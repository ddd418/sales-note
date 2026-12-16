"""고객 재고 API — 랩이 사 둔 품목(견적 한 장 단위)을 보관하며 뺄 때마다 기록하고, 엑셀로 현황을 뽑는다.

범위 규칙은 서비스 메뉴와 같다(`_dashboard_scope_users`): 영업사원은 자기 것, 매니저는 팀.
직접 만든 재고는 담당자가 누구든 보이고 고칠 수 있다.
"""

import json
import re
from datetime import date
from decimal import Decimal, InvalidOperation
from urllib.parse import quote

from django.db import transaction
from django.db.models import Prefetch, Q
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_POST

from reporting.models import CustomerStock, CustomerStockItem, CustomerStockRelease, FollowUp
from reporting.views import (
    _api_login_required_response,
    _dashboard_scope_users,
    _user_display_name,
    can_access_followup,
    get_accessible_products,
    get_user_profile,
)

MAX_ITEMS = 100
MAX_QUANTITY = 1_000_000


def _error(message, status=400):
    return JsonResponse({'success': False, 'error': message}, status=status)


def _parse_payload(request):
    try:
        payload = json.loads(request.body.decode('utf-8') or '{}')
    except (ValueError, UnicodeDecodeError):
        return None
    return payload if isinstance(payload, dict) else None


def _int_or_none(value):
    try:
        return int(value) if value not in (None, '') else None
    except (TypeError, ValueError):
        return None


def _quantity(value, label):
    try:
        quantity = int(str(value).replace(',', '').strip())
    except (TypeError, ValueError):
        raise ValueError(f'{label}은 숫자로 입력하세요.')
    if quantity < 1 or quantity > MAX_QUANTITY:
        raise ValueError(f'{label}은 1 이상이어야 합니다.')
    return quantity


def _amount(value):
    if value in (None, ''):
        return None
    try:
        amount = Decimal(str(value).replace(',', '')).quantize(Decimal('1'))
    except (InvalidOperation, ValueError):
        raise ValueError('단가는 숫자로 입력하세요.')
    if amount < 0:
        raise ValueError('단가는 0 이상이어야 합니다.')
    return amount


def _scope(request):
    profile = get_user_profile(request.user)
    scope_users, _selected = _dashboard_scope_users(request, profile)
    return scope_users, set(scope_users.values_list('id', flat=True))


def visible_stocks(request, scope_users):
    return CustomerStock.objects.filter(Q(owner__in=scope_users) | Q(created_by=request.user)).distinct()


def _can_edit(stock, viewer, scope_ids):
    return stock.owner_id in scope_ids or stock.created_by_id == viewer.id


def _stock_queryset(queryset):
    return queryset.select_related('followup', 'followup__company', 'followup__department', 'owner').prefetch_related(
        Prefetch(
            'items',
            queryset=CustomerStockItem.objects.order_by('position', 'id').prefetch_related(
                Prefetch('releases', queryset=CustomerStockRelease.objects.select_related('created_by').order_by('-released_on', '-id')),
            ),
        ),
    )


def _lab_label(followup):
    parts = [
        followup.company.name if followup.company_id else '',
        followup.department.name if followup.department_id else '',
        followup.customer_name or followup.manager or '',
    ]
    return ' · '.join(part for part in parts if part)


def _customer_payload(followup):
    return {
        'id': followup.id,
        'name': followup.customer_name or followup.manager or '담당자 미정',
        'company': followup.company.name if followup.company_id else '',
        'department': followup.department.name if followup.department_id else '',
        'label': _lab_label(followup),
        'href': f'/customers/{followup.id}/',
    }


def _released(item):
    return sum(release.quantity for release in item.releases.all())


def _item_payload(item):
    released = _released(item)
    return {
        'id': item.id,
        'productId': item.product_id,
        'code': item.code,
        'name': item.name,
        'unit': item.unit,
        'quantity': item.quantity,
        'released': released,
        'remaining': item.quantity - released,
        'unitPrice': int(item.unit_price) if item.unit_price is not None else None,
    }


def _release_payload(release, item):
    return {
        'id': release.id,
        'itemId': item.id,
        'code': item.code,
        'name': item.name,
        'unit': item.unit,
        'quantity': release.quantity,
        'date': release.released_on.isoformat(),
        'note': release.note,
        'createdBy': _user_display_name(release.created_by) if release.created_by_id else '',
    }


def _totals(items):
    quantity = sum(item.quantity for item in items)
    released = sum(_released(item) for item in items)
    return quantity, released


def _title(stock):
    return stock.title or stock.reference or '고객 재고'


def stock_summary_payload(stock, viewer, scope_ids):
    items = list(stock.items.all())
    quantity, released = _totals(items)
    dates = [release.released_on for item in items for release in item.releases.all()]
    return {
        'id': stock.id,
        'title': _title(stock),
        'reference': stock.reference,
        'customer': _customer_payload(stock.followup),
        'owner': _user_display_name(stock.owner) if stock.owner_id else '',
        'itemCount': len(items),
        'quantity': quantity,
        'released': released,
        'remaining': quantity - released,
        'emptyItems': sum(1 for item in items if item.quantity - _released(item) <= 0),
        'lastReleasedOn': max(dates).isoformat() if dates else None,
        'createdAt': timezone.localtime(stock.created_at).date().isoformat(),
        'canEdit': _can_edit(stock, viewer, scope_ids),
        'href': f'/stocks/{stock.id}/',
    }


def stock_detail_payload(stock, viewer, scope_ids):
    items = list(stock.items.all())
    releases = sorted(
        (_release_payload(release, item) for item in items for release in item.releases.all()),
        key=lambda row: (row['date'], row['id']),
        reverse=True,
    )
    return {
        **stock_summary_payload(stock, viewer, scope_ids),
        'note': stock.note,
        'items': [_item_payload(item) for item in items],
        'releases': releases,
        'exportUrl': f'/reporting/api/stocks/{stock.id}/export.xlsx',
    }


# ------------------------------------------------------------------- 읽기

@never_cache
@ensure_csrf_cookie
@require_GET
def stocks_api(request):
    auth_response = _api_login_required_response(request)
    if auth_response:
        return auth_response
    scope_users, scope_ids = _scope(request)
    stocks = _stock_queryset(visible_stocks(request, scope_users))
    query = (request.GET.get('q') or '').strip()
    for term in query.split():
        stocks = stocks.filter(
            Q(title__icontains=term) | Q(reference__icontains=term)
            | Q(followup__customer_name__icontains=term) | Q(followup__company__name__icontains=term)
            | Q(followup__department__name__icontains=term) | Q(items__name__icontains=term)
            | Q(items__code__icontains=term)
        ).distinct()
    return JsonResponse({
        'success': True,
        'source': 'django',
        'items': [stock_summary_payload(stock, request.user, scope_ids) for stock in stocks],
    })


def _visible_stock_or_404(request, scope_users, stock_id):
    return get_object_or_404(_stock_queryset(visible_stocks(request, scope_users)), pk=stock_id)


@never_cache
@ensure_csrf_cookie
@require_GET
def stock_detail_api(request, stock_id):
    auth_response = _api_login_required_response(request)
    if auth_response:
        return auth_response
    scope_users, scope_ids = _scope(request)
    stock = _visible_stock_or_404(request, scope_users, stock_id)
    return JsonResponse({'success': True, 'source': 'django', 'item': stock_detail_payload(stock, request.user, scope_ids)})


# ------------------------------------------------------------------- 쓰기

def _write_guard(request):
    auth_response = _api_login_required_response(request)
    if auth_response:
        return auth_response
    if not request.user.is_authenticated:
        return _error('로그인이 필요합니다.', status=401)
    return None


def _editable_stock_or_error(request, stock_id):
    scope_users, scope_ids = _scope(request)
    stock = _visible_stock_or_404(request, scope_users, stock_id)
    if not _can_edit(stock, request.user, scope_ids):
        return None, _error('이 고객 재고를 바꿀 권한이 없습니다.', status=403), scope_ids
    return stock, None, scope_ids


def _apply_header(stock, payload, request):
    followup_id = _int_or_none(payload.get('customerId'))
    if not followup_id:
        raise ValueError('랩(고객)을 고르세요.')
    followup = FollowUp.objects.select_related('company', 'department').filter(pk=followup_id).first()
    if followup is None or not can_access_followup(request.user, followup):
        raise ValueError('고를 수 없는 고객입니다.')
    stock.followup = followup
    stock.title = str(payload.get('title') or '').strip()[:200]
    stock.reference = str(payload.get('reference') or '').strip()[:100]
    stock.note = str(payload.get('note') or '').strip()
    if not stock.pk:
        stock.owner = request.user


def _parse_items(stock, payload, request):
    """품목 줄을 읽어 (그대로 둘 줄 {id: 값}, 새 줄 [값]) 으로 나눈다."""
    raw_items = payload.get('items')
    if not isinstance(raw_items, list) or not raw_items:
        raise ValueError('품목을 하나 이상 넣으세요.')
    if len(raw_items) > MAX_ITEMS:
        raise ValueError(f'품목은 {MAX_ITEMS}개까지 넣을 수 있습니다.')
    product_ids = {_int_or_none(raw.get('productId')) for raw in raw_items if isinstance(raw, dict)} - {None}
    products = {product.id: product for product in get_accessible_products(request).filter(pk__in=product_ids)}
    if stock.pk:
        for item in stock.items.select_related('product').filter(product_id__in=product_ids - set(products)):
            products[item.product_id] = item.product
    if product_ids - set(products):
        raise ValueError('고를 수 없는 제품이 있습니다.')

    existing = {item.id: item for item in stock.items.all()} if stock.pk else {}
    rows = []
    for index, raw in enumerate(raw_items):
        if not isinstance(raw, dict):
            continue
        product = products.get(_int_or_none(raw.get('productId')))
        description = ''
        if product is not None:
            text = (product.description or '').strip()
            description = text.splitlines()[0].strip() if text else ''
        name = str(raw.get('name') or '').strip() or description or (product.product_code if product else '')
        if not name:
            raise ValueError(f'{index + 1}번째 품목의 이름을 넣으세요.')
        item_id = _int_or_none(raw.get('id'))
        if item_id is not None and item_id not in existing:
            raise ValueError('이 재고에 없는 품목이 있습니다.')
        rows.append({
            'id': item_id,
            'product': product,
            'code': (str(raw.get('code') or '').strip() or (product.product_code if product else ''))[:100],
            'name': name[:300],
            'unit': (str(raw.get('unit') or '').strip() or (product.unit if product else '') or '')[:20],
            'quantity': _quantity(raw.get('quantity'), f'{index + 1}번째 품목 수량'),
            'unit_price': _amount(raw.get('unitPrice')),
            'position': index,
        })
    return rows, existing


def _save_items(stock, rows, existing):
    kept = {row['id'] for row in rows if row['id'] is not None}
    for item_id, item in existing.items():
        if item_id not in kept and item.releases.exists():
            raise ValueError(f'이미 뺀 기록이 있는 품목은 지울 수 없습니다: {item.name}')
    for row in rows:
        if row['id'] is not None:
            released = sum(release.quantity for release in existing[row['id']].releases.all())
            if row['quantity'] < released:
                raise ValueError(f'{row["name"]}: 이미 {released}개를 뺐으므로 수량을 그보다 줄일 수 없습니다.')
    CustomerStockItem.objects.filter(stock=stock).exclude(pk__in=kept).delete()
    for row in rows:
        values = {key: row[key] for key in ('product', 'code', 'name', 'unit', 'quantity', 'unit_price', 'position')}
        if row['id'] is not None:
            CustomerStockItem.objects.filter(pk=row['id']).update(**values)
        else:
            CustomerStockItem.objects.create(stock=stock, **values)


def _respond(request, stock_id, scope_ids, status=200):
    scope_users, _ids = _scope(request)
    stock = _visible_stock_or_404(request, scope_users, stock_id)
    return JsonResponse({'success': True, 'item': stock_detail_payload(stock, request.user, scope_ids)}, status=status)


@require_POST
def stock_create_api(request):
    guard = _write_guard(request)
    if guard:
        return guard
    payload = _parse_payload(request)
    if payload is None:
        return _error('잘못된 요청 형식입니다.')
    _scope_users, scope_ids = _scope(request)
    stock = CustomerStock(created_by=request.user)
    try:
        _apply_header(stock, payload, request)
        rows, existing = _parse_items(stock, payload, request)
        with transaction.atomic():
            stock.save()
            _save_items(stock, rows, existing)
    except ValueError as exc:
        return _error(str(exc))
    return _respond(request, stock.pk, scope_ids, status=201)


@require_POST
def stock_update_api(request, stock_id):
    """머리(랩·이름·견적 번호·메모)와 품목 줄을 통째로 바꾼다. 뺀 기록이 있는 줄은 id 로 남겨야 한다."""
    guard = _write_guard(request)
    if guard:
        return guard
    stock, error, scope_ids = _editable_stock_or_error(request, stock_id)
    if error:
        return error
    payload = _parse_payload(request)
    if payload is None:
        return _error('잘못된 요청 형식입니다.')
    try:
        with transaction.atomic():
            _apply_header(stock, payload, request)
            rows, existing = _parse_items(stock, payload, request)
            stock.save()
            _save_items(stock, rows, existing)
    except ValueError as exc:
        return _error(str(exc))
    return _respond(request, stock.pk, scope_ids)


@require_POST
def stock_delete_api(request, stock_id):
    guard = _write_guard(request)
    if guard:
        return guard
    stock, error, _scope_ids = _editable_stock_or_error(request, stock_id)
    if error:
        return error
    stock.delete()
    return JsonResponse({'success': True})


@require_POST
def stock_release_create_api(request, stock_id):
    """품목에서 수량을 뺀다: {itemId, quantity, date, note}. 남은 수량보다 많이 뺄 수 없다."""
    guard = _write_guard(request)
    if guard:
        return guard
    stock, error, scope_ids = _editable_stock_or_error(request, stock_id)
    if error:
        return error
    payload = _parse_payload(request)
    if payload is None:
        return _error('잘못된 요청 형식입니다.')
    item = stock.items.filter(pk=_int_or_none(payload.get('itemId'))).first()
    if item is None:
        return _error('품목을 고르세요.')
    try:
        quantity = _quantity(payload.get('quantity'), '뺄 수량')
    except ValueError as exc:
        return _error(str(exc))
    raw_date = str(payload.get('date') or '').strip()
    try:
        released_on = date.fromisoformat(raw_date[:10]) if raw_date else timezone.localdate()
    except ValueError:
        return _error('날짜를 다시 고르세요.')
    with transaction.atomic():
        item = CustomerStockItem.objects.select_for_update().get(pk=item.pk)
        released = sum(item.releases.values_list('quantity', flat=True))
        remaining = item.quantity - released
        if quantity > remaining:
            return _error(f'{item.name}: 남은 수량({remaining})보다 많이 뺄 수 없습니다.')
        CustomerStockRelease.objects.create(
            item=item, quantity=quantity, released_on=released_on,
            note=str(payload.get('note') or '').strip()[:200], created_by=request.user,
        )
    return _respond(request, stock.pk, scope_ids, status=201)


@require_POST
def stock_release_delete_api(request, stock_id, release_id):
    """잘못 뺀 기록을 지운다(그만큼 다시 남은 수량이 된다)."""
    guard = _write_guard(request)
    if guard:
        return guard
    stock, error, scope_ids = _editable_stock_or_error(request, stock_id)
    if error:
        return error
    release = CustomerStockRelease.objects.filter(pk=release_id, item__stock=stock).first()
    if release is None:
        return _error('뺀 기록을 찾을 수 없습니다.', status=404)
    release.delete()
    return _respond(request, stock.pk, scope_ids)


# ------------------------------------------------------------------- 엑셀

@never_cache
@require_GET
def stock_export_api(request, stock_id):
    """현황(처음 · 뺀 · 남은 수량) + 뺀 내역 두 시트."""
    auth_response = _api_login_required_response(request)
    if auth_response:
        return auth_response
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter

    scope_users, _scope_ids = _scope(request)
    stock = _visible_stock_or_404(request, scope_users, stock_id)
    items = list(stock.items.all())
    today = timezone.localdate()

    thin = Side(style='thin', color='C9D3D1')
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    head_fill = PatternFill('solid', fgColor='0F3D3E')
    head_font = Font(bold=True, color='FFFFFF')
    empty_fill = PatternFill('solid', fgColor='FBE3DE')
    total_fill = PatternFill('solid', fgColor='EEF4F2')

    wb = Workbook()
    ws = wb.active
    ws.title = '재고 현황'
    ws['A1'] = f'고객 재고 현황 — {_lab_label(stock.followup)}'
    ws['A1'].font = Font(bold=True, size=14)
    ws['A2'] = ' · '.join(part for part in [
        _title(stock) if stock.title else '',
        f'견적 번호 {stock.reference}' if stock.reference else '',
        f'기준일 {today.isoformat()}',
    ] if part)
    ws['A2'].font = Font(color='5B6770')

    headers = ['No.', '품목코드', '품목명', '단위', '처음 수량', '뺀 수량', '남은 수량', '사용률', '단가(부가세 별도)', '남은 금액(부가세 별도)', '마지막으로 뺀 날']
    header_row = 4
    for column, title in enumerate(headers, start=1):
        cell = ws.cell(row=header_row, column=column, value=title)
        cell.fill = head_fill
        cell.font = head_font
        cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        cell.border = border
    row = header_row
    for index, item in enumerate(items, start=1):
        row += 1
        released = _released(item)
        remaining = item.quantity - released
        last = max((release.released_on for release in item.releases.all()), default=None)
        values = [
            index, item.code, item.name, item.unit, item.quantity, released, remaining,
            released / item.quantity if item.quantity else 0,
            int(item.unit_price) if item.unit_price is not None else None,
            int(item.unit_price) * remaining if item.unit_price is not None else None,
            last.isoformat() if last else '',
        ]
        for column, value in enumerate(values, start=1):
            cell = ws.cell(row=row, column=column, value=value)
            cell.border = border
            cell.alignment = Alignment(vertical='center', wrap_text=column == 3)
            if remaining <= 0:
                cell.fill = empty_fill
        ws.cell(row=row, column=8).number_format = '0%'
        for column in (9, 10):
            ws.cell(row=row, column=column).number_format = '#,##0'
    quantity, released_total = _totals(items)
    row += 1
    remaining_amount = sum(
        int(item.unit_price) * (item.quantity - _released(item)) for item in items if item.unit_price is not None
    )
    totals = ['', '', '합계', '', quantity, released_total, quantity - released_total,
              released_total / quantity if quantity else 0, None, remaining_amount, '']
    for column, value in enumerate(totals, start=1):
        cell = ws.cell(row=row, column=column, value=value)
        cell.font = Font(bold=True)
        cell.fill = total_fill
        cell.border = border
    ws.cell(row=row, column=8).number_format = '0%'
    ws.cell(row=row, column=10).number_format = '#,##0'
    for column, width in enumerate([6, 16, 52, 8, 11, 10, 11, 9, 16, 18, 15], start=1):
        ws.column_dimensions[get_column_letter(column)].width = width
    ws.freeze_panes = ws.cell(row=header_row + 1, column=1)

    history = wb.create_sheet('뺀 내역')
    history_headers = ['날짜', '품목코드', '품목명', '단위', '뺀 수량', '메모', '입력한 사람']
    for column, title in enumerate(history_headers, start=1):
        cell = history.cell(row=1, column=column, value=title)
        cell.fill = head_fill
        cell.font = head_font
        cell.alignment = Alignment(horizontal='center')
        cell.border = border
    releases = sorted(
        ((release, item) for item in items for release in item.releases.all()),
        key=lambda pair: (pair[0].released_on, pair[0].id),
    )
    for index, (release, item) in enumerate(releases, start=2):
        values = [release.released_on.isoformat(), item.code, item.name, item.unit, release.quantity, release.note,
                  _user_display_name(release.created_by) if release.created_by_id else '']
        for column, value in enumerate(values, start=1):
            cell = history.cell(row=index, column=column, value=value)
            cell.border = border
    if not releases:
        history.cell(row=2, column=1, value='아직 뺀 기록이 없습니다.')
    for column, width in enumerate([12, 16, 52, 8, 10, 30, 12], start=1):
        history.column_dimensions[get_column_letter(column)].width = width
    history.freeze_panes = 'A2'

    label = re.sub(r'[\\/:*?"<>|]+', '_', f'{_lab_label(stock.followup)}_{_title(stock)}').strip()[:80] or f'stock_{stock.id}'
    filename = f'{label}_재고현황_{today.strftime("%Y%m%d")}.xlsx'
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f"attachment; filename*=UTF-8''{quote(filename)}"
    wb.save(response)
    return response
