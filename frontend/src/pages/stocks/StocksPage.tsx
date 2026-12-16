import { AlertTriangle, ArrowLeft, Download, Loader2, Minus, Package, Pencil, Plus, Search, Trash2, Undo2, X } from 'lucide-react';
import { type FormEvent, useEffect, useMemo, useState } from 'react';
import type { ServiceCustomer, ServiceProduct } from '../../api/services';
import {
  createStock,
  deleteStock,
  loadStock,
  loadStocks,
  releaseStock,
  undoStockRelease,
  updateStock,
  type StockDetail,
  type StockItem,
  type StockPayload,
  type StockSummary,
} from '../../api/stocks';
import { formatDateLabel, formatNumber, formatWon } from '../../components/shared/formatters';
import { CRM_CLIENT_NAVIGATION_EVENT } from '../../navigationEvents';
import { CustomerPicker, PartNameInput } from '../services/ServicesPage';
import '../services/services.css';
import './stocks.css';

/** 고객 재고 — 랩이 사 둔 품목을 보관하며 뺄 때마다 적고, 엑셀로 처음·뺀·남은 수량을 뽑는다. */

type Route = { kind: 'list' } | { kind: 'new' } | { kind: 'detail'; id: number } | { kind: 'edit'; id: number };

function currentRoute(): Route {
  const path = window.location.pathname.replace(/\/+$/, '/');
  if (path === '/stocks/new/') return { kind: 'new' };
  const edit = path.match(/^\/stocks\/(\d+)\/edit\/$/);
  if (edit) return { kind: 'edit', id: Number(edit[1]) };
  const detail = path.match(/^\/stocks\/(\d+)\/$/);
  if (detail) return { kind: 'detail', id: Number(detail[1]) };
  return { kind: 'list' };
}

function go(href: string) {
  window.history.pushState(null, '', href);
  window.dispatchEvent(new Event(CRM_CLIENT_NAVIGATION_EVENT));
  window.scrollTo({ top: 0, left: 0, behavior: 'auto' });
}

const errorText = (caught: unknown, fallback: string) => (caught instanceof Error ? caught.message : fallback);

const today = () => {
  const now = new Date();
  return `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}-${String(now.getDate()).padStart(2, '0')}`;
};

function ErrorBanner({ message }: { message: string }) {
  if (!message) return null;
  return (
    <div className="svc-error" role="alert">
      <AlertTriangle size={16} />
      <span>{message}</span>
    </div>
  );
}

function Meter({ quantity, remaining }: { quantity: number; remaining: number }) {
  const ratio = quantity > 0 ? Math.max(0, Math.min(1, remaining / quantity)) : 0;
  return (
    <span className={`stk-meter${remaining <= 0 ? ' empty' : ''}`} title={`남은 ${remaining} / 처음 ${quantity}`}>
      <span style={{ width: `${ratio * 100}%` }} />
    </span>
  );
}

export function StocksPage() {
  const [route, setRoute] = useState<Route>(currentRoute);

  useEffect(() => {
    const refresh = () => setRoute(currentRoute());
    window.addEventListener('popstate', refresh);
    window.addEventListener(CRM_CLIENT_NAVIGATION_EVENT, refresh);
    return () => {
      window.removeEventListener('popstate', refresh);
      window.removeEventListener(CRM_CLIENT_NAVIGATION_EVENT, refresh);
    };
  }, []);

  if (route.kind === 'new') return <StockFormView key="new" />;
  if (route.kind === 'edit') return <StockFormView id={route.id} key={`edit-${route.id}`} />;
  if (route.kind === 'detail') return <StockDetailView id={route.id} key={`detail-${route.id}`} />;
  return <StockListView />;
}

// ------------------------------------------------------------------ 목록

function StockListView() {
  const [query, setQuery] = useState('');
  const [term, setTerm] = useState('');
  const [items, setItems] = useState<StockSummary[] | null>(null);
  const [error, setError] = useState('');

  useEffect(() => {
    const timer = window.setTimeout(() => setTerm(query), 250);
    return () => window.clearTimeout(timer);
  }, [query]);

  useEffect(() => {
    let alive = true;
    loadStocks(term)
      .then((rows) => {
        if (!alive) return;
        setItems(rows);
        setError('');
      })
      .catch((caught) => alive && setError(errorText(caught, '고객 재고 목록을 불러오지 못했습니다.')));
    return () => {
      alive = false;
    };
  }, [term]);

  return (
    <section className="svc-page">
      <div className="svc-toolbar">
        <h2 className="stk-heading"><Package size={20} />고객 재고</h2>
        <label className="svc-search">
          <Search size={15} />
          <input aria-label="고객 재고 검색" onChange={(event) => setQuery(event.target.value)} placeholder="랩·품목·견적 번호" value={query} />
        </label>
        <a className="svc-primary" href="/stocks/new/" onClick={(event) => { event.preventDefault(); go('/stocks/new/'); }}>
          <Plus size={15} />새 고객 재고
        </a>
      </div>
      <p className="svc-muted stk-lead">랩이 사 둔 품목을 보관해 두고, 나갈 때마다 빼서 남은 수량을 관리합니다.</p>
      <ErrorBanner message={error} />
      {items === null && !error ? <p className="svc-muted"><Loader2 className="spin-icon" size={15} /> 불러오는 중</p> : null}
      {items && items.length === 0 ? (
        <p className="svc-empty">{term ? '맞는 고객 재고가 없습니다.' : '아직 고객 재고가 없습니다. "새 고객 재고"로 랩의 품목을 넣어 주세요.'}</p>
      ) : null}
      {items && items.length ? (
        <div className="svc-table-wrap">
          <table className="svc-table stk-table">
            <thead>
              <tr>
                <th>랩</th>
                <th>이름</th>
                <th className="svc-num">품목</th>
                <th className="svc-num">처음</th>
                <th className="svc-num">뺀</th>
                <th className="svc-num">남은</th>
                <th>남은 비율</th>
                <th>마지막으로 뺀 날</th>
              </tr>
            </thead>
            <tbody>
              {items.map((row) => (
                <tr key={row.id} onClick={() => go(row.href)}>
                  <td>
                    <strong>{row.customer.company}</strong>
                    <small>{[row.customer.department, row.customer.name].filter(Boolean).join(' · ')}</small>
                  </td>
                  <td>
                    {row.title}
                    {row.reference && row.reference !== row.title ? <small>견적 {row.reference}</small> : null}
                  </td>
                  <td className="svc-num">{row.itemCount}{row.emptyItems ? <small className="stk-empty-note">{row.emptyItems}개 소진</small> : null}</td>
                  <td className="svc-num">{formatNumber(row.quantity)}</td>
                  <td className="svc-num">{formatNumber(row.released)}</td>
                  <td className="svc-num"><strong>{formatNumber(row.remaining)}</strong></td>
                  <td><Meter quantity={row.quantity} remaining={row.remaining} /></td>
                  <td className="svc-nowrap">{row.lastReleasedOn ? formatDateLabel(row.lastReleasedOn) : '-'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : null}
    </section>
  );
}

// ------------------------------------------------------------------ 상세

function ReleaseForm({ item, busy, onSubmit, onCancel }: {
  item: StockItem;
  busy: boolean;
  onSubmit: (body: { quantity: number; date: string; note: string }) => void;
  onCancel: () => void;
}) {
  const [quantity, setQuantity] = useState('1');
  const [date, setDate] = useState(today());
  const [note, setNote] = useState('');
  const amount = Number(quantity);
  const invalid = !Number.isInteger(amount) || amount < 1 || amount > item.remaining;
  return (
    <form
      className="stk-release-form"
      onSubmit={(event) => {
        event.preventDefault();
        if (!invalid) onSubmit({ quantity: amount, date, note });
      }}
    >
      <label>
        <span>뺄 수량</span>
        <input aria-label={`${item.name} 뺄 수량`} autoFocus inputMode="numeric" max={item.remaining} min={1} onChange={(event) => setQuantity(event.target.value)} type="number" value={quantity} />
        <small>남은 {formatNumber(item.remaining)}{item.unit ? ` ${item.unit}` : ''}</small>
      </label>
      <label>
        <span>날짜</span>
        <input aria-label="뺀 날" onChange={(event) => setDate(event.target.value)} type="date" value={date} />
      </label>
      <label className="stk-release-note">
        <span>메모</span>
        <input aria-label="메모" maxLength={200} onChange={(event) => setNote(event.target.value)} placeholder="예: 랩 방문 전달" value={note} />
      </label>
      <div className="stk-release-actions">
        <button className="svc-primary" disabled={busy || invalid} type="submit"><Minus size={14} />빼기</button>
        <button className="svc-ghost" onClick={onCancel} type="button">취소</button>
      </div>
    </form>
  );
}

function StockDetailView({ id }: { id: number }) {
  const [item, setItem] = useState<StockDetail | null>(null);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [releasing, setReleasing] = useState<number | null>(null);

  useEffect(() => {
    let alive = true;
    loadStock(id)
      .then((payload) => alive && setItem(payload))
      .catch((caught) => alive && setError(errorText(caught, '고객 재고를 불러오지 못했습니다.')));
    return () => {
      alive = false;
    };
  }, [id]);

  const run = (action: () => Promise<StockDetail | void>, fallback: string) => {
    setBusy(true);
    setError('');
    action()
      .then((next) => {
        if (next) setItem(next);
        setReleasing(null);
      })
      .catch((caught) => setError(errorText(caught, fallback)))
      .finally(() => setBusy(false));
  };

  if (!item) {
    return (
      <section className="svc-page">
        <a className="svc-back" href="/stocks/"><ArrowLeft size={15} />고객 재고 목록</a>
        {error ? <ErrorBanner message={error} /> : <p className="svc-muted"><Loader2 className="spin-icon" size={15} /> 불러오는 중</p>}
      </section>
    );
  }

  const itemsById = new Map(item.items.map((row) => [row.id, row]));

  return (
    <section className="svc-page">
      <a className="svc-back" href="/stocks/" onClick={(event) => { event.preventDefault(); go('/stocks/'); }}><ArrowLeft size={15} />고객 재고 목록</a>
      <header className="stk-head">
        <div>
          <p className="svc-muted">{item.customer.label}</p>
          <h2>{item.title}</h2>
          {item.reference && item.reference !== item.title ? <small className="svc-muted">견적 번호 {item.reference}</small> : null}
        </div>
        <div className="svc-head-actions">
          <a className="svc-ghost" href={item.exportUrl}><Download size={14} />엑셀 다운로드</a>
          {item.canEdit ? (
            <>
              <a className="svc-ghost" href={`/stocks/${item.id}/edit/`} onClick={(event) => { event.preventDefault(); go(`/stocks/${item.id}/edit/`); }}><Pencil size={14} />품목 수정</a>
              <button
                className="svc-ghost"
                disabled={busy}
                onClick={() => {
                  if (!window.confirm('이 고객 재고와 뺀 기록을 모두 지울까요? 되돌릴 수 없습니다.')) return;
                  setBusy(true);
                  deleteStock(item.id)
                    .then(() => go('/stocks/'))
                    .catch((caught) => setError(errorText(caught, '삭제하지 못했습니다.')))
                    .finally(() => setBusy(false));
                }}
                type="button"
              >
                <Trash2 size={14} />삭제
              </button>
            </>
          ) : null}
        </div>
      </header>

      <div className="stk-stats">
        <div><span>처음 수량</span><strong>{formatNumber(item.quantity)}</strong></div>
        <div><span>뺀 수량</span><strong>{formatNumber(item.released)}</strong></div>
        <div className="stk-stat-main"><span>남은 수량</span><strong>{formatNumber(item.remaining)}</strong></div>
        <div><span>품목</span><strong>{item.itemCount}개{item.emptyItems ? <small> · {item.emptyItems}개 소진</small> : null}</strong></div>
      </div>

      <ErrorBanner message={error} />

      <section className="svc-card">
        <h3>품목</h3>
        <div className="svc-table-wrap stk-items-wrap">
          <table className="svc-table stk-items">
            <thead>
              <tr>
                <th>품목코드</th>
                <th>품목명</th>
                <th className="svc-num">처음</th>
                <th className="svc-num">뺀</th>
                <th className="svc-num">남은</th>
                <th>남은 비율</th>
                <th />
              </tr>
            </thead>
            <tbody>
              {item.items.map((row) => (
                <tr className={row.remaining <= 0 ? 'stk-row-empty' : ''} key={row.id}>
                  <td className="svc-nowrap stk-code-cell">{row.code || '-'}</td>
                  <td className="stk-name-cell">
                    {row.name}
                    {row.unitPrice !== null ? <small>단가 {formatWon(row.unitPrice)} (부가세 별도)</small> : null}
                    {releasing === row.id ? (
                      <ReleaseForm
                        busy={busy}
                        item={row}
                        onCancel={() => setReleasing(null)}
                        onSubmit={(body) => run(() => releaseStock(item.id, { itemId: row.id, ...body }), '수량을 빼지 못했습니다.')}
                      />
                    ) : null}
                  </td>
                  <td className="svc-num svc-nowrap" data-label="처음">{formatNumber(row.quantity)} {row.unit}</td>
                  <td className="svc-num" data-label="뺀">{formatNumber(row.released)}</td>
                  <td className="svc-num" data-label="남은"><strong>{formatNumber(row.remaining)}</strong></td>
                  <td className="stk-meter-cell"><Meter quantity={row.quantity} remaining={row.remaining} /></td>
                  <td className="svc-nowrap stk-action-cell">
                    {item.canEdit && row.remaining > 0 && releasing !== row.id ? (
                      <button className="svc-ghost stk-minus" disabled={busy} onClick={() => setReleasing(row.id)} type="button">
                        <Minus size={14} />빼기
                      </button>
                    ) : null}
                    {row.remaining <= 0 ? <span className="stk-empty-note">소진</span> : null}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="svc-card">
        <h3>뺀 내역</h3>
        {item.releases.length ? (
          <ul className="stk-history">
            {item.releases.map((release) => (
              <li key={release.id}>
                <span className="svc-nowrap">{formatDateLabel(release.date)}</span>
                <span>
                  <strong>{itemsById.get(release.itemId)?.name ?? release.name}</strong>
                  {release.note ? <small>{release.note}</small> : null}
                </span>
                <span className="svc-num svc-nowrap">-{formatNumber(release.quantity)} {release.unit}</span>
                <span className="svc-muted svc-nowrap">{release.createdBy}</span>
                {item.canEdit ? (
                  <button
                    aria-label="이 기록 되돌리기"
                    className="svc-icon"
                    disabled={busy}
                    onClick={() => {
                      if (!window.confirm(`${release.name} ${release.quantity}${release.unit} 뺀 기록을 지우고 남은 수량에 되돌릴까요?`)) return;
                      run(() => undoStockRelease(item.id, release.id), '되돌리지 못했습니다.');
                    }}
                    title="되돌리기"
                    type="button"
                  >
                    <Undo2 size={14} />
                  </button>
                ) : null}
              </li>
            ))}
          </ul>
        ) : <p className="svc-muted">아직 뺀 기록이 없습니다. 품목 줄의 "빼기"로 기록하세요.</p>}
      </section>

      {item.note ? (
        <section className="svc-card">
          <h3>메모</h3>
          <p className="stk-note">{item.note}</p>
        </section>
      ) : null}
    </section>
  );
}

// ------------------------------------------------------------------ 입력·수정

type ItemRow = {
  key: number;
  id?: number;
  productId: number | null;
  code: string;
  name: string;
  unit: string;
  quantity: string;
  unitPrice: string;
  released: number;
};

let rowKey = 0;
const emptyRow = (): ItemRow => ({ key: ++rowKey, productId: null, code: '', name: '', unit: '', quantity: '1', unitPrice: '', released: 0 });

function StockFormView({ id }: { id?: number }) {
  const [customer, setCustomer] = useState<ServiceCustomer | null>(null);
  const [title, setTitle] = useState('');
  const [reference, setReference] = useState('');
  const [note, setNote] = useState('');
  const [rows, setRows] = useState<ItemRow[]>([emptyRow()]);
  const [loading, setLoading] = useState(Boolean(id));
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (!id) return undefined;
    let alive = true;
    loadStock(id)
      .then((item) => {
        if (!alive) return;
        setCustomer({ ...item.customer, phone: '', email: '' });
        setTitle(item.title === item.reference ? '' : item.title);
        setReference(item.reference);
        setNote(item.note);
        setRows(item.items.map((row) => ({
          key: ++rowKey,
          id: row.id,
          productId: row.productId,
          code: row.code,
          name: row.name,
          unit: row.unit,
          quantity: String(row.quantity),
          unitPrice: row.unitPrice !== null ? String(row.unitPrice) : '',
          released: row.released,
        })));
      })
      .catch((caught) => alive && setError(errorText(caught, '고객 재고를 불러오지 못했습니다.')))
      .finally(() => alive && setLoading(false));
    return () => {
      alive = false;
    };
  }, [id]);

  const setRow = (key: number, patch: Partial<ItemRow>) => setRows((current) => current.map((row) => (row.key === key ? { ...row, ...patch } : row)));
  const total = useMemo(() => rows.reduce((sum, row) => sum + (Number(row.quantity) || 0), 0), [rows]);

  const submit = (event: FormEvent) => {
    event.preventDefault();
    const body: StockPayload = {
      customerId: customer?.id ?? null,
      title,
      reference,
      note,
      items: rows
        .filter((row) => row.name.trim() || row.code.trim() || row.productId)
        .map((row) => ({
          ...(row.id ? { id: row.id } : {}),
          productId: row.productId,
          code: row.code,
          name: row.name,
          unit: row.unit,
          quantity: Number(row.quantity),
          unitPrice: row.unitPrice.replace(/,/g, ''),
        })),
    };
    setSaving(true);
    setError('');
    (id ? updateStock(id, body) : createStock(body))
      .then((saved) => go(saved.href))
      .catch((caught) => setError(errorText(caught, '저장하지 못했습니다.')))
      .finally(() => setSaving(false));
  };

  if (loading) return <section className="svc-page"><p className="svc-muted"><Loader2 className="spin-icon" size={15} /> 불러오는 중</p></section>;

  const back = id ? `/stocks/${id}/` : '/stocks/';
  return (
    <section className="svc-page">
      <a className="svc-back" href={back} onClick={(event) => { event.preventDefault(); go(back); }}><ArrowLeft size={15} />{id ? '고객 재고로' : '고객 재고 목록'}</a>
      <h2 className="stk-heading">{id ? '고객 재고 수정' : '새 고객 재고'}</h2>
      <form className="stk-form" onSubmit={submit}>
        <section className="svc-card">
          <h3>랩</h3>
          <div className="stk-form-grid">
            <CustomerPicker label="랩(고객)" onChange={setCustomer} placeholder="교수님·담당자·학교·연구실 이름" value={customer} />
            <label className="svc-field">
              <span>이름</span>
              <input maxLength={200} onChange={(event) => setTitle(event.target.value)} placeholder="예: 11월 연구재료" value={title} />
            </label>
            <label className="svc-field">
              <span>견적 번호</span>
              <input maxLength={100} onChange={(event) => setReference(event.target.value)} placeholder="예: 2026/11/13-13" value={reference} />
            </label>
          </div>
          <label className="svc-field">
            <span>메모</span>
            <textarea onChange={(event) => setNote(event.target.value)} placeholder="보관 장소·전달 방법 등" rows={2} value={note} />
          </label>
        </section>

        <section className="svc-card">
          <h3>품목 <small className="svc-muted">· 처음 수량 합계 {formatNumber(total)}</small></h3>
          <p className="svc-muted svc-hint">품목명 칸에 제품 코드나 이름을 치면 제품 목록에서 고를 수 있습니다. 이미 뺀 기록이 있는 품목은 지울 수 없고, 수량도 뺀 것보다 줄일 수 없습니다.</p>
          <div className="stk-item-head">
            <span>품목명</span><span>품목코드</span><span>단위</span><span>수량</span><span>단가(부가세 별도)</span><span />
          </div>
          <div className="stk-item-rows">
            {rows.map((row, index) => (
              <div className="stk-item-row" key={row.key}>
                <PartNameInput
                  onChange={(value) => setRow(row.key, { name: value })}
                  onPick={(product: ServiceProduct | null) => {
                    if (!product) {
                      setRow(row.key, { productId: null });
                      return;
                    }
                    setRow(row.key, {
                      productId: product.id,
                      name: product.name,
                      code: product.code,
                      unit: product.unit,
                      unitPrice: product.price ? String(product.price) : row.unitPrice,
                    });
                  }}
                  part={{ productId: row.productId, name: row.name }}
                />
                <input aria-label={`품목코드 ${index + 1}`} onChange={(event) => setRow(row.key, { code: event.target.value })} placeholder="품목코드" value={row.code} />
                <input aria-label={`단위 ${index + 1}`} onChange={(event) => setRow(row.key, { unit: event.target.value })} placeholder="pk" value={row.unit} />
                <input aria-label={`수량 ${index + 1}`} inputMode="numeric" min={Math.max(1, row.released)} onChange={(event) => setRow(row.key, { quantity: event.target.value })} type="number" value={row.quantity} />
                <input aria-label={`단가 ${index + 1}`} inputMode="numeric" onChange={(event) => setRow(row.key, { unitPrice: event.target.value })} placeholder="선택" value={row.unitPrice} />
                <button
                  aria-label={`품목 ${index + 1} 지우기`}
                  className="svc-icon"
                  disabled={row.released > 0}
                  onClick={() => setRows((current) => (current.length > 1 ? current.filter((other) => other.key !== row.key) : [emptyRow()]))}
                  title={row.released > 0 ? `이미 ${row.released}개를 뺀 품목이라 지울 수 없습니다` : '지우기'}
                  type="button"
                >
                  <X size={14} />
                </button>
              </div>
            ))}
          </div>
          <button className="svc-ghost" onClick={() => setRows((current) => [...current, emptyRow()])} type="button"><Plus size={14} />품목 추가</button>
        </section>

        <ErrorBanner message={error} />
        <div className="svc-form-actions">
          <button className="svc-primary" disabled={saving} type="submit">{saving ? <Loader2 className="spin-icon" size={15} /> : null}저장</button>
        </div>
      </form>
    </section>
  );
}
