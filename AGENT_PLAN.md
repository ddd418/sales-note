# AGENT_PLAN.md

## 2026-12-21 고객 재고 엑셀에서 가격 제거

**Background**: 사용자 — "고객 재고 엑셀 다운 받으면 가격이 보이거든? 가격은 다 빼 안보이게 해 재고만 보이게 해".

**Scope**: `stock_export_api` 재고 현황 시트에서 "단가(부가세 별도)"·"남은 금액(부가세 별도)" 열과 합계 금액을 뺐다. 열: No.·품목코드·품목명·단위·처음·뺀·남은 수량·사용률·마지막으로 뺀 날. 뺀 내역 시트는 원래 가격 없음. 화면·API·저장 데이터의 단가는 그대로. 테스트에 "엑셀 어디에도 가격 없음" 확인 추가, `CustomerStockApiTests` 5 OK.

**배포**: e2f2058 web SUCCESS, smoke ok.

## 2026-12-16 새 메뉴 "고객 재고" — 랩별 보관 품목, 빼기 기록, 엑셀 현황

**Background**: 사용자 — 메뉴에 "고객스탁(더 자연스러운 이름 가능)"을 만들고, 랩을 골라 품목을 넣고, 품목과 수량을 뺄 수 있게, 엑셀로 총 품목 대비 뺀 것·남은 것을 보이게. 첫 데이터로 견적서(11월 연구재료, 8품목) 품목을 한은영 교수 랩으로 만들어 두기.

**Model (0140)**: `CustomerStock`(고객=FollowUp, 이름, 견적 번호, 메모, 담당자) → `CustomerStockItem`(제품 FK 선택, 품목코드·품목명·단위, 처음 수량, 단가 부가세 별도) → `CustomerStockRelease`(뺀 수량·날짜·메모·입력자). 남은 수량 = 처음 - 뺀 합.

**API** (`reporting/api/stocks.py`, `/reporting/api/stocks/...`): 목록(검색), 상세, 만들기, 수정(머리+품목 통째, 뺀 기록 있는 줄은 삭제 불가·뺀 것보다 줄이기 불가), 삭제, 빼기(남은 수량 초과 불가, select_for_update), 빼기 되돌리기, 엑셀(시트1 재고 현황: 처음·뺀·남은·사용률·남은 금액·마지막 뺀 날 + 합계, 소진 줄 강조 / 시트2 뺀 내역). 범위는 서비스와 같음(담당자 범위 + 직접 만든 것).

**Frontend**: `/stocks/` 목록·`/stocks/new/`·`/stocks/<id>/`·`/stocks/<id>/edit/`. 서비스 화면의 고객 검색·제품 검색 칸(`CustomerPicker`, `PartNameInput`)을 내보내 재사용. 메뉴(내비 API·기본 메뉴·라우트·셸 메타). 모바일에서는 품목을 카드로 쌓음.

**MCP**: 쓰기 도구 설명에 stocks 경로 추가(쓰기 토큰은 기존 정책으로 바로 사용 가능, 삭제는 확인 필요). 읽기 허용 목록은 손대지 않음.

**Checks**: `CustomerStockApiTests` 5 OK, 전체 589 중 기존 3개만 실패, tsc, build, 로컬 Playwright(입력→빼기→엑셀→되돌리기→목록→모바일).

**배포**: 5f8b1ca, web 0cee4a59 SUCCESS(0140 적용), salesnote-mcp 39f49c28 SUCCESS, smoke ok. MCP 쓰기로 첫 고객 재고(#1, 8품목·152개) 생성.

## 2026-11-21 아침회의 활동: 같은 고객의 납품·견적은 카드 두 장

**Background**: 사용자 — 이번 주 견적(큰 금액)이 전진에 안 나온다. 확인: 같은 고객이 그 주에 납품과 견적이 둘 다 있어 납품(수주) 카드 하나로 합쳐졌다.

**Scope**:
- `_week_orders` 가 고객별로 납품·견적을 따로 돌려준다. `_auto_movement` 키를 (고객, 카드)로: 기본 카드('') + 기본 카드가 전진이 아닌 칸에 있을 때 견적 카드('quote')를 전진 칸에 따로.
- `MeetingMovementOverride.card` 추가(0139), 유일 조건 (주, 고객, 카드). 보정 API 에 `card`.
- 화면: 카드 키 `key`(고객 id / "id:quote"), 옮기기·지우기·되살리기가 카드별로.
- 테스트 확장(견적 카드만 지우면 수주 카드는 남음). 회의 테스트 32 OK, tsc, build.
- 배포: 891265f web SUCCESS, 0139 적용, smoke ok.

## 2026-11-21 아침회의: 그 주 새 납품이 있으면 단계가 뒤로 갔어도 수주

**Background**: 사용자 — 요약 수주가 1건으로 나온다(2건이어야 함). 확인: 한 고객은 그 주 납품이 있는데 파이프라인 단계가 수주→견적으로 바뀌어 단계 변경 기준 "후퇴"로 분류됐다.

**Scope**: `_auto_movement` — 단계 변경으로 잡힌 고객이라도 그 주에 새 납품 일정이 있고 분류가 수주·실주가 아니면 수주로 바꾸고 "발주 → 날짜 납품"으로 표시. 단계가 수주로 바뀐 건은 단계 라벨 그대로. 테스트 확장, 회의 테스트 32 OK.

**배포**: c1428d9 web SUCCESS, smoke ok.

## 2026-11-21 아침회의: 새 견적 일정도 활동(전진)에, 요약에 "수주" 칸

**Background**: 사용자 — "견적일정도 활동에 떠야지", "요약에는 수주된게 왜 하나밖에 반영이 안돼". 요약 매출·"납품 완료"는 완료된 납품만 센다(예정 상태 납품은 빠짐).

**Scope**:
- `_week_orders`: 그 주에 새로 만든 견적 일정도 묶는다. 납품이 있으면 납품 우선(수주), 견적만 있으면 전진("현재 단계 → 11/19 견적", 금액 = 견적 일정 금액).
- 요약 장면에 "수주 N건 · 금액" 칸 추가 = 활동 장면 수주 칸과 같은 숫자(단계 수주 + 발주 접수, 손 보정 포함). 주 매출은 그대로 납품 완료 기준.
- 테스트 확장. 회의 테스트 32 OK, tsc, build.
- 배포: 43457e9 web SUCCESS, smoke ok.

## 2026-11-21 아침회의 활동: 단계 변화 없는 재주문(새 납품 일정)도 수주 칸에

**Background**: 사용자 — 이번 주 발주가 들어온 고객들이 회의 활동 장면에 안 보인다. 확인 결과 이미 "수주" 단계인 고객이라 단계 변경 기록이 없어 잡히지 않았다.

**Scope**:
- `_week_orders`: 그 주에 새로 만든(created_at) 납품 일정(취소 제외)을 고객별로 묶어 금액·라벨("11/20 납품"/"납품 N건").
- `_auto_movement`: 단계 변경으로 안 잡힌 고객 중 발주가 있으면 won 으로("발주 → 날짜 납품"). 손 보정(옮기기·지우기)도 그대로 적용.
- 발주만 있는 주도 활동 장면을 보여준다(tracked).
- 테스트 `test_new_delivery_order_for_won_customer_shows_as_won`. 회의 테스트 32 OK, tsc, build. 커밋 1959c0f.

## 2026-11-19 수리완료보고서: 의뢰처 있는 건은 가격 숨김

**Background**: 사용자 — "서비스 에서 의뢰처 있는 곳은 보고서에서 가격 안나오게 해줘".

**Scope**: `ServiceReportPage.tsx` — `item.requester` 가 있으면 부품 표의 단가·금액 열, 공급가/부가세/합계 줄, "부가세 별도" 안내, 비용 칸의 청구 금액을 뺀다(유상/무상 글자만). 서비스 상세 화면·저장 데이터는 그대로. tsc, build.

**배포**: 316e4d3, web a1070362 SUCCESS, smoke ok.

## 2026-11-15 아침회의 서비스: 안 끝난 건은 접수일과 상관없이 지난주·이번주에 표시

**Background**: 사용자 — "아침회의에서 서비스 부분 아직 대기인거는 언제꺼여도 저번주 이번주에 다 보이게 해".

**Scope**:
- `_week_cases`: 기준 주가 지난주 이상이면 그 주 접수 건 + 상태가 접수·진행중·대기(`OPEN_STATUSES`)인 건 전부. 더 지난 주는 그 주 것만.
- 회의 서비스 payload 에 `date`(접수일), `open` 추가. 화면은 안 끝난 건에 "대기 · 11/3 접수" 표시.
- 순서 바꾸기·추가 위치 계산도 같은 범위를 쓴다.
- 테스트 `test_unfinished_services_show_in_last_and_this_week_regardless_of_date`. 회의·서비스 테스트 49 OK, tsc, build.
- 배포: 41adbd5 web SUCCESS, smoke ok.

## 2026-11-15 (정정) 위임은 고객 화면만 — 매출·대시보드·회의는 본인 것만

**Background**: 사용자 — "김도엽 과장의 매출까지 내가 가져오게 하면 어떻게 매출은 따로 관리 되어야해 내 매출만 잡아야지". f5d37d9 에서 영업사원 범위(`_dashboard_scope_users`) 전체에 위임 동료를 넣은 것이 잘못.

**Scope**:
- `_dashboard_scope_users(..., include_delegated=False)` 기본은 본인만. 고객 화면 API 7곳만 `include_delegated=True`: 고객 목록·상세, 계정 상세·수정·담당자 저장, 고객/계정 납품 엑셀.
- 대시보드·매출 상세·파이프라인·아침회의·서비스·노트/일정 목록·데모·선결제는 본인만(위임 전과 같음).
- 수정 권한(`can_modify_user_data` 등)은 위임 그대로.
- 테스트 `test_delegated_coworker_revenue_is_not_counted_as_mine`(대시보드·회의 매출 0, 회의 담당자 목록 본인만, 고객 목록·상세는 보임).
- 배포: a8ddb95, web e5635a25 SUCCESS, smoke ok. 전체 582 중 기존 3개만 실패.

## 2026-11-15 아침회의 "활동" 장면을 손으로 옮기기·지우기·넣기

**Background**: 사용자 — "아침회의에서 활동쪽 매커니즘이 잘못되어있는데 이걸 바로잡긴 어려우니까 이거 내가 직접 옮기고 삭제하고 추가할 수 있게해줘".

**Scope**:
- 모델 `MeetingMovementOverride`(0138): 주(week_start)+고객 하나당 한 줄, group = won/advanced/regressed/lost/created/hidden. 고객 실제 파이프라인 단계는 건드리지 않음(회의 화면 보정용).
- `_movement`: 자동 분류(`_auto_movement`, 단계 변경 기록) 위에 보정을 덮는다 — 옮긴 건(adjusted), 지운 건(hidden 목록으로 되살리기 가능), 직접 넣은 건(manual, "직접 추가 → 현재 단계"). 보정이 있는 주는 기록 전이라도 보여줌.
- API `POST /reporting/api/pipeline-meeting/movement/set/` {week, followupId, group}; group 빈 값 = 자동 분류로 되돌리기. 자동과 같아지면 보정 줄 삭제. 범위 밖 고객 403.
- 화면: 카드 드래그로 칸 이동, 카드의 칸 선택·휴지통·"원래대로", 칸 머리 + 로 고객 검색 추가(후퇴·실주 칸은 분류 선택), "지운 건 N" 되살리기, 기록 없는 주는 "직접 채우기".
- 테스트 3개(PipelineMeetingApiTests). 회의 테스트 30 OK, tsc, build, 로컬 Playwright(추가→옮기기→지우기) 확인.
- 배포: 41556fe, web d7dceb46 SUCCESS, 0138 적용, smoke ok.

## 2026-11-13 위임: 김도엽 과장님 고객·일정·기록을 안재현이 보고 수정

**Background**: 사용자 — "김도엽과장님이 추가한 고객이어도 나도 모두 열람 가능하고 수정까지 가능하게 해줘 지금 어차피 김도엽 과장님 이 시스템 안씀". 선택지 중 "위임"(주인은 그대로, 보기·수정만) 선택.

**Scope**:
- `UserProfile.delegated_users`(M2M, 0137) + `delegated_user_ids()` 캐시. 관리자 화면 사용자 프로필에서 바꿀 수 있음(filter_horizontal).
- `can_modify_user_data` / `can_access_user_data` / `can_access_followup`: 위임받은 사용자의 데이터 허용. 매니저는 그대로 읽기 전용.
- `_dashboard_scope_users` 영업사원 범위 = 자기 + 위임받은 사용자 → React 고객 목록·상세·대시보드·서비스 범위에 같이 보임(담당은 김도엽 그대로).
- 0137 RunPython: username `dkswogus95` 에게 이름 "김도엽"(성+이름, 공백 무시) 사용자를 위임. 정확히 1명일 때만, 배포 로그에 `delegation 0137: granted owner_id=..` / `skipped` 출력.
- 남은 한계: 본인 것만 지우게 한 일부 경로(예: 일정 삭제 API `schedule.user_id != request.user.id`)는 그대로.
- 테스트 `test_delegated_coworker_customers_are_visible_and_editable`, `test_delegation_migration_matches_by_name`. 전체 578, 기존 3개만 실패.
- 배포: f5d37d9, web b4091ee8 SUCCESS, smoke ok. 배포 로그 `delegation 0137: granted owner_id=2`.

## 2026-11-13 서비스 현황 "교체 부품" 개수에서 교정(calibration) 제외

**Background**: 사용자 — "교체 부품 개수 세는거 서비스 대시보드에서 calibration 도 같이 세고있거든? 그럼 안돼".

**Scope**:
- `reporting/api/services.py` `is_calibration_part`: 품번이 `..._Calibration`/`calibration`/KOLAS 포함, 또는 부품명에 "교정"·KOLAS·끝이 "Calibration" 이면 교정 작업 줄로 보고 개수에서 뺀다. "Calibration key", "calibration screw" 같은 실제 부품은 센다.
- 연간 현황 `partsCount`, 목록 행 `partsCount` 둘 다 적용. 부품 목록·금액 합계는 그대로(교정비도 금액에는 들어감).
- 테스트 `test_parts_count_skips_calibration_lines`. ServiceMenuApiTests 18 OK.
- 배포: f93960b, web bdb50175 SUCCESS, smoke ok. 운영 확인: 연간 교체 부품 12개(#13 10, #12 0, #11 2).

## 2026-11-13 (정정) 부품 단가는 부가세 별도 그대로, 합계만 부가세 포함

**Background**: 사용자 — "입력을 부품 가 그대로 입력하면 합계는 부가세 포함으로 나오게 하라고". 앞 작업(89d0244)에서 단가에 ×1.1 을 한 것은 요청을 잘못 읽은 것.

**Scope**:
- 제품에서 고른 단가 = 정상가 그대로(×1.1 제거). 단가·줄 금액은 부가세 별도.
- 상세 API 에 `partsVat`, `partsTotal`(= 공급가 합계 × 1.1, 원 단위 반올림) 추가. `partsAmount` 는 공급가 합계 그대로.
- 상세·보고서 부품 표 아래: 공급가 합계 / 부가세(10%) / 합계(부가세 포함). 입력 화면: "공급가 X · 합계 Y (부가세 포함)".
- 유상 청구 금액 자동 입력 = 부품 공급가 합계 × 1.1.
- MCP 설명 정정 후 salesnote-mcp 재배포.

**Checks**: ServiceMenuApiTests 17 OK, tsc, build.

**배포**: aa2d801, web 41f181fd SUCCESS, salesnote-mcp b65d3cae SUCCESS, smoke ok. 운영 제품 검색 price 가 정상가 그대로(10,000)인 것 확인. 89d0244~aa2d801 사이 저장된 #13 부품 단가는 정상가 그대로라 고칠 데이터 없음.

## 2026-11-13 서비스 교체 부품 단가 = 부가세 포함

**Background**: 사용자 — "서비스 부품 넣을때 가격들어가는데 왜 부가세 별도라고 안내 안나옴 차라리 그럼 부가세 포함한 가격이 들어가게 하셈".

**Scope**:
- `product_part_payload` price = 제품 정상가(부가세 별도) × 1.1, 원 단위 반올림(ROUND_HALF_UP). 제품 검색을 쓰는 곳은 서비스 메뉴뿐.
- 저장값(`ServicePart.unit_price`)은 그대로 입력한 금액 — 이제 "부가세 포함 단가"로 읽는다. 모델 변경 없음. 이미 저장된 부품 단가는 바꾸지 않음.
- 표시: 입력 칸 "단가(부가세 포함)", 제품 목록 가격 "(부가세 포함)", 안내 문구, 부품 합계, 상세 표 머리, 보고서 "4. 교체 부품 (금액은 부가세 포함)"·"합계 (부가세 포함)".
- MCP 도구 설명에 unitPrice 는 부가세 포함이라고 적고 salesnote-mcp 재배포.

**Checks**: pyflakes, ServiceMenuApiTests 16 OK, tsc, build. 커밋 89d0244.

**배포**: web e86d3333 SUCCESS, salesnote-mcp 8eec434a SUCCESS, smoke ok.

**추가(같은 날)** — 사용자: "청구 금액 (원)을 입력안해도 유상이면 자동입력되게해".
- `_apply_payload`: 유상인데 청구 금액이 비면 단가 적힌 부품의 합계(부가세 포함)를 넣는다. 단가 있는 부품이 없으면 비움. 직접 적은 금액은 그대로. 화면 placeholder·안내 문구, MCP 설명에도 적음.
- 테스트 `test_paid_case_without_amount_uses_parts_total`. ServiceMenuApiTests 17 OK, tsc, build.
- 배포: 커밋 dba04ec, web 9e3a8986 SUCCESS, salesnote-mcp 46d74b55 SUCCESS, smoke ok.

## 2026-11-12 장비 "모델" → "브랜드", "판단" → "점검", 서비스 MCP CRUD

**Background**: 사용자 — "모델 이 아니라 브랜드가 맞을거같아", "판단 을 점검으로 바꾸고", "서비스 여기도 mcp로 CRUD 다 할수있게하셈".

**추가 Scope(점검·MCP)**:
- "판단" 표시를 "점검"으로: 상세 흐름(증상→점검→조치), 입력 칸, 지난 이력, 보고서 "2. 점검 결과", 오류 문구. DB 칸(`diagnosis`)은 그대로, 표시 이름만(0136 에 AlterField 포함).
- MCP: 서비스 읽기 API 5개(`services_api`, `service_detail_api`, `service_form_api`, `service_customer_search_api`, `service_product_search_api`)를 읽기 토큰 허용 목록에 추가. 쓰기(만들기·수정)는 기존 쓰기 토큰 정책으로 이미 가능, 삭제는 확인 헤더(428). `salesnote-mcp/server.py` 도구 설명에 서비스 경로·payload 예시 추가 → `railway up ./salesnote-mcp --service salesnote-mcp` 로 배포. 테스트 `test_mcp_tokens_can_read_and_write_services`.

**Scope**:
- 모델(0136): `ServiceCase.model_name`, `ServiceEquipment.model_name` 을 `brand`(브랜드)로 이름 변경(RenameField — 이미 적은 값은 그대로 브랜드 칸으로 옮겨짐).
- API: 장비 항목 키 `modelName` → `brand`. 표시 순서는 "브랜드 장비명"(예: Hanil 원심분리기). 고객 상세 `assetModelName` 은 연결된 고객 장비의 모델만, `assetBrand` 추가.
- React: 입력 칸 순서 브랜드 · 장비명 · 시리얼 · 메모, 상세·목록·아침회의는 "브랜드 장비명", 수리완료보고서 칸·표 머리글 "브랜드".
- 테스트: 0134 복사 함수를 현재 모델로 부르던 테스트는 제거(그 함수는 0134 시점 모델에서만 돎, 이미 운영 적용).

**DB change required**: Yes — 0136(이름 변경). 시작 시 migrate.

**Deploy**: Done. `cdd69b0` → Railway `web` `480b1675-dc10-4afb-934f-fccf208c4796` SUCCESS, `post_deploy_smoke` ok. `salesnote-mcp` `c397f4ac-651f-4001-bf08-75142963286a` SUCCESS. 운영 MCP `salesnote_read services/form/` 200 확인. 운영 화면은 사용자 확인 대기.

**검증**: 서비스·아침회의·MCP 토큰 테스트 통과, 전체 회귀 573개 — 실패 3건은 기존 무관 결함(점검·MCP 변경 전 실행, 그 변경은 대상 테스트 33개로 확인). tsc 0, 빌드 성공. 로컬 Playwright: 기존 모델 값이 브랜드 칸으로 옮겨진 것 확인 → 브랜드 입력 → 상세/목록 "Hanil 원심분리기 외 2대"/아침회의/보고서 머리글 "브랜드".

---

## 2026-11-12 교체 부품을 제품 목록에서 고르기

**Background**: 사용자 — "교체 부품 이거는 제품에서 끌어올수 있게하자".

**Scope**:
- 모델(0135): `ServicePart.product`(제품 FK, 선택, SET_NULL — 제품이 지워져도 부품명·품번·단가는 남음).
- API `GET /reporting/api/services/products/?q=`: 제품 메뉴와 같은 범위(`get_accessible_products`, 활성 제품)에서 제품 코드·설명·규격으로 찾는다(20건). 부품명 = 설명 첫 줄(없으면 코드), 품번 = 제품 코드, 단가 = 정상가.
- 저장: 부품 줄의 `productId` 는 볼 수 있는 제품만 허용(아니면 400). 이미 그 기록에 붙어 있던 제품은 나중에 판매 중지돼도 유지. 부품명·품번이 비면 제품 값으로 채움.
- React: 부품명 칸에 치면 제품 검색 목록이 뜨고, 고르면 부품명·품번·단가가 채워지며 "제품" 표시(눌러서 연결 해제). 목록에 없으면 적은 그대로 저장.

**DB change required**: Yes — 0135(필드 추가). 시작 시 migrate.

**검증**: `ServiceMenuApiTests` 16개 통과(제품 검색 범위·비활성 제외, 제품에서 고른 부품 저장, 다른 회사 제품 400, 판매 중지 뒤 유지, 제품 삭제 뒤 부품 보존). 전체 회귀 574개 — 실패 3건은 기존 무관 결함. tsc 0, 빌드 성공. 로컬 Playwright: "펌프" 검색 → 2개 → 선택 시 이름·품번·단가 채움·"제품" 표시 → 직접 적은 부품과 함께 저장 → 상세·API 확인.

**Deploy**: Done. `ad46678` → Railway `web` `eda17692-363b-4b3e-a117-24fe8bfab854` SUCCESS, `post_deploy_smoke` ok, 제품 검색 API 비로그인 401. 운영 화면은 사용자 확인 대기.

---

## 2026-11-12 아침회의 서비스 장면 = 장비 목록

**Background**: 사용자 — "아침회의에 보이는 한 줄 요약은 하지 말고 아침회의에 서비스는 장비가 리스트로 보이게만 하자".

**Scope**:
- 회의 API 서비스 항목에 `equipments`(장비명·모델·시리얼) 추가(장비 prefetch).
- 회의 서비스 장면: 기관별로 서비스 건마다 장비 목록(장비명 모델 · S/N)만 보인다. 장비가 없으면 "장비 미입력". 고객 이름·"서비스 상세" 링크와 끌어서 순서 바꾸기는 그대로.
- 회의 화면의 빠른 입력 칸·내용 수정·삭제 버튼 제거(입력·수정은 서비스 메뉴, 머리글에 "서비스 기록 추가" 링크). 백엔드 회의 서비스 생성/수정/삭제 API 는 남겨 둠(화면에서 안 씀).
- 서비스 입력 화면 "한 줄 요약" 안내 문구에서 아침회의 언급 제거(서비스 목록 제목으로만 쓰임).

**DB change required**: No.

**검증**: 서비스·아침회의 테스트 41개 통과(회의 응답의 장비 목록 확인 추가). tsc 0, 빌드 성공. 로컬 Playwright: 이번 주 선택 → 서비스 장면에 장비 3대 목록, 입력 칸·수정 버튼 없음. 전체 회귀는 생략(회의·서비스 파일만 바뀜).

**Deploy**: Done. `77c300d` → Railway `web` `f71eb9f7-42a9-43a7-85a2-9fdab70d3dcf` SUCCESS, `post_deploy_smoke` ok. 운영 화면은 사용자 확인 대기.

---

## 2026-11-12 서비스 기록에 장비 여러 대

**Background**: 사용자 — "왜 장비는 하나밖에 못적음?". 처음 설계가 서비스 1건 = 장비 1대였다. 한 번 방문해서 여러 대를 보는 경우를 빠뜨렸다.

**Scope**:
- 모델(0134): `ServiceEquipment`(장비명·모델·시리얼·장비별 메모·순서, 시리얼 인덱스) 신설. 기존 기록의 장비 칸(또는 연결된 고객 장비)은 첫 줄로 복사. 첫 장비는 `ServiceCase.equipment_name/model_name/serial_number` 에도 계속 옮겨 둔다(고객 상세처럼 장비 하나만 보여주는 곳용).
- API: payload `equipments: [{name, modelName, serialNumber, note}]`(최대 30대, 빈 줄 무시, 예전 한 대 형식도 받음). 목록은 "원심분리기 CF-100 외 2대" + 시리얼 전부, 검색은 모든 장비의 이름·모델·시리얼·메모, 지난 이력·반복 시리얼은 어느 장비의 시리얼이든 겹치면 연결.
- React: 입력 화면 장비 줄 추가/삭제(장비별 메모 칸), 상세 장비 목록, 수리완료보고서는 1대면 기존 칸, 2대 이상이면 장비 표(No./장비명/모델/시리얼/비고). 증상·판단·조치·부품은 그대로 한 건에 함께.

**DB change required**: Yes — 0134(스키마 + 데이터 복사). 시작 시 migrate.

**검증**: `ServiceMenuApiTests` 14개(장비 여러 대 저장/수정/비우기, 두 번째 장비 시리얼로 이력·반복·검색, 0134 복사) + 아침회의 테스트 41개 통과. 전체 회귀 572개 — 실패 3건은 기존 무관 결함. tsc 0, 빌드 성공. 로컬 Playwright: 3대 입력(빈 줄 삭제) → 상세 3대 → 목록 "외 2대"·시리얼 3개 → 수정 화면 복원 → 보고서 장비 표 → 휴대폰 폭 입력.

**Deploy**: Done. `c24e9f4` → Railway `web` `e597954a-802c-4be7-b387-96933488ffe9` SUCCESS, `post_deploy_smoke` ok. 운영 화면은 사용자 확인 대기.

**Known limitations**: 부품을 장비별로 나눠 적는 칸은 없다(부품은 건 단위).

---

## 2026-11-12 서비스 메뉴(서비스 기록 · 고객/의뢰처 연결 · 수리완료보고서 · 아침회의 연결)

**Background**: 사용자 — 서비스 내역을 모아 (1) 매년 서비스 현황 파악 (2) 이력을 보고 고객에게 연락 (3) 연락할 때 증상·내 판단·교체 부품을 한눈에 (4) 수리완료보고서 출력, 고객 연결, 아침회의 연결. 진행 중 추가: 업체(대리점)가 맡기고 엔드유저가 따로 있는 경우. 결정 질문 4개에 답이 없어 기본값으로 진행: 장비는 선택 입력(시리얼 텍스트), 유상 금액은 기록하되 매출 집계와 분리, 담당은 영업사원 본인, 보고서는 기본 양식 + 브라우저 인쇄/PDF.

**이전 이력**: 2026-07-27 사용자 요청으로 장비/서비스 메뉴를 통째로 지웠고(8bca178) 모델만 남아 있었다. 이번 요구(고객 연락·판단·부품·보고서)는 그때와 다르므로 남은 `ServiceCase` 를 중심으로 다시 만든다. `/services/` 는 '삭제된 경로'(404) 목록에서 빼서 React 로 돌렸다(`sales_project/urls.py`, `frontend/server.mjs`, `post_deploy_smoke.py`).

**Scope**:
- 모델(0132): `ServiceCase` 에 기관·한 줄 요약·장비명/모델/시리얼·판단·유상/무상·청구 금액·아침회의 순서·의뢰처(고객 FK/업체명/연락처) 추가, `asset` 은 선택(SET_NULL)으로, 유형에 교정·설치. `ServicePart`(부품명·품번·수량·단가) 신설.
- 데이터(0133): 아침회의 `MeetingServiceRecord` 를 서비스 케이스로 복사(완료, 그 주 월요일, 원본 행은 보존). 예전 장비 연결 케이스는 장비·기관 칸을 채움.
- API `reporting/api/services.py`: 목록+연간 현황(월별·유형·기관·유상·부품·반복 시리얼), 상세(같은 시리얼→같은 고객→같은 기관 이력), 생성/수정/삭제, 고객 검색(같은 회사), 폼 옵션. 범위는 아침회의와 같음(`_dashboard_scope_users` + 본인 작성).
- 아침회의: 서비스 장면이 서비스 케이스를 읽고 씀(같은 URL). 그 주(월~일) 서비스일 기준, 회의에서 빠른 추가는 '완료'로 서비스 메뉴에 쌓임. 고객 이름 + "서비스 상세" 링크 표시. 남의 기록 수정/삭제는 403 → 404(보이지 않는 기록).
- 고객 상세 "서비스 기록": 서비스 케이스를 다시 포함(사용자 또는 의뢰처로 연결된 건).
- React: `/services/`(목록·현황), `/services/new/`, `/services/<id>/`(사용자·의뢰처 연락 카드, 증상→판단→조치, 부품, 지난 이력), `/services/<id>/edit/`, `/services/<id>/report/`(셸 없는 A4 수리완료보고서, 인쇄/PDF 저장).

**DB change required**: Yes — 0132(스키마), 0133(데이터). 시작 시 migrate.

**검증**: 대상 테스트 `ServiceMenuApiTests` 11개 + 아침회의 테스트 통과. tsc 0, 빌드 성공. 로컬 Playwright 로 전 흐름 확인: 고객 검색·기관 자동 채움 → 의뢰처·장비·증상/판단/조치·부품 2개·유상 저장 → 상세 → 보고서 PDF(A4 1장, 표 여백 안) → 같은 시리얼 재방문 시 지난 이력 → 수정 → 목록 현황/검색 → 아침회의(이번 주 선택) 2건 → 고객 상세 서비스 기록. 휴대폰 폭(390px) 목록·상세·입력 확인. 전역 `table { min-width: 760px }` 때문에 보고서 표가 여백 밖으로 밀리던 것 수정.

**Deploy**: Done. `58d617d` → Railway `web` `85f14c81-2953-43cf-be56-03717244d601` SUCCESS, `post_deploy_smoke` ok(`/services/` 200, 서비스 API 401 로그인 필요). 회귀 569개 — 실패 3건은 기존 무관 결함, 메뉴 테스트 1건은 서비스 메뉴 복원에 맞춰 기대값 수정. 운영 화면은 사용자 확인 대기.

**운영 데이터 정리(2026-11-12, 사용자 요청 "샘플 데이터 다 날려봐" + 목록 붙여넣기)**: 운영 서비스 케이스 10건 전부 삭제(0133 으로 옮겨온 11/2 회의 기록 9건 + 5/21 유빅스테라퓨틱스 옛 기록 1건, 부품 0). 건수 10이 아니면 중단하는 스크립트로 실행, 이후 0건. 원본 `MeetingServiceRecord` 행은 화면에 쓰이지 않고 남아 있다.

**Known limitations / 다음 후보**: 사진·첨부 없음, 회사 엑셀 양식 기반 보고서(서류 메뉴 템플릿) 미연결, 수리 후 확인 전화·보증·교정 예정 자동 리마인드 미구현, `MeetingServiceRecord` 모델/테이블은 운영 확인 후 제거.

---

## 2026-11-09 아침회의 후속 수정(장면 개편 · 서비스 기록 · 수정/드래그)

**Background**: 아침회의 모드 배포 후 사용자 요청을 회의 전후로 연달아 반영.

**Scope**:
- `bb0f620` 장면 이름 변경(움직임→활동).
- `71c5cfb` 단계 기록 이전의 지난주 활동을 복원(`backfill_stage_changes`, 운영 적용 1건: 곽민진 quote→lost 11/4), 다음 액션 X 는 회의에서만 숨김(`MeetingDismissedNote`), 요약 순서 납품 완료·견적 금액·실주 금액·활동한 계정.
- `b13c136` 장애물 장면 삭제(`PipelineNoteBrief` 제거), 2번에 서비스 장면(`MeetingServiceRecord`, 기관 + 자유 텍스트, 고객 연결 없음, 요약에 "서비스 N건"), 약속에 회의 보고 내용 수동 입력(`MeetingActionItem.kind`, 기한 되면 리마인드).
- `c1b671e` 서비스·약속 내용 수정, 서비스 드래그 순서 변경(`position`, 0131), 서비스 화면의 "N건" 제거.
- `b2a0695` 드래그 버그 수정: 기관 이름이나 항목을 다른 기관의 항목 위에 놓으면 항목 drop 핸들러가 삼켜 순서가 안 바뀌었다(기관마다 1건이면 드래그가 사실상 전부 무시됨). 이제 다른 기관 위에 놓으면 기관 순서가 바뀐다.

**DB change required**: Yes — 0129~0131, 시작 시 migrate.

**검증**: 회귀 558개(`c1b671e` 기준) — 실패 3건은 기존 무관 결함(익명 엑셀 / SESSION_SAVE / ai_chat 문구). `b2a0695` 는 프런트 파일 1개라 tsc 와 Playwright 네이티브 드래그로 확인(다른 기관 위 항목·기관 이름, 같은 기관 안, 기관 이름끼리, 새로고침 유지). **첫 배포 전 검증은 기관 제목 위 드롭만 시험해서 위 버그를 놓쳤고, 사용자가 운영에서 발견했다.** 합성 마우스 드래그(`left_click_drag`)는 HTML5 DnD 를 발생시키지 못하므로 드래그 검증은 Playwright `drag_to` 로 한다. 운영: `post_deploy_smoke` ok, 운영 화면 드래그는 사용자 확인 대기.

**Deploy**: Done. `c1b671e` → `c06956f8`, `b2a0695` → `ac7d4784-1650-46f1-bd50-569438226f15` SUCCESS.

---

## 2026-11-09 아침회의 모드 + 단계 변경 기록

**Background**: 사용자 — 파이프라인·시트를 아침회의 발표용으로 만들었는데 매주 더 효율적이고 멋지게 할 방법. 제안한 순서(기록 → 회의 모드 → 약속 이월 → AI·연출)로 진행 승인.

**Scope**:
- **단계 변경 기록**(`PipelineStageChange`, 0126, `reporting/pipeline_stage_log.py`): `save()` 경로는 시그널 한 곳, 시그널을 타지 않는 카드 끌기(`update()`)만 직접 기록. 연초 일괄 초기화는 영업 활동이 아니라 일부러 제외. 기록은 이 배포부터만 쌓인다.
- **회의 모드**(`/pipeline-meeting/`, `reporting/api/pipeline_meeting.py`, `frontend/src/pages/pipelineMeeting/`, 메뉴 "아침회의"): 요약 → 움직임 → 약속 → 막힌 건 → 이번 주 계획. 셸 없는 전체화면, 별도 청크. 기준 주 규칙은 시트와 동일(기본 지난주), 범위는 `_dashboard_scope_users`.
- **약속 이월**(`MeetingActionItem`, 0127): 완료할 때까지 이월, 몇 주째인지 표시. 막힌 건에서 고객·담당자를 채워 바로 입력.
- **AI 한 줄 요약**(`PipelineNoteBrief`, 0128): `can_use_ai` 사용자만, 막힌 건 Top 3 의 최근 노트. 원문 해시로 캐시해 같은 노트는 한 번만 호출, 실패 시 장애물 원문.

**결정 사항**: `FunnelTarget` 은 일부 부서만 입력돼 합계가 실제 매출보다 작아(dkswogus95 15,743,310) 달성률로 쓰지 않고, 게이지는 작년 전체 매출 대비 올해 누적. "지난주 약속 이행"은 실제 완료를 알 수 없어 이후 노트/완료 일정 유무("후속 기록 있음/없음")로 표시. 다음 일정은 노트 저장 때 함께 만들어지기도 해서 일정 "생성"은 후속으로 치지 않는다.

**DB change required**: Yes — 0126·0127·0128, 테이블 추가만(시작 시 migrate).

**검증**: 회귀 545개 — 실패 3건은 기존 무관 결함(익명 엑셀 / SESSION_SAVE / ai_chat 문구). 1단계 회귀에서 나온 `test_readyz` 실패는 회귀 도중 마이그레이션 파일을 추가해 생긴 일시적 실패로 단독 재실행 통과, 2~4단계 회귀에서는 재현 안 됨. 로컬 시연 데이터로 5장면·약속 추가/완료·밝은 테마 확인 후 DB 복원. 운영: `post_deploy_smoke` ok, 매니저 hana 로 회의 API 200(2.4초, 팀 3명). **운영 화면을 브라우저로 직접 열어 보지는 않았고, 실제 OpenAI 호출도 mock 테스트까지만 확인.**

**Deploy**: Done. 기록 `675f20d` → `19d3d2a5`, 회의 모드 `3a747fe` → `b142d24f-3035-4df7-b88e-b466d5c6306c` SUCCESS.

---

## 2026-11-07 일정 부가세 방식(별도/포함/없음) + 남은 레거시 화면 은퇴 + 검색형 선택 상자 스타일 복구

**Background**: 사용자 "진행해" — 앞 보고의 다음 후보 두 가지. 부가세는 "매출도 같이 반영"으로 결정(AskUserQuestion).

**부가세**: React 에 선택 UI 가 없었고 납품 품목 총액은 항상 ×1.1 → "포함" 건은 서류와 매출이 10% 어긋남. 서류 미리보기·실제 생성도 서로 다른 규칙이었다. `reporting/vat.py` 를 단일 출처로 신설해 흩어진 `* Decimal('1.1')` 약 35곳을 교체(품목 저장·견적·대시보드·외상·파이프라인·고객기록·세금계산서·서류·시그널·AI·선결제 통계). **'별도'는 예전 식 그대로라 기존 숫자 불변.** 등록/수정 API 가 `vatMode` 를 받고(없으면 기존 값 유지 — 방식을 모르는 수정이 '포함'을 '별도'로 덮어쓰지 않게), 방식이 바뀌면 그 일정의 품목·견적을 재계산(`recalculate_schedule_amounts`). 화면: 일정 폼 4곳에 "부가세" 선택, 상세 납품 합계에 "…기준" 표시. Decimal×float TypeError 잠재 버그 4곳 소멸, 이중 정의로 가려져 있던 `schedule_delivery_items_api` 사본 삭제.

**레거시 은퇴(마지막 4개)**: memo_create · followup_delete · history_by_followup · salesman_detail — 서로의 템플릿끼리만 링크된 섬(프론트·서버 응답·테스트 참조 0, memo_create 운영 접속 7일 0). GET → React 대응 화면, POST → 410. 뷰 5개 · 폼 클래스 6개 · 템플릿 6개 삭제. views.py 20,051 → 19,212줄, 템플릿 24 → 15개.

**검색형 선택 상자 스타일 복구**: 예전 커밋 8c44c0e("메일/명함 메뉴 삭제")가 규칙까지 지워 고객·부서 선택 목록이 스타일 없이 펼쳐지던 기존 문제. 지금 코드가 쓰는데 스타일이 사라진 클래스를 전수 비교 — 이것 하나뿐.

**DB change required**: No(스키마). **운영 데이터 1건 재계산 대기**: 기존에 '포함'으로 설정돼 있던 일정 895(hana008, 2026-05-06 납품 예정, 선결제·견적·활동기록 연결 없음)의 품목 2개 총액이 아직 옛 규칙(×1.1) 값(6,528,852 / 4,016,265). 새 규칙 값은 5,935,320 / 3,651,150. **2026-11-09 사용자 승인("너가 처리해") 후 처리 완료** — `recalculate_schedule_amounts(Schedule.objects.get(pk=895))`: 6,528,852 → 5,935,320, 4,016,265 → 3,651,150. 운영에서 '별도'가 아닌 일정은 이 1건뿐. 이 건은 '예정' 상태라 현재 실제 매출 집계에는 영향 없음.

**검증**: 회귀 **525개** — 실패 3건은 기존 무관 결함뿐. `ScheduleVatModeRevenueTests` 7개. `tsc` 0, 빌드 성공, 로컬에서 일정 수정 폼의 부가세 선택·검색형 선택 상자 확인. `post_deploy_smoke.py` ok. 운영 dashboard/pipeline/followups/schedules API 200, 옛 메모 주소 302 → /notes/?create=1.

**Deploy**: Done. Commit `717943a` on `origin/main`. Railway `web` deploy `83df8b07-346f-43ab-962a-fe291e6fe078` SUCCESS.

---

## 2026-11-07 최적화 3단계: App.tsx 화면별 분리 + 지연 로딩

**Background**: App.tsx(16k줄)에 화면 18개가 전부 들어 있어 어느 화면을 열든 383KB 를 통째로 내려받았다.

**Scope**: ts-morph 로 최상위 선언 214개의 의존 그래프를 만들고 화면 그룹(고객·노트·일정·선결제·데모·프로필·직원·서류·제품)별 도달 집합을 계산 — 한 그룹만 쓰는 선언은 `pages/<그룹>/`, 둘 이상이 쓰는 것은 `pages/shared/appShared.tsx`, 라우팅·전역 상태를 쥔 루트만 App.tsx 에 남김. 선언 텍스트는 그대로 옮기고 import 는 언어 서비스로 채움/정리. 화면은 `lazyPage(() => import(...))`(`pages/lazyPage.tsx`)로 열 때만 내려받는다. 동작 변경 없음.

**결과**: App.tsx 15,938 → 3,298줄. App 청크 363KB → 66KB. 화면 청크: 일정 112KB · 고객 50KB · 선결제 34KB · 노트 31KB · 제품 21KB 등.

**검증**: tsc 0 · `--noUnusedLocals` 0 · 13개 메뉴 + 고객/일정/선결제 상세 로컬 확인, JS 런타임 오류 0. 프로덕션 스모크 30/30.

**Deploy**: Done. Commit `02e851b`(백엔드 `b4f52d6` 과 같은 배포). Railway `web` deploy `2f81072c-2e28-43af-8e10-9e0fc366e6f2` SUCCESS.

---

## 2026-11-07 최적화 2단계: 레거시 Django 화면 은퇴 + 고아 코드 삭제

**Background**: 사용자 요청 — "코드 최적화 좀 하자, 안 쓰는 거 다 지우고 캡슐화해서 가볍게". 진단 결과 가장 큰 덩어리는 백엔드 레거시였다. `react_page_redirect` 로 감싼 레거시 화면 61개 경로는 GET 은 이미 React 로 보내고 있었지만 **POST 는 여전히 옛 Django 뷰가 처리**하도록 열려 있었고, 그 뷰 본문과 템플릿이 그대로 남아 있었다.

**삭제 근거(사용자 승인 후 진행)**: 레거시 경로로의 POST 가 두 갈래 증거 모두 0 —
- React 코드: Django URL 해석기로 프론트의 `/reporting/...` 호출을 전부 실제 뷰에 매핑. 61개 경로 중 POST 대상 0, 링크(GET→리다이렉트)만 22곳.
- 프로덕션 HTTP 로그(최근 7일): POST 는 전부 `/reporting/api/*`(React · MCP python-httpx)와 로그인뿐.

**Scope**:
- `reporting/urls.py`: 61개 `react_page_redirect(옛뷰, 대상)` → `react_page_retired(대상)`. 옛 주소는 계속 살아 있다(GET → React 리다이렉트, 북마크·옛 링크 보호). 옛 폼 POST 는 410. `write_api.WRITE_DENY_URL_NAMES` 는 URL 이름 차단 목록이라 그대로 둔다.
- 레거시 뷰 54개 삭제(AST 로 데코레이터·바로 위 주석까지). 이어서 vulture + 저장소 전체 문자열 교차검증으로 **고아 함수 150개**를 안정될 때까지 반복 삭제(7회차) — 대부분 화면에서 사라진 "AI 워크스페이스" 내부 함수.
- `manager_dashboard`: 맨 앞 무조건 리다이렉트 뒤 도달 불가 코드 572줄 삭제(정의 안 된 변수 26곳이 전부 여기 있었다).
- 템플릿 48개 삭제(Python·템플릿 include/extends 어디서도 참조 안 됨, 동적 로딩 `render_to_string`/`get_template` 없음 확인).
- 미사용 import 정리. `views.file_*` 처럼 `urls.py` 가 `views.` 로 꺼내 쓰는 재수출 8개는 유지.
- `android-sales-note/` 삭제 — 8월에 삭제한 옛 프론트 주소를 하드코딩해 404 였고, 사용자가 "안 씀"으로 확인.
- 삭제된 `sales-note-frontend-production` 주소를 가리키던 기본값 5곳(settings · react_redirects · urls · context_processors · 로그인 뷰)을 `/` 로 통일, `settings_production` 의 ALLOWED_HOSTS/CSRF/환경변수 키에서 제거. 운영은 원래 환경변수로 올바른 값이었고 로컬·테스트만 죽은 주소로 리다이렉트하고 있었다.

**함께 고친 실제 버그**: `/reporting/api/followups/`(MCP `salesnote_get_followups` 가 쓰는 후속 조치 큐)가 2026-05 `97f65c9` 부터 **매 호출 500**(`NameError: followup`). 같은 줄을 여러 함수에 일괄 삽입하다 `followup` 이 없는 함수에도 들어간 것 — 대입만 되고 쓰이지 않는 줄이라 삭제. 테스트가 하나도 없어 6개월간 몰랐다 → `FollowupsSummaryApiTests` 추가.

**결과**: views.py 32,348 → 20,051줄, funnel_views.py 2,379 → 1,814줄, 템플릿 74 → 24개. pyflakes "undefined name" 26 → 0.

**남은 레거시 화면(이번 범위 밖)**: 아직 실제로 화면을 그리는 5개 — `memo_create_view`, `followup_delete_view`, `history_by_followup_view`, `history_create_view`, `salesman_detail`. React 에 같은 기능이 있는지 확인 후 다음에 정리.

**DB change required**: No.

**검증**: 전체 회귀 **518개** — 실패 3건은 기존 무관 결함뿐(익명유저 엑셀 익스포트 / SESSION_SAVE_EVERY_REQUEST / ai_chat 납품 활동 문구). 옛 부가세 폼 테스트(기존 결함 4번째)는 은퇴한 폼을 검증하던 것이라 삭제 — React 에는 부가세 모드 선택 자체가 없다. `post_deploy_smoke.py` → **ok (30/30 PASS)**. 프로덕션: dashboard/pipeline/followups/prepayments/customers API **200**(followups 는 500 → 200), 옛 주소 GET 302 → React, 옛 폼 POST 410, `schedules_delete_api` 존재(GET 405).

**배포 전에 잡은 회귀 2건**: (1) 일정 삭제 — React 는 서버가 내려준 `links.deleteSchedule` / 목록 `deleteHref` 로 POST 하는데 값이 레거시 `schedule_delete` 였다(React 코드 문자열만 본 첫 분석이 놓침). 전용 API `schedules_delete_api` 로 옮기고(선결제 차감 되돌림·원장·관련 활동 삭제 그대로, 트랜잭션) 두 링크 교체. 서버가 내려주는 나머지 POST 주소는 전부 살아 있는 전용 API 임을 전수 확인. (2) `api/prepayments.py` 의 `globals().update(views 전역)` 우회 때문에 views 미사용 import 정리로 4개 이름이 끊김 → 우회 제거, 44개 이름 명시적 import.

**교훈**: 레거시 경로 은퇴 전 확인 대상은 ①프론트 코드의 주소 문자열 ②**서버가 응답으로 내려주는 주소(reverse)** ③프로덕션 로그 — 셋 다 봐야 한다.

**Deploy**: Done. Commit `b4f52d6` on `origin/main`. Railway `web` deploy `2f81072c-2e28-43af-8e10-9e0fc366e6f2` SUCCESS.

---

## 2026-11-07 최적화 1단계: 프론트 죽은 코드 · 사본 정리

**Scope**: styles.css 13,480 → 9,054줄(postcss 선택자 단위 — 존재하지 않는 클래스를 요구하는 선택자는 절대 매칭되지 않음). App.tsx 안 대시보드 사본(도달 불가: main.tsx 가 /dashboard/ 를 항상 DashboardApp 으로 보냄) 삭제 — 두 사본은 이미 어긋나 있었다. DashboardMetricCard 3벌 → 1벌. 고객 화면의 끊긴 props 32개 + 상태·핸들러 38개 + 아무도 안 읽는 폼 초기화 effect 삭제. 포매터 사본 5개 → 공용 import. legacy.ts 의 dashboard.ts 중복 구현 삭제. mockData.ts → pipelineTypes.ts(가짜 거래 170줄이 운영 번들에 있었음). 오류 알림 사본 15곳 → 공용 DashboardApiAlert + `humanizeApiError`("Customers API unavailable: 502" 같은 기술 원문을 사람 말로).

**결과**: App.tsx 16,848 → 15,938줄, legacy.ts 7,108 → 6,839줄. 빌드 App 383 → 363KB, CSS 241 → 177KB(gzip 42.5 → 34.2KB). tsc --noUnusedLocals --noUnusedParameters 0건.

**검증**: 13개 메뉴 로컬 순회 · 런타임 콘솔 오류 0. `post_deploy_smoke.py` ok.

**Deploy**: Done. Commit `891736b`. Railway `web` deploy `d28129f6-b38f-43d5-9290-6ac50cb8af9d` SUCCESS.

---

## 2026-11-07 디자인: 모노크롬 프리미엄 디자인 시스템

**Background**: 사용자 요청 — "CRM UI/UX 가 너무 별로야 완전 고급지게". 방향은 사용자가 고른 "모노크롬 프리미엄"(거의 흑백 + 딥 네이비 포인트 하나).

**싸 보이던 원인 → 처리**: 폰트가 실제로 로드되지 않았다(이름만 있고 불러오는 코드 없음 → 윈도우 맑은 고딕) → Pretendard Variable 자체 호스팅. Tailwind 기본 slate+blue · 파랑→보라 그라데이션 → 토큰 교체 + 하드코딩 색 174곳 치환(상태색은 유지). 모서리 7종 → 4종, 굵기 800/900 위주 → 600/700. 개발자 문구 노출("Django API 연결됨", 영어 장식 라벨 98곳, "CRM Workspace") 제거. KPI 6개가 5칸 그리드에서 혼자 떨어지던 문제 → 헤어라인 한 줄 표. 기존 규칙은 지우지 않고 styles.css 끝 "premium layer" 로 덮어씀.

**Deploy**: Done. Commit `0152801`. Railway `web` deploy `d1fd4593-e0bb-4e2f-8ddd-697a4ce57a0e` SUCCESS.

---

## 2026-08-31 파이프라인: 총 파이프라인 = 수주만 · 견적 없는 협상 카드 유지

**Background**: 사용자 지적(발표 직전) — 총 파이프라인에 죽은 건인 실주(₩4,237,695)까지 들어가 ₩38,214,577 이 찍힘 / 김정민을 협상으로 옮겼더니 카드가 사라짐.

**Scope**: `totalPipelineValue` = 수주 칸만(사용자 결정) → 대시보드 올해 매출과 항상 같은 수. 협상을 "금액 0 이면 카드 제외" 대상에서 뺌(템플릿 뷰 · React 보드 API 양쪽).

**프로덕션 실측**: 총 파이프라인 ₩28,903,407 = 대시보드 올해 매출. 협상 2건 → 6건.

**Deploy**: Done. Commit `c226124`. Railway `web` deploy `ea5f1935-e669-41c1-a70e-7334a7610d12` SUCCESS.

---

## 2026-08-31 파이프라인: 수주 금액을 카드 위치가 아닌 실제 납품 기준으로

**Background**: 사용자 신고 — "이다민이 꾸준히 수주되고 있는데 견적제출로 이동되니까 수주가 아예 전부 없어짐. 실제 매출은 28,903,407원인데 파이프라인에서는 24,892,736원."

원인은 두 개였다.
1. `_select_pipeline_pricing` 이 **`stage == 'won'` 일 때만** 실제 납품액(`_actual_delivery_revenue`)을 읽는다. 카드를 견적으로 옮기는 순간 납품 기록을 아예 조회하지 않아 이미 납품된 매출이 통째로 사라진다. 프로덕션 확인: 이다민은 카드가 2개(68=견적, 521=수주)인데 납품 3건(2025-08-19 / 2026-02-25 558,415 / 2026-04-08 558,415)이 **전부 카드 68** 에 붙어 있고, 수주 칸의 521 에는 납품이 없다. 즉 실적을 가진 원본을 옮기고 빈 카드만 수주에 남은 상태.
2. 파이프라인과 대시보드가 **서로 다른 매출 정의**를 썼다. `_actual_delivery_revenue` 는 일정 없는 납품 활동까지 세지만 `delivered_revenue_rows` 는 세지 않는다 — 정의가 다르면 앞으로도 계속 갈라진다.

**Scope**:
- `reporting/funnel_views.py` `pipeline_command_center_api`: 수주 칸 금액을 대시보드 매출 카드와 **같은 헬퍼(`delivered_revenue_rows`) · 같은 사용자 범위(`_dashboard_scope_users`) · 같은 기간(올해)** 으로 통일. 카드 stage 와 무관.
  - 범위를 파이프라인 쪽 `_get_accessible_followups` 로 잡으면 안 된다 — 일정 소유자와 그 일정이 달린 FollowUp 소유자가 다른 건이 있어 값이 갈라진다(**실측: 일정 소유자 기준 28,903,407 vs FollowUp 소유자 기준 28,626,207**).
  - 연도 필터는 큐리셋에서 먼저 건다. `delivered_revenue_rows` 는 일정 1건마다 품목/활동을 훑으므로, 전 연도를 계산한 뒤 거르면 파이프라인 페이지에 헛일이 그대로 붙는다.
- `total_value` 를 `sum(stage_amounts.values())` 로 변경 — 수주 칸을 덮어썼으므로 카드 값을 그대로 더하면 화면의 칸 합계들과 총액이 어긋난다.
- 프론트(`App.tsx`): 수주 카드를 다른 단계로 끌면 확인창으로 "같은 담당자로 새 카드 만들기"를 안내(새 건이면 카드를 옮기는 게 아니라 하나 더 만드는 게 맞다). **선택된 카드는 잠재 칸의 "기본 접힘 + 상위 10건" 필터에 걸려도 항상 보이게** 한다 — 복사한 카드는 항상 잠재에서 시작하므로 곧바로 숨어 "복사가 안 된다"고 보였다(실제로는 생성돼 있었다).
- `RevenueDetailPage.tsx`: "취소되지 않은 선결제만 실제 매출로 집계" 각주 수정. 선결제를 매출에서 뺀 변경 이후 설명만 옛 규칙으로 남아 있었다.
- 테스트 2개 추가: 카드가 수주 칸을 떠나도 수주 금액이 유지되는지 / **파이프라인 수주 칸 == 대시보드 올해 매출**(두 화면이 다시 갈라지면 깨진다).

**DB change required**: No.

**검증**: 전체 회귀 **516개**, 실패 4건은 기존 무관 결함(익명유저 엑셀 익스포트 / SESSION_SAVE_EVERY_REQUEST / vat_mode 폼 / ai_chat 납품 활동 문구)뿐, 신규 회귀 없음. `tsc --noEmit` 클린, `npm run build` 성공. `scripts/post_deploy_smoke.py` → **ok (30/30 PASS)**. 대시보드 API **200** 확인.

**프로덕션 실측**: 파이프라인 수주 칸 **₩24,892,736 → ₩28,903,407**, 대시보드 올해 매출 ₩28,903,407 과 **일치**. 총 파이프라인 ₩38,214,577.

**Deploy**: Done. Commit `10e68d5` on `origin/main`. Railway `web` deploy `5293a938-34f0-49f7-b14d-adfff1771de1` SUCCESS.

---

## 2026-08-31 파이프라인 시트: 발표용으로 긴 노트 접기 + 프론트 배포 경로 복구

**Background**: 사용자 요청 — "파이프라인 시트는 발표용이야. 그런데 미팅 내용이랑 영업노트 내용이 그대로 붙어 있으니까 지저분해서 발표가 안 돼." 운영 데이터 기준 노트 본문 평균 **2,189자·최대 64줄**, 최근 40건 중 26건이 `[...]` 형태의 헤드라인으로 시작한다. 사용자가 고른 방식: **첫 줄만 보이고 클릭하면 펼침**, 장애물·다음 액션도 **같은 방식으로 정리**.

**Scope**:
- `PipelineSheetPage.tsx`: `CollapsibleActivityCell` 신설 — 상황/내용·장애물·다음 액션 3개 칸에 적용. 펼침 토글은 인라인 편집 버튼 **바깥**에 둔다(중첩 `button` 은 무효 HTML이라 편집 클릭이 깨진다).
- 임계값을 칸별로 나눈다(`body` 60자 / `obstacle`·`nextAction` 30자). 하나로 두면 폭이 좁은 장애물 칸에서 3줄로 접혀 행 높이가 다시 들쭉날쭉해진다(실측: 단일 임계값일 때 109px).
- `styles.css`: `.pipeline-sheet-clamp`(1줄 말줄임), `.pipeline-sheet-more-toggle`.
- **`railway.toml`: `watchPatterns` 에 `/frontend/**` 복구.** 2026-08-16 에 빌드 비용을 아끼려고 뺐지만, 뺄 당시엔 사용자 진입점이 별도 `sales-note-frontend` 서비스였고 **같은 날 그 서비스를 삭제**했다. 지금은 `web` 이 SPA 를 서빙하는 유일한 곳이라, 이 패턴이 없으면 프론트만 고친 커밋은 빌드가 아예 안 돌아 사용자에게 영원히 반영되지 않는다. 서비스가 하나뿐이라 "중복 빌드" 문제도 이제 없다.

**DB change required**: No.

**검증**: 프론트 전용 변경. `tsc --noEmit` 클린, `npm run build` 성공. 로컬 Django+Vite 브라우저 실측 — 접힘 상태에서 헤드라인 1줄 + "더보기", 펼침 시 전체 표시 및 clamp 해제, **행 높이 109px → 77px**, 모든 행 균일. 백엔드 회귀는 같은 배포의 위 항목에서 516개 확인.

**Deploy**: Done. Commit `f2b3232` on `origin/main`. Railway `web` deploy `5293a938-34f0-49f7-b14d-adfff1771de1` SUCCESS (두 커밋이 같은 배포에 포함).

---

## 2026-08-24 파이프라인: 같은 담당자로 새 카드 만들기 버튼

**Background**: 사용자 요청 — "고객은 한명이어도 카드는 여러개 만들수 있게 하자." 같은 날 앞서 중복 생성 차단은 이미 제거했지만(`80a14ca`), 두 번째 카드를 만들려면 업체/부서/이름을 매번 손으로 다시 입력해야 하는 마찰이 남아 있었다. 사용자가 원한 건 재입력이 아니라 "기존 고객 정보를 그대로 복사해서 새 건을 시작"하는 것이었다.

**Scope**:
- 신규 엔드포인트 `funnel_pipeline_duplicate`(`POST /reporting/funnel/api/pipeline-duplicate/`, `reporting/funnel_views.py`) — 선택된 카드의 연락처 정보(company/department/customer_name/manager/contact_role/phone_number/email/address)만 복사해 새 FollowUp을 만든다. 새 카드는 항상 **'잠재'** 단계에서 시작한다(원본이 수주였어도 상관없음). 일정·영업노트·견적 같은 실제 활동 기록은 특정 건에 딸린 사실이라 복사하지 않는다 — 새 카드는 빈 이력에서 시작.
- 권한: 기존 move/probability 엔드포인트와 같은 패턴 — Manager 차단, `_get_accessible_followups` 로 접근 가능한 FollowUp인지 확인.
- 프론트: 파이프라인 보드 카드 상세 패널(`DetailPanel`)에 **"같은 담당자로 새 카드 만들기"** 버튼 추가. 성공하면 새 카드를 자동으로 선택한다. API 클라이언트 `duplicateDealCard`(`frontend/src/api/legacy.ts`).
- 테스트 4개: 연락처 복사 확인 + 잠재 단계로 시작 + 원본은 그대로(수주 유지) + 일정 안 옮겨짐 + 보드에 둘 다 노출 / 로그인 필요 / Manager 차단 / 남의 고객 접근 차단.

**DB change required**: No.

**검증**: 전체 회귀 **514개** — 실패 4건은 기존 무관 결함(익명유저 엑셀 익스포트 / SESSION_SAVE_EVERY_REQUEST / vat_mode 폼 / ai_chat 부서분석 문구)뿐, 신규 회귀 없음. `tsc --noEmit` 클린, `npm run build` 성공. `post_deploy_smoke.py` → **ok (30/30 PASS)**. 대시보드 API **200** 확인.

**Deploy**: Done. Commit `9558daf` on `origin/main`. Railway `web` deploy `9ad8912e-0441-4cd6-bc57-ae3c2dd15ed4` SUCCESS.

---

## 2026-08-24 파이프라인: 예상 매출(확률 가중)에서 수주 제외

**Background**: 사용자 지적 — 파이프라인 보드 "예상 매출 / 확률 가중" 카드가 ₩24,642,818 로 표시되는데, 수주(won) 단계는 예상 매출이 아니니 견적/협상/접촉 쪽에서만 가져와야 한다.

`weighted_value` 계산이 단계 구분 없이 모든 카드를 `금액 × 확률`로 더하고 있었다. 수주 단계 카드는 실제 납품 매출이라 확률이 사실상 100% 로 잡히므로, 이미 일어난 확정 매출(대시보드 매출 카드가 별도로 보여줌)이 "예상"에 또 섞여 숫자를 부풀리고 있었다.

**Scope**:
- `reporting/funnel_views.py`: `weighted_value` 를 `stage in ('quote', 'negotiation', 'contact')` 인 카드로만 한정. "총 파이프라인"(`totalPipelineValue`, 단순 합계) 카드는 그대로 둠 — 사용자가 확률 가중 쪽만 언급했다.
- 신규 테스트 `test_weighted_pipeline_value_excludes_won_stage`: 수주 단계에 실제 납품 매출(확률 100%)이 있어도 `weightedPipelineValue` 에 안 들어가고, 견적 단계 확률 가중치만 반영되는지 검증.
- 프론트 변경 없음 — `metrics.weightedPipelineValue` 를 그대로 표시만 한다.

**DB change required**: No.

**검증**: `PipelineApiTests` 22개 통과 → 전체 회귀 510개, 실패 4건은 기존 무관 결함(익명유저 엑셀 익스포트 / SESSION_SAVE_EVERY_REQUEST / vat_mode 폼 / ai_chat 부서분석 문구)뿐, 신규 회귀 없음. `post_deploy_smoke.py` → **ok (30/30 PASS)**. 대시보드 API **200** 확인.

**프로덕션 실측**: 예상 매출(확률 가중) **₩24,642,818 → ₩686,908**. 총 파이프라인(단순 합계)은 ₩27,001,700 로 별개 지표라 영향 없음.

**Deploy**: Done. Commit `5168939` on `origin/main`. Railway `web` deploy `599da652-f8d6-468d-9b44-5f2e03564b56` SUCCESS.

---

## 2026-08-24 파이프라인: 같은 담당자로 카드 여러 개 공존 허용

**Background**: 사용자 요청 — "파이프라인에서 접촉이랑 수주에 중복될 수 있어야 함. 예를 들어 김지훈 연구원한테 수주가 잡혀있지만 접촉에도 다른 카드인 김지훈 연구원이 있을 수 있어야 함."

카드는 2026-08-04 에 이미 건(FollowUp) 단위로 분리했지만, 실제로는 두 곳에서 막히고 있었다.

- **(a) 두 번째 카드를 만들 수 없음** — `followup_create_ajax` 가 (고객명+업체+부서+담당) 중복을 "이미 동일한 팔로우업이 존재합니다"로 거부했다. React 화면도 이 API(`/reporting/api/followups/create/`)를 쓴다. FollowUp 모델에는 유니크 제약이 없어 DB 차원 문제는 아니었다.
- **(b) 만들어도 끌려갈 위험** — 납품→수주 시그널(`_move_account_to_won`)에 "담당자 없이 부서로만 기록된 납품이면 그 부서 계정을 **전부** 수주로 이동"하는 분기가 있었다. 새로 만든 접촉/미팅 카드가 곧바로 수주로 끌려간다. 이동·숨김은 2026-08-04 에 이미 건 단위로 바꿨는데(`funnel_pipeline_move` / `_funnel_pipeline_set_hidden`) 이 시그널만 부서 단위로 남아 있었다.

**Scope**:
- `followup_create_ajax`: 중복 거부 제거. 파이프라인 카드는 "고객"이 아니라 "영업건" 단위이므로, 같은 사람과 동시에 여러 건을 진행하거나 한 건이 끝난 뒤 새 건을 시작하는 것은 정상 업무다. 사용자가 "제한 없이 허용"을 선택.
- `_move_account_to_won`: 부서 전체 이동 분기 제거. 부서만 걸린 납품은 그 부서의 **어느 건**인지 알 수 없으므로 아무 카드도 건드리지 않는다. 매출 집계는 단계와 무관하므로 카드를 안 옮겨도 그 납품은 매출로 잡힌다. 이제 안 쓰이는 `department_id` 인자도 제거.
- 테스트: 같은 담당자로 두 번째 카드 생성 / 수주 김지훈과 접촉 김지훈 공존 시 한쪽 납품이 다른 쪽을 안 끌고 감 / 부서 단위 납품이 다른 카드를 안 건드림. 부서 전체 이동을 검증하던 기존 테스트(`test_standalone_delivery_history_without_followup_advances_whole_department`)는 새 동작으로 교체.

**DB change required**: No.

**프로덕션 실측**: 김지훈 카드는 현재 **1개**(id 498, 건국대학교, `won`) — 두 번째 카드는 사용자가 UI 에서 직접 만든다. 담당자 없이 부서로만 기록된 납품은 **노트 1건 + 일정 1건**뿐이고 그 부서에 계정이 **0개**라, 이번 시그널 변경의 즉시 영향은 없다(잠재 위험만 제거).

**검증**: 전체 회귀 **509개** — 실패 4건은 기존 무관 결함(익명유저 엑셀 익스포트 / SESSION_SAVE_EVERY_REQUEST / vat_mode 폼 / ai_chat 부서분석 문구)뿐, 신규 회귀 없음. `post_deploy_smoke.py` → **ok (30/30 PASS)**. 대시보드 API **200** 확인(직전 세션에서 NameError 로 500 을 낸 적이 있어 배포마다 확인한다). 기존 김지훈 카드(498)가 `won` 그대로인 것도 확인.

**Deploy**: Done. Commit `80a14ca` on `origin/main`. Railway `web` deploy `dd65e01a-d5dd-4263-961c-ac23fda71ae4` SUCCESS.

---

## 2026-08-24 매출: 납품 1건 = 1회 계상 + 납품되면 자동 수주 전환

**Background**: 사용자 보고 — 대시보드 당해년도 매출(28,174,327)과 파이프라인 화면(24,604,360)이 다르다.

먼저 두 숫자는 **애초에 비교 대상이 아니었다**. 파이프라인의 24,604,360 은 "총 파이프라인"(보드 위 카드 값 합계)이라 아직 안 팔린 협상 건 2,747,635 가 섞여 있다. 다만 대조하는 과정에서 진짜 결함 4가지가 드러났다.

- **(a) 금액이 영업노트에만 있는 납품을 통째로 누락** — 일정 177: 일정 품목 0원인데 노트 품목 1,053,800원.
- **(b) 같은 납품을 일정·노트 양쪽에 적어둔 데이터 존재** — 일정 293: 양쪽 다 6,735,300원. 그래서 (a)를 고치겠다고 두 소스를 **더하면 이중계상**이 된다(사용자가 "일정이랑 영업노트랑 집계가 중복되면 안 된다"고 정확히 지적).
- **(c) 견적 일정에 품목을 넣고 납품노트를 달아 출고한 건 누락** — 일정 880/881, 올해 729,080원. `activity_type` 만 보면 안 잡힌다.
- **(d) 납품→수주 자동전환이 History 저장에만 걸려 있음** — 납품을 일정으로만 기록한 계정이 접촉/미팅에 잔류(5,652,652원어치: 인하대 지동환 3,255,312 / 건국대 김지훈 2,397,340). 자동전환 시그널은 2026-07-31 에 추가됐는데 두 계정의 납품노트는 6/26·7/21 로 그보다 앞섰다.

**Scope**:
- 신규 공용 헬퍼 `delivered_revenue_rows()` / `delivered_schedule_amount()` / `delivered_schedule_ids()`(views.py). **일정 1건당 한 번만** 세고, 금액은 `일정 품목 → 노트 품목 → 노트 delivery_amount → expected_revenue` 중 **먼저 잡히는 하나만** 쓴다. 두 소스를 절대 더하지 않는다(파이프라인 `_delivery_schedule_amount` 와 같은 규칙).
- 매출 대상 일정 = 완료 일정 중 `activity_type='delivery'` **또는 납품노트가 달린 것**.
- `dashboard_summary_api` 와 `revenue_detail_api` 가 **같은 헬퍼**를 거치게 함. 드릴다운 행도 품목 단위 → 일정 단위로 변경(품목 단위면 금액을 노트에서 읽어온 일정이 목록에 안 나와 합계가 어긋난다).
- 수주 자동전환: `Schedule` post_save 시그널 추가(완료된 납품 일정만, 예정은 제외). History/Schedule 공통 로직을 `_move_account_to_won()` 으로 묶음. 마이그레이션 **0125** 로 기존 잔여분 백필.
- `SchedulePipelineBackfillCommandTests` 픽스처 수정 — 이제 완료 납품 일정을 저장하면 시그널이 즉시 수주로 옮기므로, 레거시(시그널 이전) 상태는 시그널을 안 타는 `queryset.update()` 로 재현해야 커맨드를 테스트할 수 있다.

**DB change required**: Yes. `0125_backfill_won_for_delivered_schedules` — 스키마 변경 없음, `pipeline_stage` 백필 데이터 마이그레이션.

**사고 기록 (배포 직후 프로덕션 500)**: `f8307c8` 배포 직후 대시보드 API 가 `NameError: name 'Decimal' is not defined` 로 **500** 이 났다. `views.py` 는 `Decimal` 을 모듈 레벨이 아니라 함수 안에서 import 하는 파일인데 새 헬퍼가 그 관례를 안 따랐다. **테스트가 못 잡은 이유**: `item.total_price or Decimal('0')` 의 오른쪽은 금액이 0/None 일 때만 평가되는데 테스트 품목은 전부 금액이 있어 그 분기를 한 번도 안 탔다(프로덕션에는 금액이 빈 품목이 있었다). 핫픽스 `7bdf028` 로 import 추가 + 금액이 빈 품목 회귀 테스트 추가. **교훈: or-fallback 은 fallback 이 실제로 평가되는 데이터로 테스트해야 한다.**

**검증**: 전체 회귀 506개 — 실패 4건은 기존 무관 결함(익명유저 엑셀 익스포트 / SESSION_SAVE_EVERY_REQUEST / vat_mode 폼 / ai_chat 부서분석 문구)뿐, 신규 회귀 없음. 신규 테스트 6개(일정·노트 중복 시 1회만 / 노트에만 있는 금액 / 견적일정 출고 / 금액 빈 품목 / 일정만으로 납품 시 수주 전환 / 예정 상태에서는 전환 안 함). 배포 로그에 `Applying reporting.0125_backfill_won_for_delivered_schedules... OK` 확인. `post_deploy_smoke.py` → **ok (30/30 PASS)**.

**프로덕션 실측 (배포 전 → 후)**:

| 항목 | 전 | 후 |
|---|---|---|
| 대시보드 매출(dkswogus95, 올해) | 28,174,327 | **28,903,407** |
| 파이프라인 수주 | 21,856,725 (21건) | **27,509,377 (23건)** |
| FollowUp 493 인하대 지동환 | contact | **won** |
| FollowUp 498 건국대 김지훈 | contact | **won** |

**Deploy**: Done. Commit `f8307c8` + 핫픽스 `7bdf028` on `origin/main`. Railway `web` deploy `1c138fce-f7d5-473e-afe6-b495ec0c6d92`(마이그레이션 적용), `eead73b3-31ef-4acb-a3bc-80d89a58d741`(핫픽스) 둘 다 SUCCESS. 대시보드 API 200 복구 확인.

---

## 2026-08-16 매출: 선결제 이중계상 제거 (선결제는 납품 시점에만 매출)

**Background**: 사용자 지시 — "선결제 자체는 매출로 잡히면 안 됩니다. 선결제가 매출이 되는 순간은 선결제에서 납품이 실제로 될 때 매출로 전환되는 겁니다."

`dashboard_summary_api`(views.py)와 `revenue_detail_api`(api/revenue_detail.py)가 둘 다 **(완료 납품 + 선결제 등록액)** 을 매출로 합산하고 있었다. 코드 주석에도 "완료된 납품과 선결제만 실제 매출로 센다"고 명시돼 있었다. 그런데 선결제로 납품이 나가면 그 납품이 **완료 납품으로 또 잡히므로**, 같은 돈이 입금 시점과 납품 시점에 두 번 계상됐다.

**프로덕션 실측(올해, 전체 범위)**:

| 항목 | 금액 |
|---|---|
| 선결제 3건 (매출 아님) | 7,154,994 |
| 완료 납품 101품목 | 47,297,827 |
| 수정 전 표시액 | **54,452,821** |
| 수정 후(정답) | **47,297,827** |

약 13% 과다 계상. 참고로 그 납품 중 선결제로 결제된 분은 13,487,485원인데, 이건 납품 시점에 이미 정상적으로 1회 잡혀 있었다.

**"선결제를 빼면 매출이 누락되지 않는가" 안전성 검증** (이게 이번 변경의 핵심 전제):
- 전체 기간 선결제 차감 **38건 / 33,014,254원 전부가 `activity_type='delivery', status='completed'` 일정에 걸려 있고 예외가 0건**이다. 즉 모든 선결제 차감은 이미 완료 납품으로 매출에 반영된다.
- 올해만 보면 **선결제로 결제된 납품 13,487,485 == 선결제 차감액 13,487,485** 로 원 단위까지 일치.
- 따라서 선결제 항목만 제거하면 누락 없이 정확해진다(선결제 차감이 비-납품 일정에 걸리는 케이스가 생기면 이 전제가 깨지므로, 그때는 차감분을 별도로 세야 한다 — 현재 데이터에는 그런 케이스가 없다).

**Scope**:
- `reporting/views.py` `dashboard_summary_api`: 연/분기/월 매출에서 선결제 합산(`*_prepayment_revenue`) 제거. 왜 빼는지 근거를 주석으로 남김.
- `reporting/api/revenue_detail.py`: `Prepayment` 조회·항목 생성·`prepaymentTotal` 제거, `total = delivery_total`. 두 곳이 같은 기준을 쓰지 않으면 대시보드 숫자와 드릴다운 내역이 어긋나므로 항상 함께 고쳐야 한다.
- 프론트: `api/revenueDetail.ts` 에서 `prepaymentTotal`·`kind:'prepayment'` 제거, `RevenueDetailPage.tsx` 의 "선결제" 요약 카드와 죽은 분기 제거.
- 선결제 화면 자체의 집계(`prepayment_total` 등 16곳)는 매출과 무관하므로 그대로 둔다.
- 테스트: 신규 `test_prepayment_is_not_revenue_until_delivered`(선결제만 있으면 매출 0 → 그 선결제로 납품 나가면 납품분만 매출). 선결제를 매출에 더하던 기존 테스트 2개(`test_includes_prepayment_and_excludes_cancelled` → 위 테스트로 대체, `test_dashboard_summary_api_includes_year_and_quarter_revenue` 의 expected 계산) 갱신. `test_total_matches_dashboard_summary_metric` 에 "선결제가 어느 쪽에도 안 섞인다" 단정 추가.

**DB change required**: No. (계산 방식만 변경, 데이터 그대로)

**검증**: `py_compile`/`manage.py check` → `RevenueDetailApiTests`+`DashboardSummaryApiTests` 11개 PASS → `tsc --noEmit` 클린 → `npm run build` 성공 → 전체 회귀 501개, 실패 4건은 기존 무관 결함(전과 동일)으로 회귀 없음 → 배포 후 **프로덕션 라이브 대조**: readonly 대시보드 API 가 `yearRevenue = 26,846,737` 반환, 같은 범위(user=dkswogus95)의 납품 전용 합계가 정확히 `26,846,737`(선결제 5,966,994 제외, 수정 전이면 32,813,731). 대시보드가 납품만 반영함을 원 단위로 확인.

**Deploy**: Done. Commit `dae2b92` on `origin/main`. Railway `web` deploy `aceb709e-e48b-49ac-9158-a4b529f246cf` SUCCESS. `post_deploy_smoke.py` → **ok (30/30 PASS)**.

**부수 발견 — 08-16 프론트 서비스 삭제의 후속 회귀 (수정 완료)**: 로컬 `salesnote-readonly` MCP 가 삭제된 프론트 URL 을 API base 로 쓰고 있어 404 "Application not found" 로 죽어 있었다. 사용자 환경변수 `SALES_NOTE_API_BASE` 와 MCP 프로젝트(`~/Documents/Codex/2026-05-19/crm/salesnote-readonly-mcp`) 의 4개 파일(`src/server.mjs`, `scripts/start-mcp.ps1`, `scripts/set-token.ps1`, `README.md`) 을 `https://web-production-8a820.up.railway.app/reporting/api/` 로 교체하고, 새 주소에서 bearer 인증 200 을 확인했다. **주의**: 실행 중인 MCP 프로세스는 옛 환경변수로 떠 있어 Claude Code 재시작 후에 반영된다. (Railway 호스팅 `salesnote-mcp` 는 `SALESNOTE_API_BASE` 가 이미 web 을 가리켜 영향 없음.)

---

## 2026-08-16 Sales-note 서버비용 절감 — 프론트 서비스 통합 + MCP 슬립

**Background**: 사용자 요청 — "서버비용이 너무 많이 나와서 슬립기능을 쓰려하는데 안 쓰고 있을 때는 슬립하게 하는 거 어때". 조사 후 사용자가 범위를 Sales-note 로 한정("다른 워크스페이스까지 볼 거 없고 SalesNote를 줄일 것부터").

**먼저 실측한 비용 구조** (Railway 요금: RAM $10/GB·월, CPU $20/vCPU·월, 볼륨 $0.15/GB·월):

| 서비스 | RAM | 월 |
|---|---|---|
| web (Django) | 0.170GB | $1.70 |
| sales-note-frontend | 0.100GB | $1.00 |
| salesnote-mcp | 0.086GB | $0.86 |
| Postgres | 0.073GB | $0.73 |
| 볼륨(5.14GB 청구 기준) | | $0.77 |
| **합계** | | **$5.06** |

CPU 는 전 서비스 0에 수렴해 무시 가능. **슬립만으로는 최대 $2 남짓이라, 원래 요청대로 전부 슬립 거는 건 효과 대비 위험이 컸다** — 공식 문서상 (1) 슬립 판정은 *아웃바운드* 트래픽 기준이고, (2) **잠든 서비스의 첫 요청은 502 가 날 수 있으며**, (3) `web` 은 `conn_max_age=600` 으로 DB 연결을 붙잡고 있어 문서가 명시한 "슬립 차단 조건"에 해당해 애초에 잠기지도 않는다. 부팅 시 `manage.py migrate` 까지 도는 것도 콜드스타트를 키운다.

**한 것**:
- **`sales-note-frontend` 서비스 삭제 (−$1.00/월)** — 두 서비스가 **완전히 동일한 SPA 를 서빙**하고 있었다(번들 해시 동일). 삭제 전 web 이 대체 가능한지 전수 확인: SPA 라우트 15개 전부 200, 제거된 라우트 6개 전부 404, 정적자산 캐시 헤더 동일(`public, max-age=31536000, immutable`), 보호 API 401, `/healthz/` 200. 유일한 차이는 압축(brotli→gzip)인데 스모크가 둘 다 허용하고 실사용 차이가 없다. **코드 변경이 거의 불필요했던 이유**: 프로덕션엔 `FRONTEND_PIPELINE_URL` 환경변수가 없어 기본값 `'/'`(같은 호스트 상대경로)를 쓰므로, 코드 13곳에 박힌 프론트 절대 URL 은 실제로는 안 쓰이는 fallback 이었다. `scripts/post_deploy_smoke.py` 의 `DEFAULT_FRONTEND_URL` 만 web 으로 통일.
- ~~**`salesnote-mcp` 슬립 활성화 (−약 $0.86/월)**~~ — **2026-08-16 당일 되돌림. 다시 켜지 말 것.**
  켠 직후 사용자가 "CRM 커넥터가 연결이 안 된다"고 보고했다. 원인: 슬립 중인 서비스의 첫 요청은
  502 가 나는데(Railway 문서 명시), claude.ai 커스텀 커넥터는 그걸 재시도가 아니라 **연결 실패로
  판정해 커넥터를 끊어버린다**. 이 세션에서도 커넥터 도구(`salesnote_read/search/write`)가 실제로
  사라졌다. 엔드포인트 자체는 멀쩡했고(수동 요청으로 깨우면 200 정상 핸드셰이크) 오직 슬립이 원인.
  월 $0.86 아끼려고 사용자가 매일 쓰는 CRM 커넥터를 끊는 건 명백한 손해라 `sleep_application=false`
  로 복구했다. **교훈: 외부 서비스(claude.ai 커넥터 등)가 붙는 엔드포인트에는 슬립을 걸면 안 된다.**
  Railway 슬립은 "첫 요청 502 를 클라이언트가 재시도해 주는" 경우에만 쓸 수 있다.
- **볼륨 청소는 확인 결과 대상 없음** — 사용자가 "먼저 확인 후"를 조건으로 승인했고, 확인해보니 **실제 사용량은 11MB**였다(`df`: 229G 중 11M 사용). 내역: scheduled_email_attachments 7.3M, generated_documents 1.6M, document_templates 684K, todo_attachments 276K, business_card_logos 80K. 청소 코드(`reporting/tasks.py`, 100일 경과 5MB 초과 파일 삭제)는 Celery worker 미가동으로 한 번도 안 돌았지만, 지울 대상 자체가 없어 **작업하지 않음**.

**DB change required**: No.

**남은 사항 / 사용자 안내**:
- **접속 주소 변경**: `sales-note-frontend-production.up.railway.app` → **`web-production-8a820.up.railway.app`**. 루트(`/`)는 프론트 서비스와 달리 302 로 로그인 페이지를 거치므로 북마크는 `/dashboard/` 를 권장.
- 안드로이드 앱(`android-sales-note`)은 옛 주소를 하드코딩하고 있어 동작하지 않는다 — 사용자가 "안 쓴다/PC로만 쓴다"로 확인해 조치하지 않음. 다시 쓸 거면 `MainActivity.java` 의 `HOME_URL` 을 web 주소로 바꿔 재빌드 필요.
- **볼륨 청구 이슈**: Railway 는 4200MB 사용으로 집계하는데 실제 파일은 11MB 다. 250GB 로 프로비저닝된 ext4 의 메타데이터 오버헤드(약 1.6%)로 보인다. 볼륨 축소는 데이터 손실 위험 대비 이득($0.63/월)이 없어 손대지 않음.
- 코드에 남은 프론트 절대 URL fallback 13곳과 `ALLOWED_HOSTS`/`CSRF_TRUSTED_ORIGINS` 의 옛 호스트 항목은 동작에 무해해 그대로 뒀다(정리하려면 별도 작업).

**결과**: 월 **$5.06 → 약 $4.2** (프론트 서비스 제거분 $1.00 만 유효). 서비스 4개 → 3개.
MCP 슬립분($0.86)은 커넥터가 끊겨 당일 되돌렸다(위 참조).

**검증**: 삭제 후 `post_deploy_smoke.py` → **30/30 PASS**. 새 주소에서 주요 화면 5개 200 확인, 옛 주소 404 확인. `salesnote-mcp` 설정에 `Sleep when inactive: true` 반영 확인. Commit `6f10339`(스모크 스크립트) on `origin/main` — `scripts/` 는 watchPatterns 밖이라 web 재배포는 발생하지 않음.

---

## 2026-08-14 영업노트: 노트 날짜가 "다음 일정" 날짜로 끌려가던 문제 수정

**Background**: 사용자 보고 — "영업노트에서 다음일정을 27년도로 잡으면 소팅할때 27년도로 잡혀서 검색하기가 애매함. 영업노트 적을 때 자동으로 지금 일자로 저장되게 하고(어차피 다음일정은 일정기록에 남으니까) 소팅도 그렇게 되게하자."

원인은 `notes_create_api`(views.py). 노트를 저장하면 `next_action_date` 로 후속 미팅 `Schedule` 을 자동 생성한 뒤, **그 미래 일정을 노트의 `history.schedule` 로 걸어버리고** 있었다. 그러면 노트가 자기 작성일 대신 미래 일정 날짜를 갖게 되는데, 목록의 `sort_date`(`schedule__visit_date` 우선)와 표시용 `activity_date`(`_notes_history_payload`)가 둘 다 그 날짜를 쓰므로 노트가 2027/2028년으로 표시·정렬됐다. 기본 조회 구간이 "최근 한 달~오늘"이라 **오늘 적은 노트가 목록에서 아예 사라졌다** — 사용자가 말한 "검색하기가 애매함"의 실체.

**Scope**: 백엔드만 변경(프론트는 서버가 준 `activityDate` 를 그대로 표시하고 정렬도 서버가 하므로 손댈 것 없음).
- `notes_create_api`: 후속 미팅 일정은 **그대로 만들되**(일정기록에 남는다) 노트의 `schedule` 로 걸지 않는다. 사용자가 명시적으로 고른 기존 일정(`linked_schedule`)은 실제 활동 일정이므로 기존대로 연결 유지.
- `notes_summary_api` 의 `sort_date_expression` 과 `_notes_history_payload` 의 `activity_date`: 연결된 일정이 **미래면 그 날짜를 쓰지 않는다**(`__lte=today` 가드). 덕분에 **이미 그렇게 저장된 노트들도 조회 시점에 자동 교정**돼 데이터 마이그레이션이 필요 없다. 명시적으로 고른 미래 일정에 묶인 노트도 기본 구간에서 사라지지 않게 되는 부수 효과.
- 같이 발견한 시차 버그: `history.created_at.date()` 는 UTC 기준이라 **한국시간 오전 9시 전에 적은 노트가 어제 날짜로 표시**됐다. 정렬은 ORM 의 `created_at__date`(TIME_ZONE 변환 적용)를 쓰고 있어 표시와 정렬이 서로 어긋나 있었다 — `timezone.localtime()` 으로 통일.
- `_schedules_report_payload`(일정 리포트)는 일정 날짜를 쓰는 게 설계상 맞아 손대지 않음. 레거시 Django 뷰 2곳(`followup_detail_view`, `history_list_view`)도 같은 정렬식을 갖고 있으나 둘 다 `react_page_redirect` 로 감싸여 사용자에게 도달하지 않아 제외.

**DB change required**: No. (조회 시점 교정이라 기존 데이터 손대지 않음)

**검증**: `py_compile` → `manage.py check`(0 issues) → `NotesSummaryApiTests` 39개 전부 PASS(기존 링크 동작을 고정하던 테스트 3개 갱신 + 신규 회귀 테스트 2개 추가: 먼 미래 다음일정 시나리오, 이미 미래 일정에 묶여 저장된 노트의 조회 시점 교정) → 로컬 서버에 실제 로그인 세션으로 API 호출해 재현 검증: `nextActionDate=2028-03-15` 로 노트 생성 시 `activityDate` 가 오늘(2026-08-14)로 남고, 기본 조회 구간(2026-07-14~2026-08-14) 목록에 정상 노출되며, 후속 일정(2028-03-15)은 `Schedule` 로 그대로 남고 노트의 `schedule_id` 는 None 인 것을 확인(검증 데이터 정리 완료) → 전체 백엔드 회귀 501개, 실패 4건은 기존 무관 결함(전과 동일)으로 회귀 없음.

**Deploy**: Done. Commit `5a6f48e` on `origin/main`. Railway `web` deploy `17057d61-e821-43b1-8c0e-627076a59e13` SUCCESS. `sales-note-frontend` 는 `1a60af1f-4904-48ff-aae1-5008917e511b` SKIPPED — 백엔드 전용 커밋이라 정상이며, 2026-08-08 watchPatterns 정리가 실제로 동작함을 다시 확인. `post_deploy_smoke.py` → **ok (30/30 PASS)**.

---

## 2026-08-08 Railway 비용 누수 점검 및 정리

**Background**: 사용자 요청 — "railway 비용 누수가 있는지 확인해보고 쓸데없는 비용누수가 확인되면 개선해줘".

네 서비스(web/Postgres/sales-note-frontend/salesnote-mcp) 전부 CPU는 거의 0, 메모리는 0.07~0.17GB로 런타임 자체는 이미 최소 수준. 실제 낭비는 **빌드 쪽**에 있었다.

**발견 1 (수정함) — 프론트만 바뀐 커밋이 web을 통째로 재빌드**:
루트 `railway.toml`의 web `watchPatterns`에 `/frontend/**`가 들어 있어, 프론트만 바뀐 커밋에도 Django 이미지(nix로 libreoffice·unoconv·nodejs_23·나눔폰트 설치 + pip install + `npm ci --include=optional` + vite build)를 다시 만들고 프로덕션 web을 재시작(+`manage.py migrate` 재실행)해 왔다. 최근 web 빌드 12건을 git과 대조한 결과 **3건(ffb74af, e64a8ec, 5416588)이 전부 `frontend/`만 변경**된 헛빌드였다(25%). 비용보다 **매 프론트 배포마다 프로덕션 Django가 재시작되던 안정성 문제가 더 컸다**.

- 조치: web `watchPatterns`에서 `/frontend/**` 제거. 근거를 주석으로 남김 — web 이미지도 SPA를 서빙하지만, **백엔드가 그대로인 동안 web이 이전 SPA를 들고 있는 건 "직전 릴리스" 조합이라 그 자체로 정상 동작**하고, 백엔드가 바뀌는 순간 web이 재빌드되며 최신 SPA를 같이 가져간다. 사용자 진입점(안드로이드 앱·README)은 `sales-note-frontend`다.
- 검증: 이후 배포에서 프론트 서비스가 백엔드 전용 커밋(450ea8e)을 정확히 SKIPPED 처리 — watchPatterns 분리가 양방향으로 동작함을 확인.

**발견 2 (수정함) — 죽은 환경변수 7개**:
- `GMAIL_CLIENT_ID` / `GMAIL_CLIENT_SECRET` / `GMAIL_REDIRECT_URI` — 메일 메뉴 제거(Phase 5) 때 남은 찌꺼기. gmail OAuth 라우트도, `settings.GMAIL_*` 소비 코드도 전혀 없음(grep 확인). `REDIRECT_URI`는 **존재하지도 않는 옛 호스트**(`web-production-5096`, 실제는 `web-production-8a820`)를 가리키고 있었다.
- `SCHEDULED_EMAIL_INLINE_WORKER` — 코드 어디에도 없음.
- `CLOUDINARY_CLOUD_NAME` / `CLOUDINARY_API_KEY` / `CLOUDINARY_API_SECRET` — `settings.py`는 dispatcher라 Railway에서는 `settings_production`을 import하는데, 거기엔 cloudinary가 INSTALLED_APPS에도 없고 `DEFAULT_FILE_STORAGE`는 `FileSystemStorage`, `MEDIA_ROOT='/data/media'`(볼륨). cloudinary 분기는 로컬 dev 전용이고 그마저 `USE_CLOUDINARY`(미설정, 기본 false)로 꺼져 있다.
- 조치: `railway variable delete`로 7개 삭제(38→31). 대응하는 죽은 `GMAIL_*` settings 읽기도 `settings.py`/`settings_production.py`에서 제거.

**DB change required**: No.

**남긴 것 / 사용자 확인 사항**:
- `salesnote-mcp` 서비스는 **유지**. 사용자가 claude.ai에서 "오늘 있었던 일 영업노트에 써줘" 식으로 쓰는 경로가 이 서비스의 `salesnote_write` 도구다(Claude Code 세션의 `salesnote-readonly`는 읽기 전용이라 별개). access_log를 끈 설계라 트래픽 로그로는 확인이 안 되니 로그만 보고 지우면 안 됨.
- web/frontend가 SPA를 **동일 번들 해시로 중복 서빙** 중. web에서 SPA를 빼고 리다이렉트하면 빌드가 더 가벼워지지만, 안드로이드 앱·북마크 진입 경로를 건드리는 변경이라 이득 대비 위험이 커서 보류(사용자도 보류 선택).
- 구글 클라우드 콘솔의 Gmail OAuth 클라이언트는 아직 살아있음 — 기능이 없어졌으니 거기서도 삭제 권장.
- `cloudinary==1.41.0`, `django-cloudinary-storage==0.3.0`이 `requirements.txt`에 남아 프로덕션에 설치되지만 로드되지 않음(로컬 dev INSTALLED_APPS에서만 참조). 제거하면 이미지가 조금 더 가벼워짐 — 미조치.

**검증**: `py_compile` → `manage.py check`(0 issues) → 로컬/프로덕션 settings 모듈 import 확인 → 배포 후 `post_deploy_smoke.py` 전항목 PASS, `/healthz/`·`/readyz/` 200.

**Deploy**: Done. Commit `530025e`(watchPatterns) + `450ea8e`(죽은 GMAIL settings 제거) on `origin/main`. Railway `web` deploy `6502272b-c061-4aaf-9cb0-fbb4b1254079`, `a4cb4f9e-944e-4cf2-a38b-8fa21f35c441` 둘 다 SUCCESS. `sales-note-frontend`는 두 커밋 모두 SKIPPED(백엔드 전용 변경이라 정상). 환경변수 7개 삭제는 `railway variable delete`로 반영. `post_deploy_smoke.py` → **ok (전항목 PASS)**.

---

## 2026-08-04 파이프라인 보드: 카드를 건(deal) 단위로 분리 + 확률 수동 입력

**Background**: 사용자 요청 — "수주에 건국대학교 김지훈이 있는데 나중에 같은 김지훈이랑 다른 협상을 또 할 수도 있으니 카드가 두 개여도 된다. 잠재에서 김지훈이 빠져도 접촉미팅에 또 들어갈 수 있게." + "확률(%)도 파이프라인에서 직접 수정/추가할 수 있게 하자."

조사 결과 파이프라인 보드는 FollowUp을 **부서(연구실) 단위**로 그룹핑해 카드 하나로 합치고(`_pipeline_account_key`가 `department_id`로 그룹핑), 같은 부서에 단계가 다른 FollowUp이 여러 개 있으면 `PIPELINE_ACCOUNT_STAGE_PRIORITY`가 항상 가장 나중 단계(수주 등)를 대표로 뽑아 하나의 카드로만 보여주고 있었다 — 그래서 이미 수주한 건과 같은 연구실의 새 건이 카드 하나에 묻혔다. 드래그 이동/숨김도 부서 전체의 FollowUp을 한꺼번에 옮기는 부작용이 있었다(`funnel_pipeline_move`/`_funnel_pipeline_set_hidden`).

`AskUserQuestion`으로 두 가지를 확정: (1) 카드 분리 방식은 "아예 안 합치기 — 팔로우업(건)마다 카드 1개씩"(부서 단위 자동 병합 완전 폐지), (2) 확률 저장 위치는 "팔로우업에 '영업담당 확률' 필드 새로 추가"(견적/일정 자동 계산값보다 항상 우선).

**Scope**:
- `reporting/funnel_views.py` `pipeline_command_center_api`: 메인 루프를 `_pipeline_account_groups(followups)` 대신 `followups`를 직접 순회하도록 변경, 기존 헬퍼(`_pipeline_account_stage`/`_pipeline_account_followup`/`_pipeline_account_metadata`)는 원소 1개짜리 리스트로 그대로 재사용(수정 없음). `accountKey`만 `followup:{id}`로 강제 — 부서가 같아도 카드 식별이 겹치지 않게.
- **중요한 제약**: `_pipeline_account_groups`/`_pipeline_account_key`(공유 헬퍼) 자체는 건드리지 않음 — 파이프라인 시트(`reporting/api/pipeline_sheet.py`)가 그대로 부서 단위로 묶어서 보여주는 기존 동작을 유지해야 하기 때문. 보드에서만 그룹핑을 우회.
- `funnel_pipeline_move`/`_funnel_pipeline_set_hidden`(숨김/복원): "부서 전체에 적용" 분기를 제거하고 항상 대상 FollowUp 하나만 업데이트. 숨긴 카드 복원 패널 dedup 키도 `fu:{id}` 고정.
- `FollowUp.pipeline_probability_override`(nullable, 0~100) 필드 추가(마이그레이션 `0124_followup_pipeline_probability_override`). `_select_pipeline_pricing`을 얇은 wrapper로 바꿔 override가 있으면 자동 계산 확률 위에 덮어씀 — 이 함수는 파이프라인 시트도 쓰므로 두 화면 모두 일관되게 반영됨.
- 신규 API `funnel_pipeline_probability`(`POST /reporting/funnel/api/pipeline-probability/`) — `funnel_pipeline_move`와 동일한 패턴(로그인 필요, manager 차단, 0~100 검증, `probability: null`이면 override 해제).
- 프론트: `Deal.probabilityOverridden` 타입 추가, `updateDealProbability` API 함수, `DetailPanel`의 "수주 가능성" 블록에 `ProbabilityEditor`(클릭 편집 + "자동 계산으로 되돌리기") 추가.

**DB change required**: Yes. `reporting.0124_followup_pipeline_probability_override` — `FollowUp`에 nullable `PositiveSmallIntegerField` 추가만 하는 단순 마이그레이션(백필 없음, 컬럼 추가 즉시 반영).

**검증**: `py_compile`/`manage.py check`/`makemigrations --check --dry-run`("No changes detected") 통과 → `PipelineApiTests`(26개, 카드 분리·이동 스코프·확률 override 신규 테스트 포함) + `PipelineHideCardTests`(건 단위 숨김 신규 테스트 포함) + `PipelineSheetApiTests`(14개, 영향 없음 재확인) 전부 PASS → `tsc --noEmit` 클린 → `npm run build` 성공 → 로컬 Django+Vite 브라우저로 실제 확인: 같은 부서(건국대학교 화학과 연구실)에 수주 건 + 잠재 건을 심어 보드에 카드 2개로 정확히 분리되어 뜨는 것, 잠재 카드만 드래그해서 접촉/미팅으로 옮겨도 수주 카드는 그대로인 것(DB 직접 조회로 확인), 확률 수정 → 저장 → 카드/상세패널 숫자 즉시 반영, "자동 계산으로 되돌리기"로 원래 값 복구까지 전부 확인 후 테스트 데이터 정리 → 전체 백엔드 회귀 499개, 실패 4건은 기존 무관 결함(전과 동일)으로 회귀 없음.

**Deploy**: Done. Commit `110ca90` on `origin/main`. Railway `web` deploy `1717b068-9302-4bd2-8bbb-cf7580e06c4a` SUCCESS(배포 로그에 `Applying reporting.0124_followup_pipeline_probability_override... OK` 확인), `sales-note-frontend` deploy `1f026068-3599-40a6-a55a-a985d45cde48` SUCCESS. `post_deploy_smoke.py` → **ok (29/29 PASS)**.

---

## 2026-08-04 파이프라인 보드: 칸반 카드에서 다음 액션 원문 제거

**Background**: 사용자 요청 — "파이프라인에서 카드는 깔끔해야함 지저분한 기록 뜨는거 없어야함". 두 차례 `AskUserQuestion`으로 범위를 좁힘: (1) 상세패널 "최근 활동" 목록이 아니라 보드 위 칸반 카드 자체, (2) 카드에 찍히는 여러 항목 중 영업담당자가 직접 적은 자유서식 "다음 액션" 문장(`deal.nextAction`)이 "지저분한 기록"의 정체.

**Scope**: 순수 프론트엔드 변경, 백엔드/API 계약 변경 없음.
- `frontend/src/App.tsx`의 `DealCard` 컴포넌트(칸반 카드)에서 `<p>{deal.nextAction}</p>`를 제거. 큐레이션된 `attentionReason`("견적 이력 · 예정 일정" 같은 태그 요약)은 그대로 유지 — 이건 raw 텍스트가 아니라 서버가 만든 짧은 요약이라 지저분해 보이지 않음.
- `deal.nextAction` 필드 자체는 백엔드(`funnel_views.py`)에서 계속 내려주고, 리스트뷰(`<td>{deal.nextAction}</td>`)와 상세 패널(`<strong>{deal.nextAction}</strong>`)에서는 그대로 보이므로 정보 손실 없음 — 보드 카드에서만 뺀 것.
- `frontend/src/styles.css`: `.deal-card` 안에 다른 `<p>`가 없어 죽은 코드가 된 `.deal-card p` 규칙 2개 삭제.

**DB change required**: No.

**검증**: `tsc --noEmit` 클린 → `npm run build` 성공 → 로컬 Django+Vite 브라우저로 확인(e2e_salesman 로그인, `/pipeline/` 접속, 수주 단계 카드에서 다음 액션 문장이 사라지고 "견적 이력" 같은 attentionReason만 남는 것, `document.querySelectorAll('.deal-card')`로 `<p>` 태그가 전부 없어진 것을 직접 확인). 백엔드 변경이 없어 Django 회귀 스윕은 생략.

**Deploy**: Done. Commit `5416588` on `origin/main`. Railway `web` deploy `dded5fee-7f52-44dd-bc80-102b5604afa6` SUCCESS, `sales-note-frontend` deploy `46491953-fafe-4bf2-8ac9-4dc6e55a64b4` SUCCESS. `post_deploy_smoke.py` → **ok (29/29 PASS)**.

---

## 2026-08-01 파이프라인 시트: 품목 목록을 토글로 접기

**Background**: 사용자 요청 — "수주나 견적한거 품목은 숨겨져있다가 열어야 보이는 것으로 하자". 바로 앞 배포에서 견적/납품 활동 행에 품목을 항상 펼쳐서 보여줬더니 그리드가 번잡해졌다는 피드백. 백엔드가 이미 계산해 내려주는 `itemsLabel`은 그대로 두고, 프론트에서만 기본 접힘 + 클릭 시 펼침으로 바꾼다.

**Scope**: 순수 프론트엔드 변경, 백엔드/API 계약 변경 없음.
- `frontend/src/pages/pipelineSheet/PipelineSheetPage.tsx`: `expandedItems`(Set<string>, 키는 `${kind}-${id}`) 상태와 `toggleItems` 핸들러를 `PipelineSheetPage`에 추가. 신규 `ItemsCell` 컴포넌트 — `itemsLabel`이 없으면 `-`, 있으면 "품목" 토글 버튼(ChevronRight/ChevronDown 아이콘)만 보이고, 펼친 상태일 때만 실제 품목 텍스트를 버튼 아래 보여준다. `WeeklyAccountBlock`에 `expandedItems`/`onToggleItems`를 props로 통과.
- `frontend/src/styles.css`: `.pipeline-sheet-items-toggle`(알약 모양 버튼), `.pipeline-sheet-items-detail`(펼쳤을 때 품목 텍스트) 추가, `.pipeline-sheet-items` 너비를 토글 버튼에 맞게 축소.
- 엑셀 내보내기는 그대로 둠 — 다운로드는 펼쳐보는 상호작용이 없는 정적 문서라 항상 전체 품목이 보이는 편이 맞다고 판단.

**DB change required**: No.

**검증**: `tsc --noEmit` 클린 → `npm run build` 성공 → 로컬 Django+Vite 브라우저로 확인(e2e_salesman 로그인, 견적/납품 일정에 DeliveryItem을 심어 기본 상태에서는 "품목" 버튼만 보이고 클릭하면 "분광광도계 1EA" 같은 실제 품목이 펼쳐지는 것, 다시 클릭하면 접히는 것까지 확인 후 테스트 데이터 정리). 백엔드 변경이 없어 Django 회귀 스윕은 생략.

**Deploy**: Done. Commit `e64a8ec` on `origin/main`. Railway `web` deploy `593ceaec-ff59-47ba-9dae-b4ca844af369` SUCCESS, `sales-note-frontend` deploy `c6f85f5a-47ff-40ca-b787-1e59e49d82e5` SUCCESS. `post_deploy_smoke.py` → **ok (29/29 PASS)**.

---

## 2026-08-01 파이프라인 시트: 견적/납품 활동에 품목 표시

**Background**: 사용자 요청 — "파이프라인 시트에서 납품 일정 및 견적 일정에서는 어떤 품목을 했는지 명확하게 나와야함". 활동 그리드에는 그동안 일정 메모(`notes`)만 보였고, 실제로 어떤 품목(DeliveryItem)이 견적/납품됐는지는 계정 상세 화면을 따로 열어야만 알 수 있었다.

**Scope**:
- `reporting/api/pipeline_sheet.py`: `_items_label(items)` 헬퍼 추가 — DeliveryItem 목록을 "품목명 수량단위, ..." 한 줄로 요약(금액은 이미 별도 컬럼에 있으므로 넣지 않음). `_schedule_activity`는 이미 prefetch돼 있던 `linked_delivery_items`에서 바로 `itemsLabel`을 만든다. `_history_activity`는 새 `_history_items_label(history)` 헬퍼를 쓰는데, 우선순위는 History에 직접 달린 품목 → 연결된 일정(`history.schedule`)의 품목 → 레거시 자유 텍스트(`History.delivery_items`) 순(계정 상세 화면의 기존 우선순위와 동일). `_weekly_rows`의 History 쿼리셋에 `Prefetch('delivery_items_set', ...)`와 `Prefetch('schedule__delivery_items_set', ...)`를 추가해 N+1을 막음.
- 화면 그리드(`PipelineSheetPage.tsx`)와 엑셀 내보내기(`_write_weekly_sheet`) 양쪽에 "품목" 컬럼을 활동유형과 상황/내용 사이에 추가(컬럼 수 6→7, 엑셀 13→14, 금액 컬럼 인덱스 13→14로 이동). `frontend/src/api/pipelineSheet.ts`의 `PipelineSheetActivity` 타입에 `itemsLabel: string` 추가. `styles.css`에 `.pipeline-sheet-items` 규칙 추가.
- `reporting/tests.py`: 신규 `test_weekly_api_shows_items_label_for_quote_and_delivery_activities` — 견적/납품 일정의 DeliveryItem, History가 일정에 연결된 경우의 fallback, 레거시 자유 텍스트 fallback까지 모두 검증. 기존 엑셀 export 테스트를 새 컬럼 인덱스(품목=8, 상황/내용=9, 0-based)에 맞춰 갱신.

**DB change required**: No.

**검증**: `py_compile`/`manage.py check`/`makemigrations --check --dry-run`("No changes detected") 통과 → `PipelineSheetApiTests` 14개 전부 PASS → `tsc --noEmit` 클린 → `npm run build` 성공 → 로컬 Django+Vite 브라우저로 직접 확인(e2e_salesman 로그인, 견적/납품 일정에 DeliveryItem을 심어 화면과 엑셀 다운로드 모두에서 "분광광도계 1EA", "원심분리기 2대, 로터 1EA" 형태로 정확히 표시되는 것을 확인 후 테스트 데이터 정리) → 전체 백엔드 회귀 493개, 실패 4건은 이전과 동일한 기존 무관 결함(세션 저장 기본값/VAT 모드 폼/부서분석 문구/익명유저 엑셀 익스포트)으로 회귀 없음.

**Deploy**: Done. Commit `ce1fc0d` on `origin/main`. Railway `web` deploy `190dc28c-e669-4809-baf7-20bea81ffe25` SUCCESS, `sales-note-frontend` deploy `ac560969-5131-4c22-939f-b23f178259ff` SUCCESS. `post_deploy_smoke.py` → **ok (29/29 PASS)**.

---

## 2026-08-01 파이프라인 시트: 견적 전환 탭 제거 + 미접촉 계정 → 견적/납품 금액

**Background**: 사용자 요청 2건. (1) "파이프라인 시트에서 견적 전환을 아예 없앨거야 없애버려" — 견적 전환 탭을 프론트/백엔드/엑셀/테스트 전부에서 완전 제거. (2) "미접촉 계정을 싹다 없애고 미접촉 계정 위치에 견적 금액, 미접촉 금액 위치에 납품 금액 넣자 — 현재 선택한 기간의 금액이 반영되면 됨" — 미접촉 계정 경고 블록 + 관련 메트릭 카드 2개를 삭제하고 그 자리에 선택한 주(week_start~week_end)의 견적/납품 금액 합계를 넣음.

**Scope**:
- `reporting/api/pipeline_sheet.py`: `_quote_rows`/`_quotes_payload`/`pipeline_sheet_quotes_api`/`_write_untouched_sheet`/`_write_quotes_sheet` 전부 삭제. `_weekly_rows`가 quote/delivery 타입 Schedule의 `_schedule_amount()`를 그 주 안에서 누적해 `quoteAmount`/`deliveryAmount`로 반환(기존 미접촉 계산 로직 대체). `_weekly_payload`에서 `untouchedAccounts` 제거, `metrics`를 `{activeAccounts, totalActivities, quoteAmount, deliveryAmount}`로 변경.
- `reporting/urls.py`: `pipeline_sheet_quotes_api` 라우트 제거.
- `frontend/src/api/pipelineSheet.ts`: 견적 전환 관련 타입/함수 전부 삭제, `pipelineSheetExportHref`를 단일 인자로 단순화, `metrics`/`PipelineSheetWeeklyData` 타입을 새 필드로 갱신.
- `frontend/src/pages/pipelineSheet/PipelineSheetPage.tsx`: 탭 스위처 및 견적 전환 UI 전체 제거(이미 이전 세션에서 진행), 이번 세션에서 메트릭 카드 2개를 "견적 금액"/"납품 금액"으로 교체하고 미접촉 계정 경고 블록 삭제.
- `frontend/src/App.tsx`: `routeMeta.pipelineSheet.actions`에서 "견적 전환" 링크 제거, summary 문구 갱신.
- `frontend/src/styles.css`: 견적 전환 탭/미접촉 경고 전용 CSS(`pipeline-sheet-untouched*`, `pipeline-sheet-filters`, `pipeline-sheet-chip*`, `pipeline-sheet-quotes-table*`, `pipeline-sheet-account-cell`, `pipeline-sheet-expand`, `pipeline-sheet-rate*`, `pipeline-sheet-quote-detail*`) 삭제.
- `reporting/tests.py` `PipelineSheetApiTests`: `quotes_url`/`_quote` 픽스처와 견적 전환 테스트 5개, 미접촉 계정 테스트 삭제. 신규 `test_weekly_api_reports_quote_and_delivery_amount_for_the_week` 추가(quote 타입 Schedule의 `expected_revenue`, delivery 타입 Schedule의 `DeliveryItem`이 각각 `metrics.quoteAmount`/`deliveryAmount`에 정확히 반영되는지 검증). 엑셀 export 테스트를 2-시트(`주간 활동`, `다운로드 정보`) 기준으로 갱신.

**DB change required**: No.

**검증**: `py_compile` 통과 → `manage.py check`/`makemigrations --check --dry-run`("No changes detected") → `PipelineSheetApiTests` 13개 전부 PASS → `tsc --noEmit` 클린 → `npm run build` 성공 → 전체 백엔드 회귀 492개, 실패 4건 전부 이번 변경 전부터 있던 기존 무관 결함(세션 저장 기본값/VAT 모드 폼/부서분석 문구/익명유저 엑셀 익스포트)과 동일 — 회귀 없음.

**Deploy**: Done. Commit `136ace7` on `origin/main`. Railway `web` deploy `459be752-af23-41e8-9b82-32533b5e6497` SUCCESS, `sales-note-frontend` deploy `c420850c-73f6-4e52-b6f8-8f67a2fdcba6` SUCCESS. `post_deploy_smoke.py` → **ok (29/29 PASS)**.

---

## 2026-07-27 메뉴 가지치기 (7개 기능 완전 제거) — 전체 계획

**Background**: 사용자가 대시보드형 UI 대신 "엑셀 파이프라인 한 장 시트" 스타일 신규 메뉴를 만들기로 함. 그 전에 사이드바 20개 메뉴 중 7개(현황/장비/서비스/업무/메일/명함/AI)를 프론트+백엔드 모두 완전히 제거하기로 확정(라우트/뷰/URL/네비/화면 전부 삭제). **DB 테이블은 끝까지 안 건드림** — `reporting` 앱 내 모델(AIWorkspace*/CustomerAsset·ServiceCase·CalibrationRecord/EmailLog·BusinessCard 등)은 클래스 정의만 남기고(고아 상태, 마이그레이션 드랍 없음) 뷰/URL/화면만 제거. 완전히 독립된 `todos` 앱은 통째로 삭제(마이그레이션 관리 대상에서 빠질 뿐 테이블은 안 지워짐).

5개 조사 에이전트(Explore, 병렬)로 file:line 단위 정밀 인벤토리를 먼저 수행. 핵심 발견:
- `ai_chat` Django 앱은 "AI" 메뉴와 무관한 별개 기능(레거시 페인포인트 분석)이며 파이프라인 카드 추천·일정 AI코치가 이 라이브러리를 계속 사용 — **절대 건드리지 않음**.
- `schedule_ai_coach_api`, `weekly_report_ai_draft`는 "AI" 메뉴와 무관한 별도 AI-보조 기능 — 보존.
- 파이프라인 카드의 `aiDepartment` 필드는 프론트 어디에도 렌더되지 않는 죽은 데이터 — 제거해도 UI 영향 없음.
- 장비/서비스는 독립 메뉴 외에 고객상세 페이지 임베디드 CRUD 패널도 있음 — 사용자 확인 후 같이 제거.
- 메일 제거 시 일정상세 "메일 발송" 버튼 + 프로필 Gmail/IMAP 연동 설정도 동일 엔진이라 분리 불가 — 사용자 확인 후 같이 제거.
- `EmailLog`는 AI워크스페이스 액션큐/일정 상거래체크/레거시 템플릿에도 쓰이지만, AI워크스페이스 제거로 그중 상당수가 자동으로 정리됨.

**실행 순서** (뒤 단계가 앞 단계 제거로 단순해지도록): **업무 → AI → 현황 → 장비/서비스 → 메일/명함**. 각 Phase마다: 코드 수정 → `py_compile`/`manage.py check`/`makemigrations --check --dry-run`(반드시 "No changes detected") → 관련 Django 테스트 → 전체 회귀 스윕 1회 → `npm run build`(tsc가 끊긴 참조 검출) → 커밋 → 배포 → smoke → 문서 기록.

**DB change required**: No (모델 클래스는 보존, 마이그레이션 드랍 없음. `todos` 앱만 코드 전체 삭제하되 이것도 DB에 `DROP TABLE`을 실행하지 않음 — INSTALLED_APPS에서 빠지면 Django가 그 테이블을 더는 관리하지 않을 뿐).

---

## 2026-07-27 Phase 1: 업무(Tasks) 완전 제거

**Scope**: `todos/` Django 앱 전체 삭제(models/views/urls/admin/migrations/templates/tests). 프론트 `App.tsx`의 TasksPage/PersonalTasksPage/TaskManagerPage/TaskDetailPage/TaskCard/TaskComposer 등 전체 컴포넌트 트리, `CrmShell.tsx` 나비/타입, `api/legacy.ts`·`api/dashboard.ts`의 Task 타입/함수/기본값, `server.mjs`의 `/todos/*` 레거시 리다이렉트 삭제. `reporting/views.py`의 `navigation_api`(nav 항목 2개 + `canManageTasks` capability), `_download_registry`의 tasks.attachment 항목, `reporting/urls.py`의 tasks_* URL 15개, `readonly_api.py`의 allowlist 5개 제거. `reporting/templates/reporting/base.html`의 죽은 `{% url 'todos:...' %}` 링크(NoReverseMatch 위험) 제거. `sales_project/settings*.py` INSTALLED_APPS, `sales_project/urls.py` include+catch-all regex 정리.

**검증**:
- `py_compile`/`check`/`makemigrations --dry-run` 전부 통과("No changes detected").
- `npm run build`(tsc --noEmit + vite) 통과, App 번들 568.81kB → 543.28kB로 축소(실제 코드 제거 확인).
- 전체 Django 테스트 670개 실행 — 실패 3건 전부 **git stash로 원본 코드 대조 검증하여 Tasks와 무관한 기존 결함임을 확인**(`customer_delivery_records_xlsx_export_api`의 익명유저 AttributeError, `SESSION_SAVE_EVERY_REQUEST` 기본값, `test_schedule_form_includes_vat_mode`) — 회귀 아님.

**Deploy**: Done. Commit `9b1e267` on `origin/main`. Railway `web` deploy `3c71915c-ccde-4eea-87b5-795d75e61c33` SUCCESS, `sales-note-frontend` deploy `345f6d06-78d1-440f-8eaa-e983367d5c69` SUCCESS. `post_deploy_smoke.py` → ok.

---

## 2026-07-27 신규 메뉴: 파이프라인 시트 (`/pipeline-sheet/`) — 구현

**Background**: 7개 메뉴 가지치기 + 주간보고 제거(Phase 6)를 끝내고 만든 신규 메뉴. 사용자가 밝힌 목적 2가지가 설계를 전부 결정함.
- **제1목적(계획)**: 이걸 보고 큰 틀을 짜고 다음 목표를 세울 수 있어야 한다.
- **제2목적(보고)**: 이걸로 전략을 세우고, 있었던 일을 보고할 수 있어야 한다.
- 결정적 단서: 사용자의 보고는 **"이번 주 얼마·몇 건" 집계 발표가 아니라 "저번주에 누구를 방문해서 이러이러했습니다"** 서술. → 집계 요약 블록을 설계에서 빼고, **활동 1건이 한 줄**인 서술 중심 그리드로 잡음. 위에서 아래로 읽으면 그게 곧 보고.

**구조**: 메뉴 1개 + 탭 2개, 엑셀은 워크북 1개.
- **탭1 주간 활동(보고용)**: 계정(부서/연구실) 단위로 그 주의 활동을 묶고, 계정 헤더 아래 활동을 날짜순으로 편다. 컬럼 `날짜|활동|상황·내용|장애물|다음 액션|금액`. 기본 기간 = **저번 주**.
- **탭1 상단 ⚠미접촉 계정**: 금액은 큰데(>0, 진행 단계) 그 주에 손대지 못한 계정 top 12. **제1목적(계획)의 산출물** — 다음 주에 뭘 할지가 여기서 나온다.
- **탭2 견적 전환(전략용, 누적)**: 계정별 `견적건수|견적금액|전환건수|전환금액|전환율(건/금액)|미결|종료|최근견적|경과일`. 행을 펼치면 견적 1건씩. 필터 `전체/미결 있음/전환 0%/만료·거절 있음`, 정렬 6종.

**숫자 일치를 강제한 방식** (이 기능의 핵심 설계 제약):
- 계정 그룹핑·단계 판정·금액 산출을 파이프라인 화면과 **같은 헬퍼**로 처리. 그 프리페치 큐리셋을 `funnel_views.pipeline_followups_queryset()`으로 추출해 두 화면이 공유 — 한쪽만 바뀌어 금액/단계가 갈라지는 사고를 구조적으로 막음.
- 엑셀은 화면이 쓰는 `_weekly_payload()`/`_quotes_payload()`를 **그대로 호출**. 별도 쿼리를 짜지 않으므로 화면과 엑셀이 어긋날 수 없음.
- 견적 전환은 `account_operational_ledgers_for_followups`(Quote + 견적 Schedule 양쪽의 `converted_to_delivery`를 이미 채워주는 기존 원장)를 재사용 — 근사치가 아닌 실제 전환 추적.

**기간 규칙(주간보고에서 승계)**: 한 주는 **월~금 5영업일**, 주 식별자는 오직 그 주의 월요일 날짜. ISO 주차 개념 없음. 활동 창은 History가 `meeting_date` 또는 `created_at__date`, Schedule은 `visit_date`(취소 제외).

**미사용 필드 반영**: `meeting_researcher_quote`/`meeting_confirmed_facts`는 팀이 안 쓴다고 확인 → 펼침 2단계를 없애고, 내용 열은 `meeting_situation` 있으면 그것, 없으면 `content`로 자동 적응.

**만료 견적 처리**: `rejected/expired/cancelled`는 이미 끝난 건이라 "미결"로 세지 않고 `종료` 열로 분리. 그냥 미전환으로 묶으면 미결금액이 부풀어 전략 판단이 틀어짐.

**Scope**:
- 신규 `reporting/api/pipeline_sheet.py` — 주간/견적/엑셀 3개 뷰 + 헬퍼. 읽기 전용.
- `reporting/funnel_views.py` — `pipeline_followups_queryset()` 추출(파이프라인 화면과 공유), `pipeline_command_center_api` 단순화.
- `reporting/urls.py` — API 3개. `reporting/views.py` `navigation_api` — nav 항목 1개.
- `sales_project/urls.py` catch-all에 `pipeline-sheet` 추가.
- 신규 `frontend/src/api/pipelineSheet.ts`, `frontend/src/pages/pipelineSheet/PipelineSheetPage.tsx`(lazy), `lazyPages.ts`, `CrmShell.tsx`(MainView/prefix/nav/icon/meta 5곳), `App.tsx`(import/routeMeta/뷰 판정/렌더 분기), `styles.css` `.pipeline-sheet-*`(sticky 헤더 + 계정 헤더 sticky + 견적표 첫 열 고정).
- `scripts/post_deploy_smoke.py` — React 라우트 `/pipeline-sheet/`, 보호 API `/reporting/api/pipeline-sheet/weekly/` 추가.

**엑셀 시트 구성**: `주간 활동`(활동 1건 = 1행) / `미접촉 계정` / `견적 전환` / `다운로드 정보`. 사용자에게 "시트 2장"이라 말했으나 미접촉 계정을 메타 시트에 묻어두면 제1목적이 죽어서 **3장 + 정보 시트**로 늘림.

**권한**: 기존 리포트 익스포트와 달리 매니저/관리자 게이트를 두지 않고 `_dashboard_scope_users`로 자기 범위만 스코프 — 영업사원이 자기 주간분을 직접 내려받아야 하는 도구이므로.

**DB change required**: No (읽기 전용, 신규 모델 없음, `makemigrations --check` → No changes detected).

**검증**: `py_compile` / `manage.py check` / `makemigrations --check --dry-run`("No changes detected") / `PipelineSheetApiTests` 11개 통과 / `tsc --noEmit` / `npm run build` 통과. 전체 백엔드 스윕 473개 — 실패 4건은 **clean worktree(HEAD `18e2517`)에서 동일하게 재현**되어 전부 기존 결함으로 확인(회귀 0건): `customer_delivery_records_xlsx_export_api` 익명 AttributeError, `SESSION_SAVE_EVERY_REQUEST` 기본값, `test_schedule_form_includes_vat_mode`, `ai_chat` 납품 source 라벨(원장 경로가 `'납품 활동'` 대신 `'공통 납품 원장'` 반환).

**Deploy**: Done. Commit `4315afe` on `origin/main`. Railway `web` deploy `361daab4-4246-4439-9412-28a4b745556f` SUCCESS, `sales-note-frontend` deploy `46290c26-ba04-4b56-b3ef-4ed18049f68a` SUCCESS. `post_deploy_smoke.py` → **ok (27/27 PASS)**, 신규 항목 `/pipeline-sheet/` 200 + `/reporting/api/pipeline-sheet/weekly/` 401 login_required(프론트/백엔드 양쪽) 포함.

**남은 확인(사용자 로그인 필요)**: 실제 데이터로 탭1 주간 활동 서술이 보고에 바로 쓸 수 있는 수준인지, 탭2 전환율이 체감과 맞는지, 엑셀 4개 시트가 의도대로 나오는지.

---

## 2026-07-31 파이프라인 시트 탭1 그리드 인라인 수정

**Background**: 사용자가 탭1에서 자동 생성된 텍스트("자동 생성: 영업노트 후속 미팅 / 원본 노트: /notes/866/ / 다음 액션: …")를 예로 들며 "그자리에서 수정할 수 있게 하자"고 요청. 지금까지 시트는 읽기 전용이었음.

**설계**: 활동 셀(상황/내용, 장애물, 다음 액션+예정일)을 클릭하면 그 자리에서 편집 상자가 뜨고, 저장하면 원본 모델(History/Schedule)에 쓰고 `_weekly_payload()`를 재조회해 행 집계(하단 next/장애물 요약 등)까지 다시 맞춘다 — 프론트에서 집계 로직을 중복 구현하지 않기 위함.

- **History 활동**: `상황/내용`(읽기 우선순위 `meeting_situation`→`content`와 대칭으로 같은 필드에 씀, `_write_activity_body`), `장애물`(`meeting_obstacles`), `다음 액션`+`예정일`(`next_action`/`next_action_date`, 한 편집 상자에서 같이 수정)을 편집 가능.
- **Schedule 활동**: `notes` 필드 하나뿐이라 본문(body)만 편집 가능 — 장애물/다음액션 열은 계속 `-`로 고정(클릭 불가).
- **권한**: 신규 `editable` 플래그를 활동 dict에 추가, `can_modify_user_data`로 계산(본인 salesman 또는 admin만 true, manager는 읽기 전용 — 기존 히스토리 수정 API와 동일 규칙). 프론트는 `editable=false`면 버튼 대신 정적 텍스트만 렌더.
- **API**: `POST /reporting/api/pipeline-sheet/activities/<kind>/<id>/update/` (`pipeline_sheet_activity_update_api`). `select_for_update` + `transaction.atomic`, 본문은 JSON, 응답은 갱신된 activity dict.

**Scope**: `reporting/api/pipeline_sheet.py`(`_write_activity_body`, `pipeline_sheet_activity_update_api`, `_history_activity`/`_schedule_activity`에 `editable` 추가), `reporting/urls.py`(URL 1개), `frontend/src/api/pipelineSheet.ts`(`updatePipelineSheetActivity`, `editable`/`PipelineSheetActivityPatch` 타입), `frontend/src/pages/pipelineSheet/PipelineSheetPage.tsx`(`ActivityCell` 컴포넌트, 편집 상태), `styles.css`(`.pipeline-sheet-editable`/`.pipeline-sheet-edit-*`).

**검증**:
- 신규 Django 테스트 7개(로그인 필요/잘못된 kind/본문·장애물·다음액션 동시 수정/미팅 상황 필드 대칭 쓰기/예정일 빈값 처리/일정 메모 수정/타인 기록 403) — `PipelineSheetApiTests` 18/18 통과.
- `manage.py check` / `makemigrations --check --dry-run`("No changes detected") / `tsc --noEmit` / `npm run build` 통과.
- **로컬 브라우저로 실사용 검증**: 로컬 Django(`runserver`) + Vite dev 서버를 띄우고, 사용자가 예시로 든 것과 동일한 시나리오(History의 `next_action` + 그로부터 자동 생성된 Schedule.notes)를 더미 계정으로 재현. 다음 액션 셀 클릭→텍스트/예정일 수정→저장→재조회 후 새 값 반영 확인, 일정 메모(자동 생성 텍스트) 클릭→수정→저장 확인, 장애물 셀 편집 후 **취소**를 눌러 원래 값이 그대로 남는 것 확인. 더미 계정/데이터는 검증 후 삭제. (참고: 첫 시도에서 브라우저 자동화의 Ctrl+A가 텍스트 영역 포커스를 놓쳐 기존 텍스트 중간에 삽입되는 현상이 있었음 — `form_input`으로 값을 직접 채워서 재현·확인. 저장된 문자열은 항상 프론트가 보낸 그대로였으므로 백엔드/프론트 로직 문제는 아니었음.)
- `.claude/launch.json` 신규 생성(`npm --prefix frontend run dev`) — 이후 UI 변경 검증에 재사용 가능하도록 남겨둠.

**DB change required**: No.

---

## 2026-07-31 파이프라인 '접촉/미팅' 자동 채움 제거 + 기존 자동 카드 초기화

**Background**: 사용자가 파이프라인 화면에서 "접촉/미팅은 자동으로 채워지지 않게 해주세요, 제가 수동으로 채울 수 있게. 그러니 현재 접촉/미팅에있는 카드들은 전부 지워주시고"라고 요청.

**조사 결과**: `FollowUp.pipeline_stage`가 `'contact'`(라벨 "접촉/미팅")로 자동 이동하는 경로가 3곳 있었음 — 영업노트 API(`reporting/views.py:7808` 근방)/레거시 히스토리 생성 뷰(`:19903` 근방)/일정→히스토리 전환 뷰(`:22427` 근방)에서 `action_type == 'customer_meeting'`인 History를 만들 때마다 아무 확인 없이 `_try_advance_pipeline(history.followup, 'contact')`를 호출. 즉 미팅 메모 하나만 남겨도 카드가 저절로 "접촉/미팅" 칼럼으로 넘어갔음. 또한 파이프라인 화면의 "동기화" 버튼(`funnel_pipeline_sync_api`, 단일/전체)도 `_suggest_pipeline_stage()`가 최근 30일 일정·히스토리만 있으면 `'contact'`를 추천해 같은 결과를 냈음.

**변경**:
- `reporting/views.py`: 위 3곳의 `_try_advance_pipeline(..., 'contact')` 호출 블록 전부 삭제 (히스토리 저장 자체는 그대로 유지).
- `reporting/funnel_views.py`의 `_suggest_pipeline_stage()`: 견적(Quote) 기반 추천(quote/negotiation/won/lost)은 그대로 두고, 일정/히스토리만 보고 `'contact'`를 추천하던 2·3단계 분기를 제거. 이제 이 함수는 절대 `'contact'`를 반환하지 않음 — "동기화" 버튼을 눌러도 접촉/미팅으로는 안 옮겨감.
- 신규 데이터 마이그레이션 `reporting/migrations/0121_reset_auto_contact_stage_to_potential.py`: 배포 시 `python manage.py migrate`가 자동 실행하는 `RunPython`으로, 현재 `pipeline_stage='contact'`인 `FollowUp`을 전부 `'potential'`로 되돌리고 `pipeline_manually_set`도 `False`로 초기화. `0116`/`0117`의 데이터-정규화 마이그레이션과 동일한 패턴(스키마 변경 없음, `makemigrations --check`에 안 걸림, reverse는 noop).

**배포 전 프로덕션 확인(읽기 전용, `railway run -s Postgres`의 `DATABASE_PUBLIC_URL`로 직접 조회, 자격정보는 로그에 남기지 않음)**: 접촉/미팅 단계 카드 총 34개 — `pipeline_manually_set=False`(자동 채움) 21개, `True`(과거에 실제로 드래그/수동 설정) 13개. **사용자에게 확인**: 수동 설정 이력이 있는 13개도 같이 초기화할지 물었고, "34개 전부 초기화"로 확답받아 예외 없이 전체 리셋으로 확정.

**Scope**: `reporting/views.py`(3개 블록 삭제), `reporting/funnel_views.py`(`_suggest_pipeline_stage` 축소), `reporting/migrations/0121_reset_auto_contact_stage_to_potential.py`(신규).

**검증**: `py_compile` / `manage.py check` / `makemigrations --check --dry-run`("No changes detected") / `manage.py migrate reporting 0121` 로컬 적용 확인. 기존 테스트 중 `'contact'`로의 자동 전이를 `assertEqual`로 검증하는 테스트는 없음을 grep으로 먼저 확인(quote/negotiation/won/lost/potential 전이만 검증됨) — 이번 변경으로 깨지는 기존 테스트는 없을 것으로 판단, 전체 회귀 스윕으로 최종 확인.

**DB change required**: Yes — 데이터 전용 마이그레이션(스키마 변경 없음). 다음 배포 시 `migrate`가 자동 적용.

**Deploy**: Done. Commit `0817a22` on `origin/main`. Railway `web` deploy `620c6ab7-73ed-4968-8fb5-ca8dcb571dda` SUCCESS, `sales-note-frontend` deploy `e95c507b-2677-4ab2-a42e-14c5c66bc3b1` SUCCESS. 전체 백엔드 회귀 480개 — 4건은 이번 변경 전부터 있던 기존 결함(전과 동일)으로 회귀 없음. `post_deploy_smoke.py` → **ok (27/27 PASS)**. 배포 후 프로덕션 Postgres에 읽기 전용으로 직접 조회하여 `pipeline_stage='contact'` 0건 확인 — 마이그레이션이 34건 전부 `potential`로 정상 초기화.

---

## 2026-07-31 잠재 컬럼 "동일 회사 중복처럼 보임" UI 수정

**Background**: 위 접촉/미팅 초기화로 '잠재' 단계 카드가 34개 되돌아오면서, 접힌 '잠재' 컬럼의 TOP3 미리보기에 같은 회사(예: 건국대학교)의 서로 다른 부서/연구실 계정이 부서명 없이 회사명만 나란히 표시되어 완전한 중복처럼 보임(스크린샷으로 확인). 실제로는 프로덕션 DB 조회로 확인한 결과 진짜 중복이 아니라 건국대학교 산하 4개의 서로 다른 연구실(계정)이었음.

**Scope**: `frontend/src/App.tsx`의 접힌 '잠재' 컬럼 미니 리스트(`mini-deal-list`) — `deal.company`만 보이던 것을 `deal.department`가 있으면 그 아래 작은 글씨로 같이 표시. `styles.css`에 `.mini-deal-list span`을 2줄 레이아웃으로 변경.

**검증**: `tsc --noEmit` + `npm run build` 통과. 로컬 Django+Vite dev 서버를 띄우고 건국대학교 산하 서로 다른 연구실 3개를 더미로 심어 접힌 '잠재' 컬럼에서 부서명이 실제로 갈라져 표시되는 것을 브라우저로 확인, 더미 데이터는 검증 후 삭제.

**후속 수정 (같은 날)**: 사용자가 "텍스트박스가 카드를 벗어난다"고 재지적 — 부서명 라벨을 추가하며 `.mini-deal-list span`을 `flex-direction: column`으로 바꿨는데, 중첩된 `<small>`에 `min-width: 0`이 안 걸려 있어 긴 부서명이 카드 밖으로 흘러나갔음(flex/grid 아이템의 기본 `min-width: auto`가 축소를 막는 전형적인 CSS 함정). `.mini-deal-list button`/`span`/`small` 전부에 `min-width: 0`을 걸고 `box-sizing: border-box`를 추가해 고정. 아주 긴 부서명으로 더미 데이터를 만들어 `getBoundingClientRect()`로 카드 경계를 실제로 벗어나는지 JS로 기하학적 검증(스크린샷 대신 — 헤드리스 브라우저 팬이 비표시 상태라 스크린샷이 안 나와서 택한 방법).

**DB change required**: No.

---

## 2026-07-31 근거 없는 진행단계 카드 숨김 + 대시보드 매출 드릴다운

**Background**: 연간 리셋/연도 스코핑 배포 직후 사용자가 두 가지를 추가 요청 —
1. "파이프라인에서 이번년도 건이 아니면 카드도 빠져야함 0원만 되는게 아니라 카드도 안보여야함"
2. "대시보드에서 당해년도 전체 매출 클릭시 진짜 매출만 보이는 화면으로 가져야함 똑같이 현재 분기 매출도 그렇게 되어야함"

**1) 카드 숨김 — 스코프 판단**: "이번년도 건이 아니면"을 '잠재'까지 포함해 전부 적용하면, 프로스펙팅용으로 방금 CSS까지 고친 "우선 잠재 고객" TOP10 리스트가 통째로 비게 됨(잠재는 원래 근거 없이 시작하는 단계라 "0원이 된" 케이스가 아님). 사용자가 "0원만 되는게 아니라"고 콕 집은 건 바로 전 커밋에서 올해 연도로 걸러 0원이 되게 만든 **견적/협상/수주/실주** 카드를 가리키는 것으로 판단해, 그 4단계에서 금액이 0으로 계산되는 카드만 보드에서 제외하고 잠재는 그대로 둠(별도 확인 없이 진행 — 근거가 확실했음).

- `reporting/funnel_views.py`: `pipeline_command_center_api`(React 보드)와 `funnel_pipeline_view`(레거시 Django 템플릿 보드, 실제로는 `react_page_redirect`가 GET을 전부 React로 돌려보내 죽은 코드지만 일관성 위해 같이 고침) 양쪽의 카드 생성 루프에 `if stage in ('quote','negotiation','won','lost') and pricing_amount <= 0: continue` 추가.
- **로컬 검증 중 발견한 것**: 계정 그룹핑은 부서 단위라, 같은 부서 아래 여러 담당자(FollowUp)가 있으면 "가장 앞선 단계"가 그룹 전체의 단계로 채택되고 가격도 그 대표 레코드 기준으로 계산됨(`_pipeline_account_followup`가 `pricing_schedules`/`pricing_histories`는 그룹 전체에서 병합하지만, 단계별 근거 종류는 여전히 구분됨 — 견적 단계는 견적류 증거만, 납품 증거는 안 봄). 처음 만든 테스트 시나리오가 두 계정을 우연히 같은 부서에 넣어 이 병합 때문에 진짜 매출이 있는 계정까지 같이 숨겨지는 것처럼 보였는데, 부서를 분리하고 납품을 정식 경로(History 생성)로 발생시키자 정확히 의도대로 동작함을 확인 — 버그 아니라 테스트 설계 실수였음.

**2) 매출 드릴다운 — 추가로 발견한 문제**: 대시보드의 "당해년도 전체 매출"/"현재 분기 매출" 카드는 지금 `data.links.schedules`(그냥 `/schedules/`, 필터 없음)로 연결돼 있어 클릭해도 그 숫자의 근거를 볼 수 없었음. 게다가 `dashboard_summary_api`의 매출 계산 자체가 `schedule__status__in=['scheduled','completed']`로 **예정된 납품까지 매출에 포함**하고 있었음 — "진짜 매출"이라 부르기엔 부정확. 사용자에게 확인 후(완료만 = 진짜 매출, 추천안 채택) 상단 숫자 자체도 함께 고침.

- `reporting/views.py`의 `dashboard_summary_api`: `schedule__status__in=['scheduled','completed']` → `schedule__status='completed'`로 좁힘(연·분기·월 매출 전부).
- 신규 `reporting/api/revenue_detail.py` + URL `api/revenue-detail/?period=year|quarter` — `dashboard_summary_api`와 **완전히 같은 기간 경계·완료 기준**으로 계산해서 드릴다운 합계가 상단 숫자와 항상 일치하게 함. 완료 납품(DeliveryItem) + 취소 안 된 선결제(Prepayment)를 날짜순으로 나열, 각 항목 원본(`/schedules/{id}/`, `/prepayments/{id}/`)으로 링크.
- 신규 프론트 페이지 `frontend/src/pages/revenueDetail/RevenueDetailPage.tsx`(탭 2개: 당해년도/현재 분기) + `frontend/src/api/revenueDetail.ts`. 나비 항목은 아님(대시보드 카드 클릭으로만 진입) — `CrmShell.tsx`/`App.tsx`에 `MainView`·`routeShellMeta`·라우팅만 추가하고 `fallbackNavItems`엔 안 넣음. 대시보드의 두 매출 카드 `href`를 `/revenue/?period=year`/`/revenue/?period=quarter`로 변경.
- `sales_project/urls.py` catch-all 정규식에 `revenue` 추가.

**후속 추가 (같은 날)**: 사용자가 "당해년도 전체매출 분기매출 이번달매출 클릭시 해당 매출건만 소팅한 화면으로 넘어가야 합니다"라고 재요청 — 대시보드에 있는 매출 카드가 사실 3개(당해년도/분기/**이번 달**)인데 처음 구현에서 "이번 달 매출" 카드는 빠뜨리고 `data.links.schedules`(필터 없는 일정 목록)로 그대로 뒀었음. `_period_bounds`에 `period='month'` 분기 추가, `RevenueDetailPage`에 세 번째 탭("이번 달") 추가, 대시보드 "이번 달 매출" 카드 href를 `/revenue/?period=month`로 변경. 신규 테스트로 이번 달 드릴다운 합계가 `dashboard_summary_api`의 `monthlyRevenue`와 일치하는 것까지 확인(연/분기와 같은 패턴).

**Deploy**: Done. Commit `fea027a` on `origin/main`. Railway `web` deploy `506cae97-e8f3-4c9b-8233-68ad5f453112` SUCCESS, `sales-note-frontend` deploy `9932fb9a-a365-4ef9-b7a7-4daca1820844` SUCCESS. 전체 백엔드 회귀 497개 — 4건은 기존 무관 결함(전과 동일)으로 회귀 없음. `post_deploy_smoke.py` → **ok (29/29 PASS)**.

**배포했는데도 실제로는 안 고쳐졌던 근본 원인**: 사용자가 "여전히 카드 클릭하면 그냥 일정목록만 뜸"이라고 재지적. `frontend/src/main.tsx`가 경로가 `/dashboard/`로 시작하면 `App.tsx`가 아니라 **완전히 별개인 `DashboardApp.tsx`**를 마운트한다는 걸 놓쳤음 — 매출 카드 3개가 그 파일에 통째로 다시 정의돼 있었고, 지금까지의 세 커밋 전부 `App.tsx` 쪽만 고치고 있었어서 실제 대시보드(사용자가 보는 화면)에는 반영이 안 됐던 것. `DashboardApp.tsx`의 동일한 세 카드 href도 `/revenue/?period=...`로 맞춰 고침. 이번엔 로컬에서 `/dashboard/`가 실제로 `DashboardApp`을 마운트하는 것까지 확인하고, 카드를 직접 클릭해서 `/revenue/`로 정상 이동하는 것을 종단간으로 검증(이전 라운드들은 이 별도 컴포넌트의 존재를 몰라서 검증 대상 자체가 틀렸었음).

**Deploy 2**: Done. Commit `ffb74af`. Railway `web` deploy `3a5180f3-73de-4a97-b0a6-1db19819555b` SUCCESS, `sales-note-frontend` deploy `f4bcadc3-e2ea-4e87-bf4a-a82ced6b46d9` SUCCESS(프론트만 변경했지만 `web` 서비스 이미지에도 프론트 빌드가 포함돼 같이 재빌드됨). `post_deploy_smoke.py` → **ok (29/29 PASS)**.

**검증**: `py_compile` / `manage.py check` / `makemigrations --check --dry-run`("No changes detected", 스키마 변경 없음) / `tsc --noEmit` + `npm run build` 통과. 신규 테스트: `RevenueDetailApiTests` 4개(로그인 필요, 완료만 포함·예정 제외, 선결제 포함·취소 제외, **드릴다운 합계가 `dashboard_summary_api`와 정확히 일치**) + `PipelineYearResetTests`에 카드 숨김 테스트 2개(근거 없는 진행단계 숨김, 잠재는 예외) 추가 — 전부 통과. 로컬 Django+Vite로 실제 시나리오 재현: 예정 납품만 있는 계정과 완료 납품이 섞인 계정을 만들어 파이프라인 보드·매출 드릴다운·대시보드 API 세 곳의 숫자가 서로 일치하는 것까지 확인(더미 데이터는 검증 후 삭제).

**DB change required**: No.

**Deploy**: Done. Commit `dd15049` on `origin/main`. Railway `web` deploy `61a3776b-4aac-4054-a694-faa4be74b31d` SUCCESS, `sales-note-frontend` deploy `fbefd095-2316-494d-b176-2c45c05e0bc7` SUCCESS. 전체 백엔드 회귀 496개 — 4건은 기존 무관 결함(전과 동일)으로 회귀 없음. `post_deploy_smoke.py` → **ok (29/29 PASS)**, 신규 `/revenue/` 라우트 200 + `/reporting/api/revenue-detail/` 401 login_required(프론트/백엔드 양쪽) 포함.

---

## 2026-07-31 파이프라인 "올해것만" — 연간 자동 리셋

**Background**: 위 수주 합계 수정 직후 사용자가 "파이프라인에서는 올해것만 보여야함 매번 년도 바뀌면 초기화 되어야함"이라고 요청. 단계와 금액 중 뭐가 리셋되는지 물었더니 **"단계와 금액 모두 매년 1월 1일 잠재로 리셋"**으로 확답.

**인프라 제약 발견**: 이 배포 환경에는 Celery beat/worker가 별도 서비스로 떠 있지 않음(Railway 서비스 목록에 `web`/`sales-note-frontend`/`salesnote-mcp` 3개뿐, `REDIS_URL`도 `web` 서비스 환경변수에 없음) — `sales_project/celery.py`에 스케줄이 코드로는 있지만 실제로 실행되는 프로세스가 없어 스케줄 작업에 기댈 수 없음. 대신 **지연 평가(lazy) 방식**을 택함: 파이프라인을 읽거나 쓰는 모든 경로 맨 앞에서 "올해 리셋 기록이 있는가"를 확인하고, 없으면 그 자리에서 수행.

**변경**:
- 신규 모델 `PipelineYearResetLog`(연도당 1행, `year`에 unique 제약 — 동시 요청이 몰려도 DB 유니크 제약이 자연스러운 락 역할을 해 한 번만 실행됨).
- `reporting/funnel_views.py`의 `_ensure_pipeline_year_reset(today=None)` — 올해 로그가 없으면 `FollowUp.pipeline_stage`가 `'potential'`이 아닌 전부를 `'potential'`로, `pipeline_manually_set`도 `False`로 되돌림. 호출 지점 4곳: `pipeline_followups_queryset()`(모든 읽기 — 파이프라인 보드/커맨드센터 API/파이프라인 시트 공유), `_sync_schedule_pipeline()`(일정 기반 쓰기, `views.py`), `advance_pipeline_stage_on_delivery` 시그널(납품 히스토리 기반 쓰기, `signals.py`), `funnel_pipeline_move`/`funnel_pipeline_sync`(수동 이동/동기화 버튼).
- **금액도 올해 것만**: `pipeline_followups_queryset()`의 가격 계산용 프리페치(`pricing_schedules_qs`/`pricing_histories_qs`/`all_quotes`)에 올해 연도 필터 추가. 단계는 리셋되지만 프리페치가 연도로 안 걸러지면, 리셋 후 다시 '수주'가 된 카드가 재작년 납품 금액까지 같이 끌고 올 수 있어서 필요했음. 견적 단계의 "최근 견적 라운드만 보여준다"(`_latest_dated_entries`, 여러 번 견적 보낸 것 중 최신 라운드 총액)는 의도된 동작이라 건드리지 않음 — 이건 "최근 1건만 세는 버그"였던 납품 매출 합산과는 다른 개념.
- **마이그레이션 시점 함정 발견 및 수정**: 처음엔 `0123` 마이그레이션에 스키마 생성만 넣었는데, 그러면 배포 즉시(연중 아무 때나) "올해 리셋 기록이 없다"고 판단해 방금 막 백필한 수주 68개를 포함한 전체 파이프라인을 그 자리에서 다 지워버리는 사고가 날 뻔했음 — 마이그레이션 실행 시점의 실제 연도로 `PipelineYearResetLog` 1행을 미리 심는 `RunPython`을 추가해, "올해는 이미 진행 중이니 리셋 대상 아님, 다음 리셋은 내년 1월 1일에 자연스럽게"로 고침.

**Scope**: `reporting/models.py`(`PipelineYearResetLog`), `reporting/migrations/0123_pipeline_year_reset_log.py`(신규, 스키마+시드), `reporting/funnel_views.py`(`_ensure_pipeline_year_reset`, 가격 쿼리 연도 필터, 호출 지점 2곳), `reporting/views.py`(`_sync_schedule_pipeline` 호출 지점), `reporting/signals.py`(`advance_pipeline_stage_on_delivery` 호출 지점).

**검증**: `py_compile` / `manage.py check` / `makemigrations --check --dry-run`("No changes detected") / 로컬에 `0123` 적용 후 시드 행 확인. 신규 `PipelineYearResetTests` 6개(리셋이 비잠재 전부 되돌림, 같은 해 재호출은 멱등, 해가 바뀌면 다시 실행, API 호출만으로 자동 트리거, 작년 납품 금액 제외, 작년 견적 금액 제외) 통과. 전체 백엔드 회귀 490개 — 기존 무관 결함 4건 외 회귀 없음(중간에 특정 조합 실행에서 1회 재현 안 되는 산발적 실패를 봤으나, 동일 커맨드 재실행과 전체 스위트 재실행 모두 깨끗하게 통과해 테스트 환경(Windows SQLite 공유캐시 in-memory) 쪽 일시적 현상으로 판단, 로직 자체는 전용 유닛 테스트로 확정적으로 검증됨).

**DB change required**: Yes — 신규 테이블(`PipelineYearResetLog`) + 배포 시점 연도 시드 1행. 다음 배포 시 `migrate`가 자동 적용.

**Deploy**: Done. Commit `8dcc44b` on `origin/main`. Railway `web` deploy `93845cf9-a91b-46de-b0b3-4642eff64eca` SUCCESS(배포 로그에 `Applying reporting.0123_pipeline_year_reset_log... OK` 확인), `sales-note-frontend` deploy `094e5c30-b6b4-49fb-ba94-1545011d79ca` SUCCESS. 전체 백엔드 회귀 490개 — 4건은 이번 변경 전부터 있던 기존 결함(전과 동일)으로 회귀 없음. `post_deploy_smoke.py` → **ok (27/27 PASS)**. **가장 중요한 확인**: 배포 후 프로덕션 Postgres를 읽기 전용으로 직접 조회해 `PipelineYearResetLog(year=2026, affected_count=0)` 시드 확인(리셋 안 일어남) + `pipeline_stage` 분포가 배포 직전과 완전히 동일(수주 68, 잠재 346, 견적 5, 협상 1, 실주 5)함을 확인 — 배포 즉시 전체 파이프라인이 지워지는 사고 없이 안전하게 반영됨.

---

## 2026-07-31 파이프라인 '수주' 합계가 실제 매출보다 훨씬 낮은 문제

**Background**: 사용자가 "올해 전체매출이 2500만원 정도인데 파이프라인에서 보면 수주가 1400만원정도밖에 안되네 이거 해결해야함"이라고 지적.

**조사(프로덕션 읽기 전용 직접 조회로 검증)**: 원인이 구조적으로 두 가지 겹쳐 있었음.
1. **최근 납품 1건만 집계하는 버그**: `funnel_views._actual_delivery_revenue()`가 계정의 납품 이력 중 `_latest_dated_entries()`로 **가장 최근 날짜 1건만** 골라 합산했음 — 같은 계정이 연중 여러 번 납품했으면 최신 건 외에는 조용히 버려짐. 함수 이름·라벨("실제 납품 매출")과 실제 동작이 어긋나는 명백한 버그. 프로덕션 확인 결과 올해 기준으로만 약 445만원이 이렇게 누락되고 있었음.
2. **'수주' 단계로 아예 안 옮겨진 계정**: 카드가 '수주'로 바뀌는 유일한 경로가 (a) 파이프라인 "동기화" 버튼 또는 (b) `views.py`의 `_sync_schedule_pipeline()`(Schedule 생성/수정 시 `activity_type='delivery'`면 자동 이동)뿐이었음. **Schedule 없이 History만으로 기록된 납품**(standalone `action_type='delivery_schedule'`)이나 **개별 담당자 없이 부서에만 연결된 납품**은 이 경로를 타지 않아 계속 다른 단계에 머물렀음. 프로덕션 확인 결과 올해 실제 납품 매출이 있는데 '수주'가 아닌 계정이 23개(약 2,175만원)였음.

**사용자 확인**: 앞으로 납품이 완료되면 접촉/미팅과 달리 **자동으로 '수주'로 이동**시킬지 물었고, "납품은 추측이 아니라 사실"이라는 이유로 자동화 유지를 확답받음(접촉/미팅 자동화 제거와 상반된 결정이지만 신호의 확실성이 다름).

**변경**:
- `reporting/funnel_views.py`의 `_actual_delivery_revenue()`: `_latest_dated_entries()`로 잘라내지 않고 **해당 계정의 납품 항목 전부를 합산**하도록 수정(대표 표시용 날짜/객체는 계속 최신 것 사용, 금액만 전체 합).
- 신규 `reporting/signals.py`의 `advance_pipeline_stage_on_delivery` — `History` 모델의 `post_save` 시그널로 등록(기존 `update_opportunity_on_delivery`와 같은 파일·같은 패턴, 다만 저 시그널은 이제 안 쓰는 `OpportunityTracking`을 갱신하고 이건 실제로 쓰는 `FollowUp.pipeline_stage`를 갱신함). `action_type == 'delivery_schedule'`인 History가 저장될 때마다(영업노트 API, 레거시 폼, 일정→히스토리 전환, write-proxy, 관리자 화면 등 **어디서 만들어졌든 전부**) 그 계정을(담당자 없이 부서만 연결됐으면 그 부서의 계정 전체를) '수주'로 옮김 — 기존 단계·수동 설정 여부와 무관하게 덮어씀. 뷰마다 개별 호출을 심는 대신 시그널 하나로 처리해 앞으로 새 코드 경로가 생겨도 놓치지 않음. `views.py`에 처음 뷰별로 4곳 심었다가, `History`에 이미 이런 목적의 시그널(`OpportunityTracking`용)이 있는 걸 발견하고 그 패턴을 따라 시그널로 옮기며 뷰별 호출은 제거.
- 기존 `_sync_schedule_pipeline()`(Schedule 기반, `activity_type='delivery'`)은 그대로 유지 — 서로 겹쳐도(둘 다 그냥 '수주'로 세팅) 해가 없고, 이번에 추가한 시그널이 놓치는 경로(스탠드얼론 History, 부서 전용)를 보완하는 관계.
- 신규 데이터 마이그레이션 `0122_backfill_won_stage_for_delivered_accounts.py`: 완료된 납품 Schedule 또는 `delivery_schedule` History 증거가 있는데 현재 `pipeline_stage != 'won'`인 계정을 일괄 '수주'로 되돌림(전체 기간 기준, 연도 제한 없음 — 파이프라인 단계 자체가 원래 연도 구분이 없는 개념이라 다른 단계 로직과 일관되게 맞춤). 프로덕션 드라이런 확인: 대상 65개 중 52개가 실제로 바뀜(잠재 47, 견적 3, 협상 1, **실주 1** — 실주로 표시돼 있었지만 실제 납품 증거가 있어 '수주'로 정정됨).

**검증**: `py_compile` 전체 / `manage.py check` / `makemigrations --check --dry-run`("No changes detected") / 로컬에 `0122` 적용 확인 / 신규 `DeliveryPipelineSyncTests` 4개(standalone 히스토리 자동 이동, 부서 전체 이동, 기존 납품 히스토리 수정 시 재반영, 복수 납품 합산) 전부 통과 / 이번 변경으로 깨진 기존 테스트 1개 발견·수정 — `test_pipeline_api_uses_latest_delivery_date_amount_for_won`이 **버그였던 "최근 1건만" 동작을 정상으로 간주해 검증**하고 있었음. `test_pipeline_api_sums_all_delivery_dates_amount_for_won`으로 이름과 기대값을 고쳐서 새 동작(합산)을 검증하도록 수정. `PipelineApiTests`/`SchedulesSummaryApiTests`/`PipelineSheetApiTests` 등 파이프라인 관련 스위트 158개 통과, 전체 백엔드 회귀로 최종 확인 예정.

**DB change required**: Yes — 데이터 전용 마이그레이션(스키마 변경 없음, 0121과 같은 패턴). 다음 배포 시 `migrate`가 자동 적용.

**Deploy**: Done. Commit `1a069a0` on `origin/main`. Railway `web` deploy `a9d56b55-a395-454f-81a4-2e90077a0a20` SUCCESS(배포 로그에 `Applying reporting.0122_backfill_won_stage_for_delivered_accounts... OK` 확인), `sales-note-frontend` deploy `d167d7e0-91b0-495a-bf6b-950bbb51977b` SUCCESS. 전체 백엔드 회귀 484개 — 4건은 이번 변경 전부터 있던 기존 결함(전과 동일)으로 회귀 없음. `post_deploy_smoke.py` → **ok (27/27 PASS)**. 배포 후 프로덕션 Postgres에 읽기 전용으로 직접 조회해 `pipeline_stage` 분포 확인: `won` 16→68(드라이런 예측대로 52건 백필), `lost` 6→5(오분류 1건 정정).

---

## 2026-07-27 Phase 6: 주간보고(WeeklyReports) 완전 제거 — 신규 "파이프라인 시트" 준비

**Background**: 사용자가 새 메뉴 "파이프라인 시트"를 만들기로 확정. 그 시트의 탭1(주간 활동)이 기존 주간보고를 그대로 대체하므로, 죽은 코드 옆에서 유사한 새 코드를 짜는 혼선을 피하려고 **먼저 주간보고를 완전 제거**하고 시작. 원래 7개 가지치기 목록에는 없던 8번째 제거.

**신규 메뉴 설계 (사용자와 아이디어 회의로 확정, 아직 미구현)**:
- 메뉴 1개 `/pipeline-sheet/` + 탭 2개, 엑셀은 워크북 1개에 시트 2장
- **탭1 주간 활동(보고용)**: 행=계정, 펼치면 그 주 활동. 기본 기간=저번 주. 컬럼 `날짜|유형|내용|[장애물]|다음액션|예정일`. 맨 위에 파이프라인 잔량 + **⚠이번 주 활동 없는 주요 계정**(다음 주 계획이 여기서 나옴)
- **탭2 견적 전환(전략용, 누적)**: 행=계정, 펼치면 견적 1건씩. `견적건수|견적금액|전환건수|전환금액|전환율|미결|최근견적|경과일`. 정렬/필터 자유(전환율 0%, 미결 있음, 만료·거절 있음)
- 사용자의 보고 방식이 "이번주 얼마·몇건" 집계 발표가 아니라 **"저번주에 누구를 방문해서 이러이러했습니다"** 서술이라, 집계 요약 블록은 설계에서 제외하고 활동 서술 중심으로 잡음
- `meeting_researcher_quote`/`meeting_confirmed_facts` 2개 필드는 팀이 **미사용** 확인 → 펼침 2단계 없애고, 내용 열은 `meeting_situation` 있으면 그것, 없으면 `content`로 자동 적응. 장애물 열은 값이 하나도 없으면 열 자체를 숨김

**SALVAGE (제거 전에 반드시 보존)** — 새 시트가 똑같이 필요한 로직을 스크래치패드로 먼저 추출:
- `_weekly_report_default_dates` — **주 경계가 월~금(5영업일)**, 월~일 아님. 주 식별자는 오직 `week_start`(월요일 날짜), ISO 주차 개념 없음
- 기간 스코프 활동 쿼리 — Schedule + linked histories/quotes/delivery_items 프리페치 (`visit_date` 범위)
- **금액 해석 우선순위 체인**: 납품품목 합계 → `History.delivery_amount` → `Schedule.expected_revenue` (실제 업무 로직)
- `_schedule_target_labels` — followup→schedule 폴백으로 고객/업체/부서 해석
- 요일 라벨 배열, 기간 라벨 포맷
- 주의: History는 `created_at__date`, Schedule은 `visit_date`로 필터 (의도된 비대칭)

**Scope**: `views.py` 꼬리 블록(32297~EOF, 뷰 8개+헬퍼 15개), `urls.py` URL 13개+헬퍼, `readonly_api.py` allowlist 2개, `ai_chat/services.py`의 주간보고 AI 초안 생성(230줄), 프론트 페이지 컴포넌트 5개(~500줄)+state 8개+effect 3개+렌더 분기 4개, `legacy.ts` 타입 10개+함수 7개+empty 상수 6개, CSS 50개 규칙.

**AI 워크스페이스 결합 제거 (Phase 4와 동일 판단)**: AI 액션큐가 `weekly_report_ai_draft`를 **요청 시점에 `reverse()`** 하는 곳이 2군데 있어 그냥 지우면 500. Phase 4의 "해당 카드 생성 중단" 선례를 따라 `weekly_report` 액션 종류 자체를 제거(생성 루프·by-id 조회 분기·draft 타입·라벨·카운트 전부).

**DB change required**: No (`WeeklyReport` 모델 클래스 보존, 과거 주간보고 데이터는 DB에 남되 조회 화면은 없어짐 — 사용자에게 사전 고지함).

---

## 2026-07-27 Phase 5: 메일(Mail)/명함(BusinessCards) 완전 제거 (7단계 중 마지막)

**Scope**: 독립 메뉴 2개(메일함 `/mailbox/`, 명함 `/mailbox/business-cards/`) + 사용자 확인된 결합 기능 2개(일정상세 "메일 발송" 버튼, 프로필 Gmail/IMAP 연동 설정 패널) 완전 제거. Gmail OAuth, IMAP/SMTP 연동, 메일함 CRUD, 명함 CRUD, 예약 발송 큐까지 메일 엔진 전체를 삭제.

**메일 엔진 삭제 범위**: `reporting/gmail_views.py`(3566줄)/`imap_views.py`(350줄)/`imap_utils.py`(710줄)/`gmail_utils.py`(621줄) 전체 삭제, `reporting/scheduled_email_worker.py`(인라인 예약메일 워커) + `reporting/management/commands/process_scheduled_emails.py` 전체 삭제, `reporting/tasks.py`의 Celery 태스크 3개(`refresh_gmail_tokens`/`auto_sync_gmail`/`send_due_scheduled_emails`) 제거(`cleanup_old_files_task`는 무관, 보존), `sales_project/celery.py`의 beat 스케줄 2개 제거, `reporting/apps.py`의 인라인 워커 기동 코드 제거. 도근이용 스크립트 7개(check_email_95.py 등, 사용자 확인 후 함께 삭제).

**핵심 발견 (조사 에이전트)**: `EmailLog` 모델은 메일 엔진과 무관하게 AI 워크스페이스 액션큐(이메일 회신대기 카드)·일정 상세 뷰(이메일 스레드 컨텍스트, 읽기전용)·`ai_chat` 앱에서 여전히 직접 조회됨 — 모델과 그 읽기 경로는 보존, 오직 **쓰기(gmail_views/imap_views가 EmailLog를 생성하는 경로)**만 제거. AI 액션큐의 이메일 회신대기 카드 생성 로직(`_ai_workspace_email_waiting_action_payload`)이 삭제될 `mailbox_thread` URL을 요청 시점에 `reverse()`하고 있어 정상적인 사용 패턴(발송 2일 지난 미회신 메일)에서 500 에러가 날 상황이었음 — 배포 전 발견, 링크만 제거(카드 자체는 계속 생성).

**사용자 확인 필요했던 2가지**:
1. `_ai_workspace_email_context_payload`가 gmail_views.py의 순수 포맷팅 헬퍼 3개(`_email_body_text`/`_email_text_preview`/`_email_thread_identifier`, 그리고 그 의존성 `_strip_html_style_blocks`/`_strip_css_text_artifacts`/`_looks_like_email_html`/`_email_html_to_display_text`/`_strip_quoted_html_for_display`/`_strip_quoted_text_for_display`, 총 9개)를 try/except로 거안해 씀 — gmail_views.py 삭제 시 자동으로 더 허접한 fallback으로 대치되는데, **"헬퍼 이전 후 삭제" 선택** → 9개 헬퍼를 `views.py`로 이관하고 try/except 제거(항상 성공하므로).
2. 루트 도근이용 스크립트 7개 — **"같이 삭제" 선택**.

**실행 중 발견/수정한 자체 버그 3건**: (1) App.tsx의 공유 폼 헬퍼 삭제 범위가 무관한 데모 폼 헬퍼 2개(`makeDemoRecordForm`/`demoRecordFormToPayload`)까지 삼킴 — tsc가 즉시 검출, git diff로 원본 복원. (2) 같은 방식으로 프로필 기본정보/비밀번호 핸들러 4개(`handleProfileFormChange`/`handleProfilePasswordFormChange`/`handleProfileSubmit`/`handleProfilePasswordSubmit`)까지 큰 메일함 핸들러 블록 삭제에 같이 딸려나감 — tsc가 "Cannot find name"으로 검출, git diff로 원본 위치 확인 후 복원. (3) 없음(CSS는 이번엔 className 그렙 크로스체크를 먼저 하고 나서 삭제해 사고 없이 진행 — Phase 4의 교훈 적용).

**DB change required**: No (`EmailLog`/`BusinessCard`/`ScheduledEmail`/`ScheduledEmailAttachment`, `UserProfile`의 gmail_*/imap_*/smtp_* 필드 전부 `models.py`에 보존).

---

## 2026-07-27 Phase 4: 장비(Assets)/서비스(Services) 완전 제거

**Scope**: 독립 메뉴 2개(장비 `/assets/`, 서비스 `/services/`)와 고객상세 페이지에 임베디드된 장비/서비스/교정 CRUD 패널까지 전부 제거. `reporting/api/assets.py` 삭제, `views.py`의 관련 뷰 17개 + 전용 헬퍼 30여개 삭제, `navigation_api`의 'assets'/'services' 항목 제거, `_download_registry`의 assets.serviceReport/calibrationCertificate 항목 제거, `admin.py`의 3개 모델 admin 등록 제거(모델 클래스는 보존), `readonly_api.py` allowlist 2개 제거. `urls.py` 17개 URL 패턴 + `sales_project/urls.py` catch-all에서 assets/services 토큰 제거하고 `removed_react_route`로 이동(단, `/assets/<file>.<ext>` 형태의 Vite 정적파일 서빙 패턴(`react_asset`, line 52)은 손대지 않음 — 순서상 먼저 매칭되어 안전).

**"서비스 기록" 분리**: `_customer_operational_records_payload`가 ServiceCase 기반 절반과 Schedule(`activity_type='service'`) 기반 절반을 합쳐서 반환하던 것을 ServiceCase 절반만 제거(`_customer_service_case_record_payload` 헬퍼 통삭제), Schedule 절반(`_customer_service_schedule_record_payload`)은 그대로 보존.

**사용자 확인 필요했던 2가지 결정**:
1. 업체/부서 삭제 차단 로직 중 "장비" 체크(`_company_delete_blockers`/`_department_delete_blockers`의 CustomerAsset count) — 장비 화면이 없어지면 정리할 UI가 사라져 영구 삭제불가 상태가 될 위험이 있어 확인 요청 → **"차단 제거" 선택**. 장비/서비스/교정 기록이 있는 업체·부서도 이제 삭제 가능해지며, 연결된 CustomerAsset/ServiceCase/CalibrationRecord는 FK CASCADE로 조용히 함께 삭제됨(복구 불가) — 사용자가 이 트레이드오프를 인지하고 선택.
2. AI 추천 큐(`_ai_workspace_build_action_queue`)가 미해결 ServiceCase/기한도래 CalibrationRecord 기반 카드를 계속 생성하는데 그 링크가 `/assets/...`로 가서 404가 될 상황 → **"해당 카드 생성 중단" 선택**. 생성 루프 + by-id 조회 분기 + 전용 헬퍼(`_ai_workspace_service_case_action_payload`/`_ai_workspace_calibration_due_action_payload`/`_ai_workspace_latest_calibration_record`/`_ai_workspace_asset_search_href`) 전부 제거. 이 제거로 `_service_case_open_q`/`_SERVICE_CASE_OPEN_STATUSES` 등 서비스케이스 상태 헬퍼 전체가 외부 호출자를 잃어 같이 삭제 가능해짐(연쇄 정리).

**프론트**: `App.tsx`에서 독립 페이지 컴포넌트 블록(`CustomerAssetWorkQueue`~`ServicesPage`, ~1245줄), 임베디드 패널 state/refs/handler/JSX, 공유 폼 헬퍼(`makeCustomerAssetForm` 등) 전부 제거. `CrmShell.tsx`의 MainView/nav/route 정리, `api/assets.ts` 전체 삭제, `api/legacy.ts`의 관련 타입 15개+함수 7개+empty-data 상수 2개 제거(`CustomerDetailData.assetSummary` 필드까지 백엔드와 함께 정리). `server.mjs`의 `isRemovedFrontendRoute`에 `/services/`와 `/assets/`(단, Vite 빌드 결과물 해시 파일 경로는 확장자 유무로 구분해 절대 막지 않도록 부정 전방탐색 방식으로) 추가.

**실행 중 발견한 버그 2건 (자체 발견 및 수정)**:
- `_company_management_department_payload`/`_company_management_company_payload`가 `blockers` 튜플 리스트를 위치 인덱스로 읽고 있었는데, '장비' 항목을 배열 중간에서 제거하면서 이후 인덱스(`assetCount`/`prepaymentCount`/`memoCount`/`funnelTargetCount`)가 전부 한 칸씩 밀려 잘못된 값을 반환하게 됨 — 해당 딕셔너리 리터럴을 새 인덱스에 맞게 재작성하고 `assetCount` 필드 자체를 제거.
- `App.tsx`에서 공유 폼 헬퍼를 삭제하는 큰 블록 삭제 시 경계를 잘못 잡아 무관한 데모(Demo) 폼 헬퍼 2개(`makeDemoRecordForm`/`demoRecordFormToPayload`)까지 같이 지워짐 — `tsc --noEmit`이 "Cannot find name"으로 즉시 검출, git diff로 원본 복원.
- CSS 정리 중 `.customer-asset-editor-heading`을 장비 전용으로 오판해 삭제했으나 실제로는 고객상세의 담당자(계정 연락처) 수정 폼이 재사용 중이었음(className 조합 `dashboard-panel-heading customer-asset-editor-heading`) — 전체 프론트 소스에 className 문자열 grep 크로스체크로 발견, 규칙 복원.

**DB change required**: No (`CustomerAsset`/`ServiceCase`/`CalibrationRecord` 모델 클래스는 `models.py`에 보존).

---

## 2026-07-27 Phase 3: 현황(Reports/Analytics) 완전 제거

**Scope**: `reporting/api/reports.py`(2048줄, 전체 삭제) — `reports_summary_api`, `reports_customer_operations_xlsx_export_api`, `account_cleanup_decision_api`, `data_quality_contact_assign_account_api`. `reporting/views.py`의 "Phase 6: 분석 보고서" 블록(파일 끝까지 이어져 있어 한 번의 `sed` 삭제로 `analytics_dashboard_view`/`analytics_activity_csv_export`/`analytics_pipeline_csv_export`/`analytics_activity_xlsx_export`/`analytics_pipeline_xlsx_export` 등 11개 함수 동시 제거) + 별도 위치의 `account_cleanup_account_search_api` + `navigation_api`의 'analytics' 항목 + `_download_registry`의 reports.* 항목 5개(활동/파이프라인 CSV·XLSX, 계정별 운영현황 XLSX — `reverse()`가 즉시 호출되는 구조라 URL 삭제 후 그대로 두면 import 시점에 크래시했을 것, 발견 후 같이 제거). `reporting/urls.py`에서 관련 URL 패턴 전부, `readonly_api.py`/`write_api.py`의 allowlist 항목, `admin.py`의 `AccountCleanupAuditLogAdmin`/`AccountCleanupDecisionAdmin` 등록(모델 클래스는 보존), `templates/reporting/analytics_dashboard.html` 삭제, `templates/reporting/base.html`의 레거시 `{% url 'reporting:analytics_dashboard' %}` nav 링크(NoReverseMatch 위험, 테스트로 실제 발견) 제거.

프론트: `pages/reports/ReportsPage.tsx`, `api/reports.ts`, `api/accountCleanup.ts` 전체 삭제. `CrmShell.tsx`에서 'analytics' MainView/route prefix/fallback nav/icon/routeShellMeta 제거(미사용된 `Activity` 아이콘 import도 정리). `App.tsx`에서 ReportsData 타입, loadReportsData, ReportsPage lazy import, routeMeta.analytics, quick-action의 `/reports/` 링크 2곳, getCurrentView 분기, legacyFallbackViews, reports* useState 10개, 로딩 useEffect, refreshReportsData, 렌더 분기 전부 제거. `lazyPages.ts`/`api.ts`/`api/legacy.ts`의 export 배럴 정리. `server.mjs`의 `/reporting/analytics/` 레거시 리다이렉트 제거(`.reports-actions` CSS는 명함 화면과 공유라 보존). `sales_project/urls.py` catch-all regex에서 `reports`/`analytics` 토큰 제거.

**테스트**: `ReactReportsProfileBusinessCardApiTests`에서 reports/account-cleanup 관련 메서드만 제거(Profile/BusinessCard 메서드는 보존), `test_common_account_ledger_feeds_reports_customer_detail_and_ai`는 reports API 호출 부분만 잘라내고 account_detail/AI ledger 검증은 유지, `CoreCrmLegacyRedirectTests`/`AnonymousAccessTests`의 `analytics_dashboard` reverse 참조 제거, `ExportPermissionTests`의 analytics export 권한 테스트 4개 + 이제 미사용인 `_check_export` 헬퍼 제거, `ReactNavigationApiTests`의 'analytics' 단언을 `assertNotIn`으로 교체.

**DB change required**: No (AccountCleanupAuditLog/AccountCleanupDecision 모델 클래스는 `models.py`에 보존).

---

## 2026-07-27 Phase 2: AI(ai-workspace) 완전 제거

**Scope**: `ai_workspace_*` 뷰 11개(views.py) + private 헬퍼 다수, URL 12개, readonly allowlist 3개, navigation_api의 'ai' 항목, 프론트 `pages/ai/AIWorkspacePage.tsx`(전체 삭제) + `api/aiWorkspace.ts`(전체 삭제) + App.tsx 내 죽은 AI워크스페이스 중복 구현(~4000줄, 구조적으로 도달 불가능했던 레거시 코드) + `CustomerAiResultPanel`(죽은 코드) + 파이프라인 `aiDepartment` 필드(프론트 어디서도 렌더 안 됨, 백엔드 `_pipeline_ai_department_payload` 제거).

**절대 건드리지 않은 것**: `ai_chat` Django 앱(별개 레거시 기능, 파이프라인·스케줄AI코치가 공유 라이브러리로 계속 사용), `schedule_ai_coach_api`+헬퍼(`_schedule_ai_coach_context`/`_generate_schedule_ai_coach`/`_ai_workspace_json_from_text`/`_ai_workspace_question_model_label`/`AI_WORKSPACE_DEFAULT_QUESTION_MODEL`), `weekly_report_ai_draft`(이미 스텁), 프론트 `ScheduleAICoachPanel`/`AIEvidenceList`(스케줄상세에서 계속 사용) 및 그 타입 의존성(`AIWorkspaceActionEvidence`/`ScheduleAICoach`/`ScheduleAICoachResponse`/`generateScheduleAICoach` — `api/ai.ts`/`api/legacy.ts`에 최소 보존).

**테스트 구조 변경**: `AIWorkspaceSummaryApiTests`(4648줄) 전체 삭제 전, 그 안에 섞여 있던 스케줄AI코치 테스트 3개를 새 `ScheduleAiCoachApiTests` 클래스로 추출 이관.

**DB change required**: No. `AIWorkspaceActionFeedback`/`AIWorkspaceQuestionFeedback`/`AIWorkspaceQuestionLog`/`AIWorkspaceMemory`/`AIWorkspaceAnswerDirection` 모델 클래스는 `models.py`에 그대로 정의 유지(고아 상태, 테이블 보존) — admin.py 등록만 제거.

**Validation**: py_compile/check/makemigrations --dry-run 전부 OK. `npm run build` 통과, App 번들 543.28kB → 513.59kB. 백엔드 타깃 테스트(ScheduleAiCoachApiTests/PipelineApiTests/ReactNavigationApiTests/SalesNoteReadonlyBearerApiTests) 25개 OK. 확장 회귀 스윕 진행 중.

**Deploy**: Done. Commit `bb334de` on `origin/main`. Railway `web` deploy `0aaeabef-22da-40ca-bcf8-41d20d5cd5c6` SUCCESS, `sales-note-frontend` deploy `1532ce72-69da-41b5-9d13-a93a43f020ca` SUCCESS. `post_deploy_smoke.py` updated (removed defunct `/ai-workspace/` checks) → ok. Prod-verified: backend `/reporting/api/ai-workspace/` 404, frontend SPA falls back to pipeline view.


## 2026-07-13 Frontend PWA (설치형 앱 셸) plan

**Background**:

- 사용자가 React 프론트를 PWA(홈 화면 설치, 앱 셸 오프라인 로드)로 만들어달라고 요청.
- 앱은 CRM(선결제/일정/고객 실데이터)이라 오프라인 캐싱 정책이 안전해야 함: API 응답은 절대 캐시하지 않는다.

**DB change required**: No.

**Implementation scope**:

- `frontend/scripts/generate-pwa-icons.mjs`: 의존성 없이(zlib만) 브랜드 컬러(#2563eb) 파이프라인 글리프 아이콘 PNG 생성 (192/512 any + maskable, apple-touch-icon 180, favicon 16/32/48) → `frontend/public/`.
- `frontend/vite.config.ts`: `vite-plugin-pwa` 추가. `registerType: 'autoUpdate'`, manifest(name/icons/theme_color/background_color/display=standalone/start_url=`/`), workbox `globPatterns`는 앱 셸 파일만(js/css/html/png/svg/ico), `navigateFallbackDenylist`로 `/reporting/`, `/todos/`, `/ai/`, `/static/`, `/media/` 제외(레거시 Django 프록시 경로는 SW가 가로채면 안 됨). API 캐싱 runtimeCaching 규칙 없음(의도적).
- `frontend/index.html`: favicon/apple-touch-icon 링크, theme-color/mobile-web-app 메타 추가. manifest 링크+SW 등록 스크립트는 플러그인이 빌드시 자동 주입.
- `frontend/server.mjs`: `.webmanifest` mime 타입 추가, `sw.js`/`registerSW.js`/`manifest.webmanifest`는 no-cache(그 외 정적 파일은 기존 immutable 장기 캐시 유지) — 그래야 배포 후 사용자가 옛 서비스워커에 갇히지 않음.

**Validation plan**:

- `npm run build` (tsc --noEmit 포함) 통과, `dist/sw.js`/`manifest.webmanifest`/아이콘 생성 확인.
- 로컬에서 빌드 산출물을 `node server.mjs`로 띄우고 브라우저로 검증: manifest 200 + 필드 확인, SW 등록 상태 `activated`, 프리캐시가 앱 셸 파일만 포함(API 없음), 아이콘 전부 200, UI 정상 렌더.
- `sw.js` 소스 직접 확인: `registerRoute`가 NavigationRoute 하나뿐이고 denylist에 레거시 경로 포함, runtimeCaching 규칙 없음(API 캐시 안 됨).

**Deploy**: Done. Commit `fecbae4` on `origin/main`. Railway frontend deploy `acddcb70-9785-40a3-ae86-0594cafc0ce0` SUCCESS. `post_deploy_smoke.py` → ok. Verified in prod: `/manifest.webmanifest` and `/sw.js` serve `no-cache`; icons serve long-cache immutable.


## 2026-06-29 Dashboard revenue includes prepayments plan

**Background**:

- User asked for dashboard revenue metrics to include prepayments (`선결제`) as revenue.
- Current React `/dashboard/` revenue cards use Django `/reporting/api/dashboard/` metrics `yearRevenue`, `quarterRevenue`, and `monthlyRevenue`.
- The API currently sums only delivery item totals from delivery schedules, so standalone prepayment deposits are not reflected.

**DB change required**: No schema migration.

- Existing `Prepayment.amount`, `Prepayment.payment_date`, `Prepayment.status`, and `Prepayment.created_by` fields are sufficient.

**Implementation scope**:

- Add non-cancelled prepayment deposit totals to dashboard year/quarter/month revenue metrics.
- Preserve existing delivery revenue calculation and dashboard scope permissions.
- Use `payment_date` for prepayment period assignment.
- Keep cancelled prepayments excluded from dashboard revenue.
- Update React dashboard card detail text from delivery-only wording to delivery + prepayment wording.
- Add focused API regression coverage.

**Validation plan**:

- Focused dashboard API test.
- `py -3.13 -m py_compile reporting\views.py reporting\tests.py`
- `py -3.13 manage.py test reporting.tests.DashboardSummaryApiTests --keepdb --verbosity=1`
- `py -3.13 manage.py check`
- `py -3.13 manage.py makemigrations --check --dry-run`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `git diff --check`
- Commit, push, deploy backend/frontend, and smoke production dashboard.

**Status**: Implemented, pushed, deployed to Railway, and smoke-tested.

## 2026-06-29 Reports quote-item sort plan

**Background**:

- User asked for `/reports/` to support sorting by accounts that have quote items (`견적품목 있음`).
- The React reports page already shows recent quote items in the account operations table, and the Django reports API already builds quote records through the shared account ledger.
- Current reports API ordering is fixed to latest activity, so users cannot bring accounts with actual quote item lines to the top.

**DB change required**: No schema migration.

- Existing `QuoteItem` and quote schedule `DeliveryItem` records already expose item counts through the account ledger payload.

**Implementation scope**:

- Add a reports `sort` filter value for quote items.
- Track actual quote item count per account row.
- Sort rows with actual quote items first when `sort=quote_items`.
- Preserve existing date/user/company/department/delivery/prepayment filters and XLSX export query behavior.
- Add a React select option labeled `견적품목 있음` on `/reports/`.
- Add focused API regression coverage for quote-item sorting.

**Validation plan**:

- Focused reports API tests.
- `py -3.13 -m py_compile reporting\api\reports.py reporting\tests.py`
- `py -3.13 manage.py check`
- `py -3.13 manage.py makemigrations --check --dry-run`
- `cd frontend; npm run build`
- `git diff --check`
- Commit, push, deploy backend/frontend, and smoke production routes.

**Status**: Implemented, pushed, deployed to Railway, and smoke-tested.

## 2026-06-26 Department-level pipeline account merge plan

**Background**:

- User reported that schedule `927` (김혜란 교수 quote) and schedule `936` (김종환 연구원 delivery) belong to the same account/lab, but React `/pipeline/` shows them as two separate pipeline cards.
- Repository business rules state that customer/account history should be treated by `Department` where possible, not by individual `FollowUp` contacts.
- Current `/reporting/api/pipeline/` emits one deal per `FollowUp`, so contact changes inside the same lab split quote and delivery state.

**DB change required**: No schema migration.

- Existing `FollowUp.department`, `Schedule.followup`, `Schedule.department`, and `FollowUp.pipeline_stage` fields are sufficient.

**Implementation scope**:

- Keep schedule-to-followup synchronization intact.
- Group React pipeline API deals by `Department` when available, falling back to individual `FollowUp` only when no department exists.
- Pick the account-level stage from all contacts in the department, with completed delivery / `won` taking precedence over quote/contact stages and active quote stages taking precedence over lost-only state.
- Combine pricing schedules, histories, quotes, recent activities, and upcoming schedules across contacts in the same account before calculating card value.
- Preserve the existing API shape while adding account/contact metadata for future React use.
- Make manual pipeline moves apply to all accessible contacts in the same department so a grouped account card stays coherent after drag/drop or sidebar stage changes.
- Add focused regression tests for same-department quote + delivery collapse and same-department manual move propagation.

**Validation plan**:

- Focused pipeline API and move tests.
- `py -3.13 -m py_compile reporting\funnel_views.py reporting\tests.py`
- `py -3.13 manage.py test reporting.tests.PipelineApiTests --keepdb --verbosity=1`
- `py -3.13 manage.py check`
- `py -3.13 manage.py makemigrations --check --dry-run`
- `git diff --check`
- Commit, push, deploy backend, and smoke production routes.

**Status**: Implemented, pushed, deployed to Railway, and smoke-tested.

## 2026-06-25 Schedule 947 delivery prepayment save plan

**Background**:

- User reported that `/schedules/947/` does not save when entering delivery items and deducting prepayment.
- The React schedule detail page saves delivery items and prepayment selections through `/reporting/api/schedules/<id>/delivery-items/update/`.
- Production logs show `FOR UPDATE cannot be applied to the nullable side of an outer join` while saving React delivery items with prepayment deduction.
- Root cause: the prepayment lock query used `select_for_update()` after account/customer `select_related()` joins, so PostgreSQL tried to lock nullable joined tables.

**DB change required**: No schema migration.

- Existing `Schedule.department`, `Prepayment.department`, `PrepaymentUsage`, and delivery item fields are sufficient.

**Implementation scope**:

- Limit the prepayment lock query to the `Prepayment` table with `select_for_update(of=('self',))`.
- Keep same-department/account prepayment lookup behavior unchanged.
- Preserve authentication, ownership, same-company access checks, delivery item validation, quote import completion, and prepayment balance restoration behavior.
- Add a focused regression test that confirms the React delivery item save path applies a self-only prepayment row lock.

**Validation plan**:

- Focused schedule delivery/prepayment API tests.
- `py -3.13 -m py_compile reporting\views.py reporting\tests.py`
- `py -3.13 manage.py check`
- `py -3.13 manage.py makemigrations --check --dry-run`
- `git diff --check`
- Commit, push, deploy backend/frontend as needed, and smoke production routes.

**Status**: Implemented, pushed, deployed to Railway, and smoke-tested.

## 2026-06-17 Quote schedule cancellation to lost pipeline plan

**Background**:

- User reported that lost deals should behave like the existing quote pipeline automation: when a quote schedule is cancelled, the related customer card should automatically move to `실주`.
- Existing models are sufficient: `Schedule.status='cancelled'`, `Schedule.activity_type='quote'`, and `FollowUp.pipeline_stage='lost'`.
- Legacy `OpportunityTracking` already has quote-cancel handling, but the React CRM pipeline uses `FollowUp.pipeline_stage`.

**DB change required**: No schema migration.

- Use existing `Schedule` and `FollowUp` fields.

**Implementation scope**:

- Extend the quote schedule pipeline sync helper to handle cancelled quote schedules.
- Keep active quote schedule behavior moving cards forward to `견적 제출`.
- Do not overwrite already-won customer cards when a quote schedule is cancelled.
- Apply the shared helper from React schedule create/update APIs and legacy schedule status/edit paths.
- Add focused regression tests for quote schedule cancellation moving the React pipeline card to `실주`.

**Validation plan**:

- Focused schedule API tests.
- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

**Status**: Implemented, pushed, deployed to Railway, and smoke-tested.

## 2026-06-15 Sales note next-action auto meeting schedule plan

**Background**:

- User wants a meeting schedule to be created automatically on the selected follow-up date when writing a sales note.
- React quick note creation already sends `nextActionDate` to `notes_create_api`.
- Existing models are sufficient: `History.next_action_date` stores the follow-up date and `Schedule` stores customer/department meeting schedules.

**DB change required**: No schema migration.

- Use existing `History.schedule` and `Schedule` fields.

**Implementation scope**:

- Add a backend helper that creates or reuses a `customer_meeting` `Schedule` for the note's `next_action_date`.
- Support both customer-linked and department-only sales notes.
- Avoid duplicate auto-created schedules for the same owner, target, date, and auto-note marker.
- Keep linked source schedules intact; the auto-created schedule should be the future follow-up meeting, not the source meeting/report schedule.
- Return the created/reused follow-up schedule in the note create API response and show a useful success message.
- Add focused tests for customer notes, department-only notes, no-date notes, and duplicate prevention.

**Validation plan**:

- Focused notes create API tests.
- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- Commit, push, deploy backend, and smoke `/notes/?create=1`, `/schedules/`, and protected API behavior.

**Status**: Implemented, pushed, deployed to Railway, and smoke-tested.

## 2026-06-15 Asset 1 service overdue completion-date fix plan

**Background**:

- User reported `/assets/?asset=1` still shows `A/S · 처리 지연` even after the service was handled.
- Production read-only probe shows asset `1` has one `ServiceCase` with `status=received`, `due_date=2026-05-26`, `completed_date=2026-05-22`, and a resolution note.
- Root cause: service overdue/open calculations only check `status` and `due_date`; they ignore `completed_date`, so a handled case with a stale open status is still treated as overdue.

**DB change required**: No schema migration.

- Existing `ServiceCase.completed_date` and `status` fields are sufficient.
- No production data mutation is required because payload/read calculations can treat completed-date cases as closed, and future saves can normalize the status.

**Implementation scope**:

- Add shared service-case helpers for open/effective status/lifecycle labeling.
- Exclude `completed_date` cases from open/overdue asset metrics, filters, work queue, and service list metrics.
- Return an effective `completed` status/label in API payloads when `completed_date` exists but status is still open.
- Normalize future service saves so entering a completed date marks the case completed.
- Add focused regression tests for completed-date service cases with stale open statuses.

**Validation plan**:

- Focused customer asset and service summary API tests.
- Rollback/read-only production DB probe for asset `1` payload behavior.
- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- Commit, push, deploy backend, and smoke `/assets/?asset=1` plus protected API behavior.

**Status**: Implemented, pushed, deployed to Railway, and smoke-tested.

## 2026-06-15 Schedule 930 delivery item save PostgreSQL lock fix plan

**Background**:

- User reported `/schedules/930/` still returns `{"success": false, "error": "납품 품목 저장 중 오류가 발생했습니다."}` when saving delivery items after checking quote import.
- A rollback-only reproduction against the production PostgreSQL database returned the same 500 without persisting changes.
- The actual exception is `FOR UPDATE cannot be applied to the nullable side of an outer join` in `_schedules_mark_source_quote_schedules_completed`.
- Root cause: `Schedule.objects.select_for_update().select_related('followup', 'followup__department')` creates nullable outer joins while PostgreSQL tries to lock all selected joined tables.

**DB change required**: No schema migration.

- Existing schema is correct; production `reporting_deliveryitem.option_description` and quote source columns exist.

**Implementation scope**:

- Limit the quote schedule row lock to the `Schedule` table with `select_for_update(of=('self',))`.
- Keep the followup/department eager loads for target matching.
- Keep the existing checked quote completion regression tests focused on completion/permission behavior.
- Verify the PostgreSQL lock behavior with a rollback-only production DB probe before deployment.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\tests.py`
- Focused schedule delivery item checked quote tests.
- Rollback-only production DB reproduction for schedule `930` and quote `919`.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- Commit, push, deploy backend, and smoke `/schedules/930/` plus protected schedule API behavior.

**Status**: Implemented, pushed, deployed to Railway, and smoke-tested.

## 2026-06-15 AI workspace UI and mailbox direct-send fix plan

**Background**:

- User reported `/ai-workspace/` has two UI regressions:
  - `부서 브리핑 대상` should not show department rows until the user searches.
  - `CRM 브리핑 질문` appears like raw HTML because the split AI page does not match the styled controls used by the existing React CRM UI.
- User also reported `/mailbox/scheduled/5/` still falls into scheduled mail. The frontend no longer intentionally sends `queue_send`, but the backend still treats any `queue_send` request as a queued `ScheduledEmail`, so stale clients or alternate paths can still create reservation-like mail.

**DB change required**: No schema migration.

- Existing AI and mailbox models are sufficient.

**Implementation scope**:

- Bring the split AI workspace page back in line with the styled CRM controls.
- Hide department target rows until a search query exists, and show only searched institutions/departments.
- Keep selected department briefing state through URL params, but do not auto-pick a visible target when no query is entered.
- Remove the backend `queue_send` immediate-send fallback for React mailbox send/reply APIs so `바로 발송` either sends now or requires explicit future `scheduled_at`.
- Keep real scheduled mail and scheduled-email `바로 보내기` behavior.

**Validation plan**:

- `python -m py_compile reporting\gmail_views.py reporting\tests.py`
- Focused mailbox send/reply tests.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `git diff --check`
- Commit, push, deploy affected Railway services, and smoke `/ai-workspace/`, `/mailbox/scheduled/5/`, protected API behavior.

**Status**: Implemented, locally validated, pushed, deployed to Railway, and smoke-tested.

## 2026-06-15 Department-only checked quote delivery 500 fix plan

**Background**:

- User reported that checking a quote import and saving delivery items returns `납품 품목 저장 중 오류가 발생했습니다` with HTTP 500.
- The checked quote completion path added on 2026-06-15 validates quote/delivery target through `_schedules_quote_matches_delivery_target`.
- Department-only schedules can have `followup=None` and `department` set, so dereferencing `delivery_schedule.followup.department_id` can raise an exception.

**DB change required**: No schema migration.

- Existing `Schedule.department` and `FollowUp.department` are sufficient.

**Implementation scope**:

- Make quote/delivery target matching null-safe.
- Treat same followup as a match only when both schedules actually have a followup id.
- Fall back to comparing department ids from either `Schedule.department_id` or the linked followup's department id.
- Add focused tests for department-only checked quote completion and wrong department rejection.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\tests.py`
- Focused schedule delivery item checked quote tests.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- Commit, push, deploy backend, and smoke `/schedules/930/` plus protected schedule API behavior.

**Status**: Implemented, locally validated, pushed, deployed to Railway, and smoke-tested.

## 2026-06-15 Mail immediate send and scheduled send-now UX plan

**Background**:

- User reported that pressing `바로 발송` in React mailbox is currently handled as a scheduled/queued email, which is confusing and must be fixed.
- User wants links inserted in a mail body to be testable before sending.
- User wants pending scheduled emails to support `바로 보내기` when plans change.

**DB change required**: No schema migration.

- Existing `ScheduledEmail`, `ScheduledEmailAttachment`, and `EmailLog` models are sufficient.
- No model fields or migrations are planned.

**Implementation scope**:

- Backend:
  - Add a POST API to send a pending `ScheduledEmail` immediately.
  - Reuse `send_scheduled_email()` so attachments, Gmail/SMTP logic, reply linkage, and `EmailLog` creation stay consistent.
  - Preserve scheduled email cancellation and permission scoping.
- Frontend:
  - Stop sending `queue_send` for `바로 발송`; direct sends should return to/refresh sent mail instead of the scheduled mailbox.
  - Add a link-test area to the rich editor that lists links in the draft body and opens them in a new tab before sending.
  - Add `바로 보내기` buttons to scheduled email list rows and scheduled detail pages.
- Tests:
  - Add or update focused mailbox API tests for direct immediate send and scheduled send-now.

**Validation plan**:

- `python -m py_compile reporting\gmail_views.py reporting\urls.py reporting\tests.py`
- Focused mailbox API tests.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `git diff --check`
- Commit, push, deploy affected Railway services, and smoke `/mailbox/` plus protected mailbox API behavior.

**Status**: Implemented, locally validated, pushed, and deployed to Railway.

## 2026-06-15 Quote-linked delivery completion by checked quote plan

**Background**:

- User reported that delivery schedule `930` should complete quote schedule `919` when the delivery is saved as that quote's delivery, even if the user does not import the quote items exactly.
- Current delivery-item save logic completes quote schedules only when imported/linked quote item quantities are fully exhausted.
- React currently sends row-level quote links through `sourceQuoteScheduleIds`; that must remain quantity/progress based so partial deliveries do not become completed accidentally.

**DB change required**: No schema migration.

- Existing `Schedule` and `DeliveryItem` quote linkage fields are sufficient.
- Add no model fields or migrations.

**Implementation scope**:

- Backend:
  - Keep existing source quote progress checks for imported quote rows and existing link cleanup.
  - Add a separate checked/force-complete quote schedule id payload path for “this delivery belongs to this quote” selections.
  - Reuse the same ownership and customer/department target validation before completing the quote.
  - Preserve partial-import behavior and reopen behavior when old links are removed.
- Frontend:
  - Include currently checked quote-import cards as checked quote schedule ids when saving delivery items.
  - Keep `선택 적용` behavior unchanged for users who want to copy quote item rows.
- Tests:
  - Add a focused API test for manual delivery rows plus checked quote schedule completion.
  - Keep existing partial import, full import, and removed-link tests passing.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\tests.py`
- Focused schedule delivery item API tests.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `git diff --check`
- Commit, push, deploy affected Railway services, and smoke `/schedules/930/` plus protected schedule API behavior.

**Status**: Implemented, locally validated, pushed, and deployed to Railway.

## 2026-06-09 Mail sync/send responsiveness plan

**Background**:

- User reported that mail synchronization and sending feel too slow.
- React mailbox calls `/reporting/api/mailbox/send/`, `/reporting/api/mailbox/reply/<id>/`, and `/reporting/api/mailbox/sync/`.
- Current React send/reply path waits for Gmail/SMTP network delivery inside the web request.
- Current Gmail sync fetches full message details for every listed Gmail message before it knows whether the message is relevant, and first sync with zero new matched mail can repeat the same scan because `gmail_last_sync_at` is not updated.

**DB change required**: No schema migration.

**Implementation scope**:

- Add a React-only queued send mode so immediate compose/reply requests can create a due `ScheduledEmail` and return quickly; the existing scheduled-mail inline worker will deliver it shortly after.
- Keep legacy Django template send behavior synchronous for compatibility.
- Reduce Gmail sync work by using metadata-only fetches before full body fetches, avoiding full detail calls for already-stored messages, bulk-checking existing Gmail ids, and always updating successful Gmail sync timestamps.
- Let the React mailbox sync button work for any connected mailbox provider while preserving auth and CSRF behavior.
- Add focused tests for queued React sending and faster Gmail sync behavior.

**Validation plan**:

- `python -m py_compile reporting\gmail_views.py reporting\gmail_utils.py reporting\tests.py`
- Focused mailbox API tests.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- Commit, push, deploy affected Railway services, and smoke `/mailbox/` plus mailbox API login protection.

**Status**: Implemented, locally validated, pushed, and deployed to Railway.

## 2026-06-08 Weekly report schedule load department-only fix plan

**Background**:

- User reported `/weekly-reports/new/` cannot load schedules.
- The React editor calls `/reporting/api/weekly-reports/schedules/`.
- The Django API assumes every `Schedule` has `followup`; recent CRM behavior allows department-only schedules, so a department-only schedule in the selected week can raise a 500 when reading `fu.customer_name`.

**DB change required**: No schema migration.

**Implementation scope**:

- Make `weekly_report_load_schedules` safely handle schedules with `followup=None` and `department` present.
- Include `Schedule.department` and `department.company` in the query.
- Return clear fallback labels such as `담당자 미등록` for customerless department schedules.
- Preserve the existing flat and categorized response shapes.
- Add a focused test covering department-only schedules in weekly report loading.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\tests.py`
- Focused weekly report schedule load tests.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- Commit, push, deploy backend, and smoke `/weekly-reports/new/` plus weekly schedules API login protection.

**Status**: Implemented, locally validated, pushed, and deployed to Railway.

## 2026-06-05 Quote schedule auto pipeline card plan

**Background**:

- User requested that submitting a quote automatically puts a quote card into `/pipeline/`.
- Current React pipeline cards are `FollowUp` based.
- Quote schedules and quote items are already available to the pipeline API for amount/item display, but quote schedule creation/update does not reliably advance the customer pipeline stage to `quote`.

**DB change required**: No schema migration.

- Use existing `FollowUp.pipeline_stage` and `Schedule(activity_type='quote')`.
- Do not add a separate quote-card table.

**Implementation scope**:

- Add a small shared helper that advances the linked `FollowUp` to `quote` when a non-cancelled quote schedule is saved.
- Apply it to React schedule create/update APIs.
- Apply it to legacy Django schedule create/edit form flows for compatibility.
- Preserve manual forward-only behavior: do not move `won`/`lost` backward and do not downgrade later stages.
- Add tests proving quote schedule creation/update moves the customer into the quote pipeline and appears in the pipeline API.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\tests.py`
- Focused schedule/pipeline tests.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- Commit, push, deploy, and smoke `/pipeline/` plus schedule create API protection.

**Status**: Implemented, locally validated, pushed, and deployed to Railway.

## 2026-06-05 Company management search move selector plan

**Background**:

- User requested `/companies/` department move editing to use searchable company selection instead of a long plain select.
- User also requested the `선택 고정` button and its supporting code to be removed.

**DB change required**: No schema migration.

**Implementation scope**:

- Replace the department edit `소속 업체/학교` `<select>` with a searchable company picker in React.
- Preserve department move permission behavior by disabling non-manageable company targets.
- Remove `선택 고정` UI from the selected company detail header.
- Remove the fixed-selection `company_id` URL/API echo path that supported that button.
- Remove company-level link fields used only by that fixed-selection action from frontend types/normalization and Django company management payload.
- Add/adjust tests so the company management API no longer exposes fixed-selection href fields.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\tests.py`
- Focused company management API tests.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- Commit, push, deploy, and smoke `/companies/`.

**Status**: Implemented, locally validated, pushed, and deployed to Railway.

## 2026-06-05 Account cleanup preview removal plan

**Background**:

- User requested complete removal of the `정리 영향` / cleanup preview feature at `/accounts/<id>/cleanup-preview/`.
- The feature currently appears from account detail actions, company department rows, report cleanup candidate links, frontend routing, and `/reporting/api/accounts/<id>/cleanup-preview/`.
- This should remove the preview workflow itself, not merely hide one menu item.

**DB change required**: No schema migration.

- Do not drop existing `AccountCleanupAuditLog` / `AccountCleanupDecision` tables in this task because they are historical/audit records and reports data-quality decisions still reference them.
- Remove live links, route handling, preview API, preview page, preview export registry entry, and preview-specific tests.

**Implementation scope**:

- Remove React `/accounts/<id>/cleanup-preview/` route detection, state, lazy page import, and page component.
- Remove `정리 영향` links from account detail, company management, and reports.
- Remove cleanup preview fields from account/customer/company/report API payloads.
- Remove Django cleanup preview API URL and view helpers.
- Keep unrelated data-quality decisions/hold/dismiss and quick account assignment behavior if still referenced by reports.
- Add/adjust tests so cleanup-preview URLs are absent from payloads and production route falls back away from the removed preview page.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\api\reports.py reporting\api\accounts.py reporting\urls.py reporting\tests.py`
- Focused Django tests for account/company/reports payloads after cleanup-preview removal.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `git diff --check`
- Commit, push, deploy affected Railway services, and smoke `/accounts/<id>/cleanup-preview/` no longer renders the removed page.

**Status**: Implemented, locally validated, pushed, and deployed to Railway.

## 2026-06-05 Department company transfer plan

**Background**:

- User needs to move an existing 부서/연구실 from one 업체/학교 to another when the real organization changes, for example `덕성여자대학교 - 푸드테크연구실` moving under `경희대학교`.
- This should preserve the department/account identity and existing CRM history, not delete/recreate or merge the department.
- The existing React `/companies/` screen already supports department editing, so the lowest-friction workflow is to add a target 업체/학교 selector to that edit state.

**DB change required**: No schema migration.

- `Department.company` already stores the current owner 업체/학교.
- Existing records linked directly to the department keep their department id.
- Records that denormalize both `company` and `department`, especially `FollowUp`, need a consistency update when the department moves.

**Implementation scope**:

- Extend the department update API to accept a target `company_id`/`companyId`.
- Allow moves only when the user can manage the source department and the target 업체/학교 is in the same permitted management scope.
- Keep manager users read-only and keep other internal companies blocked.
- Update current-contact records (`FollowUp`) for the moved department to the new company so customer lists/search/reporting stay consistent.
- Add a target 업체/학교 selector in the React `/companies/` department edit row and keep the selected company focused after a move.
- Preserve existing delete/create behavior and `/reporting/*` routes.

**Validation plan**:

- `python manage.py test reporting.tests.CustomersSummaryApiTests.test_department_update_api_moves_department_to_same_scope_company_and_updates_contacts reporting.tests.CustomersSummaryApiTests.test_department_update_api_blocks_move_to_other_company_scope reporting.tests.CustomersSummaryApiTests.test_company_and_department_manage_apis_update_and_delete_owner_records reporting.tests.CustomersSummaryApiTests.test_company_and_department_manage_apis_block_manager_and_other_user --keepdb`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `git diff --check`
- Commit, push, deploy affected Railway services, and smoke `/companies/`.

## 2026-06-04 AI workspace first-load performance plan

**Background**:

- User reported that `/ai-workspace/` takes too long to load.
- Investigation showed the first screen does not call OpenAI; it waits on the CRM React bundle and AI workspace summary API.
- `/ai-workspace/` currently routes through the large `frontend/src/App.tsx` CRM bundle, so the AI screen loads the whole CRM app before rendering.
- Production static asset timing showed `App-*.js` and global CSS are meaningful first-load costs even before authenticated API work.

**DB change required**: No schema migration.

- This is a frontend routing/code-splitting and loading-state improvement.
- Existing Django AI APIs remain authenticated and session scoped.

**Implementation scope**:

- Add a dedicated lazy React entry for `/ai-workspace/` so it does not import the full `App.tsx` bundle on first load.
- Move/rebuild the AI workspace page surface into a focused `frontend/src/pages/ai/AIWorkspacePage.tsx` chunk.
- Keep the existing AI summary/question/history/memory APIs and payload compatibility.
- Keep AI behavior briefing-only; do not add strategy/draft generation UI.
- Keep `/reporting/*` and Django API auth behavior unchanged.

**Validation plan**:

- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- Confirm `dist/assets` has a separate AI workspace chunk and that `App-*.js` is no longer required for `/ai-workspace/` first entry.
- `python manage.py check`
- `git diff --check`
- Deploy affected Railway frontend/backend services and smoke `/ai-workspace/`.

## 2026-06-04 Same-company company/department management access plan

**Background**:

- User reported that `/companies/` should allow access to departments registered by coworkers in the same internal company.
- The page already lists same-company coworker 업체/부서 through the broader company scope, but management permissions still use `created_by == request.user`.
- Same-company departments can be shared CRM accounts, so salesman users in the same `UserCompany` should be able to manage those 업체/부서 records.

**DB change required**: No schema migration.

- This is an authorization/scope fix only.
- Do not expose other internal companies' data.

**Implementation scope**:

- Broaden company/department management helpers so same-company salesman users can manage coworker-created 업체/부서 records.
- Keep manager accounts read-only.
- Keep other internal companies blocked.
- Apply the same rule to account-level department management for empty/coworker-created department accounts.
- Update regression tests for `/companies/` payload and mutation APIs.

**Validation plan**:

- `python manage.py test reporting.tests.CustomersSummaryApiTests.test_companies_management_api_salesman_owner_permissions_and_search reporting.tests.CustomersSummaryApiTests.test_company_and_department_manage_apis_update_and_delete_owner_records reporting.tests.CustomersSummaryApiTests.test_company_and_department_manage_apis_block_manager_and_other_user reporting.tests.CustomersSummaryApiTests.test_empty_department_account_detail_allows_same_company_coworker_management --keepdb`
- `python manage.py test reporting.tests.CustomersSummaryApiTests --keepdb`
- `python manage.py check`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `git diff --check`
- Deploy backend to Railway and smoke `/companies/`.

## 2026-06-02 Reports service drilldown sales-note exclusion plan

**Background**:

- User reported that `/reports/` customer operation drilldown shows normal sales-note memo cards under the `서비스` column.
- Account/customer detail operational records were already corrected to use only structured `ServiceCase` and `Schedule(activity_type='service')` rows.
- The reports API still adds `History(action_type='service')` into `customerOperations.rows[].drilldown.services`.
- `History.ACTION_CHOICES` currently labels `service` as `메모`, so these rows should not be counted as service records.

**DB change required**: No schema migration.

- This is an API classification fix only.
- Existing sales notes remain in normal note/history surfaces.

**Implementation scope**:

- Remove `History(action_type='service')` from reports customer operation service metrics and service drilldown.
- Keep structured `ServiceCase` records in the service summary.
- Keep `Schedule(activity_type='service')` service schedules in the service summary, including schedules that have linked histories.
- Add a reports API regression test proving memo-type histories do not appear in service counts/drilldown.

**Validation plan**:

- `python manage.py test reporting.tests.ReactReportsProfileBusinessCardApiTests.test_reports_api_excludes_service_memos_from_customer_operation_services --keepdb`
- `python manage.py test reporting.tests.ReactReportsProfileBusinessCardApiTests --keepdb`
- `python manage.py check`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `git diff --check`
- Deploy backend to Railway and smoke `/reports/`.

## 2026-06-02 Quote item option/explanation plan

**Background**:

- User requested that quote creation from `/schedules/918/` support a separate option/explanation per quote row.
- Schedule quote rows already persist `DeliveryItem.notes`, but the React label is a generic `적요` and document variables only expose it as `품목N_적요/비고`.
- Follow-up correction: the user expects an actual option row under each quote item in the generated quotation, not merely text in the old remarks/summary column.

**DB change required**: Yes.

- Add `DeliveryItem.option_description` for row-level quote option/explanation.
- Keep `DeliveryItem.notes` as the existing row remarks/`적요` field.
- Copy only recently updated quote item notes from the temporary broken rollout window into `option_description` so entered options are not lost.

**Implementation scope**:

- Make the React quote row editor show both `적요` and `옵션/설명` for quote schedules.
- Add API support so `notes` maps to row remarks and `optionDescription` maps to option rows.
- Add document template variables `품목N_옵션` and `품목N_옵션설명` alongside existing `품목N_적요/비고`.
- Ensure document preview/download data and tests include the new option variables.
- Insert a generated option row below each quotation item row when that item has an option/explanation value.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.DocumentTemplatesReactApiTests.test_document_generate_xlsx_inserts_quote_item_option_rows reporting.tests.DocumentTemplatesReactApiTests.test_document_generate_xlsx_replaces_quote_item_option_variables --keepdb`
- `python manage.py test reporting.tests.SchedulesSummaryApiTests reporting.tests.DocumentTemplatesReactApiTests --keepdb`
- `python manage.py makemigrations --check --dry-run`
- `python manage.py check`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `git diff --check`
- Deploy backend/frontend to Railway and smoke `/schedules/918/`.

## 2026-06-02 Account service records sales-note mixup fix plan

**Background**:

- User reported that `/accounts/375/` shows a memoed sales note inside the service record section labelled `A/S, 수리, 서비스 일정`.
- Current account operational records combine `ServiceCase`, `History(action_type='service')`, and `Schedule(activity_type='service')`.
- `History.ACTION_CHOICES` maps `service` to `메모`, so service-typed sales notes can appear as service records.

**DB change required**: No schema migration.

- Production data should not be deleted.
- This is an API classification/display fix.

**Implementation scope**:

- Confirm production account 375 has service history rows mixed into service records.
- Change customer/account operational service records to include only structured `ServiceCase` rows and `Schedule(activity_type='service')` rows.
- Keep service notes visible in the normal sales-note timeline, not the service record ledger.
- Preserve service schedules even when they have linked histories.
- Add regression coverage for account/customer operational records.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.CustomersSummaryApiTests --keepdb`
- `python manage.py check`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `git diff --check`
- Deploy affected services to Railway and smoke `/accounts/375/`.

## 2026-06-02 AI legacy customer priority reference removal plan

**Background**:

- User is concerned that AI could still reference the retired customer priority field even after the UI/data cleanup.
- The old `FollowUp.priority` values `urgent` and `followup` were already normalized in production, but AI prompts, payloads, and stored JSON also need to stop using customer priority signals.
- Service case priority is a separate A/S workflow field and should remain untouched.

**DB change required**: No schema migration.

- One-time production JSON cleanup should remove old AI result keys such as `prioritySignal`, `followup_priority_recommendations`, `customer_priority_recommendations`, and `priority_recommendation`.
- Strip legacy priority fields from stored recommended goals so old AI analysis history does not keep suggesting priority-based actions.
- Do not update or delete customer/contact/service records.

**Implementation scope**:

- Remove `FollowUp.priority` and `get_priority_display()` from AI briefing/context prompts.
- Stop AI department/followup analysis from requesting or applying customer priority recommendations.
- Keep backward-compatible response counters only where older React callers may expect those keys, with zero/null values.
- Remove `prioritySignal` from AI workspace feedback prompts, normalized results, action payloads, and history content.
- Ensure recommended goals and next actions use execution need/status language instead of customer priority language.

**Validation plan**:

- `python -m py_compile ai_chat\services.py ai_chat\views.py ai_chat\department_prompt.py reporting\views.py ai_chat\tests.py reporting\tests.py`
- `python manage.py test ai_chat.tests.AIDepartmentAnalysisMemoryTests reporting.tests.AIWorkspaceSummaryApiTests --keepdb`
- `python manage.py check`
- `git diff --check`
- Deploy affected backend services to Railway.
- Verify production AI JSON no longer contains retired customer-priority fields after cleanup.

## 2026-06-02 Legacy customer priority cleanup plan

**Background**:

- User confirmed that the old customer "긴급/팔로업" priority flow should no longer be used.
- Current CRM direction is to manage customer progress through `pipeline_stage`, not `FollowUp.priority`.
- Production DB still has old `FollowUp.priority` values: `urgent` 15, `followup` 85.

**DB change required**: No schema migration.

- One-time production data cleanup should update old `FollowUp.priority in ('urgent', 'followup')` to `scheduled`.
- Do not delete customer/contact records.
- Do not touch `ServiceCase.priority`; that is separate A/S/service workflow priority.

**Implementation scope**:

- Stop React customer/account create and edit flows from sending customer priority.
- Make Django customer/contact create and edit APIs default missing priority to `scheduled`.
- Stop AI workspace CRM sync from writing `FollowUp.priority` for urgent/followup signals; keep status/pipeline/history sync behavior.
- Add/update tests so customer creation no longer requires priority and AI sync no longer writes customer priority.
- Run production cleanup after deployment.

**Validation plan**:

- `python manage.py test reporting.tests.CustomersSummaryApiTests reporting.tests.PrepaymentCustomerApiTests reporting.tests.AIWorkspaceSummaryApiTests --keepdb`
- `python manage.py check`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `git diff --check`
- Deploy affected services to Railway.
- Verify production `reporting_followup` has no `urgent` or `followup` rows after cleanup.

## 2026-06-02 Pipeline contact/potential probability cleanup plan

**Background**:

- User reported that `/pipeline/` shows contact/meeting and potential customers with 42% probability even though no probability was entered.
- Production DB check showed no stored `42` probability values in `Schedule`, `Quote`, or `OpportunityTracking`; the value comes from pipeline API stage defaults.

**DB change required**: No.

- Production `reporting_schedule` has no `probability = 42` rows.
- Production `reporting_quote` has no `probability = 42` rows.
- Production `reporting_opportunitytracking` has no `probability = 42` rows.
- The correction should be API/UI behavior: user-unentered contact/potential probability must remain `null`.

**Implementation scope**:

- Change pipeline API fallback probability for `potential` and `contact` stages to `None`.
- Keep entered quote/schedule probabilities intact.
- Adjust React pipeline types and display so `null` renders as `미입력`, not `0%` or `42%`.
- Treat `null` as 0 only for weighted pipeline math.

**Validation plan**:

- `python -m py_compile reporting\funnel_views.py`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `git diff --check`
- Deploy affected services to Railway and smoke `/pipeline/`.

## 2026-06-01 Demo form UI cleanup plan

**Background**:

- User reported that the new demo registration form UI is unacceptable.
- The form was using a new `customer-edit-form` class, so native inputs/selects did not inherit the established CRM form styling.
- Product fallback input also made the primary product-linked workflow look confusing.

**DB change required**: No.

- Keep the existing `DemoRecord` model and migration.
- This task is a React/CSS UI correction only.

**Implementation scope**:

- Reuse the established `notes-create-form` and `notes-create-grid` styling for the demo form.
- Make product selection from the product list the visible primary path and remove the direct product-name field from the form UI.
- Tighten the form layout, field grouping, control styling, and action row so it matches the CRM product UI.
- Preserve backend compatibility for `productName` fallback data.

**Validation plan**:

- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `git diff --check`
- Deploy `sales-note-frontend` to Railway and smoke `/demos/`.

## 2026-06-01 Demo management menu plan

**Background**:

- User requested a `데모관리` menu to see which customer/account has which demo.
- Demo records should be connected to products where possible.
- Customer/account profile pages should also show demo status.

**DB change required**: Yes.

- Add a `DemoRecord` model linked to `Company`, `Department`, optional `FollowUp`, and `Product`.
- Keep product-linked demos as the primary path, with a fallback product name for historical/manual compatibility.

**Implementation scope**:

- Add DemoRecord model, migration, and Django admin registration.
- Add authenticated JSON APIs for demo list/create/update/delete with existing salesman/admin/manager edit rules.
- Add demo summary payloads to customer and customerless account detail APIs.
- Add React API module and `/demos/` menu/page with filters, status summary, product/account/customer display, and inline create/edit/delete.
- Add a customer profile `데모 현황` section linking back to the demo management screen.
- Keep existing CRM routes and permissions unchanged.

**Validation plan**:

- `python -m py_compile reporting\models.py reporting\views.py reporting\api\demos.py reporting\tests.py`
- `DJANGO_SETTINGS_MODULE=sales_project.settings_production SECRET_KEY=test-secret-key python manage.py test reporting.tests.DemoRecordsApiTests reporting.tests.ReactNavigationApiTests --keepdb`
- `DJANGO_SETTINGS_MODULE=sales_project.settings_production SECRET_KEY=test-secret-key python manage.py check`
- `DJANGO_SETTINGS_MODULE=sales_project.settings_production SECRET_KEY=test-secret-key python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `git diff --check`
- Deploy Sales-note `web` and `sales-note-frontend`, then run production smoke for `/demos/` and a customer profile.

## 2026-06-01 Customer priority UI removal plan

**Background**:

- User reported that the customer menu shows `Priority / 우선 계정`, but the business has no reliable criteria for that priority concept.
- The customer screen currently exposes a priority filter, a priority badge in status rows, and a `Priority / 우선 계정` side panel.
- Account/contact edit forms also show customer priority even though users should not manage that field from the customer menu.

**DB change required**: No.

- Keep the existing `FollowUp.priority` field and API payload compatibility for legacy data and backend defaults.
- This task only removes customer-facing React UI controls/display for customer priority.

**Implementation scope**:

- Remove the customer list priority filter and stop syncing `priority` into `/customers/` URL/query API calls.
- Remove the `Priority / 우선 계정` side panel from the customer page.
- Remove visible customer priority badges from customer list/detail status rows.
- Hide customer priority selectors from account contact add/edit and customer edit forms while preserving backend payload defaults.
- Keep service/asset priority controls untouched because those are separate operational workflows.

**Validation plan**:

- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `DJANGO_SETTINGS_MODULE=sales_project.settings_production SECRET_KEY=test-secret-key python manage.py check`
- `DJANGO_SETTINGS_MODULE=sales_project.settings_production SECRET_KEY=test-secret-key python manage.py makemigrations --check --dry-run`
- `git diff --check`
- Deploy `sales-note-frontend` to Railway and run production smoke for `/customers/`.

## 2026-06-01 Android APK wrapper plan

**Background**:

- User requested an Android APK for the current Sales Note CRM with a suitable app icon.
- The CRM runtime already lives at the authenticated React production URL, while Django remains the backend/API/auth server.
- A thin Android WebView wrapper is the lowest-risk mobile delivery path because it preserves the existing authentication, permissions, API behavior, and React CRM screens.

**DB change required**: No.

- No Django model, migration, API, or production web runtime change is needed.
- The APK project will load the existing production frontend URL and rely on the current session/login flow.

**Implementation scope**:

- Add a standalone `android-sales-note` Android project.
- Implement a native `MainActivity` WebView wrapper for `https://sales-note-frontend-production.up.railway.app/`.
- Preserve WebView cookies/session, JavaScript, DOM storage, file chooser upload, downloads via Android DownloadManager, refresh, and back navigation.
- Add adaptive launcher icon resources with a CRM-style notebook/check mark look.
- Build a debug-signed installable APK and copy it to the local `output/` folder for installation.
- Add Android build outputs/APK artifacts to `.gitignore`.

**Validation plan**:

- Build the Android APK with Gradle.
- Verify APK metadata with Android SDK build tools where available.
- `git diff --check`
- No Railway deployment because this task does not change the web runtime.

## 2026-06-01 Empty account linked notes plan

**Background**:

- User reported that `/accounts/378/` does not show linked sales notes when the department account has no contact/customer.
- The empty department account detail response hard-codes `recentNotes` to an empty list and `recentNotes` metrics to `0`.
- The regular account detail query also only reads notes through linked `FollowUp` contacts, so department-only notes can be missed.

**DB change required**: No.

- Existing `History.department` already stores department-only sales notes.
- No model or migration change is needed.

**Implementation scope**:

- Add a shared account-note queryset that includes both contact-linked notes and direct department-linked notes.
- Use that queryset for regular customer/account detail recent notes, overdue actions, and upcoming actions.
- Use the same note queryset in empty department account detail so linked department-only notes render.
- Add a focused regression test for empty department account detail showing a department-only note.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\tests.py`
- `DJANGO_SETTINGS_MODULE=sales_project.settings_production SECRET_KEY=test-secret-key python manage.py test reporting.tests.CustomersSummaryApiTests --keepdb`
- `DJANGO_SETTINGS_MODULE=sales_project.settings_production SECRET_KEY=test-secret-key python manage.py check`
- `DJANGO_SETTINGS_MODULE=sales_project.settings_production SECRET_KEY=test-secret-key python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `git diff --check`
- Deploy Sales-note `web` and `sales-note-frontend`, then run production smoke.

## 2026-06-01 Remove note edit service status plan

**Background**:

- User reported that `/notes/815/` edit mode shows a `상태` field, which should not exist in the sales note edit flow.
- The React note edit form still renders service note status and the update API requires it for `service` action notes.

**DB change required**: No.

- Existing `History.service_status` can remain for legacy/backward compatibility.
- No model or migration change is needed.

**Implementation scope**:

- Remove service status from the React sales note edit form state, validation, and update payload.
- Keep note update API backward compatible with optional `serviceStatus`, but do not require it.
- Clear service status when React saves without that field, so the hidden value does not keep driving note status labels.
- Add a regression test that service note edit works without a status payload.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\tests.py`
- `DJANGO_SETTINGS_MODULE=sales_project.settings_production SECRET_KEY=test-secret-key python manage.py test reporting.tests.NotesSummaryApiTests --keepdb`
- `DJANGO_SETTINGS_MODULE=sales_project.settings_production SECRET_KEY=test-secret-key python manage.py check`
- `DJANGO_SETTINGS_MODULE=sales_project.settings_production SECRET_KEY=test-secret-key python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `git diff --check`
- Deploy Sales-note `web` and `sales-note-frontend`, then run production smoke.

## 2026-06-01 Empty department customer search plan

**Background**:

- User reported that `/customers/?q=서울시+보건` should show department/research-lab accounts even when no customer/contact is connected yet.
- The current customers summary API builds account rows from `FollowUp` records, so departments with zero scoped contacts are omitted from search results.

**DB change required**: No.

- Existing `Department` rows and empty account detail routes already support customerless department accounts.
- No model or migration change is needed.

**Implementation scope**:

- Add accessible empty departments to `/reporting/api/customers/` account-mode results.
- Apply search, owner, and company filters to empty department rows while excluding them from contact-specific filters such as priority/stage/grade/score.
- Keep contact mode as contact-only, but make account metrics/pagination count empty department accounts.
- Add a focused API regression test for searching an empty department account.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\tests.py`
- `DJANGO_SETTINGS_MODULE=sales_project.settings_production SECRET_KEY=test-secret-key python manage.py test reporting.tests.CustomersSummaryApiTests --keepdb`
- `DJANGO_SETTINGS_MODULE=sales_project.settings_production SECRET_KEY=test-secret-key python manage.py check`
- `DJANGO_SETTINGS_MODULE=sales_project.settings_production SECRET_KEY=test-secret-key python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `git diff --check`
- Deploy Sales-note `web` and `sales-note-frontend`, then run production smoke.

## 2026-06-01 Department-only note edit plan

**Background**:

- User reported that editing a sales note linked only to a department shows no customer options and then blocks save with a customer-required validation.
- Note creation already supports department-only notes, but note update still requires `followupId`.

**DB change required**: No.

- Existing `History.department` and nullable `History.followup` fields already support this state.
- No model or migration change is needed.

**Implementation scope**:

- Allow `notes_update_api` to resolve either a selected customer or a selected department.
- Preserve existing department-only notes even if a contact was later added to that department.
- Keep customer-linked notes protected from being saved without a customer when the department has contacts.
- Update the React note edit form to show department selection and allow an empty customer for department-only notes.
- Add a focused API regression test for editing a department-only note.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\tests.py`
- `DJANGO_SETTINGS_MODULE=sales_project.settings_production SECRET_KEY=test-secret-key python manage.py test reporting.tests.NotesSummaryApiTests --keepdb`
- `DJANGO_SETTINGS_MODULE=sales_project.settings_production SECRET_KEY=test-secret-key python manage.py check`
- `DJANGO_SETTINGS_MODULE=sales_project.settings_production SECRET_KEY=test-secret-key python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `git diff --check`
- Deploy Sales-note `web` and `sales-note-frontend`, then run production smoke.

## 2026-06-01 Pipeline quote item sidebar plan

**Background**:

- User requested that the `/pipeline/` right sidebar show which items were quoted when selecting quote/negotiation customers.
- The sidebar already shows quote number/source/amount/date, but not quote line items.

**DB change required**: No.

- Use existing `DeliveryItem` rows attached to quote schedules or quote histories.
- Use existing `QuoteItem` rows when the pipeline price source is the `Quote` model.

**Implementation scope**:

- Add quote item payloads to `latestQuote.items` from the same pricing source that drives the pipeline card amount.
- Include item name, quantity, unit, unit price, total price, quote group, and source label.
- Render quote items below the `들어간 견적` summary in the React pipeline detail sidebar.
- Keep the UI compact so the sidebar stays scannable.
- Add focused pipeline API tests for quote/negotiation item payloads.

**Validation plan**:

- `python -m py_compile reporting\funnel_views.py reporting\tests.py`
- `DJANGO_SETTINGS_MODULE=sales_project.settings_production SECRET_KEY=test-secret-key python manage.py test reporting.tests.PipelineApiTests --keepdb`
- `DJANGO_SETTINGS_MODULE=sales_project.settings_production SECRET_KEY=test-secret-key python manage.py check`
- `DJANGO_SETTINGS_MODULE=sales_project.settings_production SECRET_KEY=test-secret-key python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `git diff --check`
- Deploy Sales-note `web` and `sales-note-frontend`, then run production smoke.

## 2026-06-01 Quote required and meeting optional probability plan

**Background**:

- User clarified quote probability must be manually entered and required.
- Meeting probability should also use 5% increments, but it is optional.
- If meeting probability is not entered, it must remain `null`, not `0`.
- Existing meeting probability values should be aligned to 5% increments.

**DB change required**: Yes, data migration only.

- No schema change is needed.
- A data migration will normalize existing `Schedule(activity_type='customer_meeting')` probability values to the nearest 5% while preserving `NULL`.

**Implementation scope**:

- Keep model-level probability normalization on save.
- Fix optional probability parsing so explicit `0` remains valid.
- Require probability only when a schedule is a quote.
- Preserve `NULL` probability in schedule API payloads instead of converting missing values to `0`.
- Update React schedule create/edit forms so quote probability is required and meeting probability is optional.
- Add focused API tests for required quote probability and optional meeting probability `NULL`.

**Validation plan**:

- `python -m py_compile reporting\models.py reporting\views.py reporting\admin.py reporting\tests.py reporting\migrations\0117_normalize_meeting_probability_to_five_percent.py`
- `DJANGO_SETTINGS_MODULE=sales_project.settings_production SECRET_KEY=test-secret-key python manage.py test reporting.tests.SchedulesSummaryApiTests --keepdb`
- `DJANGO_SETTINGS_MODULE=sales_project.settings_production SECRET_KEY=test-secret-key python manage.py check`
- `DJANGO_SETTINGS_MODULE=sales_project.settings_production SECRET_KEY=test-secret-key python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `git diff --check`
- Deploy Sales-note `web` and `sales-note-frontend`, confirm migration `0117`, then run production smoke.

## 2026-06-01 Quote probability 5 percent step plan

**Background**:

- User requested that quote probability should be entered in 5% increments.
- Existing quote/schedule probability values that are not multiples of 5 should be aligned to 5% increments.

**DB change required**: Yes, data migration only.

- No schema change is needed.
- A data migration will round existing `Quote.probability`, `Schedule.probability`, and legacy opportunity probability fields to the nearest 5% and recompute weighted revenue where applicable.

**Implementation scope**:

- Add a shared model helper to clamp probability to `0..100` and round to the nearest 5.
- Normalize `Schedule.probability`, `Quote.probability`, and `OpportunityTracking.probability` on save.
- Normalize React schedule create/edit payloads and make probability inputs step by 5.
- Add a data migration for existing non-5% probabilities.
- Update focused tests for schedule API rounding and Quote weighted revenue rounding.

**Validation plan**:

- Focused Django tests for schedule create/update probability rounding and Quote probability/weighted revenue.
- `python -m py_compile reporting\models.py reporting\views.py reporting\admin.py reporting\tests.py reporting\migrations\0116_normalize_probability_to_five_percent.py`
- `DJANGO_SETTINGS_MODULE=sales_project.settings_production SECRET_KEY=test-secret-key python manage.py test reporting.tests.SchedulesSummaryApiTests reporting.tests.ScheduleVatModeTests --keepdb`
- `DJANGO_SETTINGS_MODULE=sales_project.settings_production SECRET_KEY=test-secret-key python manage.py check`
- `DJANGO_SETTINGS_MODULE=sales_project.settings_production SECRET_KEY=test-secret-key python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `git diff --check`
- Deploy Sales-note `web` and `sales-note-frontend`, run migrations, then production smoke.

## 2026-06-01 Pipeline selected customer quote-first sidebar plan

**Background**:

- User reported that the `/pipeline/` selected-customer sidebar should show which quote was entered, not AI content.
- The current sidebar renders a large department AI card before the quote box, so quote context is visually buried.

**DB change required**: No.

- Existing pipeline API `latestQuote` fields are enough for a quote-first sidebar.
- No model or migration change is needed.

**Implementation scope**:

- Remove the Department AI card/actions from the pipeline selected-customer sidebar.
- Promote the quote information block near the top of the sidebar and label it as `들어간 견적`.
- Show quote number/source, amount/stage, quote date, basis date when different, and valid-until if present.
- Preserve stage move controls, next action, next schedule, quote comparison, tags, activity list, and customer detail link.

**Validation plan**:

- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `DJANGO_SETTINGS_MODULE=sales_project.settings_production SECRET_KEY=test-secret-key python manage.py check`
- `DJANGO_SETTINGS_MODULE=sales_project.settings_production SECRET_KEY=test-secret-key python manage.py makemigrations --check --dry-run`
- `git diff --check`
- Deploy Sales-note frontend/runtime and production smoke.

## 2026-06-01 Lost pipeline quote amount display plan

**Background**:

- User reported that lost pipeline deals should still show how much the quote was.
- Current pipeline pricing uses quote schedule/history references for `quote` and `negotiation`, but `lost` can fall back to Quote model only and miss quote schedule/history amounts.

**DB change required**: No.

- Existing quote schedule items, quote history items, and Quote model records are enough.
- No model or migration change is needed.

**Implementation scope**:

- Include `lost` stage when selecting quote reference pricing for pipeline cards.
- Preserve won-stage actual delivery revenue behavior and quote-vs-actual comparison.
- Keep existing React display behavior; the API value/latestQuote payload should make lost cards show quote amount and quote date.

**Validation plan**:

- Focused Django pipeline API test for lost-stage quote schedule pricing.
- `python -m py_compile reporting\funnel_views.py reporting\tests.py`
- `DJANGO_SETTINGS_MODULE=sales_project.settings_production SECRET_KEY=test-secret-key python manage.py test reporting.tests.PipelineApiTests --keepdb`
- `DJANGO_SETTINGS_MODULE=sales_project.settings_production SECRET_KEY=test-secret-key python manage.py check`
- `DJANGO_SETTINGS_MODULE=sales_project.settings_production SECRET_KEY=test-secret-key python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `git diff --check`
- Deploy Sales-note `web` and `sales-note-frontend`, then production smoke.

## 2026-06-01 Pipeline quote date display plan

**Background**:

- User reported that quote deals on `/pipeline/` should show when the quote was entered.
- The current pipeline API exposes `basisDate`, but React does not receive a dedicated quote date field and the UI does not surface it on pipeline cards/list/detail.

**DB change required**: No.

- Existing `Quote.quote_date`, quote `Schedule.visit_date`, and quote `History` pricing dates are enough.
- No model or migration change is needed.

**Implementation scope**:

- Add `quoteDate` to the pipeline API `latestQuote` payload for quote model, quote schedule, and quote history pricing sources.
- Keep delivery revenue payloads as delivery-based values so won deals do not show a misleading quote-entered date.
- Display `견적일` on pipeline cards, list rows, and the selected-customer detail panel.
- Preserve existing `basisDate`, quote comparison, pipeline stage move, AI briefing, and `/reporting/*` behavior.

**Validation plan**:

- Focused Django pipeline API tests for quote model, quote schedule, and quote history `quoteDate`.
- `python -m py_compile reporting\funnel_views.py reporting\tests.py`
- `DJANGO_SETTINGS_MODULE=sales_project.settings_production SECRET_KEY=test-secret-key python manage.py test reporting.tests.PipelineApiTests --keepdb`
- `DJANGO_SETTINGS_MODULE=sales_project.settings_production SECRET_KEY=test-secret-key python manage.py check`
- `DJANGO_SETTINGS_MODULE=sales_project.settings_production SECRET_KEY=test-secret-key python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `git diff --check`
- Deploy Sales-note `web` and `sales-note-frontend`, then production smoke.

## 2026-06-01 Notes department search by contact name plan

**Background**:

- User reported that `/notes/?create=1` should show the correct department/research lab even when typing a researcher/contact name in the department search field.
- React `SearchableSelect` already supports a hidden `searchText` field, but notes create department options only include company/department text and department notes.

**DB change required**: No.

- Existing `FollowUp.customer_name`, `FollowUp.manager`, `FollowUp.email`, and `FollowUp.phone_number` are enough.
- No model or migration change is needed.

**Implementation scope**:

- Add scoped contact names and contact metadata to department option `searchText` for notes create/edit payloads.
- Reuse the same scoped payload enrichment for schedule create/edit department selects because they share the same department selector pattern.
- Update the notes create placeholder to make person-name search discoverable.
- Preserve existing permission scope so users do not receive contact names outside their accessible user/company scope.

**Validation plan**:

- Focused Django notes summary API tests for department search text by contact name.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `git diff --check`
- Deploy Sales-note `web` and `sales-note-frontend`, then production smoke.

## 2026-05-31 Pipeline detail sidebar collapse plan

**Background**:

- User reported that the `/pipeline/` right sidebar should be collapsible.
- The current React pipeline page always renders a selected-customer detail panel as the third column, reducing board/list scan width.

**DB change required**: No.

- This is a React layout interaction only.
- Existing Django APIs, authentication, permissions, and `/reporting/*` routes remain unchanged.

**Implementation scope**:

- Add a toolbar icon button to collapse/expand the right selected-customer detail sidebar.
- Persist the user's collapsed preference locally in the browser.
- Expand the pipeline board/list area when the sidebar is collapsed.
- Preserve saved views, stage moves, AI briefing actions, and selected customer behavior when the sidebar is expanded again.

**Validation plan**:

- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- Deploy Sales-note frontend/runtime and production smoke.

## 2026-05-31 Weekly reports Django button removal plan

**Background**:

- User reported that `/weekly-reports/` still shows a Django button.
- Weekly reports are already served as a React CRM screen, so visible Django-template shortcut buttons should not appear in the user workflow.

**DB change required**: No.

- This is a React display cleanup only.
- Existing Django API and compatibility routes remain available.

**Implementation scope**:

- Remove visible Django shortcut buttons from weekly reports list, detail, and edit React screens.
- Preserve React create, edit, print, delete, filters, and manager comment actions.
- Do not remove backend routes or API payload fields yet, to preserve compatibility.

**Validation plan**:

- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `python manage.py check`
- `git diff --check`
- Deploy Sales-note frontend/runtime and production smoke.

## 2026-05-31 Notes, schedules, account service cleanup plan

**Background**:

- User wants note detail to show next action directly under the activity body.
- Schedule detail should expose any linked sales note instead of making the user hunt for it.
- Account detail should remove contact status display and hide unnecessary asset/service fields.
- Asset service flow should focus on service history, not calibration history.
- Notes list search should work by a person's name and default to a one-month date range ending today.

**DB change required**: No.

- Existing `History`, `Schedule`, `FollowUp`, `Department`, `CustomerAsset`, and service/calibration models are enough.
- Purchase/warranty/calibration data can remain stored for backward compatibility, but it should no longer be exposed in the requested React service flows.

**Implementation scope**:

- Add inline next-action display to React note detail.
- Add one-month default date filters to notes list and API, and broaden note search over customer, schedule, department, and owner/reviewer names.
- Keep schedule detail `relatedNotes` tied to the schedule and make the linked note block explicit in the React detail page.
- Remove account contact status row from account detail.
- Hide customer asset purchase date and warranty fields from create/edit/view.
- Remove calibration buttons, forms, filters, columns, metrics, and history blocks from account asset/service and asset directory UI so service history is the visible workflow.
- Preserve existing backend routes and API compatibility for older clients.

**Validation plan**:

- `python -m py_compile reporting\views.py`
- Focused Django tests for notes summary and schedule detail APIs.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `git diff --check`
- Deploy Sales-note `web` and `sales-note-frontend`, then provide production manual checks.

## 2026-05-31 Sales-note Railway runtime cost reduction plan

**Background**:

- User asked to proceed with all Sales-note-only optimizations: backend memory reduction, scheduled email duplicate-loop prevention, and frontend service integration.
- Current Sales-note cost is mostly memory, with `web` as the largest contributor.
- The existing production architecture keeps Django `web`, React `sales-note-frontend`, and Postgres running separately.

**DB change required**: No.

- No models or migrations are needed.
- Changes are runtime configuration, process coordination, and static React serving only.

**Implementation scope**:

- Change Railway/Gunicorn backend command from two worker processes to one worker process with threads.
- Add a PostgreSQL advisory lock around scheduled email dispatch so duplicate server processes cannot process due email batches concurrently.
- Build the React frontend inside the backend Railway build and serve the built React shell/assets from Django for migrated CRM routes.
- Keep existing `/reporting/*`, `/todos/*`, `/ai/*`, auth, admin, API, media, and legacy fallback routes intact.
- Keep the existing `sales-note-frontend` service online until the backend-served React URL is manually verified; do not touch other Railway projects.

**Validation plan**:

- Parse Railway/Nixpacks TOML with Python `tomllib`.
- `python -m py_compile` for changed Python modules.
- Focused Django tests for backend React static serving and removed route behavior.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `git diff --check`
- Deploy Sales-note `web`, verify backend direct React routes, then verify production smoke for existing frontend URL and backend URL.

## 2026-05-31 Railway deploy watch pattern cost-control plan

**Background**:

- Railway deployment history shows documentation-only commits redeploying both `web` and `sales-note-frontend`.
- The user asked to keep functionality intact while reducing Railway waste.
- Railway watch paths can skip deployments when changed files do not match configured runtime paths.

**DB change required**: No.

- This is a Railway build/deploy configuration change only.
- No Django models, migrations, or API payloads are changed.

**Implementation scope**:

- Add backend watch patterns to the root `railway.toml` so `web` deploys only for Django/backend/runtime config paths.
- Add frontend watch patterns to `frontend/railway.toml` so `sales-note-frontend` deploys only for React/frontend runtime paths.
- Keep start commands, healthchecks, restart policy, routes, and application behavior unchanged.
- Document the expected effect: future `AGENT_REPORT.md`, README, and docs-only root commits should not redeploy both runtime services.

**Validation plan**:

- Parse both TOML files with Python `tomllib`.
- `python manage.py check`
- `cd frontend && node --check server.mjs`
- `git diff --check`
- Commit/push and verify Railway deployment manifests include the configured watch patterns.

## 2026-05-30 Department select search fix plan

**Background**:

- User searched `서울시 보건환경연구원` in `/notes/` department/research-lab quick-create select and got no result.
- Current React select filters only the preloaded option list, and notes/schedules preload department targets with a low default limit.
- Search normalization is literal, so abbreviations such as `서울시` do not match stored names such as `서울특별시`.

**DB change required**: No.

- Existing `Department`/`Company` data and permissions are enough.
- No migrations are planned.

**Implementation scope**:

- Increase quick-create department target preload enough to cover normal CRM account lists without requiring exact first-page ordering.
- Make React searchable selects ignore spacing and match common Korean administrative aliases such as `서울시` ↔ `서울특별시`.
- Preserve permission scoping and department-only write rules.

**Validation plan**:

- Focused Django API test for department create option limit coverage.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- Railway frontend/backend deployment and production smoke.

## 2026-05-29 Department-only note/schedule support plan

**Background**:

- User wants quick sales notes and schedules to remain customer-first, but allow saving against a department/account when that department has no customer/contact yet.
- AI Workspace should be able to search customerless departments and answer about notes/memos left on those departments.
- Current React quick-create flows require `followupId`, `Schedule.followup` is non-null, and AI department lists are derived from existing `FollowUp` rows, so customerless departments are excluded.

**DB change required**: Yes.

- Add nullable `department` links to `History` and `Schedule`.
- Make `Schedule.followup` nullable so department-only schedules can exist.
- Backfill existing note/schedule department values from their current followup department.

**Implementation scope**:

- Add migration and model/index updates for department-linked notes and schedules.
- Extend notes and schedules JSON APIs to return department options, accept `departmentId`, and keep customer-linked behavior as the default.
- Keep manager write restrictions and user/company scoping intact.
- Make schedule/note detail/list payloads null-safe for department-only records.
- Include customerless departments, `DepartmentMemo`, department-linked notes, and department-linked schedules in AI Workspace summary/question context.
- Update React quick note, schedule list, and schedule calendar create forms with department selection and customer filtering.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\models.py reporting\tests.py`
- `python manage.py makemigrations --check --dry-run`
- Focused Django tests for department-only note/schedule create and AI customerless department context
- `python manage.py check`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `git diff --check`
- Railway backend/frontend deployment and production smoke for `/notes/`, `/schedules/`, `/schedules/calendar/`, and `/ai-workspace/`

## 2026-05-28 Railway DB high-volume mitigation plan

**Background**:

- User reported Railway database warning/error as `High Volume`.
- Production smoke endpoints are currently healthy, so the immediate risk looks like high database write/query volume rather than a total outage.
- Production currently has `SESSION_SAVE_EVERY_REQUEST = True`, which writes the Django session row on every authenticated API request. React pages make multiple API requests per navigation, so read-only usage can still create many DB writes.

**DB change required**: No.

- This is a Django runtime settings change only.
- No model fields or migrations are planned.

**Implementation scope**:

- Change production default `SESSION_SAVE_EVERY_REQUEST` to `False` while keeping `SESSION_COOKIE_AGE` at 30 days.
- Keep an environment variable escape hatch so it can be re-enabled explicitly if needed.
- Add a focused settings regression test and document the DB-volume reason in the operations runbook.

**Validation plan**:

- `python -m py_compile sales_project/settings_production.py reporting/tests.py`
- Focused Django settings test
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- production smoke after deploy

## 2026-05-28 React form focus guidance plan

**Background**:

- User reported that buttons like `담당자 추가` open a form/section elsewhere on the page without moving focus, making it hard to know where to continue.
- Several React CRM pages use inline create/edit panels below the action button or in a side panel.

**DB change required**: No.

- This is a frontend interaction improvement only.
- No model fields or migrations are planned.

**Implementation scope**:

- Add a shared React helper that scrolls an opened panel into view, focuses the first usable field, and briefly highlights the section.
- Apply it to inline create/edit panels for account/contact management, customer assets/service/calibration, notes, schedules, calendar editors, business cards, employees, document templates, and products.
- Keep existing forms, permissions, submit behavior, and routes unchanged.

**Validation plan**:

- `cd frontend; npx tsc --noEmit --pretty false`
- `cd frontend; npm run build`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

## 2026-05-28 Notes date-only next action display plan

**Background**:

- User reported `/notes/` showing `다음 액션 없음` together with a future date such as `6월 28일`.
- A note can have `next_action_date` even when the free-text `next_action` field is empty.
- The React table currently falls back to `다음 액션 없음` based only on the text field, so a scheduled follow-up date is visually contradicted.

**DB change required**: No.

- Existing `History.next_action` and `History.next_action_date` already represent the data.
- No model fields or migrations are planned.

**Implementation scope**:

- Add a display-only `nextActionDisplay` field to note API payloads.
- Keep raw `nextAction` unchanged so edit forms do not save fake text.
- Show `후속 예정` when a next-action date exists but text is empty.
- Use the display field in notes list/detail and compact customer note lists.
- Add focused tests for date-only next-action payloads.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\tests.py`
- Focused Django tests for `NotesSummaryApiTests`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `git diff --check`

## 2026-05-27 AI contact evidence strengthening plan

**Background**:

- User asked why the AI listed KOTITI as a currently-contacted customer without enough evidence; the hidden reason was a recent sent email.
- The AI workspace question context currently exposes recent email history separately, but the customer list mostly exposes stage/status fields, so the model can list customers by pipeline stage without explaining the source.

**DB change required**: No.

- This task strengthens AI question context, deterministic briefing behavior, prompt rules, and tests only.
- No model fields or migrations are planned.

**Implementation scope**:

- Add per-customer contact evidence to AI question context from recent email, schedule, sales note, quote/delivery signals, plus the pipeline/status fallback.
- Preserve CRM links for those evidence rows, including mailbox thread, customer, schedule, and note links.
- For "currently contacting / contact in progress customer list" questions, return a CRM-data-based briefing that lists customers with evidence instead of relying on model inference.
- Update AI prompt rules so any customer list must include why each customer was included and identify stage-only rows clearly.

**Validation plan**:

- Focused Django tests for AI contact evidence context and contact-progress answer behavior.
- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

## 2026-05-28 Empty department account detail unblock plan

**Background**:

- Production `/accounts/376/` shows "접근 가능한 부서/연구실 계정이 없습니다."
- The React account detail screen is also the place where a user adds the first 담당자 to a newly created 부서/연구실.
- Current backend account detail/write APIs require an accessible `FollowUp` representative before returning account data or accepting contact creation, so an empty `Department` account is impossible to open.

**DB change required**: No.

- Existing `Department.created_by`, `Company`, and `FollowUp.department` already model the account and future contacts.
- No migrations or model fields are planned.

**Implementation scope**:

- Allow account detail API to return an account-only payload for an accessible `Department` even when it has zero `FollowUp` contacts.
- Keep the payload compatible with the existing React customer detail screen by providing empty metrics, records, attachment lists, and disabled customer-only actions.
- Preserve authentication and scoping: admin can access all, manager/same-company scopes can read, and only admin or the department owner/existing account owner can manage.
- Allow account info update and first contact creation when the department is accessible and manageable, without requiring an existing representative contact.
- Add focused tests for empty account detail, first contact creation, read-only manager behavior, and other-company blocking.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\tests.py`
- Focused Django tests for `CustomersSummaryApiTests`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

## 2026-05-26 Remove customer quick create panel plan

**Background**:

- User asked to remove the `고객 빠른 등록` section from `/customers/?create=1` because it makes the customer list below harder to view.
- The React customers page currently opens the inline quick-create panel when the `create=1` query parameter is present and also exposes a top summary button for that panel.

**DB change required**: No.

- This task changes React route/query behavior, visible customer page actions, tests/checks, and docs only.
- No model fields or migrations are planned.

**Implementation scope**:

- Stop auto-opening the customer quick-create panel from `?create=1`.
- Remove the visible `새 고객 등록` summary button from the customers page.
- Remove the dashboard/route quick action that links to `/customers/?create=1`.
- Preserve customer list, filters, account detail, exports, permissions, and existing backend APIs.

**Validation plan**:

- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `python manage.py check`
- `git diff --check`
- Production smoke after push/deploy window.

## 2026-05-26 Hide quote base unit price column plan

**Background**:

- User asked whether `기준단가 가리기` can remove the whole column, not only blank the values.
- Quotation documents are generated from Excel templates and then optionally converted to PDF, so hiding the column in the XLSX before conversion will affect both Excel and PDF output.

**DB change required**: No.

- This task changes XLSX template post-processing, tests, and docs only.
- No model fields or migrations are planned.

**Implementation scope**:

- Detect worksheet columns containing `{{품목N_기준단가}}` template tokens.
- When quotation `hide_base_unit_price` is enabled, mark those columns hidden in the generated XLSX before Excel download or PDF conversion.
- Preserve the existing value-blanking behavior as a fallback for templates that are not column-structured.
- Keep transaction statements, delivery notes, permissions, and calculations unchanged.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\tests.py`
- Focused Django tests for XLSX base-unit-price column hiding and existing preview behavior.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- Production smoke after Railway deployment.

## 2026-05-26 Quote base unit price hide option plan

**Background**:

- User asked for a `기준단가 가리기` option when creating quotation documents.
- When checked, the base/standard unit price should not appear in quotation PDF or Excel output.
- Existing document generation already exposes `품목N_기준단가` and preview `baseUnitPrice`, so this can be handled as a generation-time option.

**DB change required**: No.

- This task changes React document controls, API request parameters, document variable mapping, tests, and docs only.
- No model fields or migrations are planned.

**Implementation scope**:

- Add a quotation-only `기준단가 가리기` checkbox in the React schedule document download panel.
- Send the option to both document preview and PDF/XLSX generation requests.
- For quotation documents with the option enabled, blank `품목N_기준단가` and hide `baseUnitPrice` in preview payloads while preserving quote price, discount price, totals, VAT, and quote-group behavior.
- Keep transaction statement and delivery note document output unchanged.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\tests.py`
- Focused Django tests for document preview base unit price hiding.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- Production smoke after Railway deployment for schedule detail document APIs.
- `git diff --check`

## 2026-05-26 AI briefing CRM record links plan

**Background**:

- User asked that when AI briefing mentions quotes, deliveries, meetings, and similar CRM records, it should also provide the relevant link.
- AI Workspace and schedule briefing already return structured evidence, but question contexts and fallback evidence do not consistently carry React CRM links.
- React evidence blocks currently render label/value text only, so even linked evidence is not visible as a clickable target.

**DB change required**: No.

- This task only changes AI context payloads, answer/evidence normalization, React rendering, tests, and docs.
- No model fields or migrations are planned.

**Implementation scope**:

- Add link metadata to AI Workspace question context for recent notes, schedules, quote records, delivery records, delivery payment split rows, and schedule briefing scope/evidence.
- Preserve `href` and optional link label fields through AI evidence normalization and saved question logs.
- Instruct the briefing prompt to include evidence links when citing CRM quote, delivery, meeting, schedule, or note records.
- Render evidence links in the AI Workspace question answer, question history detail, and schedule briefing panel.
- Keep briefing-only behavior, nano model selection, permissions, and `/reporting/*` APIs unchanged.

**Validation plan**:

- `python -m py_compile ai_chat\services.py reporting\views.py reporting\tests.py`
- Focused Django tests for AI evidence link preservation and CRM context links.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- Production smoke after Railway deployment for `/ai-workspace/` and schedule/AI protected APIs.
- `git diff --check`

## 2026-05-26 Remove receivables unregistered state plan

**Background**:

- User clarified there should be no `미등록` state in `외상고객`.
- Every non-prepayment delivered item should start as an outstanding receivable/customer item.
- Only card payment and settlement should remove an item from outstanding receivables.

**DB change required**: No.

- This task changes API default classification, React filters/controls, tests, and docs only.
- Existing `DeliveryItem.tax_invoice_issued` values remain for backward compatibility, but the receivables API treats eligible delivered items as receivable-managed by default.

**Implementation scope**:

- Remove the `unregistered` API status/filter option.
- Treat every non-prepayment, non-card, non-settled delivered item as `외상 진행중`.
- Remove the separate `외상` checkbox column from `/receivables/`; users should only change `카드` and `수금`.
- Keep 선결제 exclusion and mutation blocking intact.
- Avoid showing `외상 미등록` in React delivery-item status text.

**Validation plan**:

- `python -m py_compile reporting\api\receivables.py reporting\tests.py`
- `python manage.py test reporting.tests.ReceivablesApiTests --verbosity=2`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- Production smoke after Railway deployment for `/receivables/` and protected APIs.
- `git diff --check`

## 2026-05-26 Receivables status update 500 hotfix plan

**Background**:

- User reported `Receivable item update unavailable: 500` when changing a receivable item to card payment or settled from production `/receivables/`.
- Railway logs show PostgreSQL raised `FOR UPDATE cannot be applied to the nullable side of an outer join` in `receivable_item_status_api`.
- The API locks a `DeliveryItem` with `select_for_update()` while also using `select_related()` across nullable `schedule` and `history` relationships.

**DB change required**: No.

- This is an API query-shape fix only.
- No model fields or migrations are planned.

**Implementation scope**:

- Lock only the target `DeliveryItem` row during status mutation.
- Read related schedule/history data lazily after the item lock instead of joining nullable relations in the `FOR UPDATE` query.
- Add a regression test that status updates succeed and the first DeliveryItem lookup query does not join nullable relations.
- Preserve the prepayment exclusion and mutation block added in the previous task.

**Validation plan**:

- `python -m py_compile reporting\api\receivables.py reporting\tests.py`
- `python manage.py test reporting.tests.ReceivablesApiTests --verbosity=2`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- Deploy to Railway and verify production smoke plus `/receivables/` update behavior where possible.

## 2026-05-26 Exclude prepayment deliveries from receivables plan

**Background**:

- User clarified that prepayment deliveries must not be treated as receivables.
- The `/receivables/` API currently starts from delivered `DeliveryItem` rows and filters by receivable/card/settlement flags, so prepayment-deduction schedules can be counted if an old invoice/receivable flag is set.
- Prepayment delivery status is already represented structurally by `Schedule.use_prepayment`, `Schedule.prepayment`, `Schedule.prepayment_amount`, `Schedule.delivery_payment_type`, `Schedule.delivery_payment_status`, and `PrepaymentUsage`.

**DB change required**: No.

- This task changes API filtering, direct mutation guardrails, labels, tests, and docs only.
- No model fields or migrations are planned.

**Implementation scope**:

- Exclude schedule-linked and history-linked prepayment-deduction delivery items from the `외상고객` list, summary, customer rollups, and all status filters.
- Reject direct receivable status updates for prepayment-deduction delivery items even if a stale item update URL is called.
- Keep normal non-prepayment receivable/card/settled behavior unchanged.
- Clarify the React filter label so “all” means all receivable-management 대상, not all delivery items including prepayment.

**Validation plan**:

- `python -m py_compile reporting\api\receivables.py reporting\tests.py`
- Focused Django tests for receivables listing, prepayment exclusion, direct mutation guardrail, and existing permission/status behavior.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- Production smoke after Railway deployment for `/receivables/` and protected APIs.
- `git diff --check`

## 2026-05-25 AI nano briefing-only conversion plan

**Background**:

- User asked to change the current AI mini usage to nano.
- User clarified that AI should now be a briefing-only tool, not a creative, strategy, email/script, or draft-generation tool.
- Existing AI Workspace question prompts still present AI as a CRM strategy architect and allow prompt/email/artifact generation.
- Schedule detail and weekly-report screens still expose AI draft-style actions.

**DB change required**: No.

- This task changes model defaults, API behavior, prompts, React copy/controls, tests, and docs only.
- No model fields or migrations are planned.

**Implementation scope**:

- Change shared CRM AI model defaults and React question choices from `gpt-5.4-mini` to `gpt-5.4-nano`.
- Replace AI Workspace strategy prompt/rules with CRM-data briefing-only rules.
- Disable creative/action draft APIs and remove user-visible AI draft controls where the React screen exposes them.
- Convert schedule AI wording/output to a CRM briefing and stop providing note/mail drafts from that flow.
- Keep authentication, `can_use_ai` permission checks, `/reporting/*` API routes, and stored AI question history compatibility intact.
- Keep weekly report manual editing and schedule note creation available without AI drafting.

**Validation plan**:

- `python -m py_compile ai_chat\services.py reporting\views.py reporting\tests.py`
- Focused Django tests for AI permissions, AI Workspace summary/question, schedule AI briefing, and disabled draft APIs.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && node --check server.mjs`
- `cd frontend && npm run build`
- Local browser smoke for `/ai-workspace/` where feasible.
- Production smoke after Railway deployment for protected AI APIs and React route.
- `git diff --check`

## 2026-05-25 Credit customer receivables menu plan

**Background**:

- User wants all current scattered tax-invoice input/check controls removed from existing screens.
- Going forward, tax-invoice and card-payment checks/cancellations must be possible only from one React menu named `외상고객`.
- This is not real tax-invoice issuance. The purpose is operational receivables/credit-customer tracking.
- Credit must be trackable per delivery item, even when multiple items belong to the same transaction statement.
- The screen must show total outstanding credit, sortable credit-customer/item lists, and allow marking items paid when customers settle credit.

**DB change required**: Yes.

- `DeliveryItem.tax_invoice_issued` already exists and will be reused as the per-item `세금계산서/외상 등록` flag.
- Add per-item card-payment and settlement fields to `DeliveryItem` so the `외상고객` page can track card collection and paid/cancelled status without treating old invoice flags as real issuance.
- No customer, schedule, history, or prepayment schema changes are planned.

**Implementation scope**:

- Add Django receivables APIs for summary, sortable customer/item lists, and per-delivery-item status updates.
- Add React `/receivables/` page and left navigation item labeled `외상고객`.
- Add `/reporting/receivables/` compatibility redirect to React.
- Remove/hide schedule detail tax-invoice toggle and delivery-item edit checkbox from existing React screens.
- Make legacy tax-invoice mutation endpoints return `410 Gone` with a message pointing users to `외상고객`.
- Preserve read-only historical tax-invoice fields for compatibility and display where needed.
- Keep file/Excel/prepayment/schedule APIs and authentication/authorization behavior intact.

**Validation plan**:

- `python -m py_compile reporting\api\receivables.py reporting\urls.py reporting\views.py reporting\tests.py`
- `python manage.py makemigrations --check --dry-run` before schema edits, then create migration and re-run.
- Focused Django tests for receivables API listing/update permissions and disabled legacy tax-invoice endpoints.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && node --check server.mjs`
- `cd frontend && npm run build`
- Production smoke after Railway deployment plus manual authenticated `/receivables/` test.
- `git diff --check`

## 2026-05-25 React menu/navigation speed improvement plan

**Background**:

- User reported that opening each menu or refreshing pages feels significantly slow in production.
- The current React sidebar navigation uses plain document links, so top-level CRM menu clicks trigger a full browser navigation and reload the frontend shell.
- The frontend production static server sets long-lived cache headers for hashed assets, but it does not compress JS/CSS/HTML responses when the browser requests gzip/Brotli.
- Previous performance work reduced backend/API load, so this task focuses on the frontend runtime path users feel during menu movement and refresh.

**DB change required**: No.

- This task changes React navigation handling, frontend static-file delivery, smoke checks, and docs only.
- No model, migration, or data changes are planned.

**Implementation scope**:

- Convert left CRM sidebar menu clicks for same-origin React routes into lightweight client-side navigation with `history.pushState`, while preserving normal browser behavior for modified clicks, downloads, Django legacy/auth routes, API/media/static paths, and external links.
- Teach `App.tsx` to re-render when the sidebar changes the URL or the user uses browser back/forward, so route detection and page loading follow the updated path.
- Add gzip/Brotli compression to the Node frontend server for compressible static assets such as HTML, JS, CSS, JSON, SVG, and text.
- Extend production smoke to verify frontend static asset compression as well as cache headers.
- Update `AGENT_REPORT.md` with validation, deployment status, and a manual production speed test process.

**Validation plan**:

- `python -m py_compile scripts\post_deploy_smoke.py`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && node --check server.mjs`
- `cd frontend && npm run build`
- Local frontend server static compression smoke.
- Production post-deploy smoke with cache/compression assertions.
- `git diff --check`

## 2026-05-25 Remove forbidden data-cleanup and downloads menus plan

**Background**:

- User explicitly stated that `/data-cleanup/` and `/downloads/` must never exist as menus and asked to remove them entirely.
- These routes are currently exposed through React routing/navigation, frontend legacy redirect mapping, and production smoke route checks.
- Backend file/download APIs and account cleanup APIs may still be used by existing buttons, reports, exports, and admin workflows, but the standalone React menu pages must not be available.

**DB change required**: No.

- This task removes frontend menu/page route exposure and updates checks/docs only.
- No model, migration, or data changes are planned.

**Implementation scope**:

- Remove `/data-cleanup/` and `/downloads/` from React view detection, lazy page rendering, navigation metadata, and secondary dashboard links.
- Remove frontend legacy redirects from `/reporting/data-cleanup/` and `/reporting/downloads/` to those React pages.
- Make direct frontend access to `/data-cleanup/` and `/downloads/` fall through to the standard not-found experience instead of rendering CRM tool pages.
- Keep backend protected APIs and existing report/download endpoints intact where other legitimate screens depend on them.
- Update production smoke route/API lists so the removed pages are not treated as expected public React routes.
- Record the removal and manual verification steps in `AGENT_REPORT.md`.

**Validation plan**:

- `python -m py_compile scripts\post_deploy_smoke.py reporting\urls.py reporting\tests.py`
- Focused Django redirect/navigation tests that referenced these legacy routes.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- Production smoke after Railway deployment plus manual checks that `/data-cleanup/` and `/downloads/` no longer render those menu pages.
- `git diff --check`

## 2026-05-25 React full replacement Z-step legacy retirement and final transition plan

**Background**:

- User asked to complete the legacy-removal/final-transition step so user-facing CRM screens are React-only and Django remains login/auth/API/file/admin backend plus intentionally retained helper screens.
- Most migrated `/reporting/*` template routes already redirect authenticated GET/HEAD requests to React, but `/reporting/weekly-reports/*` still renders Django templates directly even though React weekly-report pages and APIs exist.
- Template deletion needs to be split into auditable PR-sized units with reference-search evidence, redirect/410 policy, backup/rollback steps, deployment smoke, and manual production verification.

**DB change required**: No.

- This task changes URL routing, retirement policy helpers, docs, and tests.
- No model fields, migrations, or data changes are planned.

**Implementation scope**:

- Define a documented legacy template retirement map and minimal retained Django-template set.
- Add a final-transition helper for parity-complete legacy routes: authenticated GET/HEAD redirects to React; non-GET legacy form actions return `410 Gone` with the React target so users must use the React API-backed flow.
- Convert weekly-report legacy template routes to the final-transition policy as the first deletion unit.
- Delete weekly-report Django templates only after URL references no longer render them.
- Keep weekly-report JSON APIs, load-schedules API, AI draft API, manager-comment API, and permission checks unchanged for React.
- Update README and the operations runbook with candidate groups, redirect/410/404 policy, backup/restore checks, deletion-PR sequencing, deploy smoke, and manual verification.
- Update tests from legacy template rendering expectations to React redirect/410 expectations.

**Validation plan**:

- `python -m py_compile reporting\react_redirects.py reporting\urls.py reporting\tests.py`
- Focused Django tests for weekly-report legacy redirects/retired form actions and weekly-report React APIs.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- Production smoke after Railway deployment for `/weekly-reports/`, `/reporting/weekly-reports/`, protected weekly-report APIs, and representative existing routes.
- `git diff --check`

## 2026-05-25 React full replacement Y-step performance and operations optimization plan

**Background**:

- User asked to complete performance/operations optimization so the React migration does not slow down the CRM or increase Railway operating cost.
- `frontend/src/App.tsx` still imports several heavy page modules eagerly and also loads pipeline data for almost every non-dashboard route.
- Reports/customers/assets APIs already have pagination and some indexes, but reports still performs per-user/per-customer aggregate queries and several high-traffic model orderings need explicit composite indexes.
- The frontend static server already separates HTML and hashed asset cache policy, and backend error webhook logging exists for `ERROR_ALERT_WEBHOOK_URL`.

**DB change required**: Yes.

- Add focused composite indexes for the high-traffic React list/report paths: follow-up updated ordering, history by follow-up/date and next-action review queue, schedule upcoming-by-followup, asset filtered ordering, service-case asset timeline, and prepayment user/status/date ordering.
- No model fields or data-shape migrations are planned.

**Implementation scope**:

- Add React route code splitting for already extracted page modules and wrap lazy CRM page rendering with a consistent loading fallback.
- Reduce `App.tsx` eager page imports and avoid loading pipeline data on unrelated routes such as customers, reports, downloads, data-cleanup, assets, services, mail, profile, and AI.
- Optimize reports summary aggregates by batching per-user activity counts, active follow-up counts, overdue counts, customer last-activity metadata, and pipeline stage counts.
- Tighten the asset work-queue calibration query so it loads only the latest calibration per asset instead of scanning every calibration record in scope.
- Add model indexes matching the large reports/customers/assets/prepayments query patterns.
- Extend post-deploy smoke checks to verify frontend HTML/static asset cache headers.
- Add frontend proxy/server operational error logging with optional webhook alerts, without logging cookies, headers, request bodies, or query strings.
- Check Railway deployment/runtime status from the available CLI and document any CPU/RAM/egress visibility limits.

**Validation plan**:

- `python -m py_compile scripts\post_deploy_smoke.py`
- `python manage.py makemigrations --check --dry-run` before DB edits, then create the focused index migration and re-run checks.
- Focused Django tests for reports/customers/assets API behavior plus migration state.
- `python manage.py check`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- Railway CLI status/deployment check where available.
- Production post-deploy smoke with cache-header assertions.
- `git diff --check`

## 2026-05-25 React full replacement X-step test and QA expansion plan

**Background**:

- User asked to expand tests/QA so regressions after React replacement are blocked by automated tests.
- A Playwright harness already exists under `frontend/e2e`, with deterministic Django seed data and local Django/Vite web servers.
- Current coverage exercises customer/account detail, reports, prepayments, cleanup preview, Excel download permissions, and basic salesman/manager/admin export behavior.
- The post-deploy smoke script currently checks health, login, dashboard shell, and one protected reports API.

**DB change required**: No.

- This task changes test files, seed metadata only if needed, and smoke automation.
- No model fields or migrations are planned.
- The E2E seed command remains local/test-only and refuses production-like environments by default.

**Implementation scope**:

- Run the existing Playwright E2E suite and stabilize any failing selectors or seed assumptions.
- Add role-permission E2E coverage for salesman, manager, and admin navigation/API capabilities beyond Excel-only checks.
- Keep the core E2E scenarios focused on customer detail, account detail, reports, prepayments, cleanup preview, and Excel download.
- Strengthen `scripts/post_deploy_smoke.py` so production smoke checks representative React routes and protected domain APIs, not only the dashboard/reports API.
- Document the QA workflow and manual server validation steps in `AGENT_REPORT.md`.

**Validation plan**:

- `python -m py_compile scripts\post_deploy_smoke.py reporting\management\commands\seed_e2e_data.py`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `$env:E2E_SQLITE_DATABASE="output/e2e/e2e.sqlite3"; python manage.py seed_e2e_data --output output/e2e/seed.json`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npx playwright test`
- `python scripts\post_deploy_smoke.py --backend-url https://web-production-8a820.up.railway.app --frontend-url https://sales-note-frontend-production.up.railway.app`
- `git diff --check`

## 2026-05-25 React full replacement W-step Django view/service layer cleanup plan

**Background**:

- User asked to clean the Django view/service layer so Django acts as the API and business-logic server, not the CRM page renderer.
- `reporting/views.py` remains very large and still contains mixed legacy pages, JSON APIs, Excel exports, AI logic, and helper code.
- Reports/data-quality APIs are already partially split into `reporting/api/reports.py`, and a shared ledger implementation exists in `reporting/account_ledger.py`.

**DB change required**: No.

- This task is Python module organization and service-layer routing only.
- No model fields or migrations are planned.

**Implementation scope**:

- Add domain API modules for accounts/customers, assets/services, prepayments, and AI workspace.
- Physically split the prepayment legacy/API/Excel block out of `reporting/views.py` into `reporting/api/prepayments.py`.
- Route account/customer, reports, prepayment, asset/service, and AI JSON/API endpoints through `reporting.api.*` modules using `lazy_view`.
- Introduce `reporting/services/account_ledger.py` as the canonical account ledger service namespace and update reports, customer detail, AI services, tests, and seed fixtures to import through it.
- Keep backward-compatible behavior and URL names unchanged.
- Preserve existing Django templates and legacy redirect fallbacks while React remains the CRM UI.
- Use the existing shared account ledger fixture and focused regression tests to confirm customer detail, reports, Excel, and AI continue to share the same calculation contract.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\urls.py reporting\api\*.py reporting\services\*.py ai_chat\services.py reporting\tests.py`
- Focused Django tests for account ledger consistency, prepayment APIs, account/customer APIs, reports API/XLSX, asset APIs, and AI workspace protected endpoints.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- Local anonymous API smoke for `/reporting/api/customers/`, `/reports/`, `/prepayments/`, `/customer-assets/`, `/ai-workspace/`.
- Production smoke after Railway deployment.
- `git diff --check`

## 2026-05-25 React full replacement V-step API layer modularization plan

**Background**:

- User asked to split the frontend API layer by domain and clean common fetch/CSRF/login/error handling.
- `frontend/src/api.ts` is still a large mixed API surface while some newer domains already live under `frontend/src/api/`.
- React screens currently import most domain APIs from the central barrel, which makes account, report, prepayment, asset, and AI contracts harder to maintain independently.

**DB change required**: No.

- This task only changes TypeScript API organization and frontend imports.
- Existing Django JSON/API response contracts remain unchanged.

**Implementation scope**:

- Turn `frontend/src/api.ts` into a compatibility barrel and move the legacy mixed implementation to `frontend/src/api/legacy.ts`.
- Add stable domain entry modules for accounts, assets, prepayments, and AI while preserving existing named exports for backward compatibility.
- Keep reports, downloads, and account cleanup domain modules as first-class exports.
- Add shared JSON fetch helpers for content-type validation, login redirect handling, CSRF headers, and consistent error messages.
- Update React screens touched by these domains to import from domain modules instead of the central mixed API where practical.
- Preserve old `from './api'` imports through the barrel so API response compatibility and incremental migration are safe.

**Validation plan**:

- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- Focused Django/API smoke for protected reports/customers/prepayments/assets/AI endpoints.
- Browser/local smoke for `/customers/`, `/reports/`, `/prepayments/`, `/assets/`, `/ai-workspace/`, and `/downloads/` anonymous/login routing.
- `git diff --check`

## 2026-05-25 React full replacement U-step file/excel/download commonization plan

**Background**:

- User asked to complete React full replacement item U for files, Excel, downloads, and common attachment controls.
- Django already owns the protected file, generated document, Excel/CSV export, Gmail attachment, asset service report, and calibration certificate endpoints.
- React currently uses several download buttons and three separate attachment UIs for notes, schedules, and tasks.

**DB change required**: No.

- Existing `HistoryFile`, `ScheduleFile`, `TodoAttachment`, document, product, report, prepayment, asset, and mailbox models support this scope.
- No model fields or migrations are planned.

**Implementation scope**:

- Add an authenticated download registry API listing all known download/export routes, including parameterized routes, auth/role policy, scope labels, expected filename patterns, streaming/large-download notes, and React entry points.
- Add a React `/downloads/` page that shows download URLs by business area, displays range and expected filename before the user downloads, and keeps Django as the actual file/Excel handler.
- Add `/reporting/downloads/` legacy GET/HEAD routing and navigation entry to the React download hub.
- Preserve existing protected Django download endpoints and add focused regression tests for registry auth plus representative anonymous/unauthorized download blocking.
- Extract a shared React `AttachmentManager` component and use it for note, schedule, task, and customer attachment lists without changing backend upload/delete endpoints.
- Keep upload/download/delete actions using existing Django APIs, CSRF/session handling, and permission checks.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\file_views.py reporting\urls.py reporting\tests.py`
- Focused Django tests for download registry/navigation and representative protected file/download endpoints.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- Browser/local smoke for `/downloads/`, `/reporting/downloads/`, protected `/reporting/api/downloads/`, and React attachment sections.
- `git diff --check`

## 2026-05-25 React full replacement T-step data cleanup tools plan

**Background**:

- User asked to complete React full replacement item T for data quality and cleanup tools.
- Existing backend already detects duplicate account/contact candidates in the reports API, stores manual hold/dismiss decisions in `AccountCleanupDecision`, records execution logs in `AccountCleanupAuditLog`, and exposes department/contact merge dry-run/execute APIs.
- Existing React reports page surfaces cleanup candidates, but the workflow is not yet a dedicated inspection/execution/audit screen.

**DB change required**: No.

- Existing `AccountCleanupDecision` and `AccountCleanupAuditLog` models support hold/dismiss, dry-run, limited admin execution, and audit history.
- No model fields or migrations are planned.

**Implementation scope**:

- Add a dedicated React `/data-cleanup/` screen for data quality operations.
- Reuse the reports summary API with a larger cleanup candidate/history limit for the dedicated cleanup screen.
- Add React API clients for department merge dry-run/execute and FollowUp/contact merge dry-run/execute.
- Show account cleanup candidate lists with direct cleanup preview links.
- Let users manually hold, dismiss, and restore cleanup candidates from React.
- Connect duplicate account candidates to the Department merge dry-run API and duplicate contact candidates to the FollowUp/contact merge dry-run API.
- Show the dry-run transfer plan, warnings, required confirmation text, and admin-only execution control in React.
- Show recent cleanup audit/decision history in React and allow decision restore where applicable.
- Add `/data-cleanup/` to navigation and route handling while preserving `/reports/` cleanup links.
- Add focused tests for data cleanup navigation and API payload limits plus existing cleanup API coverage.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\api\reports.py reporting\urls.py reporting\tests.py`
- `python manage.py test reporting.tests.ReactNavigationApiTests reporting.tests.ReactReportsProfileBusinessCardApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- Production smoke for `/data-cleanup/`, `/reporting/data-cleanup/`, protected reports API with cleanup limits, cleanup preview links, and protected dry-run APIs.
- `git diff --check`

## 2026-05-25 React full replacement S-step profile/settings replacement plan

**Background**:

- User asked to complete React full replacement item S for profile and personal settings.
- React already owns `/profile/` and existing profile JSON APIs support profile lookup/update, password change, and email disconnect.
- Remaining full-replacement gaps are legacy `/reporting/profile/` and `/reporting/profile/edit/` template entry points, IMAP connect still opening a Django template, and OAuth/IMAP flows redirecting back to Django profile screens.

**DB change required**: No.

- Existing `User`, `UserProfile`, Gmail token fields, and IMAP/SMTP fields support this scope.
- No model fields or migrations are planned.

**Implementation scope**:

- Keep `/profile/` as the canonical React personal settings screen.
- Redirect authenticated GET/HEAD legacy profile/edit and IMAP/Gmail disconnect URLs to React profile while preserving POST fallback behavior where legacy endpoints still mutate state.
- Add a profile IMAP JSON API for connect/save and connection tests so users can complete company email settings from React.
- Extend the React profile page with an IMAP/company-email connection panel while preserving Gmail OAuth connect/disconnect behavior.
- Keep password change, profile update, and email disconnect on existing protected APIs.
- Remove profile from React fallback metadata so personal settings no longer rely on a Django template.
- Add focused tests for profile legacy redirects, profile API links, IMAP connect API save/test behavior, and manager email-connection restriction.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\gmail_views.py reporting\urls.py reporting\tests.py`
- `python manage.py test reporting.tests.CoreCrmLegacyRedirectTests reporting.tests.ReactReportsProfileBusinessCardApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- Local/production smoke for `/profile/`, `/reporting/profile/`, `/reporting/profile/edit/`, `/reporting/imap/connect/`, profile update, password change, IMAP save/test, Gmail OAuth entry, and disconnect.
- `git diff --check`

## 2026-05-25 React full replacement R-step product/document-template replacement plan

**Background**:

- User asked to complete React full replacement item R for product management and document-template management.
- React already owns `/products/` and `/documents/`, and Django already exposes JSON APIs for product list/save/bulk delete/reference replacement/export and document-template list/create/update/delete/default-toggle.
- Remaining full-replacement gaps are legacy `/reporting/products/*` GET pages still opening Django templates, visible product Django edit fallback links, actual product XLSX upload from React, and explicit legacy/default-route regression coverage.

**DB change required**: No.

- Existing `Product`, `DocumentTemplate`, and `DocumentGenerationLog` models support this scope.
- No model fields or migrations are planned.

**Implementation scope**:

- Keep `/products/` as the canonical React product-management screen.
- Redirect authenticated GET/HEAD legacy product list/create/edit/delete URLs to React equivalents while preserving POST fallback routes and existing bulk JSON compatibility.
- Add a protected product XLSX import API that parses uploaded workbook rows into the same product upsert service used by the React paste flow.
- Add a React product XLSX upload control that uses the new API and reloads the product list without changing existing paste, search, edit, delete, replacement, or export behavior.
- Remove visible Django product edit fallback links from React rows.
- Keep `/documents/` as the canonical React document-template screen and preserve template upload/download/default-toggle APIs.
- Redirect authenticated GET/HEAD legacy document-template default-toggle URL to React, preserving POST fallback behavior.
- Add focused tests for product legacy redirects, product XLSX import/export protection and mutation permissions, manager read-only scope, document-template legacy redirects/default toggle, and existing document-template role policy.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\urls.py reporting\tests.py`
- `python manage.py test reporting.tests.CoreCrmLegacyRedirectTests reporting.tests.DocumentTemplatesReactApiTests reporting.tests.ProductManagementReactApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- Local/production smoke for `/products/`, `/documents/`, product/document legacy redirects, product XLSX import/export login protection, and protected mutation APIs.
- `git diff --check`

## 2026-05-25 React full replacement Q-step mail/business-card/AI workspace replacement plan

**Background**:

- User asked to complete React full replacement item Q for mailbox, business cards, and AI Workspace.
- React already owns `/mailbox/`, `/mailbox/thread/<id>/`, `/mailbox/scheduled/<id>/`, `/mailbox/business-cards/`, `/ai-workspace/`, and `/ai-workspace/questions/<id>/` UI surfaces.
- Django still exposes legacy template routes for mailbox compose/list/thread/reply and business-card CRUD.
- User previously requested AI question/answer history lists to show only the question text; answers should be visible only from the detail view.

**DB change required**: No.

- Existing email, scheduled email, business card, AI question log, AI feedback, and AI memory models/APIs support this replacement scope.
- No model fields or migrations are planned.

**Implementation scope**:

- Keep mailbox list/detail/reply/compose/scheduled-send workflows in React using the existing `/reporting/api/mailbox/*` APIs.
- Keep business-card management in React using `/reporting/api/business-cards/*`.
- Redirect authenticated GET/HEAD legacy mailbox and business-card template URLs to React equivalents, while preserving POST fallback endpoints during transition.
- Remove visible Django fallback links from React mail/business-card metadata and API fallbacks where they are no longer needed.
- Ensure the AI question history list renders question text and metadata only; keep full answers available from `/ai-workspace/questions/<id>/`.
- Confirm AI Workspace APIs and tests are using the shared common account-ledger data source for delivery/prepayment split logic.
- Add focused tests for legacy mail/business-card redirects, protected React APIs, AI question-history payload/detail behavior, and common-ledger source guardrails.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\gmail_views.py reporting\urls.py reporting\tests.py`
- `python manage.py test reporting.tests.MailboxReactReplacementTests reporting.tests.BusinessCardReactReplacementTests reporting.tests.AIWorkspaceReactReplacementTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- Local/production smoke for `/mailbox/`, `/mailbox/thread/<id>/`, `/mailbox/business-cards/`, `/ai-workspace/`, `/ai-workspace/questions/<id>/`, legacy redirects, and protected APIs.
- `git diff --check`

## 2026-05-25 React full replacement P-step user/employee management plan

**Background**:

- User asked to complete React full replacement item P for admin user management and manager employee management.
- Current React `/employees/` exists only as a manager employee list and still links create/edit actions to Django templates.
- Admin navigation currently points to legacy `/reporting/users/` instead of a React user-management screen.
- Existing Django templates support admin user list/create/edit/toggle/delete and manager same-company employee list/create/edit.

**DB change required**: No.

- Existing Django `User`, `UserProfile`, and `UserCompany` models already support role, company, active status, Excel permission, AI permission, and created-by audit fields.
- No model fields or migrations are planned.

**Implementation scope**:

- Make React `/employees/` the canonical user/employee management screen for both admin and manager.
- Extend the employees JSON API to support:
  - admin listing all users with company/role/status/search filters
  - manager listing same-company manager/salesman users only
  - permission metadata that defines what each role can create, edit, deactivate, and change
- Add JSON mutation APIs for employee create/update and active-status toggle.
- Keep manager scope limited to same-company users; manager can create salesman accounts only and cannot change role, company, or AI permission.
- Keep admin scope global; admin can create/update users, assign company/role, set Excel/AI permissions, change password, and activate/deactivate non-self users.
- Avoid hard delete in React for this phase; use activation status for operational safety.
- Remove visible Django fallback links from the React employee page and route metadata.
- Redirect authenticated GET/HEAD legacy admin and manager user-management URLs to React `/employees/`, while preserving POST fallback routes during transition.
- Add focused tests for admin global list/create/update/toggle, manager same-company scoping, manager mutation restrictions, salesman blocking, and legacy redirects.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\urls.py reporting\tests.py`
- `python manage.py test reporting.tests.ReactNavigationApiTests reporting.tests.EmployeeManagementApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- Local/production smoke for `/employees/`, `/reporting/users/`, `/reporting/manager/users/`, and protected employee APIs.
- `git diff --check`

## 2026-05-25 React full replacement O-step tasks/comments/delegation plan

**Background**:

- User asked to complete React full replacement item O for personal tasks, manager task assignment, comments, delegation, status/deadline flow, and role policy.
- The `todos` Django app remains the canonical backend for `Todo`, `TodoAttachment`, and `TodoLog`, while React already has `/tasks/`, `/tasks/manager/`, and `/tasks/<id>/`.
- Current React task screens still expose visible Django fallback links, and task detail has attachments/status/edit but no dedicated comment-submit flow.
- Legacy `/todos/*` GET pages can still open Django templates.

**DB change required**: No.

- Existing `TodoLog.ActionType.COMMENTED` is enough for task comments/audit entries.
- No model fields or migrations are planned.

**Implementation scope**:

- Keep React `/tasks/`, `/tasks/manager/`, and `/tasks/<id>/` as the user-facing task collaboration surfaces.
- Add a task comment JSON API that writes `TodoLog(COMMENTED)` entries and returns the refreshed React task detail payload.
- Add React task-detail comment composer and comment list while preserving the existing audit/status log.
- Keep manager read-only for core sales data, but allow manager task assignment, status handling for tasks they assigned, attachments, and comments.
- Preserve current admin policy: admin keeps user-management capability and personal task access, while manager-only task assignment remains manager scoped unless explicitly expanded later.
- Remove visible Django task links from React task cards/list/detail/manager surfaces.
- Redirect authenticated GET/HEAD legacy `/todos/*` task screens to React equivalents while preserving existing POST fallback routes and legacy HTMX/API compatibility.
- Add focused tests for comment permission/scope, manager comment without core-sales mutation rights, and legacy task redirects.

**Validation plan**:

- `python -m py_compile todos\views.py todos\urls.py reporting\urls.py todos\tests.py`
- `python manage.py test todos.tests.ReactTasksApiTests reporting.tests.NavigationApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- Local/production smoke for `/tasks/`, `/tasks/manager/`, `/tasks/<id>/`, `/todos/` redirects, task comment API, and protected task APIs.
- `git diff --check`

## 2026-05-25 React full replacement N-step asset/service/calibration replacement plan

**Background**:

- User asked to complete React full replacement item N for `/assets/`, `/services/`, A/S, and calibration workflows.
- `CustomerAsset`, `ServiceCase`, and `CalibrationRecord` models and React `/assets/` and `/services/` pages already exist.
- Existing React asset creation is account-aware, but the create panel can auto-select the first account/contact, which is risky for operations.
- Direct links from `/services/` to `/assets/?asset=<id>` should reliably open the selected asset drawer even when the asset is outside the current filtered/first-page result.
- Service report download permission should match the same service-case visibility rules used by the React service list.

**DB change required**: No.

- Existing `CustomerAsset.company`, `CustomerAsset.department`, optional `CustomerAsset.primary_followup`, `ServiceCase.asset`, and `CalibrationRecord.asset` support account-based operation.
- No model fields or migrations are planned.

**Implementation scope**:

- Keep `/assets/` as the canonical React 장비/A/S/교정 operation screen and `/services/` as the service ledger list.
- Make asset registration explicitly account-first: no default first-account selection, no automatic contact selection in React.
- Treat the asset 담당자 as auxiliary: leave `CustomerAsset.primary_followup` empty on account-first create unless the user explicitly chooses a contact.
- Improve account autocomplete ranking for exact/start-with matches on company, department, and contact fields.
- Let `/assets/?asset=<id>` load the selected asset into the drawer even if it is outside the active filter result or initial 120 rows, while preserving filter metrics.
- Keep asset edit/status change, A/S create/update/report upload, calibration create/update/certificate upload flows in React.
- Keep service report/certificate download routes protected by Django auth and scope checks; align service report download scope with `/services/` list visibility.
- Add focused tests for no-contact account-first creation, selected asset include-by-ID, account search ranking, and service report scoped download parity.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\urls.py reporting\tests.py`
- `python manage.py test reporting.tests.CustomersSummaryApiTests reporting.tests.ServiceCasesSummaryApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- Local/production smoke for `/assets/`, `/assets/?asset=<id>`, `/services/`, protected customer-assets/services APIs, and protected report/certificate download URLs.
- `git diff --check`

## 2026-05-25 React full replacement M-step prepayment replacement plan

**Background**:

- User asked to complete React full replacement item M for prepayments.
- The account-based prepayment schema, ledger entries, account/customer APIs, React list/create/detail/account pages, delivery deduction drilldowns, account Excel export, and mutation APIs already exist.
- Remaining full-replacement gaps are React create/edit treating contact as required primary data, visible links back to Django prepayment templates, and legacy `/reporting/prepayment/*` GET pages still opening Django templates.

**DB change required**: No.

- Existing `Prepayment.department`, `Prepayment.customer`, `PrepaymentUsage`, and `PrepaymentLedgerEntry` support account-first operation and audit history.
- No model fields or migrations are planned.

**Implementation scope**:

- Keep the React prepayment registration flow account-first and make the contact selector optional/auxiliary; backend may infer an accessible account contact when omitted.
- Preserve edit compatibility while avoiding accidental account/contact mismatch.
- Remove visible Django prepayment-screen links from React list/detail/account pages; keep backend Excel and API links protected.
- Redirect authenticated GET/HEAD legacy prepayment template URLs to React:
  - list to `/prepayments/`
  - create to `/prepayments/new/`
  - detail/edit/delete/transfer to `/prepayments/<id>/`
  - customer scope to `/prepayments/customer/<id>/`
- Keep legacy POST fallbacks and Excel download routes intact during the transition.
- Add focused tests for prepayment legacy redirects, account-first create without contact, manager read-only behavior, cancel/delete/transfer permissions, account drilldown payloads, and account Excel protection.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\urls.py reporting\tests.py`
- `python manage.py test reporting.tests.CoreCrmLegacyRedirectTests reporting.tests.PrepaymentsSummaryApiTests reporting.tests.PrepaymentDetailApiTests reporting.tests.PrepaymentCustomerApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- Local/production smoke for `/prepayments/`, `/prepayments/new/`, `/prepayments/<id>/`, `/prepayments/account/<id>/`, protected prepayment APIs, legacy redirects, and Excel login protection.
- `git diff --check`

## 2026-05-25 React full replacement L-step reports replacement plan

**Background**:

- User asked to complete React full replacement item L for `/reports/`.
- Current React reports already provides the account/customer operations table, date/user filters, account drilldown rows, previous-period comparison, delivery/prepayment-balance filters, account operations XLSX export, and data cleanup candidate cards.
- Remaining full-replacement gaps are legacy `/reporting/analytics/` page entry, manager/admin company-wide user scope consistency, stable account row identity for drilldown, and explicit export/report parity documentation.

**DB change required**: No.

- Existing `FollowUp`, `Department`, `Schedule`, `DeliveryItem`, `Quote`, `Prepayment`, `PrepaymentUsage`, `CustomerAsset`, `ServiceCase`, and account-cleanup models are sufficient.
- No model fields or migrations are planned.

**Implementation scope**:

- Redirect authenticated GET requests for legacy `/reporting/analytics/` to React `/reports/`, preserving date/user/filter query parameters and keeping CSV/XLSX export endpoints as protected backend routes.
- Add the same legacy reports redirect to the production frontend server's migrated-route map so frontend-domain bookmarks do not proxy to a Django template.
- Make reports manager/admin scope use all active users in the same company, not only `salesman`, while keeping salesman users scoped to themselves.
- Keep the React 담당자 filter backed by the same company-wide user list and preserve selected-user scoping.
- Add a stable `accountKey` to account operation rows so account/contact ID collisions cannot break row expansion.
- Extend period comparison payloads for prepayment amount/balance/usage metrics and surface that in React comparison cards.
- Keep current account drilldown, delivery presence filter, prepayment balance filter, Excel export scope, and data cleanup-to-account links intact.
- Add focused tests for the reports legacy redirect, manager company-wide scope, stable account keys, comparison payload, and scoped XLSX export behavior.

**Validation plan**:

- `python -m py_compile reporting\api\reports.py reporting\views.py reporting\urls.py reporting\tests.py`
- `python manage.py test reporting.tests.CoreCrmLegacyRedirectTests reporting.tests.ReactReportsProfileBusinessCardApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- Local/production smoke for `/reports/`, `/reporting/analytics/`, protected reports API, and account operations XLSX.
- `git diff --check`

## 2026-05-25 React full replacement K-step delivery/quote/document flow plan

**Background**:

- User asked to complete React full replacement item K for delivery, quotation, and document generation flows.
- React schedule detail already supports delivery/quote item editing, quote item import into delivery schedules, document preview/download buttons, registered generated-document deletion, and protected backend file endpoints.
- Remaining React parity gaps are explicit tax-invoice status operation from the schedule detail screen and legacy document-template page entry points.

**DB change required**: No.

- Existing `Schedule`, `DeliveryItem`, `History`, `ScheduleQuoteGroupNote`, `DocumentTemplate`, and `DocumentGenerationLog` models are sufficient.
- No model fields or migrations are planned.

**Implementation scope**:

- Add a schedule-detail tax-invoice summary payload for delivery schedules: total items, issued/pending counts, status label, and owner-only bulk toggle link.
- Add a React schedule-detail control to change delivery tax-invoice status without opening a Django template screen.
- Keep per-item tax-invoice checkboxes in the existing delivery/quote item editor.
- Redirect authenticated GET requests for document template list/create/edit/delete legacy pages to React `/documents/`, while preserving POST/download/backend routes.
- Keep document preview, PDF/Excel generation, generated document download/delete, template download, and schedule file routes protected by Django auth/permission checks.
- Add focused tests for tax-invoice payload/toggle behavior, manager read-only blocking, protected document endpoints, and legacy document-template redirects.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\urls.py reporting\tests.py`
- `python manage.py test reporting.tests.CoreCrmLegacyRedirectTests reporting.tests.SchedulesSummaryApiTests reporting.tests.DocumentTemplatesReactApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- Local/production smoke for `/schedules/<id>/`, `/documents/`, schedule document generation links, generated document download, and tax-invoice toggle.
- `git diff --check`

## 2026-05-25 React full replacement J-step schedule/calendar replacement plan

**Background**:

- User asked to complete React full replacement item J for schedules and calendar.
- `/schedules/` and `/schedules/calendar/` already have React list/calendar/detail surfaces and JSON APIs, but a few legacy schedule and personal-schedule URLs can still open Django template screens.
- Manager calendar policy must keep the first view as company-wide 직원전체, while salesman schedule creation must keep working.

**DB change required**: No.

- Existing `Schedule`, `PersonalSchedule`, `History`, `DeliveryItem`, `ScheduleFile`, and document generation models are sufficient.
- No model fields or migrations are planned.

**Implementation scope**:

- Redirect authenticated GET requests for legacy schedule delete and personal schedule create/detail/edit/delete pages into React calendar/detail intents, while keeping POST fallback routes for transition compatibility.
- Make personal schedule payloads use React calendar hrefs so list/calendar/detail links do not send users to Django templates.
- Let the React calendar consume `create=personal`, `date`, `time`, and `personal=<id>` URL intents so old bookmarks and redirected URLs open the right calendar panel.
- Keep manager read-only behavior and company-wide calendar default unchanged.
- Preserve React customer schedule create/edit/delete/status-change, salesman create flow, schedule detail, delivery item editing, file handling, and document generation links.
- Document the month/week/day decision: month view plus selected-day detail is current parity; week/day views remain future enhancement unless operations asks for them after production testing.
- Add focused tests for legacy redirects, personal schedule React hrefs, manager default scope, delete fallback, detail delivery/document payloads, and personal schedule APIs.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\urls.py reporting\personal_schedule_views.py reporting\tests.py`
- `python manage.py test reporting.tests.CoreCrmLegacyRedirectTests reporting.tests.SchedulesSummaryApiTests --verbosity=2`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- Local/production smoke for `/schedules/`, `/schedules/calendar/`, `/schedules/<id>/`, legacy schedule/personal schedule redirects, and protected schedule APIs.
- `git diff --check`

## 2026-05-25 React full replacement I-step sales note replacement plan

**Background**:

- User asked to complete React full replacement item I for `/notes/`.
- Legacy History screens should no longer be required for list/detail/create/edit/delete/comment/file workflows.
- Existing React notes page already covers list, detail, edit, review toggle, comments, and files, but delete and schedule-linked quick creation need parity tightening.

**DB change required**: No.

- Existing `History`, `HistoryFile`, `Schedule`, `DeliveryItem`, and permission models are sufficient.
- No model fields or migrations are planned.

**Implementation scope**:

- Add a React notes delete API and expose delete permissions/links in the note detail payload.
- Redirect authenticated GET requests for the legacy History delete screen to React note detail with a delete intent, while keeping POST fallback for transition compatibility.
- Add React note deletion UI on `/notes/<id>/` and keep manager/admin read-only mutation restrictions.
- Add schedule-linked quick-create options so `/notes/?create=1&schedule=<id>` selects the matching customer and preserves delivery schedule context.
- Keep delayed follow-up removal policy by ensuring React filters do not expose an overdue follow-up filter entry.
- Remove remaining clickable reply links that send users to Django History detail templates.
- Tighten direct file delete permissions to match the React note edit permission.
- Add focused tests for delete API/redirect, schedule-linked note creation, manager read-only, file permissions, and create filter options.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\urls.py reporting\file_views.py reporting\tests.py`
- `python manage.py test reporting.tests.NotesSummaryApiTests --verbosity=2`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- Local/production smoke for `/notes/`, `/notes/<id>/`, legacy `/reporting/histories/<id>/delete/`, and protected notes APIs.
- `git diff --check`

## 2026-05-25 React full replacement H-step company/department management plan

**Background**:

- User asked to complete React full replacement item H for company and department management.
- Legacy `/reporting/companies/` includes company list/detail/create/edit/delete, department create/edit/delete, search, delete blocking, and manager read-only views.
- Existing React customer quick-create panel has partial company/department inline management, but it is hidden inside customer creation and does not replace the dedicated legacy workflow.

**Decision**: A dedicated React screen is required.

- New canonical route: `/companies/`.
- Django keeps `/reporting/*` routes for compatibility, but authenticated GET requests for company/department legacy screens should redirect to `/companies/`.
- Django remains responsible for auth, permissions, blockers, JSON APIs, and transition-period POST fallback.

**DB change required**: No.

- Existing `Company`, `Department`, `FollowUp`, `CustomerAsset`, `Prepayment`, `DepartmentMemo`, and `FunnelTarget` relations are enough.
- No migration is planned.

**Implementation scope**:

- Add a company/department management summary API with search, counts, owner/salesperson context, delete blockers, cleanup guidance links, and permission flags.
- Reuse existing create/update/delete APIs for mutations.
- Add React `/companies/` page with company search, company create/edit/delete, selected-company department search, department create/edit/delete, read-only manager state, and delete-blocker guidance.
- Add navigation entry and route metadata for `companies`.
- Redirect legacy company/department GET routes to React while preserving POST fallback.
- Add focused tests for salesman owner permissions, manager read-only visibility, admin global visibility, and login protection.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\urls.py reporting\tests.py`
- `python manage.py test reporting.tests.CustomersSummaryApiTests --verbosity=2`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- Local/production smoke for `/companies/` and protected company management API.
- `git diff --check`

## 2026-05-25 React full replacement G-step account detail replacement plan

**Background**:

- User asked to complete React full replacement item G for `/accounts/<department_id>/`.
- Account detail should support department/lab account-level operations in React without falling back to Django templates.
- Existing account APIs already reuse the customer detail payload with department-scoped ledgers, account management, contact management, and cleanup preview APIs.

**DB change required**: No.

- Existing `Company`, `Department`, `FollowUp`, ledger, prepayment, asset, service, calibration, note, and schedule models are sufficient.
- No model fields or migrations are planned.

**Implementation scope**:

- Verify `/accounts/<department_id>/` routes load React account detail through `account_detail_summary_api`.
- Make account detail mode explicit in React so account pages do not expose representative-contact edit/delete as a primary account action.
- Add API permission/link signals for account cleanup preview and activity creation availability.
- Ensure account detail keeps account-level ledger, prepayment, delivery Excel, assets, A/S, calibration, recent notes/schedules, and attachments reachable in React.
- Preserve Django `/reporting/*` backend/API/file routes and legacy templates until production manual testing is complete.
- Add focused tests for account detail payload links, manager read-only state, contact management, and account update behavior.
- Record results in `AGENT_REPORT.md`.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\urls.py reporting\tests.py`
- `python manage.py test reporting.tests.CustomersSummaryApiTests --verbosity=2`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- Local/production smoke for `/accounts/<department_id>/` and protected account API.
- `git diff --check`

## 2026-05-24 React full replacement F-step customer detail replacement plan

**Background**:

- User asked to continue React full replacement item F for `/customers/<id>/`.
- Legacy `followup_detail` should no longer be needed for day-to-day customer detail work once React detail parity is complete.
- Customer detail must show basic/contact/address/memo data and connect notes, schedules, quotes, deliveries, prepayments, assets, service cases, calibrations, files, and Excel links.

**DB change required**: No.

- Existing `FollowUp`, `History`, `HistoryFile`, `Schedule`, `ScheduleFile`, `Quote`, `Prepayment`, `CustomerAsset`, `ServiceCase`, and `CalibrationRecord` models are sufficient.
- No model fields or migrations are planned.

**Implementation scope**:

- Compare legacy `followup_detail.html` actions/links against React `CustomerDetailPage`.
- Extend the customer detail API payload where React lacks detail actions, file attachment summaries, or export links.
- Add React detail sections/actions so basic info, account/contact info, notes, schedules, quotes, deliveries, prepayments, assets, A/S, calibration, files, and Excel downloads are reachable without opening the Django detail page.
- Preserve `/reporting/followups/<id>/` as a compatibility redirect/fallback.
- Add focused customer detail API tests for links, files, exports, and permissions.
- Record the result in `AGENT_REPORT.md` and a separate memo under `D:\projects\해야할일`.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.CustomersSummaryApiTests --verbosity=2`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- Local browser smoke for `/customers/<id>/` fallback/detail shell.
- `git diff --check`

## 2026-05-24 React full replacement E-step customer/account list replacement plan

**Background**:

- User asked to continue React full replacement item E for `/customers/`.
- Legacy Django customer list still has filter/export/list behaviors that the React customers page only partially covers.
- The React direction is account-first rows with a contact/person row mode available as supporting workflow.

**DB change required**: No.

- Existing `FollowUp`, `Company`, `Department`, and permission model are sufficient.
- No model fields or migrations are planned.

**Implementation scope**:

- Add React customer list parity for search, owner scope, priority, pipeline stage, company, customer grade, score-level filters, row mode, and pagination.
- Expose row policy, filter options, pagination metadata, and Excel download URLs from `/reporting/api/customers/`.
- Make legacy customer Excel downloads honor the same React filter set where possible.
- Remove reliance on the legacy Django company list as the main customer-list management path.
- Add focused role/filter/pagination/export tests for salesman, manager, and admin data scope.
- Record the result in `AGENT_REPORT.md` and a separate memo under `D:\projects\해야할일`.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.CustomersSummaryApiTests --verbosity=2`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- Local browser smoke for `/customers/` account/contact row modes.
- `git diff --check`

## 2026-05-24 React full replacement D-step common shell/layout plan

**Background**:

- User asked to continue React full replacement item D.
- The CRM React shell exists in both `App.tsx` and the optimized `/dashboard/` bundle `DashboardApp.tsx`, but it is duplicated.
- Loading/empty/error state UI also has repeated local implementations.

**DB change required**: No.

- Frontend shell/component consolidation and navigation permission tests only.
- No model fields or migrations are planned.

**Implementation scope**:

- Extract a shared CRM `AppShell`, `TopBar`, and navigation icon map into `components/shared`.
- Use the shared shell in both the full CRM app and dashboard-only app.
- Add shared loading, empty, and API alert state components and use them in the dashboard/full app entry points.
- Tighten navigation API role tests for salesman, manager, and admin menu differences.
- Verify mobile/tablet shell layout with a local React browser check.
- Record the result in `AGENT_REPORT.md` and a separate memo under `D:\projects\해야할일`.

**Validation plan**:

- `python manage.py test reporting.tests.ReactNavigationApiTests --verbosity=2`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- Local browser/Playwright check for desktop, tablet, and mobile shell widths.
- `git diff --check`

## 2026-05-24 React full replacement C-step auth/session flow plan

**Background**:

- User asked to continue React full replacement item C for authentication/session flow.
- The current login page is still a Django `LoginView` template at `/reporting/login/`.
- React API clients already redirect `login_required` responses to `/reporting/login/?next=<current React path>`, but the Django login form must preserve that `next` value on POST.

**DB change required**: No.

- Authentication/session compatibility only.
- No model fields or migrations are planned.

**Implementation scope**:

- Confirm current `/reporting/login/` template dependency and session/CSRF settings.
- Decide whether to replace the login page with React now or intentionally keep Django login during migration.
- Document the future React auth API design for session status, login, logout, CSRF, and safe `next` redirects.
- Preserve `next` from the Django login page through form POST.
- Allow absolute frontend `next` URLs that match `FRONTEND_PIPELINE_URL`, while still relying on Django safe redirect validation.
- Update focused auth smoke tests.
- Record the result in `AGENT_REPORT.md` and a separate memo under `D:\projects\해야할일`.

**Validation plan**:

- `python -m py_compile reporting/views.py`
- `python manage.py test reporting.tests.AuthenticationSmoke --verbosity=2`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

## 2026-05-24 React full replacement B-step route design plan

**Background**:

- User asked to continue React full replacement item B.
- Goal is to decide the React canonical route surface, legacy-to-React redirects, bookmark compatibility policy, and shared 404/403/login-required screen policy.
- This follows the A-step Django template/route inventory and should not remove or rewrite legacy screens yet.

**DB change required**: No.

- Documentation/design only.
- No model, migration, API, redirect, or frontend runtime behavior changes.

**Implementation scope**:

- List the current React route surface for dashboard, customers, accounts, reports, prepayments, assets, services, schedules, tasks, mail, documents, products, profile, and AI.
- Include current additional React surfaces already present in code: pipeline, notes, employees, business cards, and weekly reports.
- Define canonical React URLs and legacy `/reporting/*` URLs that should redirect or remain backend/API/session routes.
- Define compatibility policy for existing bookmarks and document links.
- Define common 404, permission denied, and login-required screen behavior for the React-only CRM target.
- Record the result in `AGENT_REPORT.md` and a separate memo under `D:\projects\해야할일`.

**Validation plan**:

- Inspect `frontend/src/App.tsx`, `frontend/src/DashboardApp.tsx`, `frontend/src/main.tsx`, `frontend/server.mjs`, `frontend/src/api/shared.ts`, `reporting/urls.py`, `reporting/react_redirects.py`, and `sales_project/urls.py`.
- `python manage.py check`
- `git diff --check`

## 2026-05-24 React full replacement A-step inventory plan

**Background**:

- User asked to start item A from the React full replacement checklist.
- Goal is to inventory Django templates, reporting URLs, render-based views, and React/legacy mapping before removing any legacy surface.

**DB change required**: No.

- Documentation/inventory only.
- No runtime behavior changes.

**Implementation scope**:

- List all `reporting/templates` files.
- Classify every `reporting/urls.py` route group as React replaced, API/backend keep, legacy fallback, or deletion candidate.
- List Django views that still call `render()` or declare a Django template.
- Map React routes/screens to existing Django API and legacy fallback routes.
- Record results in `AGENT_REPORT.md` and a separate memo under `D:\projects\해야할일`.

**Validation plan**:

- `rg` and PowerShell inventory commands over templates, URLs, views, and React routes.
- `python manage.py check`
- `git diff --check`

## 2026-05-24 Salesman company/department management visibility plan

**Background**:

- User reported that salesmen can register 업체/부서 but cannot see edit/delete controls for those records.
- Legacy Django management routes exist, but the React customers page only exposes inline create controls.

**DB change required**: No.

- Existing `Company` and `Department` ownership fields are enough.
- Delete is limited to records without linked operational data.

**Implementation scope**:

- Add JSON update/delete APIs for customer company and department records.
- Allow admin and the original registering salesman to update/delete; keep manager read-only.
- Expose management capability, delete blockers, and API URLs in `/reporting/api/customers/`.
- Add a React management panel inside the customer create drawer for visible edit/delete controls.
- Preserve existing legacy `/reporting/companies/*` and `/reporting/departments/*` routes.

**Validation plan**:

- Focused Django customer API tests for owner update/delete, manager block, other-company block, and delete blockers.
- `python -m py_compile reporting/views.py`
- `python manage.py test reporting.tests.CustomersSummaryApiTests --verbosity=2`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `git diff --check`

## 2026-05-23 DashboardApp overdue follow-up panel removal follow-up plan

**Background**:

- User reported that `Follow-up / 지연 후속조치` still appears in production.
- The previous cleanup removed it from `App.tsx`, but the optimized dashboard route uses the separate `DashboardApp.tsx` bundle.

**DB change required**: No.

- Frontend presentation only.

**Implementation scope**:

- Remove the overdue follow-up metric and panel from `DashboardApp.tsx`.
- Replace remaining visible `Follow-up` eyebrow text on detail-side related-info panels with `Related` to avoid confusion.
- Confirm no visible `Follow-up`, `지연 후속`, or `지연 후속조치` strings remain under `frontend/src`.

**Validation plan**:

- `rg -n "Follow-up|지연 후속조치|지연된 후속조치|지연 후속" frontend/src`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `git diff --check`

## 2026-05-23 Schedule calendar manager default and overdue follow-up cleanup plan

**Background**:

- User requested manager `/schedules/calendar/` to open on the all-employee calendar by default.
- Manager cannot create personal schedules, so the `내 일정` filter is unnecessary for manager.
- User also requested delayed follow-up action UI to be removed for salesman, manager, and admin.

**DB change required**: No.

- This task changes API defaults/options and React presentation only.
- No model fields or migrations are planned.

**Implementation scope**:

- Coerce manager schedule calendar default `data_filter` from `me` to `all`.
- Hide the `내 일정` data filter option for manager and label all-company calendar as `직원전체`.
- Keep salesman/admin calendar filtering behavior unchanged.
- Remove visible `지연 후속` cards, panels, and note filter option from the React CRM UI.
- Keep existing backend overdue fields available so unrelated calculations and API compatibility are preserved.

**Validation plan**:

- Focused Django schedule calendar API tests for manager default scope and filter options.
- `python -m py_compile reporting/views.py`
- `python manage.py test reporting.tests.SchedulesSummaryApiTests --verbosity=2`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `git diff --check`

## 2026-05-23 Admin user management menu restore plan

**Background**:

- User reported that the admin account's user management menu is missing.
- Manager-only `직원관리` was added as a separate same-company employee workflow, but admin still needs access to the existing full user management workflow.
- Legacy admin user management already exists at `/reporting/users/` and remains protected by admin role checks.

**DB change required**: No.

- This task only restores a navigation entry and capability flag.
- No model fields or migrations are planned.

**Implementation scope**:

- Add admin-only `사용자관리` item to `/reporting/api/navigation/`.
- Point the menu to the existing `/reporting/users/` route instead of creating a duplicate React screen.
- Keep manager `직원관리` and admin `사용자관리` separate.
- Keep salesman from seeing either management menu.

**Validation plan**:

- Focused Django navigation API tests for salesman, manager, and admin menu visibility.
- `python -m py_compile reporting/views.py`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `git diff --check`

## 2026-05-23 Manager-only employee management menu plan

**Background**:

- User requested an employee management menu available only to manager accounts.
- Legacy Django manager user management already exists at `/reporting/manager/users/` and is protected by `role_required(['manager'])`.
- React CRM navigation currently does not expose this manager-only function.

**DB change required**: No.

- This task adds a manager-only navigation item and a read/list React API surface.
- Existing legacy create/edit user flows are reused.

**Implementation scope**:

- Add manager-only `employees` item to `/reporting/api/navigation/`.
- Add `/reporting/api/employees/` that returns same-company manager/salesman accounts for managers only.
- Add React `/employees/` route with employee list, search, role filter, and links to legacy create/edit screens.
- Keep salesman/admin users from seeing the menu or accessing the employee API.
- Preserve existing legacy `/reporting/manager/users/*` routes.

**Validation plan**:

- Focused Django tests for navigation item visibility and employee API permissions/scope.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `git diff --check`

## 2026-05-23 Manager read-only company-wide access plan

**Background**:

- User clarified that manager accounts must be read-only for core CRM data but must see all people's data inside the same company.
- Manager screens must still identify whose data each row belongs to.
- Exceptions: manager can input comments, assign tasks, and handle documents.

**DB change required**: No.

- This task only tightens permission checks and UI/API capability flags.
- No model fields or migrations are planned.

**Implementation scope**:

- Keep existing company-wide manager read access for customers, schedules, assets, reports, products, and prepayments.
- Make manager prepayment list default to same-company team scope instead of "me".
- Block manager core prepayment mutations: create, update, cancel, delete, transfer, including legacy Django views and React APIs.
- Keep owner/created-by labels visible so managers know whose data they are viewing.
- Make product master management read-only for manager: list/search/export remain available; create/update/bulk delete/reference replacement are blocked.
- Hide React product edit/bulk mutation UI when `scope.canManage` is false.
- Preserve manager comment, task assignment, and document template/document flows.

**Validation plan**:

- Focused Django tests for prepayment and product manager permission behavior.
- Existing focused tests for manager task assignment and document template permissions.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `git diff --check`

## 2026-05-23 Homepage speed optimization plan

**Background**:

- User requested homepage optimization with maximum speed improvement and no functional changes as the first rule.
- Current React production build ships a single large initial JS bundle (`dist/assets/index-Cv-dcE4R.js`, 833,505 bytes) even for `/dashboard/`.
- `/dashboard/` only needs dashboard data, navigation, shell, and dashboard widgets, but the current static `App.tsx` import parses customer, reports, prepayment, asset, mail, document, product, weekly report, and AI UI code on first load.

**DB change required**: No.

- This task only changes frontend module loading and client API module boundaries.
- No model fields or migrations are planned.

**Implementation scope**:

- Add a dashboard-only API module under `frontend/src/api/dashboard.ts` so `/dashboard/` does not import the large compatibility `frontend/src/api.ts` barrel.
- Add a dashboard-only React entry component that renders the same shell, top bar, navigation, logout behavior, metrics, lists, quick actions, and loading/error states as the current dashboard.
- Change `frontend/src/main.tsx` to route `/dashboard/` to the lightweight dashboard entry and lazy-load the existing full CRM `App.tsx` for all other routes.
- Keep `/reports/`, `/customers/`, `/assets/`, `/prepayments/`, `/ai-workspace/`, and all other routes on the existing app path.
- Preserve all existing backend API routes and authentication behavior.

**Validation plan**:

- Compare production build asset sizes before/after.
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- Browser/E2E smoke for dashboard and a non-dashboard route.
- `git diff --check`

## 2026-05-23 Operations and deployment stabilization plan

**Background**:

- User requested task `4-5. 운영/배포 안정화`.
- Current Railway backend start command runs migrations before Gunicorn, but there is no explicit Railway healthcheck path.
- Post-deploy smoke, backup/restore rehearsal, runtime env/security checks, and alerting procedures are partially manual and scattered across old notes/scripts.

**DB change required**: No.

- This task adds health endpoints, operational scripts/commands, logging configuration, and runbook documentation.
- No model fields or migrations are planned.

**Implementation scope**:

- Backend/Frontend health:
  - Add public non-data `/healthz/` for Railway liveness checks.
  - Add `/readyz/` for post-deploy smoke checks with DB/migration readiness.
  - Configure Railway backend and frontend healthcheck paths.
  - Add a frontend `/healthz/` response in the Node static/proxy server.
- Post-deploy smoke:
  - Add a script that checks backend health/readiness, login protection, frontend bundle reachability, and optional authenticated API access when credentials are supplied through env/CLI.
- Backup/restore rehearsal:
  - Add a safe rehearsal script using `pg_dump`/`pg_restore` with explicit target reset confirmation.
  - Add a simple backup management command used by the existing backup API, with retention and non-secret output.
  - Fix backup status checks so missing optional email settings do not break status responses.
- Logs/error alerts/env checks:
  - Add optional webhook error logging via `ERROR_ALERT_WEBHOOK_URL`.
  - Add a runtime config audit management command for session, env, security, backup, and alert variables.
  - Remove hardcoded superuser/password deployment behavior from legacy `build.sh`.
- Documentation:
  - Add an operations runbook for Railway healthcheck, migration deploys, smoke tests, backup/restore rehearsal, logs/alerts, and periodic env/security review.
  - Link the runbook from README.

**Validation plan**:

- `python -m py_compile sales_project/health.py sales_project/logging_handlers.py reporting/backup_api.py reporting/management/commands/audit_runtime_config.py reporting/management/commands/simple_backup.py`
- Focused Django tests for health/readiness and ops commands
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `python manage.py audit_runtime_config --json`
- `python scripts/post_deploy_smoke.py --backend-url http://127.0.0.1:8000 --frontend-url http://127.0.0.1:4173` when local servers are available, otherwise syntax/dry-run validation
- `python scripts/backup_restore_rehearsal.py --dry-run`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `git diff --check`

## 2026-05-23 E2E and QA expansion plan

**Background**:

- User requested task `4-4. 테스트/QA 확대`.
- Current CRM has focused backend/unit coverage, but no persistent browser-level regression checks for the React CRM workflows.
- The target flows are customer detail, account detail, reports, prepayments, account cleanup impact preview, Excel download, and role-specific behavior for `salesman`, `manager`, and `admin`.

**DB change required**: No.

- Add a deterministic local/CI E2E seed command only.
- No model fields or migrations are planned.

**Implementation scope**:

- Add a Playwright test harness under `frontend/` with a Django + Vite web server setup.
- Add a safe `seed_e2e_data` management command that creates isolated `e2e_*` users, account ledger data, and IDs/credentials consumed by browser tests.
- Cover these browser flows:
  - customer detail account ledger and prepayment sections
  - account detail account-scoped ledger
  - reports filters, drilldown, data cleanup linkage, and Excel action visibility
  - account prepayment drilldown and account Excel link
  - account cleanup impact preview
  - Excel export allowed for manager/admin and blocked for salesman
- Keep seeded data names clearly prefixed and refuse production-like environments by default.

**Validation plan**:

- `python -m py_compile reporting/management/commands/seed_e2e_data.py`
- `python manage.py seed_e2e_data --output output/e2e/seed.json`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npx playwright test`
- `git diff --check`

## 2026-05-23 Documentation and root cleanup plan

**Background**:

- User requested task `4-3. 문서와 루트 정리`.
- README should keep matching the current internal Sales Note CRM direction.
- Root cleanup candidates must not be deleted until deployment/config/reference usage is checked.

**DB change required**: No.

- This task only updates docs and removes unused historical artifacts.
- No model fields or migrations are planned.

**Reference check summary**:

- Active Django settings are `sales_project.settings` and production branches into `sales_project.settings_production`.
- `sales_project/urls.py` includes active apps `reporting`, `todos`, and `ai_chat`.
- Production/local `INSTALLED_APPS` include `todos`, not `todolist`.
- `lovable/` is a standalone TSX/CSS prototype folder. No imports, URL routing, build config, Railway config, or Django settings reference it.
- `sales-reporting-system/` is a standalone static prototype/reporting-planning artifact. No runtime config references it.
- `todolist/` is a separate empty Django app skeleton and is not the active `todos/` app.
- Root `settings_correct.py` does not exist, but tracked duplicate `sales_project/settings_correct.py` exists and is not referenced by `DJANGO_SETTINGS_MODULE`, Railway, `manage.py`, ASGI, WSGI, or scripts.

**Implementation scope**:

- Remove only verified unused candidates:
  - `lovable/`
  - `sales-reporting-system/`
  - `todolist/`
  - `sales_project/settings_correct.py`
- Keep active apps and runtime files untouched:
  - `reporting/`
  - `todos/`
  - `ai_chat/`
  - `frontend/`
  - `sales_project/settings.py`
  - `sales_project/settings_production.py`
- Strengthen README with:
  - active app/directory map
  - root hygiene notes
  - cleanup status for removed historical candidates
  - guidance for future artifact cleanup.

**Validation plan**:

- `python -m py_compile sales_project/settings.py sales_project/settings_production.py sales_project/urls.py reporting/urls.py`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `python manage.py test reporting.tests.AuthenticationSmoke --verbosity=1`
- `git diff --check`
- No Railway deployment unless runtime behavior changes.

## 2026-05-23 Account ledger service consolidation plan

**Background**:

- User requested task `4-2. 공통 계정 원장 서비스 정리`.
- Current account-level calculations are partially shared through `reporting/account_ledger.py`, but customer detail, reports, Excel, and AI still build delivery/quote/prepayment totals in separate code paths.
- The business rule is that account history should be based on the `Department` account whenever possible, not on one individual `FollowUp` contact.

**DB change required**: No.

- This task is service/refactor only.
- No model fields or migrations are planned.

**Implementation scope**:

- Extend `reporting/account_ledger.py` into a common department-account ledger service:
  - account key and account prepayment filter helpers
  - delivery ledger records and payment split totals
  - quote ledger records including Quote rows and quote schedules
  - prepayment ledger records and balance totals
  - prepayment usage/deduction records
- Rewire `/reports/` customer operations API and Excel export to use the common ledger result for delivery, quote, prepayment, and deduction totals.
- Rewire customer/account detail operational records to use the same common ledger result.
- Rewire AI quote/delivery/prepayment context to consume the common ledger result so AI answers see the same delivery payment split as reports.
- Add shared test fixture helper for department account ledger scenarios and use it in focused API/AI tests.

**Validation plan**:

- `python -m py_compile reporting/account_ledger.py reporting/views.py reporting/api/reports.py reporting/tests.py ai_chat/services.py`
- Focused account ledger tests covering reports/customer detail/AI agreement
- Existing `ReactReportsProfileBusinessCardApiTests`, `CustomersSummaryApiTests`, and AI payment split tests as practical
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- Frontend build only if response payload shape requires TS changes.

## 2026-05-23 Large file split phase 1 plan

**Background**:

- User requested task `4-1. 큰 파일 분리`.
- Current hot files are large and risky:
  - `reporting/views.py`: ~35,980 lines
  - `frontend/src/App.tsx`: ~23,473 lines
  - `frontend/src/api.ts`: ~10,729 lines
- The long-term target is smaller Django API modules and React page/API modules while preserving `/reporting/*` routes and deployed behavior.

**DB change required**: No.

- This task is structural only.
- No model or migration changes are planned.

**Implementation scope**:

- Backend:
  - Create `reporting/api/` as the new Django API module namespace.
  - Move the reports/data-quality API implementation from `reporting/views.py` into `reporting/api/reports.py`.
  - Route `/reporting/api/reports/`, `/reporting/api/reports/customer-operations.xlsx`, cleanup decision, and data-quality quick assignment through the new module.
  - Keep existing URL names and auth/permission behavior unchanged.
  - Leave account/prepayment/asset/AI API implementations in place for this phase, but establish the package structure for follow-up extraction.
- Frontend:
  - Create `frontend/src/api/` as the new API module namespace.
  - Move account-cleanup API client functions into `frontend/src/api/accountCleanup.ts`.
  - Move report-related TypeScript types and the reports data loader into `frontend/src/api/reports.ts`.
  - Keep `frontend/src/api.ts` as the compatibility barrel so existing imports continue to work.
  - Move the `/reports/` React page into `frontend/src/pages/reports/ReportsPage.tsx`.
  - Move the account cleanup preview React page into `frontend/src/pages/accounts/AccountCleanupPreviewPage.tsx`.
  - Add shared React helpers under `frontend/src/components/shared`.
  - Leave `pages/prepayments` as the next split target for the account-based prepayment workflow.
- Tests/docs:
  - Run focused reports/data-quality tests to verify moved Django routes.
  - Run Django checks, migration dry-run, TypeScript/build, and server syntax checks.

**Validation plan**:

- `python -m py_compile reporting/views.py reporting/urls.py reporting/api/reports.py reporting/tests.py`
- Focused `ReactReportsProfileBusinessCardApiTests`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- Production smoke after push/deploy.

## 2026-05-23 Data quality cleanup tools plan

**Background**:

- User requested task `3-5. 데이터 품질/정리 도구`.
- Existing `/reports/` already exposes read-only duplicate account/contact and unassigned contact candidates.
- Existing `AccountCleanupAuditLog` stores merge execution history, but there is no persistent operator decision for “보류/제외”.
- Current cleanup normalization only removes whitespace/some punctuation/case, so institution aliases, lab notation, and bracket notation need stronger matching.

**DB change required**: Yes.

- Add `AccountCleanupDecision` to persist manual candidate decisions:
  - candidate type/key
  - decision `hold` or `dismissed`
  - optional source/target Department and FollowUp references
  - reason, creator/updater, timestamps
- Extend `AccountCleanupAuditLog` action choices with a contact account assignment action for unassigned-data quick fixes.

**Implementation scope**:

- Backend:
  - Improve cleanup normalization with Unicode normalization, bracket removal, institution alias mapping, and lab notation folding.
  - Add deterministic candidate keys to duplicate account/contact and unassigned company/department candidates.
  - Add a decision API to hold, dismiss, or restore cleanup candidates.
  - Filter dismissed candidates out of `/reports/` while keeping held candidates visible with review status.
  - Add recent cleanup history payload combining merge/assignment audit logs and candidate decisions.
  - Add a quick account assignment API for contacts that are missing or placeholder company/department data.
- Frontend:
  - Add hold/dismiss controls to `/reports/` data cleanup candidate cards.
  - Add a quick-fix panel for department/company-unassigned contacts using account autocomplete.
  - Add a recent cleanup history panel with restore actions for held/dismissed decisions.
  - Keep `/reporting/*` and existing cleanup preview routes intact.
- Tests:
  - Extend reports data-quality tests for alias/bracket/lab normalization, candidate keys, decisions, and history.
  - Add focused tests for decision hold/dismiss/restore and quick account assignment audit logging.

**Validation plan**:

- `python -m py_compile reporting\models.py reporting\views.py reporting\urls.py reporting\admin.py reporting\tests.py`
- `python manage.py makemigrations reporting --name account_cleanup_decisions`
- Focused Django tests for `ReactReportsProfileBusinessCardApiTests`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- Browser/local `/reports/` smoke when feasible
- `git diff --check`
- Commit, push, Railway deployment/smoke.

## 2026-05-22 Account detail management v1 plan

**Background**:

- User wants `/accounts/<id>/` to become the central department/lab account screen, not just a representative contact detail.
- Business records already share delivery, quote, prepayment, asset, and service ledgers by Department.
- The missing pieces are account-level address/memo management and explicit contact roles/actions under the account.

**DB change required**: Yes.

- Add account-level `Department.address` and `Department.notes`.
- Add contact-level `FollowUp.contact_role` with roles:
  - `pi`: PI
  - `practitioner`: 실무자
  - `purchasing`: 구매/행정 담당자
  - `tax_invoice`: 세금계산서 담당자
- Add `FollowUp.is_active` so contacts can be preserved but hidden/marked inactive operationally.

**Implementation scope**:

- Backend:
  - Extend account detail payload with Department address/notes, PI contact, active/inactive contact counts, contact role labels, and account/contact management URLs.
  - Add account info update API for company, department/lab name, address, memo.
  - Add account contact create/update API for role, contact details, target department move, active/inactive status, priority, status, and pipeline.
  - Preserve existing account ledger behavior; moving a contact changes its department and therefore moves linked record scope with the contact.
  - Keep manager users read-only; sales users can manage their own account contacts; admins can manage all.
- Frontend:
  - Add account management forms to `/accounts/<id>/`.
  - Use searchable company/department selectors so users do not need IDs.
  - Show contact role badges and active/inactive state.
  - Add contact create, edit/move, deactivate/reactivate actions from the account screen.
- Tests/docs:
  - Add focused tests for account payload role fields, account info update, contact create, contact move, and inactive toggle.
  - Run backend focused tests, Django checks, migration dry-run, TypeScript/build, and deployment smoke.

**Validation plan**:

- `python -m py_compile reporting\models.py reporting\views.py reporting\admin.py reporting\tests.py`
- Focused `CustomersSummaryApiTests` account management tests.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `git diff --check`
- Commit, push, Railway deployment/smoke.

## 2026-05-22 AI delivery payment ledger-only answer plan

**Background**:

- User wants AI answers about 선결제/일반 납품 to stop reading notes and guessing.
- Customer detail, reports, Excel, and AI should all use the same department/lab account delivery ledger facts.
- The existing AI prompt already includes delivery payment split rules, but payment split questions can still be sent to OpenAI when a model key is available.
- `ai_chat.services` uses the shared `delivery_payment_payload()` helper, but it does not fully expose the newer `paymentStatus` fields to AI context yet.

**DB change required**: No.

- Reuse `Schedule.delivery_payment_status`, `Schedule.delivery_payment_type`, `Schedule.use_prepayment`, `Schedule.prepayment`, `Schedule.prepayment_amount`, and `PrepaymentUsage`.
- No migrations are needed.

**Implementation scope**:

- Backend:
  - Make delivery payment split questions return a deterministic ledger answer before any OpenAI call.
  - Mark the response source as a structured ledger answer and keep question logs/audit history intact.
  - Enrich `deliveryPaymentSplit` with ledger source metadata and evidence field names so the basis is explicit.
  - Include delivery date, item summary, payment status label, prepayment deduction amount, and structured evidence in answer/evidence rows.
  - Propagate `paymentStatus`, `paymentStatusLabel`, and `paymentStatusEvidence` from the shared delivery ledger helper through AI quote/delivery data.
  - Preserve AI Workspace for other strategy questions and keep AI UI out of customer/account detail.
- Frontend:
  - Accept the new `ledger` source for AI Workspace question responses and label it as CRM 원장 답변.
- Tests/docs:
  - Add/update focused tests proving payment split questions do not call OpenAI and that memo-only “선결제” text stays in the non-prepayment bucket.
  - Run focused backend AI tests, Django checks, migration dry-run, frontend typecheck/build, and deployment smoke.

**Validation plan**:

- `python -m py_compile ai_chat\services.py reporting\views.py reporting\tests.py`
- Focused AI Workspace payment split tests.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `git diff --check`
- Commit, push, Railway deployment/smoke.

## 2026-05-22 Delivery payment status explicit field plan

**Background**:

- User wants delivery payment handling to be more explicit instead of relying only on inferred prepayment usage.
- Current CRM already has `Schedule.delivery_payment_type` for normal vs prepayment deduction, but it does not cover workflow states such as payment review, settlement completed, or cancelled/returned.
- Reports, Excel exports, customer/account detail, and AI context should all read the same structured delivery payment status from the common account ledger helper.

**DB change required**: Yes.

- Add `Schedule.delivery_payment_status` with explicit choices:
  - `normal`: 일반 납품
  - `prepayment_deduction`: 선결제 차감 납품
  - `needs_review`: 결제 확인 필요
  - `settled`: 정산 완료
  - `cancelled_returned`: 취소/반품
- Create a migration that backfills existing delivery schedules from structured fields:
  - cancelled deliveries → `cancelled_returned`
  - structured prepayment deliveries → `prepayment_deduction`
  - remaining deliveries → `normal`

**Implementation scope**:

- Backend:
  - Add Schedule constants/field for delivery payment status.
  - Extend `reporting.account_ledger.delivery_payment_payload()` with `paymentStatus`, `paymentStatusLabel`, and evidence.
  - Keep `paymentSource` and existing normal/prepayment split for compatibility.
  - Sync status when prepayments are applied/restored and when common delivery payment sync runs.
  - Include payment status in customer/account delivery payloads, reports recent delivery rows, customer delivery XLSX, reports XLSX, and AI delivery context.
- Frontend:
  - No new editing UI in this pass. Existing screens can consume the new API fields without breaking.
- Tests/docs:
  - Add/update focused tests for API payload status labels and XLSX columns.
  - Run focused backend tests, Django checks, React typecheck/build if API types are touched, migration dry-run, and deployment smoke.

**Validation plan**:

- `python -m py_compile reporting\models.py reporting\account_ledger.py reporting\views.py reporting\admin.py reporting\tests.py`
- Focused customer/account delivery and reports API tests.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- Frontend build only if React types/runtime are changed.
- `git diff --check`
- Commit, push, Railway deployment/smoke.

## 2026-05-22 Account cleanup execution API v1 plan

**Background**:

- User wants the first implementation step for department/contact duplicate cleanup execution after read-only previews.
- Department/lab account is the business ledger scope, so department merges must move contact/account relations and equipment department links together.
- Contact merges must transfer linked records without deleting the source contact, because original traceability is important.
- Actual execution is risky, so v1 must default to dry-run and require admin permission, exact confirmation text, and audit logging for execution.

**DB change required**: Yes.

- Add an `AccountCleanupAuditLog` model to store source/target, action type, dry-run/execute mode, snapshots, results, user, and confirmation text.
- Create a reporting migration for the audit log table.

**Implementation scope**:

- Backend:
  - Add department merge API at `/reporting/api/accounts/<department_id>/cleanup-merge/`.
  - Add contact merge API at `/reporting/api/customers/<followup_id>/cleanup-merge/`.
  - Support `mode=dry_run` that calculates affected records and does not update data.
  - Support `mode=execute` only for admin/superuser with exact `confirmationText`.
  - Department execution moves `FollowUp.department`, `CustomerAsset.department`, preserves source department details in target/source department memos, and records audit log.
  - Contact execution moves `History`, `Schedule`, `Quote`, `Prepayment`, `ServiceCase`, `CalibrationRecord`, and `CustomerAsset.primary_followup`, then pauses/preserves the source `FollowUp`.
  - Keep source Department and FollowUp rows; do not delete source records.
  - Update cleanup checklist messaging so audit log is now available but UI merge remains intentionally absent.
- Frontend:
  - No merge button in this task. Existing preview remains read-only.
- Tests/docs:
  - Add focused API tests for dry-run no-op behavior, admin/confirmation gates, execution transfer counts, preservation, and audit log creation.
  - Run focused backend validation, Django checks, migration dry-run, and deployment smoke.

**Validation plan**:

- `python -m py_compile reporting\models.py reporting\views.py reporting\urls.py reporting\tests.py`
- Focused account cleanup preview/merge API tests.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- Commit, push, Railway deployment/smoke.

## 2026-05-22 Account cleanup pre-merge checklist plan

**Background**:

- User explicitly said a real merge/transfer execution button is dangerous before a checklist exists.
- Cleanup preview already calculates contacts, schedules/deliveries, quotes, prepayments, prepayment usages, assets, service cases, and calibration counts.
- Before any future merge, operators need a visible checklist covering account identity, contact-only differences, prepayment risk, linked records, surviving account name, traceability, audit log, and backup/export readiness.

**DB change required**: No.

**Implementation scope**:

- Backend:
  - Extend `/reporting/api/accounts/<department_id>/cleanup-preview/` with a read-only `mergeReadiness` checklist.
  - Add statuses/details for same-company/account identity, contact-only review, prepayment balance, prepayment usage, linked records, surviving account naming, source traceability, preview readiness, export readiness, and audit-log requirement.
  - Add `?export=1` support to download the same preview payload as JSON before any future merge.
  - Keep `canMerge` false because there is still no execution API and no merge audit-log model.
- Frontend:
  - Render a pre-merge checklist panel on `/accounts/<id>/cleanup-preview/`.
  - Show the JSON export link and make audit-log requirement explicit.
  - Keep the page read-only; no merge button.
- Tests/docs:
  - Extend account cleanup preview tests for checklist statuses and export response headers.
  - Run focused backend tests, React typecheck/build, Django checks, migration dry-run, and deployment smoke.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.ReactReportsProfileBusinessCardApiTests.test_account_cleanup_preview_api_returns_source_and_target_impact reporting.tests.ReactReportsProfileBusinessCardApiTests.test_account_cleanup_preview_api_requires_login_and_blocks_inaccessible_target --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `git diff --check`
- Commit, push, Railway deployment/smoke.

## 2026-05-22 Reports cleanup candidate preview-link plan

**Background**:

- User wants `/reports/` data cleanup candidates to open the existing cleanup impact preview without entering department IDs.
- Duplicate account candidates already know their candidate department IDs, so the report API can provide a ready-made `/accounts/<source>/cleanup-preview/?target=<target>` link.
- The UI should make candidate-based navigation obvious when cleanup candidates exist.

**DB change required**: No.

**Implementation scope**:

- Backend:
  - Add cleanup preview hrefs to duplicate account candidate groups and per-department candidate rows.
  - Keep the target/source pairing deterministic and read-only.
  - Preserve existing reports API shape and authentication.
- Frontend:
  - Add `정리 영향 미리보기` actions to `/reports/` data cleanup candidate cards.
  - Normalize the new href fields through the existing React route normalizer.
  - Keep account detail links available next to preview links.
- Tests/docs:
  - Extend the existing reports data-quality API regression to assert the generated source/target preview links.
  - Run focused backend tests, React typecheck/build, checks, and deployment smoke.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.ReactReportsProfileBusinessCardApiTests.test_reports_api_returns_data_quality_cleanup_candidates --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `git diff --check`
- Commit, push, Railway deployment/smoke.

## 2026-05-22 Account cleanup target search plan

**Background**:

- User confirmed that entering a raw department ID in cleanup preview is not usable.
- The target account should be selected by searching company, department/lab, PI/manager, contact name, or email.
- Existing department autocomplete is close, but the cleanup preview needs account-specific display metadata and the same account access scope.

**DB change required**: No.

**Implementation scope**:

- Backend:
  - Add an account cleanup target search API.
  - Search accessible department/lab accounts by company, department, contact name, PI/manager, and email.
  - Return account labels, contact previews, PI/manager previews, and direct preview/account links.
- Frontend:
  - Replace target department ID input with a search box and selectable results.
  - Keep direct comparison state in the URL via `target=<department_id>` after selecting a result.
  - Keep cleanup preview read-only.
- Tests/docs:
  - Add focused API regression for search, auth, and inaccessible account exclusion.
  - Run Django checks, migration dry-run, focused tests, React typecheck/build, and diff checks.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\urls.py reporting\tests.py`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- Focused account cleanup search/preview API tests.
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `git diff --check`
- Commit, push, Railway deployment/smoke.

## 2026-05-22 Account cleanup impact preview plan

**Background**:

- User confirmed the account prepayment route deployment and asked to proceed.
- The next safe data-cleanup step is not a destructive merge, but a read-only preview of what would be affected before any department/lab account merge or record transfer.
- Operators need to see contacts, schedules/deliveries, quotes, prepayments, assets, service cases, and calibration records that belong to one account scope.

**DB change required**: No.

**Implementation scope**:

- Backend:
  - Add `/reporting/api/accounts/<department_id>/cleanup-preview/`.
  - Return read-only account impact metrics for the source department/lab account.
  - Optionally compare against `?target=<department_id>` to preview combined scope and warnings.
  - Keep permission checks aligned with existing account detail access.
- Frontend:
  - Add `/accounts/<department_id>/cleanup-preview/` React route.
  - Add a compact impact preview page with affected tables and contacts.
  - Add an account detail action link to the preview.
  - Keep the page read-only; no merge/write buttons.
- Tests/docs:
  - Add focused API tests for source preview, target comparison, auth, and inaccessible target blocking.
  - Run Django checks, migration dry-run, focused tests, React typecheck/build, and diff checks.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\urls.py reporting\tests.py`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- Focused account cleanup preview API tests.
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `git diff --check`
- Commit, push, Railway deployment/smoke.

## 2026-05-22 Account prepayment route plan

**Background**:

- User confirmed the latest account-detail deployment and asked to proceed.
- Account detail now clearly works as a department/lab shared ledger, but the prepayment detail link still routes through `/prepayments/customer/<followup_id>/`.
- The existing backend customer prepayment payload already aggregates by department when a department exists, but the React URL should also be account-based so operators do not think 선결제 is 담당자-only.

**DB change required**: No.

**Implementation scope**:

- Backend:
  - Add a department/lab account prepayment API at `/reporting/api/prepayments/account/<department_id>/`.
  - Keep existing customer prepayment API and Django customer prepayment route working as compatibility routes.
  - Add account prepayment links to customer/account detail and prepayment payloads.
- Frontend:
  - Add `/prepayments/account/<department_id>/` routing.
  - Load the same prepayment customer page with account-scoped API data.
  - Update account detail action labels/links from 고객별 선결제 to 계정 선결제 where applicable.
- Tests/docs:
  - Extend focused prepayment/customer-detail API regression tests.
  - Run Django checks, migration dry-run, focused tests, React typecheck/build, and diff checks.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\urls.py reporting\tests.py`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- Focused customer/prepayment account API tests.
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `git diff --check`
- Commit, push, Railway deployment/smoke.

## 2026-05-22 Account detail shared-ledger plan

**Background**:

- User confirmed `/reports/` and asked to proceed with the next task.
- Next priority is `/accounts/<department_id>/`, because the business works by department/lab account rather than individual FollowUp contact.
- Existing API already gathers department-shared delivery, quote, prepayment, asset, and service records, but the screen should make the shared ledger scope and record ownership clearer.

**DB change required**: No.

**Implementation scope**:

- Backend:
  - Add explicit account ledger scope labels to the account payload.
  - Add explicit delivery split counts for prepayment-deduction deliveries and normal deliveries.
  - Keep payment classification based only on structured prepayment usage fields.
- Frontend:
  - Add a compact account ledger scope strip on customer/account detail.
  - Show record-level contact/owner context in delivery, quote, service, and prepayment lists.
  - Show contact address/detail snippets in the account contact list.
  - Keep AI out of the customer/account detail screen.
- Tests/docs:
  - Extend focused customer/account detail API regression tests.
  - Run Django checks, migration dry-run, focused tests, React typecheck/build, and diff checks.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- Focused customer/account detail API test.
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `git diff --check`
- Commit, push, Railway deployment/smoke.

## 2026-05-22 Reports zero cleanup state plan

**Background**:

- User confirmed `/reports/` shows data cleanup metrics all zero.
- Zero cleanup candidates can be a valid state, but the current UI still renders four empty candidate sections and appears like the page has no useful report content.
- The main value of `/reports/` should remain the account operations table; cleanup candidates should be secondary.

**DB change required**: No.

**Implementation scope**:

- Frontend:
  - Show the account operations table before the data cleanup panel.
  - When cleanup candidate count is zero, replace the four empty candidate sections with one concise normal-state message.
  - Keep the detailed candidate evidence UI for nonzero cleanup states.
- Tests/docs:
  - Run React typecheck/build and diff checks.
  - Update the agent report with deployment status.

**Validation plan**:

- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `git diff --check`
- Commit, push, Railway deployment/smoke.

## 2026-05-22 Reports data quality evidence plan

**Background**:

- User confirmed the account-first customer list and asked to continue the next improvement.
- The CRM now needs safer department/contact cleanup groundwork before any merge or transfer tooling.
- `/reports/` already surfaces duplicate/missing data candidates, but candidates need stronger evidence so operators can review the actual department/contact records instead of relying on AI-style inference.

**DB change required**: No.

**Implementation scope**:

- Backend:
  - Add read-only evidence fields to report data quality duplicate account/contact candidates.
  - Include department-level record totals, contact previews, review labels, and suggested review actions.
  - Keep the payload based on existing structured counts for schedules, notes, quotes, and prepayments.
- Frontend:
  - Show the review label, total related records, suggested action, and direct department/contact links on `/reports/`.
  - Keep cleanup candidates read-only; no destructive merge/delete action in this step.
- Tests/docs:
  - Extend the reports API regression test to cover the new evidence fields.
  - Run Django checks, focused tests, React typecheck/build, and diff checks.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- Focused reports API data quality test.
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `git diff --check`
- Commit, push, Railway deployment/smoke.

## 2026-05-22 Customer list account-first plan

**Background**:

- User wants customer 기준을 담당자가 아니라 부서/연구실 계정으로 정리.
- Detail/reports already moved toward department-account ledger, but `/customers/` list still primarily renders individual `FollowUp` rows.
- The next safe step is to add account-grouped rows while preserving existing customer payload for compatibility.

**DB change required**: No.

**Implementation scope**:

- Backend:
  - Add account-grouped `accounts` and `priorityAccounts` payloads to `/reporting/api/customers/`.
  - Group same-department `FollowUp` contacts into one account row.
  - Sum activity/schedule/overdue counts and expose contact count/preview.
  - Keep existing `customers` and `priorityCustomers` payloads unchanged for compatibility.
- Frontend:
  - Add account fields to customer API types.
  - Render `/customers/` main table and priority panel using account rows when available.
  - Make row links open `/accounts/<department_id>/` for department accounts.
- Tests/docs:
  - Add API regression for same-department account grouping.
  - Run focused Django tests and React build.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\tests.py`
- Focused customer API tests.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- Commit, push, Railway deployment/smoke.

## 2026-05-22 Session persistence plan

**Background**:

- User said they are logged in and do not want the session to expire quickly.
- Current local settings explicitly use a 1-day session, while production does not document the desired CRM session lifetime.
- We should improve persistence without weakening authentication to an unlimited session.

**DB change required**: No.

**Implementation scope**:

- Set a clear 30-day default `SESSION_COOKIE_AGE` for local and production.
- Keep `SESSION_COOKIE_HTTPONLY`, `SESSION_COOKIE_SAMESITE='Lax'`, and secure cookies in production.
- Set `SESSION_EXPIRE_AT_BROWSER_CLOSE=False`.
- Keep `SESSION_SAVE_EVERY_REQUEST=True` so active use refreshes expiry.
- Allow Railway/operator override through the `SESSION_COOKIE_AGE` environment variable.

**Validation plan**:

- `python manage.py check`
- `python manage.py diffsettings | findstr SESSION`
- Production unauthenticated smoke remains login-protected.

## 2026-05-22 Reports customer operations XLSX plan

**Background**:

- User asked to continue improvement work and report what changed plus what they should check.
- `/reports/` now shows a department/lab-account operations table, but operators still need a spreadsheet export of the same ledger for review and sharing.
- The export must use the same structured department-account payload as the screen so delivery, quote, prepayment, and service totals do not diverge.

**DB change required**: No.

- Reuse the existing `/reporting/api/reports/` customer operations payload.
- Keep current admin/manager export permission behavior.

**Implementation scope**:

- Backend:
  - Add a reports customer operations XLSX endpoint.
  - Include selected date range and manager salesperson filter in the export URL.
  - Export account rows with delivery split, quotes, prepayments, service counts, latest dates, recent delivery items, and account links.
- Frontend:
  - Add the XLSX link to Reports API types/defaults.
  - Add a `/reports/` `현황 엑셀` action for users who can export.
- Tests/docs:
  - Add XLSX permission/download regression tests.
  - Run Django/React validation.
  - Update `AGENT_REPORT.md`, commit, push, deploy, and provide production manual test steps.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\urls.py reporting\tests.py`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- Focused reports API/XLSX Django tests.
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- Railway deployment status and production bundle/API smoke.

## 2026-05-22 Reports data quality candidates plan

**Background**:

- User asked to continue improvement work without stopping between tasks.
- The next high-value area is duplicate/merge tooling, but destructive merge actions should not be introduced before operators can see candidates.
- First step: add a read-only data quality panel to `/reports/`.

**DB change required**: No.

- Use existing `FollowUp`, `Company`, `Department`, `Schedule`, `History`, `Quote`, and `Prepayment`.

**Implementation scope**:

- Backend:
  - Add `dataQuality` to `/reporting/api/reports/`.
  - Detect department/account name similarity by normalized company+department names.
  - Detect duplicate contact candidates by same account scope and same email/name key.
  - List contacts missing department or company assignment.
- Frontend:
  - Add `dataQuality` types and normalization.
  - Add `/reports/` `데이터 정리 후보` panel.
- Tests/docs:
  - Add reports API regression for cleanup candidates.
  - Update report, commit, push, deploy, then provide manual check steps.

**Validation plan**:

- `python manage.py test reporting.tests.ReactReportsProfileBusinessCardApiTests.test_reports_api_returns_data_quality_cleanup_candidates`
- Existing reports test(s)
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- Railway deployment status and production bundle smoke.

## 2026-05-22 Account contacts detail plan

**Background**:

- User asked to keep moving and to report both progress and what needs manual checking after each task.
- The first account-ledger foundation created `/accounts/<department_id>/`, but the screen still needed a clearer account-level contact roster.
- The next useful step is to make the department/lab account detail feel less like a single 담당자 page.

**DB change required**: No.

- Reuse existing `FollowUp.department` membership.
- Do not add merge/dedupe tables yet.

**Implementation scope**:

- Backend:
  - Add `account` summary payload to customer/account detail APIs.
  - Include accessible same-department contacts with owner, status, priority, pipeline, phone/email, and links.
- Frontend:
  - Extend `CustomerDetailData` with `account` and `contacts`.
  - Show account contact count in profile fields.
  - Add a `계정 담당자` panel with same-department contacts.
- Tests/docs:
  - Extend customer/account detail tests to assert account contact roster.
  - Update `AGENT_REPORT.md` after validation/deployment.

**Validation plan**:

- Focused Django customer/account detail test.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- Commit, push, confirm Railway deployment status, and provide manual test steps.

## 2026-05-22 Department account ledger foundation plan

**Background**:

- User wants the CRM customer basis corrected from one `FollowUp` contact to the real business unit: `Department` / lab account.
- Delivery, quote, prepayment, service, and asset records should be shared by same department/lab.
- Delivery payment classification should be explicit and reusable rather than inferred ad hoc in each screen.
- Customer detail, reports, exports, and AI answers must share the same structured account ledger basis so AI does not guess from notes.

**DB change required**: Yes.

- Add `Schedule.delivery_payment_type` as an explicit delivery payment classification field.
- Backfill existing delivery schedules:
  - `prepayment_deduction` when `Schedule.use_prepayment`, `Schedule.prepayment`, `Schedule.prepayment_amount`, or `PrepaymentUsage` indicates structured prepayment usage.
  - `normal` otherwise.
- Keep existing `use_prepayment`, `prepayment`, `prepayment_amount`, and `PrepaymentUsage` as the financial evidence/ledger data.

**Implementation scope**:

- Backend:
  - Add a small account ledger helper module for department account scope and delivery payment classification.
  - Make customer detail history/schedule/operational sections use same-department account scope.
  - Add `/reporting/api/accounts/<department_id>/` for React account detail.
  - Add `/reporting/api/accounts/<department_id>/delivery-records.xlsx` for account delivery export.
  - Keep `/reporting/api/customers/<followup_id>/` and existing customer export URLs working as compatibility entry points.
  - Align reports and AI delivery split with the shared classification helper.
- Frontend:
  - Treat `/accounts/<department_id>/` as the account detail view.
  - Keep `/customers/<id>/` working, but label the page as department/lab account context.
  - Show explicit payment type labels/evidence in delivery records.
  - Add account links from customer detail and reports where the backend provides them.
- Documentation:
  - Update README to reflect the current Django/React/Railway CRM architecture.
  - Update AGENT_REPORT after validation.

**Validation plan**:

- `python manage.py makemigrations --check --dry-run` before/after as appropriate.
- `python manage.py check`
- Focused Django tests for customer/account detail, reports, delivery export, and AI delivery split.
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- Browser/local smoke on `/customers/<id>/`, `/accounts/<department_id>/`, `/reports/` if a local server is available.
- Commit/push/deploy affected services after validation.

## 2026-05-21 Customer detail department-shared records plan

**Background**:

- User clarified that customer detail records must not be limited to one customer/contact name.
- If multiple FollowUps belong to the same department/lab, delivery, quote, and prepayment records are shared and should appear together.
- This matters for cases such as a customer named "한은영" where records may be attached to another contact in the same department.

**DB change required**: No.

- Reuse existing `FollowUp.department`, `Schedule`, `Quote`, `DeliveryItem`, `Prepayment`, and `PrepaymentUsage`.
- No model fields or migrations are needed.

**Implementation scope**:

- Backend:
  - Add a same-department FollowUp scope helper for customer operational records.
  - Expand customer detail delivery, quote, and prepayment records to all FollowUps in the same department.
  - Expand customer detail prepayment summary and customer delivery XLSX export to the same department scope.
  - Keep existing authentication and user scope behavior; do not expose records outside the currently accessible user scope.
- Frontend:
  - Update customer detail section text to make it clear delivery/quote/prepayment are same-department records.
  - Keep the existing `납품 엑셀` button.
- Tests/docs:
  - Add/update focused tests proving same-department delivery, quote, and prepayment records appear from sibling FollowUps.
  - Update `AGENT_REPORT.md` after validation and deployment.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\tests.py frontend/src/App.tsx`
- Focused customer detail/export tests.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `git diff --check`
- Commit, push, deploy affected Railway services, and smoke production `/customers/471/` plus protected export route behavior.

## 2026-05-21 Customer delivery records Excel export plan

**Background**:

- User wants `/customers/471/` customer detail to support downloading only that customer's delivery records as Excel.
- The customer detail page already shows structured delivery records in React.
- Export must use the same factual delivery split as the customer detail page: structured prepayment fields only.

**DB change required**: No.

- Reuse existing `FollowUp`, `Schedule`, `History`, `DeliveryItem`, `Prepayment`, and `PrepaymentUsage` data.
- No model fields or migrations are needed.

**Implementation scope**:

- Backend:
  - Add an authenticated customer-scoped delivery records XLSX endpoint.
  - Use existing customer access/scope rules and the same operational delivery payload helper.
  - Export one row per delivered item, with a fallback row for delivery schedules without item lines.
  - Include delivery date, schedule id, customer/company/department, owner, status, payment source, prepayment used amount, item, quantity, unit, unit price, total amount, notes, and evidence.
- Frontend:
  - Add the XLSX download link to the React customer detail payload.
  - Add a `납품 엑셀` button to the delivery records section.
  - Keep existing customer detail sections and AI-free behavior.
- Tests/docs:
  - Add focused export tests for auth/scope, XLSX response, and prepayment classification text.
  - Update `AGENT_REPORT.md` after validation and deployment.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\urls.py reporting\tests.py`
- Focused customer delivery export tests.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `git diff --check`
- Commit, push, deploy affected Railway services, and smoke production `/customers/471/` plus protected export route behavior.

## 2026-05-21 Reports customer operational status table plan

**Background**:

- User reported that React `/reports/` is currently not useful and should be rebuilt.
- The desired page is a wide customer-by-customer operational status table.
- It should show the same operational signals surfaced on customer detail: delivery records, quote counts, service records, and prepayment records.
- Delivery status must distinguish structured prepayment-deducted deliveries from normal deliveries.

**DB change required**: No.

- Reuse existing `FollowUp`, `History`, `Schedule`, `DeliveryItem`, `Quote`, `Prepayment`, `PrepaymentUsage`, `CustomerAsset`, and `ServiceCase` data.
- No model fields or migrations are needed.

**Implementation scope**:

- Backend:
  - Keep `/reporting/api/reports/` and its authentication/scope behavior.
  - Add customer-level operational summary rows with quote, delivery, prepayment, and service counts/totals.
  - Classify delivery payment type only from structured schedule/prepayment usage fields.
  - Preserve old top-level metrics enough to avoid breaking callers during the React transition.
- Frontend:
  - Replace the current analytics-style `/reports/` view with a dense, wide customer operations table.
  - Show per-customer delivery count/amount, normal vs prepayment-deducted delivery counts, quote count/amount, prepayment balance/usage, service count, latest dates, and recent delivered items.
  - Keep date and salesperson filters.
  - Remove analytics/AI-style panels from this page.
- Tests/docs:
  - Update focused reports API tests for customer operational rows and structured prepayment classification.
  - Update `AGENT_REPORT.md` after validation and deployment.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\tests.py`
- Focused reports API tests.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `git diff --check`
- Commit, push, deploy affected Railway services, and smoke production `/reports/` plus protected API behavior.

## 2026-05-21 Customer detail operational records plan

**Background**:

- User reported that production React customer detail `/customers/156/` should show what was delivered to that customer and how.
- The page must show service records, quote records, delivery records, and prepayment records.
- Delivery rows must clearly separate structured prepayment-deducted delivery from normal/no-prepayment delivery.
- Customer detail must not show an AI panel; AI should remain available only in dedicated AI/pipeline contexts where intended.

**DB change required**: No.

- Reuse existing `Schedule`, `History`, `Quote`, `DeliveryItem`, `Prepayment`, `PrepaymentUsage`, `CustomerAsset`, and `ServiceCase` data.
- No model fields or migrations are needed.

**Implementation scope**:

- Backend:
  - Extend `/reporting/api/customers/<id>/` with a customer-scoped operational records payload.
  - Include service, quote, delivery, and prepayment record lists plus counts/totals.
  - Classify delivery payment type from `Schedule.use_prepayment`, `Schedule.prepayment`, `Schedule.prepayment_amount`, and `PrepaymentUsage` only.
  - Keep unauthenticated access blocked and existing `/reporting/*` routes/API behavior preserved.
- Frontend:
  - Add operational record sections to React `/customers/<id>/`.
  - Render delivery badges for `선결제 차감 납품` vs `일반 납품` with structured evidence/usage where present.
  - Keep address/detail visibility and existing edit/assets/prepayment summary behavior.
  - Ensure no customer-detail AI panel is rendered.
- Tests/docs:
  - Add focused API tests for operational record payload shape and delivery prepayment classification.
  - Update `AGENT_REPORT.md` after validation and deployment.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\tests.py`
- Focused customer detail summary API tests.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `git diff --check`
- Commit, push, deploy affected Railway services, and smoke production `/customers/156/` plus protected API behavior.

## 2026-05-21 AI prepayment delivery split factuality plan

**Background**:

- AI Workspace answered a request to split deliveries into prepayment vs normal payment by inferring from memo text.
- The CRM already stores structured prepayment usage on delivery schedules through `Schedule.use_prepayment`, `Schedule.prepayment`, `Schedule.prepayment_amount`, and `PrepaymentUsage`.
- The fix should make AI answers use those structured fields, not note wording, previous AI logs, or delivery memo guesses.

**DB change required**: No.

- Reuse existing `Schedule`, `DeliveryItem`, `Prepayment`, and `PrepaymentUsage` fields.
- No model fields or migrations are needed.

**Implementation scope**:

- Enrich AI quote/delivery gathering so each delivery carries structured prepayment classification and usage evidence.
- Add an AI Workspace `deliveryPaymentSplit` context for prepayment-used deliveries and deliveries with no prepayment usage record.
- Add fallback and prompt rules for 선결제/일반결제/선결제 없이 납품 분리 questions:
  - classify as prepayment only from structured schedule/prepayment usage fields;
  - never classify from memo text alone;
  - phrase non-prepayment rows as "선결제 사용 기록 없음" unless a separate payment method field exists.
- Add focused tests for context, fallback answer behavior, and OpenAI prompt payload/rules.

**Validation plan**:

- `python -m py_compile ai_chat\services.py reporting\views.py reporting\tests.py`
- Focused AI Workspace tests for prepayment delivery split.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- Push and deploy the runtime backend/frontend source through Railway if validation passes.

## 2026-05-20 Customer asset direct create deployment recovery plan

**Background**:

- Railway recovered enough to deploy, but initial CLI local uploads to `backboard` timed out with 504/operation timeout.
- The backend service already had GitHub source `ddd418/sales-note`; the frontend service was previously CLI-upload based and needed GitHub source/root/start-command separation for reliable deploys.
- The runtime feature is `/assets/` direct `장비 등록` with existing Django auth/API preservation.

**DB change required**: No.

**Deployment scope**:

- Push runtime feature commit to `main`.
- Deploy `web` from GitHub commit containing the backend API changes.
- Connect `sales-note-frontend` to `ddd418/sales-note` with `/frontend` root directory.
- Add frontend Node/runtime deploy config so Railway builds with supported Node and starts `server.mjs` via `npm run start`.
- Verify production unauthenticated smoke:
  - `/assets/` static shell returns 200.
  - JS bundle contains the create flow marker.
  - protected customer-assets API returns 401 for anonymous users.
  - login route returns 200 through the frontend proxy.

**Validation plan**:

- Re-run frontend build after deploy config changes.
- Poll Railway deployment statuses for `web` and `sales-note-frontend`.
- Run production smoke against `https://sales-note-frontend-production.up.railway.app`.
- Update `AGENT_REPORT.md` and `NEXT_TASK.md` with deployment status and manual server test process.

## 2026-05-20 Customer asset directory direct create local plan

**Background**:

- Railway is currently unavailable for user-side access, so this batch will be implemented and verified locally only.
- The previous `/assets/` operational V2 lets users update assets, service cases, and calibration records from the directory, but new asset creation still requires entering a customer detail page first.
- The desired UX is a direct `장비 등록` flow on `/assets/` that selects a customer/follow-up, creates a `CustomerAsset`, and then opens the new asset in the directory drawer.

**DB change required**: No.

- Reuse `CustomerAsset` and the existing `customer_asset_save_api` rules.
- Do not add model fields or migrations.

**Implementation scope**:

- Backend:
  - Extend `/reporting/api/customer-assets/` with `canManage`, manager read-only message, and direct-create customer options.
  - Reuse existing customer-scoped asset create URLs so manager blocking and owner/admin permission checks stay aligned with customer detail creation.
- Frontend:
  - Add a `장비 등록` CTA and inline create panel to `/assets/`.
  - Let users select a customer/follow-up, enter the same asset fields used elsewhere, save, clear directory filters, and select the created asset via `asset=<id>`.
  - Keep managers read-only by hiding/disabling the create panel.
- Tests/docs:
  - Add focused backend tests for direct-create metadata and manager read-only behavior.
  - Update `AGENT_REPORT.md` after local validation.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\urls.py reporting\tests.py`
- Focused customer asset API tests.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npx tsc --noEmit --pretty false`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- Local browser smoke for `/assets/` if local servers are started successfully.
- `git diff --check`

## 2026-05-19 Customer asset directory operational V2 plan

**Background**:

- Global CRM benchmark review identified equipment/assets, A/S cases, and calibration history as a priority gap.
- React `/assets/` already exists as a searchable directory, but it is mostly read-only and still pushes operational edits back to customer detail.
- User wants React stabilized quickly so legacy Django frontend pages can later be closed safely.

**DB change required**: No.

- Reuse `CustomerAsset`, `ServiceCase`, `CalibrationRecord`, and existing upload fields.
- No migrations or new models are planned for this batch.

**Implementation scope**:

- Backend:
  - Extend the customer asset directory API with work queue items and asset-scoped mutation/download links.
  - Add asset-scoped POST APIs for asset updates, service case create/update, and calibration create/update.
  - Add scoped GET APIs for service report and calibration certificate downloads.
  - Preserve existing customer-detail asset APIs and existing permission behavior.
- Frontend:
  - Add an operational work queue to `/assets/`.
  - Add row selection and a detail drawer for asset editing, service case create/update, calibration create/update, and file download links.
  - Preserve existing filters and support restoring a selected asset from `asset=<id>`.
- Tests/docs:
  - Add focused API tests for scoped mutations, manager/other-scope denial, downloads, and work queue payload.
  - Update `AGENT_REPORT.md` after validation.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\urls.py reporting\tests.py`
- Focused customer asset API tests.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npx tsc --noEmit --pretty false`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `git diff --check`

## 2026-05-19 Backend public URL exposure reduction plan

**Background**:

- User wants to eventually close `web-production-2cc17.up.railway.app`, remove remaining Django frontend paths, and delete legacy template files.
- Immediate deletion is not safe until React parity and production manual verification are complete.
- The current frontend server still redirects non-migrated legacy full-page requests to the backend public URL, which keeps that URL visible to users.

**DB change required**: No.

- Frontend server routing only.
- Preserve Django backend, APIs, auth/session, static/media, files, exports, OAuth, and remaining fallback pages.

**Implementation scope**:

- Remove the hardcoded production backend URL fallback from `frontend/server.mjs`.
- Keep migrated core CRM legacy routes redirecting to React routes.
- Stop redirecting non-migrated legacy pages to the backend public URL.
- Proxy remaining legacy `/reporting/*`, `/todos/*`, and `/ai/*` pages through the frontend domain during the transition.
- Document the shutdown path: React parity, backend private networking, public backend domain removal, then template cleanup.

**Validation plan**:

- `cd frontend; node --check server.mjs`
- `cd frontend; npm run build`
- Local frontend smoke with `DJANGO_BASE_URL` set:
  - Core legacy URL still redirects to React.
  - Non-migrated legacy URL no longer returns a `Location` header pointing to backend public URL.
  - `/reporting/api/*` remains proxied/protected.
- Commit, push, deploy `sales-note-frontend`, then production smoke the same behavior.

## 2026-05-19 Core CRM Django frontend shutdown phase 1 plan

**Background**:

- User wants to close the Django frontend quickly and stabilize React as the primary CRM UI.
- First batch is core CRM only: dashboard, customers/followups, notes/histories, schedules, and pipeline.
- Template deletion is intentionally deferred until production manual verification is complete.

**DB change required**: No.

- Redirect and React link cleanup only.
- Preserve existing models, migrations, APIs, auth, file handling, exports, and OAuth/session routes.

**Implementation scope**:

- Backend:
  - Add authenticated legacy GET/HEAD redirects from core Django template URLs to React routes.
  - Preserve non-GET legacy form behavior for the transition period.
  - Keep `/reporting/api/*`, login/logout, static/media, export/download, Gmail/IMAP/OAuth, manager/admin, and non-core pages on Django.
- Frontend server:
  - Redirect the same core `/reporting/*` GET/HEAD page URLs to React instead of proxying them to Django.
  - Continue proxying APIs, auth/session routes, static/media, and non-GET legacy actions.
- React:
  - Replace visible core CRM links that point at Django templates with React routes where React equivalents exist.
  - Preserve export/download/OAuth links.
- Docs:
  - Update `AGENT_REPORT.md` and `NEXT_TASK.md` with the deployed state and next batch.

**Validation plan**:

- `python -m py_compile reporting\urls.py reporting\react_redirects.py reporting\tests.py`
- Focused redirect/auth tests for core legacy URLs.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; node --check server.mjs`
- `cd frontend; npx tsc --noEmit --pretty false`
- `cd frontend; npm run build`
- `git diff --check`
- Commit, push, deploy Railway `web` and `sales-note-frontend`, then smoke production legacy redirects and React bundle/API protection.

## 2026-05-19 AI asset/service/calibration action integration plan

**Background**:

- User manually verified the latest AI answer readability fix and asked to continue the previous CRM/global feature work.
- Customer asset/service/calibration v1 and the `/assets/` directory already exist.
- The known remaining gap is that equipment/service/calibration signals are visible in React, but not yet surfaced as AI Workspace execution recommendations.

**DB change required**: No.

- Reuse existing `CustomerAsset`, `ServiceCase`, `CalibrationRecord`, and `AIWorkspaceActionFeedback`.
- Do not add migrations or change existing data shape.

**Implementation scope**:

- Backend:
  - Add open/overdue service cases to AI Workspace `actionQueue`.
  - Add due/overdue calibration records to AI Workspace `actionQueue`.
  - Support rebuilding these action ids for draft generation and feedback submission.
  - Include scoped asset/service/calibration actions in department and all-department AI question context.
  - Keep existing user ownership, department scope, action feedback hiding, and auth/AI permission rules.
- Frontend:
  - Add action kind labels/counts/types for service and calibration actions.
  - Add asset links in action cards where available.
  - Keep `/assets/` creation/editing behavior unchanged.

**Validation plan**:

- Add focused tests proving:
  - AI Workspace summary includes service and calibration actions.
  - Department-scoped summary filters these actions to the selected department.
  - Draft rebuild works for a service/calibration action after it falls out of the current top queue.
- Run:
  - `python -m py_compile reporting\views.py reporting\tests.py`
  - `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests --verbosity=1`
  - `python manage.py check`
  - `python manage.py makemigrations --check --dry-run`
  - `cd frontend; npx tsc --noEmit --pretty false`
  - `cd frontend; npm run build`
  - `cd frontend; node --check server.mjs`
  - `git diff --check`

## 2026-05-19 AI email waiting same-followup reply rule plan

**Background**:

- User clarified that if a received email is connected to the same customer/follow-up, that should be enough to treat the sent email as having a reply.
- The previous fix still required same follow-up plus normalized subject/participants when thread IDs differ.
- CRM usage should prioritize the explicit follow-up/customer connection over brittle mail-thread metadata.

**DB change required**: No.

- Reuse `EmailLog.followup`, `sent_at`, `received_at`, `created_at`, and existing email type/status fields.
- No migration or schema change.

**Implementation scope**:

- Backend:
  - Treat any received email on the same follow-up after the sent email time as a reply for `email_waiting` suppression.
  - Keep the requirement that the sent email must be connected to a follow-up.
  - Leave the existing exact-thread behavior implicitly covered by the same follow-up rule.
- Tests:
  - Add/adjust regression coverage where received mail has the same follow-up but different thread id, different subject, and no matching participant metadata.
  - Keep "no received reply" and email waiting dedupe tests passing.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\tests.py`
- Focused email-waiting tests.
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

## 2026-05-19 AI email waiting reply detection plan

**Background**:

- User reported that the same "오늘 내가 해야할 일이 있을까?" AI answer told them to check whether Kim Myeonghwan had replied.
- The reply had already arrived, so the AI action queue treated a replied sent email as still waiting.
- Existing email-waiting suppression only checks received mail by matching Gmail/message thread identifiers, which can miss replies imported with a different or missing thread id.

**DB change required**: No.

- Reuse `EmailLog` fields: `followup`, `email_type`, `sent_at`, `received_at`, `in_reply_to`, thread/message ids, sender/recipient, and subject.
- No migration or schema change.

**Implementation scope**:

- Backend:
  - Add a helper that checks whether a sent email has a received reply after it was sent.
  - Keep the existing exact thread/message id match.
  - Add fallback matching for the same followup, normalized subject, and reciprocal email participant.
  - Use this helper before adding `email_waiting` actions to the AI action queue.
- Tests:
  - Add regression coverage for a Kim Myeonghwan-style reply where the received email has a different thread id but same followup, same normalized subject, and reciprocal sender/recipient.
  - Keep existing email-waiting queue tests passing.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\tests.py`
- Focused email-waiting action queue tests.
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

## 2026-05-19 AI verified memory and recent outbound mail task filtering plan

**Background**:

- User reported that an all-department AI question (`오늘 내가 해야할 일이 있을까?? 이다민 연구원이랑 김기윤연구원 한은영교수 제외하고`) ignored active verified memory.
- The specific active memory says Moon Saerom's pipette label/model follow-up was already handled via KakaoTalk and resolved.
- User also noted that Lee Junseo had already been emailed yesterday, but the AI still treated that customer as a generic June follow-up.

**DB change required**: No.

- Reuse `AIWorkspaceMemory`, `EmailLog`, and existing AI Workspace context payloads.
- No migration or data model change.

**Implementation scope**:

- Backend:
  - Before generating AI answers, filter `recommendedActions` and `openFollowups` according to the actual question.
  - Remove candidates that match explicit exclusion names in the question.
  - Remove candidates that match active verified memories containing completion/resolution signals.
  - For "today / 해야 할 일" task questions, remove candidates that already have a recent outbound email/contact in `recentEmails`.
  - Return filtered/skipped action diagnostics in the question response context so production behavior can be checked without exposing unrelated data.
  - Strengthen prompt rules so OpenAI must treat the filtered action list as the executable list and mention skipped/resolved candidates only if useful.
- Tests:
  - Add regression coverage for verified memory suppressing a resolved customer action.
  - Add regression coverage for recent sent email suppressing a "today task" candidate.
  - Add regression coverage for explicit exclusion names.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\tests.py`
- Focused AI Workspace filtering tests.
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

## 2026-05-19 AI workspace readable line-break plan

**Background**:

- User confirmed the AI answer is now freer, but long single-paragraph answers are hard to read.
- Example: a detailed Seoul National University lab sales-cycle answer returned useful content, but sections and numbered points were inline instead of separated by line breaks.

**DB change required**: No.

- Backend prompt/normalization and display formatting only.
- Preserve the free-form answer behavior from the previous fix.

**Implementation scope**:

- Keep AI answer format flexible, but ask the model to use readable paragraph breaks.
- Add backend normalization that inserts line breaks before inline numbered sections like `1)`, `2)`, `3)` when the answer arrives as one long paragraph.
- Preserve existing newlines for prompt/email/artifact generation.
- Add focused tests for readability formatting and rerun AI validation/build checks.
- Update `AGENT_REPORT.md`, commit, push, deploy, and smoke test.

**Current status**:

- Implementation, local validation, runtime commit/push, Railway backend deployment, and production smoke are complete. User production manual verification is next.

## 2026-05-19 React Reports/Profile/Business Cards UI polish plan

**Background**:

- User completed production manual verification for the newly migrated React pages.
- User requested proper UI improvement for each page created in that batch.
- Target pages: `/reports/`, `/mailbox/business-cards/`, `/profile/`.

**DB change required**: No.

- Frontend-only visual and interaction polish.
- Preserve existing React routes, Django JSON APIs, permissions, and fallback routes.

**Implementation scope**:

- Reports:
  - Improve scan hierarchy for filters, metrics, activity mix, customer ranking, and operational risk tables.
  - Keep reporting dense and internal-CRM oriented rather than marketing-style.
- Business cards:
  - Make list/editor layout more usable, improve card state, default badge, preview surface, and form rhythm.
  - Preserve isolated iframe preview behavior.
- Profile:
  - Make account, role, email connection, and password panels easier to scan and act on.
  - Preserve existing submit/disconnect flows.
- Validation:
  - Run frontend type check/build.
  - Use Playwright or equivalent local browser verification on the three target routes.
  - Update `AGENT_REPORT.md`, commit, push, deploy, and smoke test.

**Current status**:

- Implementation, local validation, runtime commit/push, Railway backend/frontend deployment, and production smoke are complete. User production manual verification is next.

## 2026-05-19 AI workspace free-form answer plan

**Background**:

- User reported that AI workspace answers are too template-like.
- Example failure: when asking for a copy-paste prompt for an external AI strategy consultation, the answer still forced `추천 판단`, `버릴 선택`, `판단 이유`, `예외 조건`, `추천 접근`, and action-card sections.

**DB change required**: No.

- Prompting and response normalization change only.
- Preserve existing AI permissions, question logging, feedback memory, CRM context, and JSON API contract.

**Implementation scope**:

- Make the AI answer style follow the user's requested deliverable instead of forcing one strategy template.
- Keep `decision`, `perspective`, and `actionItems` optional, used only when the question actually benefits from those structures.
- Ensure external-AI prompt, email draft, script, memo, and similar generation requests return the requested artifact directly.
- Preserve structured CRM action cards for whole-workspace prioritization questions where action lists are the actual request.
- Add focused backend tests and rerun AI/frontend validation.

**Current status**:

- Implementation, local validation, runtime commit/push, Railway backend/frontend deployment, and production smoke are complete. User production manual verification is next.

## 2026-05-19 Mailbox bugfix and sales-note activity label plan

**Background**:

- User reported three mailbox bugs after the React migration work:
  - Scheduled emails are not dispatched when their scheduled time arrives.
  - Replying from a sent-only thread sends the reply to the current user instead of the original recipient.
  - Rich mail formatting is broken in that reply path.
- User also requested that the sales-note activity type currently shown as `서비스` be renamed to `메모`.

**DB change required**: No schema/data field change expected.

- Scheduled email processing and reply behavior use existing `ScheduledEmail` and `EmailLog` models.
- The activity type request should preserve the existing stored value where possible and change the user-facing label.
- If Django records a choices-only migration for label state, verify that it does not alter table schema or stored rows.

**Implementation scope**:

- Enable the inline scheduled-email dispatcher by default on Railway server processes while keeping management commands safe.
- Make sent-only thread replies target the original recipient both in React and Django fallback flows.
- Preserve sanitized rich HTML when replying from sent-only threads.
- Rename the sales-note `service` activity label to `메모` in model/options/frontend surfaces without touching equipment service-case wording.

**Validation plan**:

- Focused Django mailbox tests for scheduled dispatch, sent-only reply recipient, and rich reply HTML preservation.
- Focused Django tests/API checks for sales-note activity labels.
- `python -m py_compile` on touched backend files.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run` after deciding whether a choices migration is required.
- `cd frontend; npx tsc --noEmit --pretty false`
- `cd frontend; npm run build`
- `git diff --check`

**Current status**:

- Implementation, local validation, commit/push, Railway backend/frontend deployment, and production smoke are complete. User production manual verification is next.

## 2026-05-19 Reports/Profile/Business Cards React migration plan

**Background**:

- User confirmed that the legacy analytics, business cards, and profile workflows should now be moved into React.
- Before migration, the existing Django views/templates and the global benchmark reference were reviewed.
- Decision: improve analytics with equipment/service/calibration KPIs from the global reference, while migrating business cards and profile as focused parity screens with React CRM UX.

**DB change required**: No.

- Reuse existing `History`, `FollowUp`, `CustomerAsset`, `ServiceCase`, `CalibrationRecord`, `BusinessCard`, `User`, and `UserProfile` models.
- No model fields or migrations are expected.
- Preserve existing `/reporting/analytics/`, `/reporting/business-cards/`, and `/reporting/profile/` Django fallback pages until production manual verification is complete.

**Implementation scope**:

- Backend:
  - Add React-facing JSON APIs for reports, profile, and business cards under `/reporting/api/*`.
  - Preserve session authentication, CSRF behavior, company/user scoping, manager/admin visibility, and owner-only business card access.
  - Keep existing analytics CSV/XLSX export endpoints and expose their links through the reports API.
  - Return active business cards by default for React and keep soft delete behavior.
- Frontend:
  - Replace the temporary fallback pages with real React screens.
  - Use canonical React routes `/reports/`, `/mailbox/business-cards/`, and `/profile/`.
  - Keep `/analytics/` and `/business-cards/` as aliases to the new React screens.
  - Update navigation to point to canonical routes.
  - Render business card signature previews in an isolated preview surface rather than injecting into the app DOM.
- Documentation:
  - Update `AGENT_REPORT.md` with implementation result, validation, deployment status, known limitations, and manual production test process.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\gmail_views.py reporting\urls.py reporting\tests.py`
- Focused Django tests for reports/profile/business card APIs.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `git diff --check`
- Production smoke after Railway deploy:
  - React `/reports/`, `/analytics/`, `/mailbox/business-cards/`, `/business-cards/`, `/profile/` return 200.
  - Anonymous `/reporting/api/reports/`, `/reporting/api/profile/`, and `/reporting/api/business-cards/` return login-required JSON.
  - Legacy Django fallback routes remain protected/available.

**Current status**:

- Implementation, local validation, commit/push, Railway backend/frontend deployment, and production smoke are complete. User production manual verification is next.

## 2026-05-19 React legacy fallback menu visibility plan

**Background**:

- User clarified that the legacy analytics, business cards, and profile entries are still not visible from the React side.
- The previous route canonicalization clarified that `/reporting/analytics/`, `/reporting/business-cards/`, and `/reporting/profile/` are Django fallback pages, but it did not expose React-side menu entries.
- The immediate need is menu visibility and a React entry point, not full React feature parity for these three workflows in this batch.

**DB change required**: No.

- No model, migration, permission, or data-shape changes are required.
- Preserve the Django fallback pages and authenticated behavior.

**Implementation scope**:

- Backend:
  - Add `analytics`, `businessCards`, and `profile` items to `GET /reporting/api/navigation/` so logged-in React users see them in the sidebar.
  - Keep menu hrefs on React-owned shell routes: `/analytics/`, `/business-cards/`, `/profile/`.
- Frontend:
  - Add the same fallback entries to static React navigation for API-unavailable states.
  - Add icons, route metadata, and current-view detection for `/analytics/`, `/business-cards/`, and `/profile/`.
  - Render lightweight React shell pages that link to the existing Django fallback pages for the actual legacy workflow.
- Tests:
  - Add focused navigation API coverage for anonymous protection and authenticated menu item visibility.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\tests.py`
- Focused Django navigation API tests.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npx tsc --noEmit --pretty false`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `git diff --check`
- Production smoke after deploy:
  - `/reporting/api/navigation/` includes `analytics`, `businessCards`, and `profile` for authenticated users.
  - Frontend `/analytics/`, `/business-cards/`, `/profile/` return 200.
  - Legacy fallback URLs still redirect/canonicalize as previously verified.

**Current status**:

- Implementation, local validation, commit/push, Railway backend/frontend deployment, and production smoke are complete. User production manual verification is next.

## 2026-05-19 Frontend legacy Django route canonicalization plan

**Background**:

- User pointed out that `https://sales-note-frontend-production.up.railway.app/reporting/analytics/`, `/reporting/business-cards/`, and `/reporting/profile/` are not React screens.
- These routes are intentionally still Django fallback pages from the previous menu triage, but the frontend service currently proxies `/reporting/*`, which can make legacy Django template pages appear under the React frontend domain.
- React should not pretend these legacy pages are migrated. API calls still need same-origin proxying for the React app.

**DB change required**: No.

- No model, migration, permission, or data-shape changes are required.
- Preserve Django legacy pages and `/reporting/api/*` behavior.

**Implementation scope**:

- Frontend server:
  - Redirect full-page `GET`/`HEAD` requests for legacy Django page namespaces (`/reporting/*`, `/todos/*`, `/ai/*`) to the backend Django canonical domain.
  - Continue proxying `/reporting/api/*`, `/static/*`, `/media/*`, frontend-domain session routes (`/reporting/login/`, `/reporting/logout/`, Gmail/IMAP connect flows), and non-GET legacy form/API actions to Django.
  - Update the fallback Django backend URL used by the frontend server to the current production backend domain.
- Documentation:
  - Record that analytics, business cards, and profile remain Django fallback screens until explicit React replacements are built and manually verified.

**Validation plan**:

- `cd frontend; node --check server.mjs`
- `cd frontend; npm run build`
- Local production-server smoke:
  - `/reporting/analytics/`, `/reporting/business-cards/`, `/reporting/profile/` redirect to the Django backend domain.
  - `/reporting/api/navigation/` remains proxied and login-protected.
  - `/ai-workspace/` remains a React route.
- Production smoke after Railway frontend deploy with the same URLs.

**Current status**:

- Implementation, local validation, commit/push, Railway frontend deployment, `DJANGO_BASE_URL` environment update, and production smoke are complete. User production manual verification is next.

## 2026-05-19 Django menu triage and React navigation cleanup plan

**Background**:

- Before adding global features that include equipment/assets, the Django sidebar menu needs a quick product-fit triage.
- The user chose the scoped option: classify menus and clean React navigation/quick actions, without building a new React screen in this batch.
- React remains the primary CRM frontend. Django templates remain as authenticated fallback/admin/compatibility screens.

**DB change required**: No.

- No model, migration, permission, or data-shape changes are required.
- Preserve `/reporting/*`, `/todos/*`, `/ai/*`, and all existing legacy fallback routes.

**Menu decision matrix**:

| Django menu/workflow | Decision | Runtime handling |
| --- | --- | --- |
| 대시보드, 고객, 장비, 파이프라인, 영업노트, 일정, 업무, 메일, 주간보고, 서류, 제품, 선결제, AI | React primary | Keep in React navigation and React quick actions. |
| 고객사/부서/카테고리 관리 | Django fallback | Do not add to React top navigation yet; keep authenticated Django routes/API for customer create/edit support. |
| 고객 리포트 | Django fallback / not a React main menu | Remove from React primary shortcuts; keep legacy URL available. |
| 관리자/사용자 관리, 업체 조회, 프로필, 백업 | Admin/ops fallback | Do not expose as React CRM main menu in this pass. |
| Analytics/report exports | Django fallback | Keep exports and analytics routes; do not add to React main menu in this pass. |
| Django TODOLIST, Django mailbox, Django product/prepayment/document management links | Legacy fallback | Remove from route-hub shortcuts where React parity already exists; keep detailed fallback links only where useful. |
| 명함 관리 | Django fallback | Keep route available; do not migrate or add to React navigation in this pass. |

**Implementation scope**:

- Backend:
  - Keep `GET /reporting/api/navigation/` response shape unchanged and continue returning only React CRM primary menu items.
  - Change dashboard and notes API link defaults to prefer React routes where React screens already exist.
- Frontend:
  - Replace route hub shortcuts that point at legacy Django pages with React-first links.
  - Fix AI route hub links from `/ai/` to `/ai-workspace/`.
  - Remove customer/notes list side shortcuts that promote `고객 리포트`, `고객사 관리`, or `Django 영업노트` as primary actions.
  - Keep detailed/contextual Django fallback links for edit/detail/export workflows that still need them.
- Documentation:
  - Record the final menu triage, preserved legacy routes, validation, deployment, and manual test process in `AGENT_REPORT.md`.

**Validation plan**:

- `python -m py_compile reporting\views.py`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npx tsc --noEmit --pretty false`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `git diff --check`
- Production smoke after Railway deploy:
  - `/reporting/api/navigation/` remains login-protected for anonymous users.
  - React `/dashboard/`, `/customers/`, `/notes/?review=unreviewed`, `/pipeline/`, `/ai-workspace/` return 200 from frontend.
  - Legacy fallback `/reporting/companies/`, `/reporting/customer-report/`, `/reporting/analytics/` remain protected/available behind login.

**Current status**:

- Implementation, local validation, commit/push, Railway deployment, and production smoke are complete. User production manual verification is next.

## 2026-05-18 Customer detail AI removal plan

**Background**:

- User clarified that the customer detail AI integration should not be a copied/legacy Department AI surface.
- Customer-detail AI should be removed because the AI Workspace menu already covers AI questions.
- Schedule detail AI coach remains in scope and should not be removed.

**DB change required**: No.

- Do not delete existing AI question logs, including any `source=customer_detail` rows.
- Preserve AI Workspace APIs, schedule AI coach, and existing `/reporting/*` authentication/routes.

**Implementation scope**:

- Backend:
  - Remove customer detail `aiDepartment` payload from the customer detail API.
  - Remove the customer-detail AI question API route/view and customer-detail question helper context.
  - Remove customer-detail AI question API tests.
- Frontend:
  - Remove all AI UI from React customer detail, including the Department AI card/result panel and the customer situation question panel.
  - Remove customer-detail AI question client/type/state/styles.
  - Keep shared AI Workspace and pipeline AI types/components if still used outside customer detail.
- Tests:
  - Update customer detail API expectations.
  - Keep schedule AI coach regression coverage.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\urls.py reporting\tests.py`
- Focused customer-detail API and schedule AI coach tests.
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npx tsc --noEmit --pretty false`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `git diff --check`

**Current status**:

- Implementation, backend/frontend validation, local smoke, commit/push, Railway deployment, and production smoke are complete. User production manual verification is next.

## 2026-05-18 AI cost/speed optimization and detail AI integration plan

**Background**:

- User completed manual verification for the previous AI Workspace memory-management work.
- Next task is to make the existing AI runtime cheaper/faster without weakening quality, then bring scoped AI help into React customer and schedule detail screens.
- Customer detail AI should answer user questions only, scoped to the current customer plus department background.
- Schedule detail AI should act as an execution coach that recommends how to handle the current schedule, not as a generic question box.

**DB change required**: No.

- Reuse existing AI logs for customer-detail questions.
- Do not persist schedule coach output in v1.
- Preserve all existing `/reporting/*` routes and legacy screens.

**Implementation scope**:

- Backend:
  - Centralize safe OpenAI model defaults around a fast/cost-conscious model while preserving environment overrides.
  - Add prompt-cache parameters and lightweight token/cached-token logging to existing OpenAI calls.
  - Add authenticated customer-detail AI question API scoped to one customer plus department context.
  - Add authenticated schedule-detail AI coach API that generates recommendations without saving them.
- Frontend:
  - Add a customer-detail AI question panel in React.
  - Add a schedule-detail AI coach panel in React with an option to apply the generated report-note draft locally.
  - Keep schedule coach recommendations on the detail page only.
- Tests:
  - Cover permissions, scoping, logging/no-storage behavior, and fallback responses for the new APIs.

**Validation plan**:

- `python -m py_compile ai_chat\services.py reporting\views.py reporting\urls.py reporting\tests.py`
- Focused Django tests for customer-detail AI question and schedule AI coach APIs.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npx tsc --noEmit --pretty false`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `git diff --check`

**Current status**:

- Backend APIs, React panels, focused tests, full AI Workspace regression tests, Django checks, frontend type-check/build, local anonymous route smoke, commit/push, Railway deployment, and production smoke are complete. User production manual verification is next.

## 2026-05-18 AI Workspace memory management v1 plan

**Background**:

- User completed production manual verification for the AI Workspace verified memory foundation.
- Next task is to let users manage their own approved AI memories from React before moving to non-AI work.
- Current `AIWorkspaceMemory` already stores user-approved memory/corrections and injects only active memories into future AI question context.

**DB change required**: No.

- Reuse existing `AIWorkspaceMemory`.
- Do not create shared/company-wide memory in v1.
- Do not hard-delete memories; use `is_active` so audit/context history remains recoverable.

**Implementation scope**:

- Backend:
  - Add authenticated, `can_use_ai`-guarded memory list API for the current user's memories only.
  - Add current-user-only memory update API for title, content, type, scope, and department.
  - Add current-user-only active/inactive toggle API.
  - Keep inactive memories out of AI question `verifiedMemories`.
- Frontend:
  - Add an AI Workspace `검수 기억 관리` panel.
  - Support status/type/scope/keyword filters, inline edit, and active/inactive toggle.
  - Refresh AI Workspace data after create/update/toggle so context counts stay current.
- Tests:
  - Cover list permissions, current-user scoping, filters, update/toggle ownership, inaccessible department blocking, and active-memory context injection.

**Validation plan**:

- `python -m py_compile reporting\models.py reporting\views.py reporting\urls.py reporting\tests.py`
- Focused `reporting.tests.AIWorkspaceSummaryApiTests` memory API tests.
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npx tsc --noEmit --pretty false`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `git diff --check`

**Current status**:

- Backend APIs, React panel, tests, Django checks, frontend build, local route smoke, commit/push, Railway deployment, production smoke, and user production manual verification are complete.

## 2026-05-18 AI Workspace quality and verified memory plan

**Background**:

- User wants AI quality to be stabilized before moving to other CRM/React migration work.
- Current AI Workspace already stores question/answer logs and has backend support for answer feedback, but there is no explicit user-approved long-term memory UI.
- AI must not automatically treat its own previous answers as facts. CRM records, product facts, emails, and user-verified corrections must outrank raw AI history.

**DB change required**: Yes.

- Add a scoped `AIWorkspaceMemory` table for user-approved memories/corrections.
- Store user, optional department, scope type, memory type, title, content, source question log, source feedback, active flag, and timestamps.
- Do not alter existing CRM data tables or delete existing AI question logs.

**Implementation scope**:

- Backend:
  - Add `AIWorkspaceMemory` model, admin registration, migration, and payload helper.
  - Add API endpoint to save verified memories from an AI question answer.
  - Include active verified memories in department/all-department AI question context.
  - Include recent same-scope question logs only as conversation context, explicitly lower priority than CRM facts and verified memories.
  - Tighten prompt rules so verified memory is strong guidance, while raw AI history is weak continuity only.
- Frontend:
  - Add answer review controls in AI Workspace: `맞음`, `틀림`, `정정 저장`, `앞으로 기억`.
  - Use existing question feedback API for `맞음`/`틀림`/style feedback.
  - Use the new memory API for approved corrections and durable memory.
  - Show saved memory confirmation without leaving the AI page.
- Tests:
  - Cover memory permission, department scoping, source question ownership, and context injection.
  - Cover existing question feedback API enough to ensure `incorrect` requires a comment.

**Validation plan**:

- `python -m py_compile reporting\models.py reporting\views.py reporting\urls.py reporting\admin.py reporting\tests.py`
- `python manage.py makemigrations --check --dry-run` before migration creation to confirm only intended change.
- `python manage.py makemigrations reporting`
- Focused AI Workspace tests.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npx tsc --noEmit --pretty false`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `git diff --check`

**Current status**:

- Backend model/API/context, React review UI, focused tests, Django checks, frontend build, commit, push, Railway backend/frontend deploy, and production smoke checks are complete. User production manual verification is next.

## 2026-05-18 React tasks/TODO v2 detail plan

**Background**:

- User completed manual verification for React Tasks/TODO v1.
- V1 covers list/create/request/status/manager assignment, but task rows still fall back to Django for detail, edit/delete, logs, and attachments.
- Existing `todos` models already include `TodoAttachment` and `TodoLog`, so v2 can extend React without DB changes.

**DB change required**: No.

**Implementation scope**:

- Backend:
  - Add React task detail API for `/tasks/<id>/`.
  - Return task metadata, attachments, and recent activity logs.
  - Add scoped update, delete, and attachment upload APIs.
  - Preserve existing `/todos/*` legacy screens as fallback.
- Frontend:
  - Add `/tasks/<id>/` React detail route.
  - Link task cards to React detail.
  - Show task summary, description, related customer, people, attachments, logs, status actions, edit form, and delete/upload actions when permitted.
- Tests:
  - Add focused API coverage for task detail permissions, update/delete, and attachment upload.

**Validation plan**:

- `python -m py_compile todos\views.py todos\tests.py reporting\urls.py`
- Focused `todos.tests.ReactTasksApiTests` detail/update/delete/upload tests.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npx tsc --noEmit --pretty false`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `git diff --check`

**Current status**:

- Implementation, local validation, commit, and push complete. Railway platform outage caused failed deployments and temporary edge fallback 404. Production availability was restored after `sales-note-frontend` existing-image redeploy and user-triggered `web` deploy. `web` is running commit `1469a9e`; frontend is serving the previous stable image, so deploy the latest frontend bundle only after the user confirms production is stable.

## 2026-05-18 Scheduled email automatic dispatch plan

**Background**:

- User completed manual verification for scheduled mailbox detail.
- Scheduled email creation/list/detail/cancel now works, but production still needs an always-on execution path for due scheduled email dispatch.
- Current Railway services are `web`, `sales-note-frontend`, and `Postgres`; there is no dedicated worker/beat service.

**DB change required**: No.

**Implementation scope**:

- Backend:
  - Add a guarded inline scheduled-email dispatcher loop that can run inside the production web process only when explicitly enabled by environment variable.
  - Extend `process_scheduled_emails` management command with `--loop` and `--interval` so a future Railway worker/cron service can run the same logic without code changes.
  - Preserve existing Celery task path.
- Production:
  - Enable the inline dispatcher on the `web` service with a non-secret environment variable.
  - Keep this documented as a pragmatic bridge until a dedicated worker/cron service is added.

**Validation plan**:

- `python -m py_compile reporting\apps.py reporting\scheduled_email_worker.py reporting\management\commands\process_scheduled_emails.py`
- Focused scheduled email tests.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

**Current status**:

- Implementation, local validation, commit, push, Railway deployment, production environment enablement, and production smoke complete. User production manual verification is next.

## 2026-05-18 Scheduled mailbox detail route fix plan

**Background**:

- User reported that clicking a scheduled email row on `/mailbox/?box=scheduled` navigates back to the same scheduled mailbox list.
- Root cause: scheduled email list items use `/mailbox/?box=scheduled` as their `threadHref` because no detail route/API existed.

**DB change required**: No.

**Implementation scope**:

- Backend:
  - Add a scheduled email detail API returning the same thread-like payload shape React already uses for email detail pages.
  - Change scheduled list item `threadHref` to `/mailbox/scheduled/<id>/`.
- Frontend:
  - Detect `/mailbox/scheduled/<id>/`.
  - Load scheduled email detail data.
  - Reuse the thread detail page but hide reply/star/trash actions and show cancel action for pending scheduled mail.
- Tests:
  - Add regression coverage for scheduled list row detail href and scheduled detail API.

**Validation plan**:

- `python -m py_compile reporting\gmail_views.py reporting\urls.py reporting\tests.py`
- Focused scheduled mailbox list/detail API tests.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npx tsc --noEmit --pretty false`
- `cd frontend; npm run build`
- Local preview smoke for `/mailbox/scheduled/<id>/` route rendering.
- `git diff --check`

**Current status**:

- Implementation, local validation, commit, push, Railway backend/frontend deployment, and production smoke complete. User production manual verification is next.

## 2026-05-18 Scheduled mailbox disconnected view fix plan

**Background**:

- User reported that the scheduled email view shows the generic Gmail/IMAP connection message and prevents checking scheduled emails.
- Scheduled email review/cancel should be available even when the provider connection is missing; only actual sending requires Gmail or IMAP.

**DB change required**: No.

**Implementation scope**:

- Frontend:
  - Hide the generic connection-required banner on `box=scheduled`.
  - Show a scheduled-mail-specific status message.
  - Disable compose when no mail provider is connected.
- Tests:
  - Add backend regression coverage that scheduled mail API returns pending scheduled emails even without a connected provider.

**Validation plan**:

- `python -m py_compile reporting\tests.py`
- Focused scheduled mailbox API regression test.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npx tsc --noEmit --pretty false`
- `cd frontend; npm run build`
- Local preview smoke for `/mailbox/?box=scheduled`.
- `git diff --check`

**Current status**:

- Implementation, local validation, commit, push, Railway backend/frontend deployment, and production smoke complete.
- User production manual verification pending.

## 2026-05-18 AI mini-only + scheduled email plan

**Background**:

- User asked to remove GPT-5.5 from AI model selection and center AI question answering on GPT-5.4 mini.
- User also asked to add scheduled email sending after Gmail re-authentication.
- These affect runtime behavior in both Django APIs and the React CRM frontend.

**DB change required**: Yes.

- AI model cleanup does not need a migration.
- Scheduled email needs pending outbound mail to persist before sending, so add a separate `ScheduledEmail` queue model instead of overloading delivered `EmailLog` rows.

**Implementation scope**:

- Backend:
  - Limit AI workspace question model choices/defaults to `gpt-5.4-mini`.
  - Keep old/stale client values from breaking by normalizing invalid AI model ids to the default mini model.
  - Add scheduled email persistence and due-send execution path.
  - Keep delivered mail in `EmailLog`; create `EmailLog` only after a scheduled email is actually sent.
  - Add a Celery task and management command so production can send due scheduled emails through a worker/beat or Railway cron process.
- Frontend:
  - Remove GPT-5.5 from AI model choice fallbacks and defaults.
  - Add send-now vs scheduled-send controls to the mailbox compose panel.
  - Show scheduled/pending status in mailbox lists.
- Tests:
  - Add focused coverage for mini-only AI selection.
  - Add focused coverage for scheduling an email without immediate provider send and sending due scheduled mail later.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\gmail_views.py reporting\tasks.py sales_project\celery.py reporting\tests.py`
- Focused Django tests for AI workspace model selection and scheduled email APIs/tasks.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npx tsc --noEmit --pretty false`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `git diff --check`

**Current status**:

- Implementation, local validation, commit, push, Railway backend/frontend deployment, and production smoke complete.
- User production manual verification pending.

## 2026-05-18 React tasks/TODO v1 + navigation API plan

**Background**:

- User completed manual verification for the weekly report line-break fixes and asked to continue.
- The agreed next React migration task is `업무/TODO React v1 + 권한 기반 메뉴 기반 정리`.
- Existing legacy TODO workflow lives in the `todos` app under `/todos/*` and already has models for `Todo`, `TodoCategory`, `TodoAttachment`, and `TodoLog`.

**DB change required**: No.

- Reuse existing `todos` models.
- Do not add migrations.

**Locked v1 scope**:

- Include:
  - Personal tasks list: my tasks, received tasks, requested tasks.
  - Task creation.
  - Peer task request.
  - Status actions: approve, reject, ongoing, on hold, done.
  - Manager-only task assignment and manager task status updates.
  - Backend navigation API and React dynamic navigation fallback.
- Exclude for v1:
  - Attachments.
  - Edit/delete.
  - Category CRUD.
  - Full task detail migration.
  - Legacy template deletion.

**Permission defaults**:

- Personal `/tasks/` is available to authenticated users.
- Manager assignment `/tasks/manager/` is available only to role `manager`, matching legacy TODO behavior.
- Same-company scoping must be preserved for peer assignees, manager assignees, and customer search.

**Implementation scope**:

- Backend:
  - Add `/reporting/api/navigation/`.
  - Add React-facing task APIs under `/reporting/api/tasks/*`.
  - Keep `/todos/*` legacy screens as fallback.
  - Add focused API tests in `todos/tests.py`.
- Frontend:
  - Add `/tasks/` and `/tasks/manager/` route handling.
  - Add navigation loader with existing static nav fallback.
  - Add task list/create/status UI and manager assignment UI.
- Documentation:
  - Update `AGENT_REPORT.md` after validation/deployment.

**Validation plan**:

- `python -m py_compile todos\views.py todos\tests.py reporting\views.py reporting\urls.py`
- Focused `todos.tests` API tests.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npx tsc --noEmit --pretty false`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `git diff --check`

**Current status**:

- Implemented, locally validated, committed, pushed, and deployed. User production manual verification pending.

## 2026-05-18 Weekly report paragraph spacing fix plan

**Background**:

- User manually checked the previous weekly report line-break fix and reported a remaining issue:
  entries separated by a blank line in the textarea are saved/displayed as visually adjacent blocks on `/weekly-reports/3/`.
- React weekly report saving already converts blank lines into separate `<p>` blocks, but the React detail CSS made adjacent paragraphs appear too tight to read as an intentional blank line.

**DB change required**: No.

**Implementation scope**:

- Backend:
  - Preserve adjacent paragraph boundaries in the safe fallback renderer used when full `bleach` CSS sanitization is unavailable.
- Backend tests:
  - Add regression coverage that schedule-like blocks separated by blank lines are saved as distinct paragraphs and round-trip to textarea text with blank lines intact.
- Frontend:
  - Adjust React weekly report detail paragraph spacing so adjacent `<p>` blocks show a clear blank-line gap.

**Validation plan**:

- `python -m py_compile reporting\tests.py`
- Focused weekly report paragraph spacing regression test.
- `python manage.py test reporting.tests.WeeklyReportReactApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npx tsc --noEmit --pretty false`
- `cd frontend; npm run build`
- `git diff --check`

**Current status**:

- Implementation, local validation, commit, push, Railway backend/frontend deployment, and production smoke complete.
- Waiting for user production manual verification.

## 2026-05-18 Weekly report line break rendering fix plan

**Background**:

- User reported that line breaks are not applied on React weekly report detail: `/weekly-reports/3/`.
- The React page renders sanitized report HTML from Django API.
- Existing renderer treated rich-text HTML as HTML only when the content started with an HTML tag, so mixed text like `첫 줄<br>둘째 줄` could be escaped and displayed without actual line breaks.

**DB change required**: No.

**Implementation scope**:

- Backend:
  - Update weekly report HTML detection to recognize allowed rich-text tags anywhere in the field, not only at the start.
  - Preserve sanitization before rendering.
- Tests:
  - Add regression coverage for inline `<br>` and escaped `&lt;br&gt;` content in weekly report detail API.

**Validation plan**:

- `python -m py_compile reporting\utils_html.py reporting\tests.py`
- Focused weekly report line-break tests.
- `python manage.py test reporting.tests.WeeklyReportReactApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

**Current status**:

- Implementation, local validation, commit, push, Railway backend deployment, and production smoke complete.
- Waiting for user production manual verification.

## 2026-05-18 Customer asset directory / search v1 plan

**Background**:

- User manually verified customer asset/service/calibration v1 and asked to continue.
- V1 lets users manage equipment from a single customer detail page, but there is no React screen to search across all owned customer assets.
- React migration direction favors a dedicated CRM workflow over sending users back to Django admin or per-customer pages.

**DB change required**: No.

- Reuse `CustomerAsset`, `ServiceCase`, and `CalibrationRecord`.
- Add read-only list/search API and React page only.

**Implementation scope**:

- Backend:
  - Add `/reporting/api/customer-assets/` JSON API.
  - Scope records by existing dashboard/user visibility rules.
  - Support keyword, status, owner, service state, and calibration due filters.
  - Return metrics, filter options, latest service/calibration payloads, and links to React customer detail.
- Frontend:
  - Add `/assets/` route and navigation item.
  - Add React asset directory page with KPI cards, filters, and a dense asset table/card list.
  - Keep asset creation/editing in customer detail v1; list rows deep-link to `/customers/<id>/`.
- Tests:
  - Add API login, scope, search/filter, and manager visibility tests.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\urls.py reporting\tests.py`
- Focused customer asset directory API tests.
- `python manage.py test reporting.tests.CustomersSummaryApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npx tsc --noEmit --pretty false`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- Local smoke for `/assets/` where feasible.
- `git diff --check`

**Current status**:

- Implementation, local validation, commit, push, Railway deployment, and production smoke complete.
- Waiting for user production manual verification.

## 2026-05-18 Customer asset / service / calibration v1 plan

**Background**:

- User chose the hybrid direction: keep React migration moving, but start the global CRM expansion as a React-first workflow.
- The benchmark gap analysis identified customer-owned equipment, A/S cases, and calibration records as the largest life-science CRM gap.
- Current React customer detail already has customer summary, notes, schedules, prepayments, and AI context, so v1 should attach the new workflow there instead of creating a separate menu first.

**DB change required**: Yes.

- Add `CustomerAsset`, `ServiceCase`, and `CalibrationRecord` models in `reporting`.
- Ownership model:
  - Asset belongs to `Company` and `Department`.
  - Optional primary `FollowUp` links the asset to a specific 담당자/customer detail.
  - Records keep `created_by` and timestamps for permission scope and traceability.
- v1 intentionally does not force serial-number uniqueness because legacy/field data can be incomplete or duplicated.

**Implementation scope**:

- Backend:
  - Add models, admin registration, and migration.
  - Add customer-detail asset summary payload.
  - Add JSON APIs for creating/updating assets, service cases, and calibration records from React.
  - Reuse existing login, company/user scope, and manager read-only rules.
- Frontend:
  - Extend React customer detail API types and normalization.
  - Add a customer-detail `장비/A/S/교정` section with empty state, compact metrics, recent assets, and inline create/edit forms.
  - Do not add a separate navigation item in v1.
- Existing behavior:
  - Keep `/reporting/*` Django template routes as fallback.
  - Do not delete legacy templates or change public routes.
  - Do not connect this to AI recommendations yet.

**Validation plan**:

- `python -m py_compile reporting\models.py reporting\views.py reporting\urls.py reporting\admin.py reporting\tests.py`
- Focused Django tests for customer asset summary and mutation permissions.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npx tsc --noEmit --pretty false`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- Local browser smoke for customer detail asset/service/calibration forms where feasible.
- `git diff --check`

**Current status**:

- Implemented, locally verified, committed, pushed, and deployed to Railway `web` and `sales-note-frontend`.
- Railway `web` deployment `0cbdaf15-58f9-4f72-9e9f-bc6c2e704cf6` is SUCCESS.
- Railway `sales-note-frontend` deployment `fd28bb07-8fd4-49da-bc1b-691fff53059d` is SUCCESS.
- Production smoke passed: backend login 200, frontend `/customers/` 200 with bundle `assets/index-DW6PG7yO.js`, protected customers/AI APIs anonymous 401.

## 2026-05-18 AI Workspace email CRM context fix plan

**Background**:

- User reported that `/ai-workspace/?department_id=146` does not use email history even when explicitly asked to reference mail.
- Current AI Workspace action queue can surface `email_waiting`, but department/all-scope question context did not include recent `EmailLog` subjects or bodies.
- AI answers must be able to reference mail as part of CRM evidence, while still staying inside the authenticated user's CRM scope.

**DB change required**: No.

- Reused existing `EmailLog` links to `FollowUp` and `Schedule`.
- No model or migration changes.

**Implementation scope**:

- Backend:
  - Added a scoped recent-email context payload for AI Workspace questions.
  - Included sent/received date, subject, body excerpt, contact, customer/company/department, thread link, and attachment filenames.
  - Added `recentEmails` to both selected-department and all-department question contexts.
  - Updated prompt rules so explicit mail/email requests must use `crmContext.recentEmails` or state that no matching email exists.
  - Returned `recentEmailCount` in the question response context for verification/debugging.
- Tests:
  - Added focused tests proving department-scope question prompts include recent email body/subject.
  - Added a fallback test proving explicit mail questions can answer from recent email context when OpenAI is unavailable.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\tests.py`
- Focused AI Workspace email-context tests.
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

**Current status**:

- Implemented, locally verified, committed, pushed, and deployed to Railway `web`.
- Railway `web` deployment `f06d55db-ece2-4146-8ab9-327b639ece5e` is SUCCESS.
- Production smoke passed: backend login 200, AI Workspace API anonymous 401, frontend AI Workspace page 200.

## 2026-05-18 CRM global benchmark gap analysis plan

**Background**:

- User provided a global CRM benchmark report covering customer DB, pipeline, activities, quotes, products/orders, service, assets/calibration, marketing, analytics, workflow, AI, and security.
- Current code inspection shows strong existing coverage in customer/activity/pipeline/product/quote/delivery/mail/weekly-report/AI areas.
- The largest business-specific gaps are customer-owned equipment/assets, serial/warranty/calibration history, formal A/S service cases/SLA, campaign/consent, and domain audit logging.

**DB change required**: No.

- This task is documentation and roadmap analysis only.
- No runtime behavior, model, API, React route, migration, or deployment change is required.

**Implementation scope**:

- Add a CRM benchmark gap analysis document that maps the provided global CRM 12-axis framework to the current Sales Note implementation.
- Classify each axis as strong, partial, weak, or missing using current model/API/frontend evidence.
- Identify business risk, benchmarkable improvements, and recommended P0/P1/P2 priorities.
- Highlight the next recommended implementation candidate: customer asset + service/calibration CRM groundwork.
- Update `AGENT_REPORT.md` with summary, files changed, validation, deployment status, and recommended next task.

**Validation plan**:

- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

**Current status**:

- Completed as documentation-only benchmark analysis in `CRM_BENCHMARK_GAP_ANALYSIS.md`.

## 2026-05-17 AI Workspace all-department question plan

**Background**:

- User requested AI Workspace questions that cover all departments, not only the selected department.
- Model selection must remain available for both GPT-5.5 and GPT-5.4 mini.
- Current backend already supports no-`departmentId` question requests by building global CRM context and saving `AIWorkspaceQuestionLog(scope_type='all', department=NULL)`, but the React UI blocks submitting without a department and the history payload only returns department history.

**DB change required**: No.

- Saving all-department answers is recommended because AI answers can affect sales decisions and should be auditable.
- Store them in the existing `AIWorkspaceQuestionLog` table with `scope_type='all'` and `department=NULL`.
- This keeps one history/detail/delete model while allowing department history and all-department history to be filtered separately.

**Implementation scope**:

- Backend:
  - Add `question_scope=all|department` support to the AI Workspace summary API.
  - Return all-department question history from existing `AIWorkspaceQuestionLog` when `question_scope=all`.
  - Make question API accept explicit `scopeType='all'` and save the answer as an all-scope log.
  - Update all-scope back links to return to `/ai-workspace/?question_scope=all`.
- Frontend:
  - Add a question scope segmented control: selected department vs all departments.
  - Keep GPT-5.5 / GPT-5.4 mini selection unchanged.
  - For all-department scope, submit without `departmentId`, show all-department counts, refresh all-scope history, and keep the URL query in sync.
  - Keep department detail links, deletion, and pagination working per selected scope.
- Tests:
  - Add backend tests for all-scope question save and all-scope history filtering.
  - Add local UI smoke for all-department scope question/history/delete rendering with mocked data.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests.test_ai_workspace_department_question_records_all_scope_question_log reporting.tests.AIWorkspaceSummaryApiTests.test_ai_workspace_summary_includes_all_scope_question_history --verbosity=1`
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npx tsc --noEmit --pretty false`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- Local Playwright smoke for department/all question scope and history delete UI.
- `git diff --check`

## 2026-05-17 AI Workspace question history delete plan

**Background**:

- 운영 `/ai-workspace/?department_id=10` 수동 검수 후, 사용자가 질문/답변 기록 리스트에서 개별 기록 삭제 기능을 요청했다.
- 현재 질문 기록은 `AIWorkspaceQuestionLog`에 저장되고, React 리스트 항목은 `/ai-workspace/questions/<id>/` 상세 링크로만 동작한다.

**DB change required**: No.

- 기존 `AIWorkspaceQuestionLog` row를 삭제한다.
- 새 필드, migration, soft-delete 상태는 이번 범위에 추가하지 않는다.

**Implementation scope**:

- Backend:
  - 현재 사용자 소유 + `can_use_ai` 권한을 확인하는 질문 로그 삭제 API를 추가한다.
  - 다른 사용자 기록은 404로 차단한다.
  - 삭제 성공 시 삭제된 기록 id와 돌아갈 AI Workspace 링크를 JSON으로 반환한다.
- Frontend:
  - 질문/답변 기록 리스트 카드에 아이콘 삭제 버튼을 추가한다.
  - 삭제 버튼 클릭은 상세 링크 이동과 충돌하지 않도록 이벤트 전파를 막는다.
  - 삭제 중 상태, confirm, 성공/실패 메시지, 삭제 후 현재 페이지 refresh를 처리한다.
- Existing behavior:
  - 질문 기록 상세 페이지, 질문 실행, 페이지네이션, 기존 AI 권한/로그인 보호는 유지한다.

**Validation plan**:

- 소유자 삭제 성공, 다른 사용자 기록 삭제 차단, AI 권한 없는 사용자 삭제 차단 테스트 추가.
- `python -m py_compile reporting\views.py reporting\urls.py reporting\tests.py`
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests.test_ai_workspace_question_log_delete_api_deletes_owner_log reporting.tests.AIWorkspaceSummaryApiTests.test_ai_workspace_question_log_delete_api_blocks_other_users_log reporting.tests.AIWorkspaceSummaryApiTests.test_ai_workspace_question_log_delete_api_requires_ai_permission --verbosity=1`
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npx tsc --noEmit --pretty false`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- Local browser smoke for AI Workspace question history delete UI.
- `git diff --check`

## 2026-05-17 AI Workspace product-code grounding fix plan

**Background**:

- AI Workspace 부서 질문 답변에서 `P4345N00` 제품을 `튜브(P4345N00)`처럼 실제 제품 성격과 맞지 않게 표현하는 문제가 확인됐다.
- 로컬 제품 마스터 기준 `P4345N00`은 `RLD-1250NS, 1250 µL Low Retention Paradigm Refills, Benchtop, 8 x 96 / pk`, 규격 `5 pk / CS`, 단위 `pk`로 등록되어 있다.
- 현재 AI 질문 컨텍스트의 견적/납품 품목은 대부분 `product` 코드만 전달하고 제품 설명/규격/단위가 빠져, 모델이 코드만 보고 임의 분류를 붙일 수 있다.

**DB change required**: No.

- 기존 `Product.description`, `Product.specification`, `Product.unit`을 읽기만 한다.
- 새 필드, migration, 데이터 보정 스크립트는 추가하지 않는다.

**Implementation scope**:

- AI용 견적/납품 품목 payload에 제품 마스터의 `productCode`, `productDescription`, `productSpecification`, `productUnit`, `productLabel`을 추가한다.
- AI Workspace 부서 질문 컨텍스트에 코드별 `productFacts`를 포함해 제품 마스터 설명/규격/단위를 명시한다.
- 질문 프롬프트 rules에 “제품 코드는 식별자이며, productFacts/제품 설명에 없는 품목 유형을 새로 붙이지 말라”는 규칙을 추가한다.
- OpenAI 응답 정규화 후 제품 코드 주변의 `튜브(P4345N00)` 같은 unsupported label을 제품 마스터 label 또는 `P4345N00 품목`으로 치환하는 deterministic guard를 추가한다.
- 기존 `/reporting/*`, AI 권한, 부서 접근 권한, React UI는 유지한다.

**Validation plan**:

- 제품 마스터가 연결된 납품 품목에서 AI context가 제품 설명/규격/단위/productFacts를 포함하는지 테스트한다.
- OpenAI 응답이 unsupported label을 붙여도 정규화 단계에서 제품 마스터 label로 치환되는지 테스트한다.
- `python -m py_compile ai_chat\services.py reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests.test_ai_workspace_question_context_includes_product_master_facts reporting.tests.AIWorkspaceSummaryApiTests.test_ai_workspace_department_question_product_guard_replaces_unsupported_label --verbosity=1`
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

**Current status**:

- 구현, 로컬 검증, 커밋/푸시 완료: `2045f77 fix: ground AI product code labels`.
- Railway `web` GitHub 자동 배포 완료: `f6bc2817-10a8-4291-8d69-64504029dc86` SUCCESS.
- 운영 smoke 완료: backend login 200, AI Workspace API anonymous 401, logs startup OK.

## Current task — AI Workspace 질문 중심 단순화와 부서별 Q&A 기록

**목표**: AI Workspace의 과도한 추천/분석 섹션을 화면에서 줄이고, 부서 선택 기반의 질문 흐름과 부서별 질문/답변 기록, 현재 답변 방향만 남겨 사용자가 판단에 집중할 수 있게 한다.

### 확인된 범위

- 화면에서 숨김: AI 추천 실행 목록, AI 실행 피드백, 고객 분석 대상, 추천 질문, 추천 목표 및 관련 요약 패널.
- 화면에 유지: 부서 상황 질문, 부서 분석 대상.
- 기존 AI 추천 실행/피드백/목표/질문 API와 데이터는 삭제하지 않고 보존한다.
- 부서별 질문과 답변 스냅샷은 사용자별로 기록하고, 선택한 부서 아래에서 페이지네이션으로 보여준다.
- 답변 방향성은 사용자+부서별 현재 값 하나만 저장하며, 변경 시 덮어쓴다.
- 현재 답변 방향성은 이후 질문 프롬프트에 사용자 선호로 반영하되 CRM 사실로 취급하지 않는다.
- 부서 질문을 보낼 때마다 사용자가 `GPT-5.5` 또는 `GPT-5.4 mini` 모델을 선택할 수 있게 한다.

### 구현 계획

- `AIWorkspaceQuestionLog`, `AIWorkspaceAnswerDirection` 모델과 migration을 추가한다.
- AI Workspace summary/question API에 선택 부서의 질문 기록과 현재 답변 방향성을 포함한다.
- 질문 답변 생성 성공 시 질문/답변 스냅샷을 저장한다.
- 현재 답변 방향성을 저장/수정하는 API를 추가한다.
- 질문 API에 선택 모델 검증과 응답/기록 스냅샷 반영을 추가한다.
- React API 타입과 클라이언트를 갱신한다.
- React AI Workspace 화면을 부서 목록, 부서 질문 패널, 모델 선택, 현재 답변 방향성, 질문/답변 기록으로 단순화한다.
- Django 테스트, check, migration dry-run, frontend 타입체크/빌드, diff check를 실행한다.
- `AGENT_REPORT.md`를 갱신하고 커밋/푸시/배포 후 운영 smoke와 수동 검증 절차를 제공한다.

### 검증 계획

- 질문 API가 질문 기록을 생성하고 응답에 로그 정보를 포함하는지 확인한다.
- summary API가 현재 사용자와 선택 부서의 질문 기록만 페이지네이션으로 반환하는지 확인한다.
- 방향성 API가 AI 권한과 부서 접근 권한을 검증하고, 사용자+부서별 현재 값 하나만 유지하는지 확인한다.
- 현재 답변 방향성이 질문 생성 컨텍스트에 포함되는지 확인한다.
- 질문 API가 허용 모델만 받고 선택 모델을 응답과 기록에 남기는지 확인한다.
- React 빌드 결과에 삭제 대상 섹션명이 표시되지 않는지 확인한다.

### 현재 상태

- `AIWorkspaceQuestionLog`, `AIWorkspaceAnswerDirection` 모델, migration, admin 등록 구현 완료.
- AI Workspace summary/question API에 질문 기록, 답변 방향, 모델 선택 payload 반영 완료.
- 질문 생성 시 선택 모델 검증, 응답 모델 라벨, 질문/답변 스냅샷 기록 구현 완료.
- 답변 방향 저장 API 구현 완료.
- React AI Workspace 화면을 `부서 분석 대상`과 `부서 상황 질문` 중심으로 단순화 완료.
- 질문 모델 선택, 현재 답변 방향 저장, 질문/답변 기록 페이지네이션 UI 구현 완료.
- Django AI Workspace 전체 테스트, check, migration dry-run, frontend 타입체크/빌드, 로컬 Playwright smoke, diff check 통과.
- 커밋/푸시 완료: `1f8878e feat: simplify ai workspace questions`.
- Railway `web` 배포 완료: `875c6e05-2ff9-47cf-91b3-47be2b2698f7` SUCCESS.
- Railway `sales-note-frontend` 배포 완료: `c0132d9b-bc90-45a1-909e-5020a147e0bf` SUCCESS.
- 운영 smoke 완료: 최신 프론트 번들, migration 적용, backend anonymous auth response 확인.

---

## Current task — AI Workspace 저장형 질문 피드백 루프

**목표**: AI Workspace 질문 답변에 대한 사용자의 평가와 수정 코멘트를 저장하고, 이후 같은 사용자의 질문 답변 컨텍스트에 반영해 답변 톤과 판단 품질을 점진적으로 개선한다.

### 확인된 상태

- `AIWorkspaceActionFeedback`은 추천 실행 목록에 대한 현장 답변과 AI 판단 결과를 저장한다.
- 부서/전체 질문 API(`/reporting/api/ai-workspace/question/`)는 현재 질문과 CRM 컨텍스트를 기반으로 JSON 답변을 생성하지만, 질문 답변 자체에 대한 사용자 평가를 저장하지 않는다.
- React AI Workspace 질문 패널은 답변을 표시하지만, 답변이 좋았는지/어떤 방향으로 수정해야 하는지 기록하는 UI가 없다.
- 기존 액션 피드백과 질문 답변 피드백은 목적이 다르므로 별도 모델이 필요하다.

### 구현 계획

- `AIWorkspaceQuestionFeedback` 모델과 migration을 추가한다.
- 저장 항목은 사용자, 부서, 범위 유형, 질문, 답변 스냅샷, source, 평가값, 수정 코멘트, 생성/수정 시각으로 제한한다.
- `POST /reporting/api/ai-workspace/question/feedback/` API를 추가하고 로그인 및 `can_use_ai` 권한을 유지한다.
- `rating`은 `helpful`, `needs_style`, `incorrect`만 허용하고, `needs_style`/`incorrect`는 코멘트를 필수로 검증한다.
- 질문 답변 컨텍스트에 현재 사용자 본인의 최근 질문 피드백만 포함한다.
- OpenAI 프롬프트에는 질문 피드백을 CRM 사실이 아니라 답변 방식 선호/오류 회피 기준으로만 사용하도록 규칙을 추가한다.
- React 질문 답변 카드 아래에 평가 버튼과 코멘트 입력/저장 상태를 추가한다.
- 회사 전체 공유, 관리자 승인형 좋은 답변 라이브러리, fine-tuning은 이번 범위에서 제외한다.

### 검증 계획

- `python -m py_compile reporting\models.py reporting\views.py reporting\urls.py reporting\admin.py reporting\tests.py`
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests.test_ai_workspace_question_feedback_api_requires_ai_permission reporting.tests.AIWorkspaceSummaryApiTests.test_ai_workspace_question_feedback_api_records_feedback reporting.tests.AIWorkspaceSummaryApiTests.test_ai_workspace_question_feedback_api_requires_comment_for_negative_rating reporting.tests.AIWorkspaceSummaryApiTests.test_ai_workspace_question_context_includes_only_own_question_feedback --verbosity=1`
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npx tsc --noEmit --pretty false`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 `/ai-workspace/` smoke 확인.

### 현재 상태

- `AIWorkspaceQuestionFeedback` 모델, migration, admin 등록 구현 완료.
- 질문 피드백 저장 API와 URL 추가 완료.
- 질문 답변 컨텍스트에 현재 사용자 본인의 최근 질문 피드백만 포함하도록 구현 완료.
- OpenAI 프롬프트에 질문 피드백을 답변 방식 선호/오류 회피 기준으로만 쓰도록 규칙 추가 완료.
- React AI Workspace 질문 답변 카드에 `답변 피드백` 평가/코멘트/저장 UI 추가 완료.
- 집중 테스트 4건, AI Workspace 전체 테스트 52건, Django check, migration dry-run, frontend 타입체크/빌드, node syntax check, diff check 통과.
- 로컬 Playwright smoke에서 질문 답변 후 `방향 수정` 피드백 저장 UI와 API payload, 성공 메시지, 콘솔 오류 없음 확인.
- 커밋/푸시 완료: `cd6ac20 feat: add ai question feedback loop`.
- Railway `web` 배포 완료: `22388975-3692-4d8a-9b6f-9fabac311e79` SUCCESS.
- Railway `sales-note-frontend` 배포 완료: `e99e2be2-10b1-42be-96fc-2640b0c56d1b` SUCCESS.
- 운영 smoke 완료: `/ai-workspace/` 최신 번들 `assets/index-DNG2AEtn.js`에 `답변 피드백`/새 API 클라이언트 포함, AI Workspace summary anonymous 401, question feedback POST without auth/CSRF 403.

---

## Completed task — AI Workspace 선택지형 질문 결론 강화

**목표**: AI Workspace 질문이 “할까/말까”, “A가 좋을까 B가 좋을까”처럼 선택지형일 때, CRM 브리핑보다 먼저 추천 선택을 명확히 제시하고 버릴 선택과 예외 조건을 함께 보여준다.

### 확인된 상태

- 질문 답변 API는 `summary`, `actionItems`, `perspective`, `evidence`를 반환한다.
- 직전 작업으로 고객 입장 추정은 표시되지만, 선택지형 질문에서 결론이 여전히 부드럽게 보일 수 있다.
- React Department Q&A 답변 카드는 `summary` 아래에 고객 관점 섹션을 표시한다.
- DB 모델 변경과 migration은 필요 없다.

### 구현 계획

- 질문 답변 JSON 계약에 optional `decision` 객체를 추가한다.
- `decision`에는 `recommendedChoice`, `rejectedChoice`, `reason`, `exception`을 담는다.
- OpenAI 프롬프트에 “선택지형 질문이면 반드시 하나를 고르고 decision을 채운다” 규칙을 추가한다.
- 샘플/재견적/피드백 fallback은 “샘플 피드백을 다시 캐묻지 말고, 재견적 설명 끝에 조건 확인처럼 짧게 묻기”를 추천 판단으로 반환한다.
- 스케일업 fallback은 “같은 품목 업셀보다 소모 속도/다음 실험/동반 소모품 확인”을 추천 판단으로 반환한다.
- React 답변 카드 최상단에 `추천 판단` 박스를 추가한다.
- 기존 `/reporting/*`, AI 권한, 로그인 보호, 데이터 스코프는 유지한다.

### 검증 계획

- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests.test_ai_workspace_department_question_normalizes_decision reporting.tests.AIWorkspaceSummaryApiTests.test_ai_workspace_question_requote_sample_feedback_uses_customer_perspective reporting.tests.AIWorkspaceSummaryApiTests.test_ai_workspace_question_scale_up_uses_customer_perspective --verbosity=1`
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npx tsc --noEmit --pretty false`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 `/ai-workspace/` smoke 확인.

### 현재 상태

- 백엔드/프론트 구현은 긴급 고객 API 핫픽스 전 작업본에서 복구 완료.
- 핫픽스 commit `6026cf4`, docs commit `631010b` 이후 main 위에서 충돌 정리 완료.
- 백엔드 `decision` 정규화, OpenAI 프롬프트 규칙, 샘플/재견적/스케일업 fallback 추천 판단 구현 완료.
- React AI Workspace 질문 답변 카드에 `추천 판단` 박스와 `버릴 선택`/`판단 이유`/`예외 조건` 표시 완료.
- 질문 응답 context가 비어도 UI가 깨지지 않도록 React context 접근을 방어적으로 보강 완료.
- 집중 테스트 3건, AI Workspace 전체 테스트 48건, Django check, migration dry-run, frontend 타입체크/빌드, diff check 통과.
- 로컬 Playwright smoke에서 모킹된 AI Workspace 질문 응답의 `추천 판단`/`버릴 선택`/`판단 이유`/`예외 조건`/`고객 입장 추정`/`말문 예시` 렌더링과 콘솔 오류 없음 확인.
- 커밋/푸시 완료: `449b378 feat: add decisive ai workspace answers`.
- Railway `web` 배포 완료: `270c242e-b5ce-4006-9fbf-74a87bdcc09d` SUCCESS.
- Railway `sales-note-frontend` 배포 완료: `8cc2ad82-4610-4b59-8448-0cf5aa808d07` SUCCESS.
- 운영 smoke 완료: `/ai-workspace/` 200, latest bundle `assets/index-6cgphG4x.js`에 `추천 판단`/`버릴 선택` 포함, AI Workspace API 로그인/CSRF 보호 확인.
- 사용자 운영 계정 수동검수 완료. 현재 답변 품질은 사용자가 만족한다고 확인함.

---

## Completed task — Customers API 500 긴급 복구

**목표**: 운영 React 고객 목록(`/customers/`)에서 `/reporting/api/customers/`가 500을 반환해 `Customers API unavailable: 500`이 뜨는 문제를 즉시 복구한다.

### 확인된 상태

- 운영 프론트 `/customers/` HTML은 정상 200으로 내려온다.
- 운영 백엔드 로그에서 `/reporting/api/customers/`가 `_customers_schedule_payload()` 내부 `followup` 미정의 참조로 `NameError`를 발생시키는 것을 확인했다.
- 문제는 예정 일정이 있는 고객 payload의 `createHistoryHref` 생성 과정에서 발생한다.
- 인증/권한/CSRF 문제가 아니라 서버 코드 예외다.
- DB 모델 변경과 migration은 필요 없다.

### 현재 상태

- 운영 로그에서 `NameError: name 'followup' is not defined` 원인 확인 완료.
- `_customers_schedule_payload()`가 `schedule.followup_id`로 보고 작성 링크를 생성하도록 수정 완료.
- 고객 API 일정 snapshot 테스트에 React 보고 링크와 Django 보고 생성 링크 검증 추가 완료.
- `CustomersSummaryApiTests` 22건, Django check, migration dry-run, diff check 통과.
- 커밋/푸시 완료: `6026cf4 fix: repair customers schedule payload`.
- Railway `web` 최종 배포 완료: `e54ed6f9-51c0-46d7-b64c-8eb5aa7611c4` SUCCESS.
- 운영 smoke 완료: `/customers/` 200, anonymous `/reporting/api/customers/` 401 login_required, latest `web` logs clean.
- 사용자 운영 계정 수동검수 완료.

---

## Current task — AI Workspace 고객 관점 답변 구조화

**목표**: AI Workspace 질문 답변이 CRM 사실 요약에 머물지 않고, CRM 근거 기반 `고객 입장 추정`과 `영업 판단`, 자연스러운 말문 예시를 함께 제공하게 한다.

### 확인된 상태

- `/reporting/api/ai-workspace/question/`는 부서 또는 전체 범위 CRM 컨텍스트를 모아 OpenAI JSON 답변 또는 서버 fallback을 반환한다.
- 현재 프롬프트는 “CRM 사실만 사용”, “데이터가 없으면 추측하지 않음”을 강하게 요구해 고객 관점 추론보다 CRM 브리핑이 앞선다.
- React 답변 카드는 `summary`, `actionItems`, `bullets`, `evidence`, 마지막 주문/납품을 표시한다.
- DB 모델 변경과 migration은 필요 없다.

### 구현 계획

- 질문 답변 JSON 계약에 optional `perspective` 객체를 추가한다.
- `perspective`에는 `customerPerspective`, `salesJudgment`, `recommendedApproach`, `talkTrack`, `caution`을 담는다.
- OpenAI 프롬프트는 근거 없는 단정을 금지하되, CRM 근거 기반 고객 입장 추정은 명확히 라벨링해 허용한다.
- 서버 fallback은 샘플/재견적/피드백 질문과 스케일업 질문에서 고객 입장 추정과 영업 판단을 생성한다.
- React API 타입과 답변 카드에 고객 관점 섹션을 추가하고 기존 표시 구조는 유지한다.
- 기존 `/reporting/*`, AI 권한, 로그인 보호, 데이터 스코프는 유지한다.

### 검증 계획

- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests.test_ai_workspace_question_uses_recent_feedback_as_completed_sample_context reporting.tests.AIWorkspaceSummaryApiTests.test_ai_workspace_question_requote_sample_feedback_uses_customer_perspective reporting.tests.AIWorkspaceSummaryApiTests.test_ai_workspace_question_scale_up_uses_customer_perspective reporting.tests.AIWorkspaceSummaryApiTests.test_ai_workspace_department_question_normalizes_perspective --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npx tsc --noEmit --pretty false`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 `/ai-workspace/` smoke 확인.

### 현재 상태

- 백엔드 질문 답변 `perspective` 정규화 및 OpenAI 프롬프트 규칙 추가 완료.
- 샘플/재견적/피드백 질문과 스케일업 질문 fallback에 고객 입장 추정, 영업 판단, 추천 접근, 말문 예시, 주의점 추가 완료.
- React AI Workspace 답변 카드에 고객 관점 섹션 표시 완료.
- AI Workspace 전체 테스트 클래스 47건 통과. Django check, migration dry-run, frontend 타입체크/빌드, node syntax check, diff check 통과.
- 로컬 Playwright smoke에서 모킹된 AI Workspace 질문 응답의 `고객 입장 추정`/`영업 판단`/`말문 예시` 렌더링과 콘솔 오류 없음 확인.
- 런타임 커밋/푸시 완료: `1046222 feat: add customer perspective to ai workspace answers`.
- Railway `web` 배포 완료: `46c28289-582f-44c8-be31-ff9e03af260c` SUCCESS.
- Railway `sales-note-frontend` 배포 완료: `c02dfa17-3d05-474a-b0c0-79558dfb7e9b` SUCCESS.
- 운영 smoke 완료: `/ai-workspace/` 최신 번들 반영, 번들 내 `고객 입장 추정`/`말문 예시` 포함, AI Workspace API 로그인/CSRF 보호 확인.

---

## Current task — AI Workspace 현장 답변 기반 추천 목표 보강

**목표**: AI Workspace 추천 액션에 남긴 최근 현장 답변을 `recommendedGoals`와 추천 질문 프롬프트 맥락에 보수적으로 반영해, 오래된 분석보다 최신 영업 상황을 더 잘 따르게 한다.

### 확인된 상태

- `AIWorkspaceActionFeedback`은 추천 액션 답변, AI 판단 결과, 연결 고객, 상태, 생성된 영업노트를 이미 저장한다.
- 현재 답변은 액션 숨김/이력/질문 컨텍스트에는 쓰이지만, `/reporting/api/ai-workspace/`의 `recommendedGoals`와 prompt target에는 충분히 반영되지 않는다.
- React 추천 목표 카드는 title/description/reason/customer/priorityLabel 중심으로 표시된다.
- DB 모델 변경과 migration은 필요 없다.

### 구현 계획

- 최근 30일 이내의 사용자 소유 `AIWorkspaceActionFeedback`만 추천 신호로 사용한다.
- `next_action` 상태와, `answered` 중 `follow_up_needed`, `positive_buying_signal`, `email_waiting` 의도만 추천 목표로 승격한다.
- `resolved`, `dismissed`, `resolved_no_purchase`, `shouldHide`, `decision=hide`는 추천 목표와 프롬프트 맥락에서 제외한다.
- 현장 답변 기반 목표는 `최근 현장 답변 기반`으로 표시하고 기존 분석 기반 추천을 완전히 대체하지 않고 앞쪽에 보강한다.
- 부서 상세 모드에서는 해당 부서의 고객 답변만, 전체 모드에서는 현재 사용자 소유 고객 답변만 사용한다.
- 부서/고객/PainPoint 추천 프롬프트의 context에도 최근 현장 답변을 짧게 포함한다.

### 검증 계획

- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests.test_ai_workspace_summary_promotes_recent_field_feedback_to_recommended_goals reporting.tests.AIWorkspaceSummaryApiTests.test_ai_workspace_detail_feedback_goals_and_prompts_scope_to_requested_department --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npx tsc --noEmit --pretty false`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 `/ai-workspace/` smoke 확인.

### 현재 상태

- 현장 답변 추천 적합성 판정 helper 추가 완료.
- 최근 현장 답변 기반 `recommendedGoals` 보강과 prompt context 반영 완료.
- React 추천 목표 카드에 `최근 현장 답변 기반` 출처 표시 추가 완료.
- 새 집중 테스트 2건과 기존 AI Workspace 핵심 테스트 4건 통과.
- Django checks, migration dry-run, frontend 타입체크/빌드 통과.
- 커밋/푸시 완료: `38d474e feat: use field feedback in AI goals`.
- Railway `web` 배포 완료: `284c9f4f-8e26-4d3c-8ff6-13704e940a55` SUCCESS.
- Railway `sales-note-frontend` 배포 완료: `709404e3-1662-44fc-9a50-6a44b7e984b4` SUCCESS.
- 운영 smoke 완료: `/ai-workspace/` 최신 번들 반영 및 AI Workspace API 로그인 보호 확인.

---

## Current task — AI Workspace PI/담당자 이름 기반 부서 검색

**목표**: React AI Workspace의 분석 대상 부서 검색에서 회사/부서/고객/요약뿐 아니라 기존 FollowUp의 `manager`(PI/담당자) 이름으로도 부서를 찾을 수 있게 한다.

### 확인된 상태

- `/reporting/api/ai-workspace/`는 현재 로그인 사용자의 FollowUp만 대상으로 부서 payload를 만든다.
- 부서별 검색 후보는 `customer_name` 중심으로만 구성되어 `manager` 필드가 React 검색 대상에 포함되지 않는다.
- React `AIWorkspaceDepartmentList`는 `company`, `name`, `summary`, `customerPreview`만 검색한다.
- DB 모델 변경과 migration은 필요 없다.

### 구현 계획

- AI Workspace summary API에서 부서별 `searchText` optional 필드를 추가한다.
- `searchText`에는 현재 사용자 소유 FollowUp의 고객명과 `manager` 값을 중복 제거해 포함한다.
- React `AIWorkspaceDepartment` 타입에 `searchText`를 추가하고 부서 검색 필터에 반영한다.
- 검색 placeholder와 안내 문구를 PI/담당자 검색 가능 상태로 갱신한다.
- 기존 `/reporting/*`, AI 권한, 로그인 보호, legacy Django templates는 유지한다.

### 검증 계획

- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests.test_ai_workspace_summary_department_search_text_includes_own_manager_names_only --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npx tsc --noEmit --pretty false`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 `/ai-workspace/` smoke 확인.

### 현재 상태

- 백엔드 AI Workspace 부서 payload에 `searchText` optional 필드 추가 완료.
- React 부서 검색 필터가 `searchText`를 사용하도록 타입/UI 문구 수정 완료.
- 사용자 소유 PI/담당자명만 검색 텍스트에 포함되는 집중 테스트 통과.
- Django checks, migration dry-run, frontend 타입체크/빌드 통과.
- 커밋/푸시 완료: `2ab4f06 feat: search AI departments by PI name`.
- Railway `web` 배포 완료: `76e8a75e-4932-42cb-96a5-5d868f396c0e` SUCCESS.
- Railway `sales-note-frontend` 배포 완료: `d37621b2-596d-462a-b335-e517f0d55333` SUCCESS.
- 운영 smoke 완료: `/ai-workspace/` 최신 번들 반영 및 AI Workspace API 로그인 보호 확인.
- 운영 수동검수 완료.

---

## Current task — AI Workspace 작업별 상세 답변 개선

**목표**: AI Workspace 질문 답변이 짧은 요약/불릿으로 잘려 보이지 않도록, 고객별 추천 작업의 판단 이유, 다음 액션, 확인 시점, CRM 근거를 구조화해서 보여준다.

### 확인된 상태

- `/reporting/api/ai-workspace/question/`는 기존에 `summary`, `bullets`, `evidence` 중심으로 답변을 내려준다.
- React 답변 UI는 요약을 굵은 문장으로 표시하고, 불릿과 근거를 짧은 목록으로만 렌더링한다.
- OpenAI 프롬프트는 상세 답변을 요구하지만 JSON 스키마에 고객별 실행 항목 필드가 없어 출력이 압축된다.
- DB 모델 변경과 migration은 필요 없다.

### 구현 계획

- 답변 API에 기존 필드는 유지하고 `answer.actionItems`를 추가한다.
- `actionItems`는 순위, 고객/회사/부서, 우선순위, 판단 이유, 다음 액션, 확인 시점, CRM 근거를 포함한다.
- OpenAI 출력 토큰과 정규화 문자 제한을 늘려 장문 이유/액션이 잘리지 않게 한다.
- OpenAI 실패 fallback도 전체 범위 추천 액션/미완료 후속조치에서 `actionItems`를 생성한다.
- React AI 질문 답변 영역에 작업별 상세 블록을 추가하고 기존 summary/bullets/evidence fallback은 유지한다.

### 검증 계획

- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests.test_ai_workspace_question_answers_global_action_search_without_department reporting.tests.AIWorkspaceSummaryApiTests.test_ai_workspace_department_question_normalizes_action_items --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npx tsc --noEmit --pretty false`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 `/ai-workspace/` smoke 확인.

### 현재 상태

- 백엔드 `actionItems` 정규화, OpenAI 프롬프트/토큰 한도 조정, 전체 범위 fallback 상세 작업 생성 완료.
- React AI 질문 답변 상세 블록과 타입/스타일 추가 완료.
- 로컬 집중 테스트, Django checks, frontend 타입체크/빌드 통과.
- 전체 `AIWorkspaceSummaryApiTests` 실행 중 기존 날짜 의존 `weekly_report` 기대값 실패 1건 확인.
- 커밋/푸시 완료: `7b21380 feat: structure ai workspace action answers`.
- 문서 상태 커밋/푸시 완료: `9043770 docs: record ai answer deployment status`.
- Railway `web` 최신 main 자동 배포 완료 확인.
- Railway `sales-note-frontend` 배포 완료: `fd0ac57d-bfa6-4f1c-a673-bbe7a7a01c98` SUCCESS.
- 운영 smoke 완료: `/ai-workspace/` 최신 번들 반영 및 API 로그인 보호 확인.

---

## Current task — 일정 상세 영업노트 작성 및 AI 질문 확장

**목표**: React 일정 상세에서 영업노트를 바로 작성할 수 있게 하고, 영업노트 수정 포맷을 `활동 내용`/`다음 액션` 중심으로 단순화한다. AI Workspace는 전체 부서 범위 질문과 최신 피드백 기반 맥락 판단, 최신 외부 정보 검색 보조를 지원한다.

### 확인된 상태

- `History` 모델에는 legacy 미팅 구조화 필드가 남아 있지만, React 최종 방향은 단순 영업노트 UI다.
- 기존 React 노트 생성 화면은 이미 `활동 내용`과 `다음 액션` 중심이지만, 노트 수정 화면에는 미팅 구조화 필드 5개가 남아 있다.
- 일정 상세 API는 기존 Django `create-from-schedule` 링크만 내려주고, React 일정 상세 안에는 노트 작성 폼이 없다.
- AI 부서 질문 API는 `departmentId`를 필수로 요구하고, 답변 프롬프트도 짧은 답변 중심이다.
- AI 질문 컨텍스트는 최신 `AIWorkspaceActionFeedback`을 포함하지 않아 과거 일정 계획과 최신 완료 답변이 충돌할 수 있다.
- DB 모델 변경과 migration은 필요 없다.

### 구현 계획

- `notes_create_api`가 `scheduleId`를 받아 현재 사용자 일정과 고객이 일치할 때 `History.schedule`에 연결하도록 한다.
- 일정 상세 API의 React 노트 작성 링크와 Django fallback 링크를 분리한다.
- React 일정 상세에 일정 연결 영업노트 작성 폼을 추가한다.
- React 영업노트 상세/수정 화면에서 미팅 구조화 필드 5개를 제거하고 서버 저장 시 해당 필드는 비운다.
- 기존 legacy 미팅 필드는 과거 데이터 표시 fallback으로만 사용한다.
- AI 질문 컨텍스트에 최근 노트, 최근 일정, 최근 AI 실행 피드백을 포함한다.
- `departmentId`가 없으면 전체 부서 컨텍스트를 만들어 전체 범위 질문에 답한다.
- 최신 외부 정보가 필요한 질문은 OpenAI Responses API `web_search` 도구를 사용할 수 있게 한다.
- 답변 프롬프트를 단답형에서 판단/이유/다음 액션/타이밍/근거 중심으로 강화한다.

### 검증 계획

- `python manage.py test reporting.tests.NotesSummaryApiTests`
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests.test_ai_workspace_question_answers_global_action_search_without_department reporting.tests.AIWorkspaceSummaryApiTests.test_ai_workspace_question_uses_recent_feedback_as_completed_sample_context`
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests.test_ai_workspace_department_question_answers_last_order_from_delivery_context`
- `python manage.py check`
- `cd frontend; npm run build`
- Playwright CLI local smoke: 일정 상세 노트 작성, 노트 수정 필드 단순화, AI 전체 부서 질문 렌더링/답변 확인.
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 smoke 확인.

### 현재 상태

- 백엔드 일정 연결 노트 생성, 노트 구조화 필드 정리, AI 전역 질문/최신 피드백 컨텍스트 구현 완료.
- React 일정 상세 노트 작성 폼, 노트 수정 단순화, AI 전체/선택 부서 질문 UI 구현 완료.
- 로컬 테스트와 빌드, Playwright CLI smoke 통과.
- 커밋/푸시 완료: `4b4d764 feat: add schedule notes and broaden AI questions`.
- Railway `web` 배포 완료: `80deff19-74e4-4285-9705-dc68580f2c6e` SUCCESS.
- Railway `sales-note-frontend` 배포 완료: `27f3892c-87c7-4d51-ac43-777fd235f0b2` SUCCESS.
- 운영 smoke 완료: `/schedules/907/`, `/ai-workspace/` 최신 번들 반영 및 API 로그인 보호 확인.

---

## Current task — React 매출 지표 및 파이프라인 날짜별 금액 보정

**목표**: React 대시보드에서 현재 로그인 범위 기준 당해년도 전체 매출과 현재 분기 매출을 바로 확인할 수 있게 하고, 메인 파이프라인 카드 금액이 고객 전체 누적 매출로 부풀지 않도록 날짜별 기준 금액을 사용한다.

### 확인된 상태

- `/reporting/api/dashboard/`는 이미 `monthlyRevenue`를 납품 일정(`activity_type='delivery'`)의 `DeliveryItem.total_price` 합계로 계산한다.
- 권한 범위는 `_dashboard_scope_users()`를 통해 실무자는 본인, 매니저/관리자는 허용 범위 사용자를 기준으로 잡는다.
- `/reporting/api/pipeline/`는 한 고객의 견적 일정/활동 또는 완료 납품을 여러 날짜에 걸쳐 모두 합산해 카드 금액으로 내려줄 수 있다.
- 그 결과 파이프라인 대표 금액과 단계 합계가 최신 카드 기준 금액이 아니라 누적 매출처럼 보일 수 있다.
- DB 모델 변경과 migration은 필요 없다.

### 구현 계획

- 대시보드 API에 당해년도 매출과 현재 분기 매출을 기존 월 매출과 같은 납품 일정 기준으로 추가한다.
- API payload에 매출 기간 메타데이터를 함께 내려 React 카드 상세 문구에 사용할 수 있게 한다.
- React `DashboardData` 타입과 fallback 데이터를 확장한다.
- 대시보드 핵심 지표 카드에 `당해년도 전체 매출`, `현재 분기 매출`, `이번 달 매출`을 표시한다.
- 파이프라인 금액 산정은 최신 기준일의 견적/납품만 사용하고, 같은 날짜에 여러 건이 있으면 그 날짜 묶음만 합산한다.
- 파이프라인 상세 패널에는 금액 기준일을 표시한다.
- 대시보드 API 회귀 테스트로 본인 범위/기간별 매출 합계를 검증한다.
- 파이프라인 API 회귀 테스트로 서로 다른 날짜 금액이 누적 합산되지 않는지 검증한다.

### 검증 계획

- `python -m py_compile reporting\views.py reporting\tests.py`
- `python -m py_compile reporting\funnel_views.py`
- `python manage.py test reporting.tests.PipelineApiTests --verbosity=1`
- `python manage.py test reporting.tests.DashboardSummaryApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npx tsc --noEmit --pretty false`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 smoke 확인.

### 현재 상태

- 대시보드 API 연/분기 매출 payload 추가 완료.
- React 대시보드 매출 카드 추가 완료.
- 파이프라인 카드 금액을 최신 기준일별 금액으로 보정 완료.
- 파이프라인 상세 기준일 표시 완료.
- 로컬 백엔드 테스트, Django checks, frontend 타입체크/빌드 통과.
- 커밋/푸시 완료: `f011bc9 fix: use dated revenue for pipeline cards`.
- Railway `web` 배포 완료: `bc76b797-eb67-407b-987b-77c81c0d9f8b` SUCCESS.
- Railway `sales-note-frontend` 배포 완료: `90d787cc-e7dd-4c03-8366-4d1c4571c9d2` SUCCESS.
- 운영 smoke 완료: `/`, `/dashboard/` 최신 번들 `assets/index-Cw_brbov.js` 반영 및 API 로그인 보호 확인.

---

## Previous task — 납품 품목 할인단가 빈값 합계 0원 긴급 수정

**목표**: `/schedules/903/`에서 견적 품목 선택 적용 후 기준단가가 보이는데도 선결제 영역이 `차감할 납품 품목 합계가 없습니다`로 남는 문제를 해결한다.

### 확인된 상태

- 견적 품목 적용 후 row에는 기준단가가 정상 표시된다.
- 그러나 `할인단가`가 빈칸이면 `parsePositiveFormNumber('')`가 `0`을 반환해, 합계 계산에서 빈 할인단가를 0원 할인단가로 오인한다.
- 그 결과 기준단가가 있어도 `scheduleDeliveryEditRowsTotal()` 결과가 0원이 되어 선결제 차감이 차단된다.
- DB 모델 변경과 migration은 필요 없다.

### 구현 계획

- 프론트 숫자 파서가 빈 문자열/공백을 `null`로 반환하도록 수정한다.
- 빈 할인단가는 “미입력”으로 유지하고 기준단가를 합계 계산에 사용한다.
- 프론트 타입체크/빌드 후 운영 프론트 재배포한다.

### 현재 상태

- 빈 할인단가가 0원으로 계산되는 프론트 파싱 버그 수정 완료.
- frontend 타입체크/빌드/server.mjs 체크 통과.
- 커밋/푸시 완료: `e3d2d90 fix: treat empty discount unit price as blank`.
- Railway `sales-note-frontend` 배포 완료: `3ce950f1-f99d-4315-9dec-61808c9f1dff` SUCCESS.
- Railway `web` 배포 완료: `1c6a9e90-44cc-4d09-b90b-850d4f15889a` SUCCESS.
- 운영 smoke 완료: `/schedules/903/` 최신 번들 및 빈값 파싱 guard 반영 확인.

### 검증 계획

- `cd frontend; npx tsc --noEmit --pretty false`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `git diff --check`
- 커밋/푸시 후 Railway `sales-note-frontend` 배포 및 운영 `/schedules/903/` smoke 확인.

---

## Previous task — 견적 선택 적용 후 선결제 합계 0원 긴급 수정

**목표**: `/schedules/903/`에서 견적 품목을 선택 적용했는데도 선결제 영역이 `차감할 납품 품목 합계가 없습니다`로 남는 문제를 해결한다.

### 확인된 상태

- 견적 품목 선택 적용 자체는 되었지만, 가져온 품목의 단가가 0원/빈 값이면 프론트 납품 합계가 계속 0원으로 계산된다.
- 일부 레거시 견적 품목은 `unit_price`가 비어 있고 `total_price`만 남아 있을 수 있다.
- 기존 quote-items API는 품목별 총액/잔여액을 내려주지 않고, `unit_price`가 없으면 `unitPrice: 0`을 내려줘 프론트가 금액을 복원할 수 없다.
- DB 모델 변경과 migration은 필요 없다.

### 구현 계획

- 백엔드 quote-items API에서 품목별 `totalPrice`, `remainingAmount`, `quotedAmount`, `deliveredAmount`를 내려준다.
- `unit_price`가 없는 레거시 품목은 `total_price / quantity / 1.1`로 단가를 복원해 내려준다.
- 프론트는 견적 품목의 단가가 0이어도 품목 총액 또는 단일 견적 잔여금액으로 단가를 복원해 납품 편집 row를 만든다.
- 레거시 총액만 있는 견적 품목 회귀 테스트를 추가한다.

### 검증 계획

- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.QuoteItemsApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npx tsc --noEmit --pretty false`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 smoke 확인.

### 현재 상태

- 백엔드 quote-items API 품목별 총액/잔여액 payload 확장 완료.
- `unit_price`가 없는 레거시 품목의 단가 복원 구현 완료.
- 프론트 견적 품목 적용 시 총액 기반 단가 fallback 구현 완료.
- 로컬 백엔드 테스트, Django checks, frontend 타입체크/빌드 통과.
- 커밋/푸시 완료: `eba7dc6 fix: recover quote item prices for prepayment caps`.
- Railway `web` 배포 완료: `1b7c3300-3733-4890-9614-9e5a5483b276` SUCCESS.
- Railway `sales-note-frontend` 배포 완료: `c9a04d49-b003-4c67-8d6c-d05c1f3a68f6` SUCCESS.
- 운영 smoke 완료: `/schedules/903/` 최신 번들 및 quote-items API 로그인 보호 확인.

---

## Previous task — 납품 선결제 차감 품목 합계 0원 표시 긴급 수정

**목표**: React 일정 상세 `/schedules/903/`에서 선결제 차감 시 납품/견적 품목이 아직 반영되지 않았는데도 `품목 상한 ₩0 · 최대 차감 ₩0`으로 표시되어 사용자가 품목을 못 가져온 것으로 보이는 문제를 해결한다.

### 확인된 상태

- 선결제 목록은 정상 로드되지만, 납품 품목 편집 rows의 합계가 0원이면 선결제 차감 한도도 0원으로 계산된다.
- 현재 UI는 품목 합계가 0원이어도 선결제 row 체크와 차감 입력을 열어 사용자가 정상 차감 가능 상태로 오해할 수 있다.
- 견적 품목을 가져온 뒤에만 선결제 차감 한도를 계산할 수 있으므로, 품목 합계 0원 상태에서는 선결제 선택을 차단하고 견적 품목 불러오기 CTA를 보여줘야 한다.
- DB 모델 변경과 migration은 필요 없다.

### 구현 계획

- 납품 품목 합계가 0원일 때 선결제 차감 row 선택/금액 입력/전체 차감 버튼을 비활성화한다.
- 같은 상태에서 “먼저 견적 품목을 불러오거나 납품 품목 금액을 입력하라”는 안내와 `견적 품목 불러오기` 버튼을 선결제 영역에 표시한다.
- 저장 시에도 선결제 사용이 켜져 있는데 납품 품목 합계가 0원이면 서버 요청 전 오류로 차단한다.
- 견적 품목을 가져오면 기존 계산식으로 즉시 품목 상한/최대 차감/실결제 금액이 갱신되게 유지한다.

### 검증 계획

- `cd frontend; npx tsc --noEmit --pretty false`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `git diff --check`
- 커밋/푸시 후 Railway `sales-note-frontend` 배포 및 운영 `/schedules/903/` smoke 확인.

### 현재 상태

- 납품 품목 합계 0원 상태에서 선결제 row 선택/차감 입력/전체 차감 버튼 비활성화 구현 완료.
- 선결제 영역에 `견적 품목 불러오기` CTA 추가 완료.
- 저장 전 선결제 차감 합계 0원 차단 구현 완료.
- frontend 타입체크/빌드/server.mjs 체크/diff 체크 통과.
- 커밋/푸시 완료: `c6adaea fix: require delivery items before prepayment deduction`.
- Railway `sales-note-frontend` 배포 완료: `60a43508-8e09-465a-adbf-7e85677b0afd` SUCCESS.
- 운영 smoke 완료: `/schedules/903/` 최신 JS/CSS 번들 및 새 안내 문구 반영 확인.

---

## Previous task — 견적 품목 불러오기 API 502 긴급 수정

**목표**: React 일정 상세 `/schedules/903/`의 `견적 품목 불러오기`에서 `/reporting/api/followups/<id>/quote-items/` 호출이 502로 실패하는 문제를 해결한다.

### 확인된 상태

- React는 `loadFollowupQuoteItems()`에서 `/reporting/api/followups/<followupId>/quote-items/`를 호출하고, JSON이 아닌 502 응답이면 `Quote items API unavailable: 502`를 표시한다.
- 운영 익명 smoke에서는 프론트 프록시와 백엔드 직접 URL 모두 302 로그인 리다이렉트가 정상이라 프록시 전체 장애는 아니다.
- 해당 Django API는 같은 부서의 견적 일정을 순회하면서 각 견적 일정마다 납품 반영 수량을 별도 DB 조회로 계산한다.
- 특정 부서/고객에 견적/납품 데이터가 많으면 요청 시간이 길어져 프론트 프록시 또는 Railway edge에서 502로 보일 수 있다.
- DB 모델 변경과 migration은 필요 없다.

### 구현 계획

- 견적 일정 목록 전체에 대해 원 견적 품목별 납품 반영 수량을 bulk query로 한 번에 계산하는 helper를 추가한다.
- 기존 단일 일정 계산 helper는 유지해 다른 저장/검증 경로의 동작을 보존한다.
- `followup_quote_items_api`만 bulk helper를 사용하도록 바꿔 다중 견적/부분 납품 계산을 빠르게 처리한다.
- 여러 completed 견적의 legacy 납품 매칭도 기존 의미를 유지하되 bulk 계산으로 처리한다.
- API가 정상 JSON을 반환하도록 회귀 테스트를 추가한다.

### 검증 계획

- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.QuoteItemsApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- 커밋/푸시 후 Railway `web` 배포 및 운영 API smoke 확인.

### 현재 상태

- bulk progress helper 구현 완료.
- `followup_quote_items_api`가 다중 견적 일정의 납품 반영 수량을 bulk 계산하도록 변경 완료.
- 로컬 회귀 테스트 및 Django checks 통과.
- 커밋/푸시 완료: `f424ebc fix: bulk load quote item progress`.
- Railway `web` 배포 완료: `768f6950-9790-4ea5-a92c-a0fa5de01d27` SUCCESS.
- 운영 익명 smoke 완료: `/schedules/903/` 200, quote-items API 302 login redirect.

---

## Previous task — 일정 상세 납품품목 선결제 차감 + AI 액션 오류 긴급 수정

**목표**: React 일정 상세 `/schedules/<id>/`에서 납품품목을 저장할 때 같은 고객/부서의 선결제를 선택해 잔액에서 차감할 수 있게 한다. 이어서 AI Workspace 부서 상세 액션에서 `action_not_found`가 뜨는 경로를 막고, 중복 실행 패널을 제거한다. 납품 일정의 `견적 불러오기`는 여러 견적을 한 번에 선택해 가져올 수 있게 한다.

### 추가 긴급 요청 — 선결제 차감 상한 안내

- `/schedules/903/` 납품 품목 편집에서 선결제 차감 금액을 직접 입력할 때 납품 품목 금액 상한과 입력 후 남은 금액을 즉시 보여준다.
- `전체 차감` 버튼을 추가해 해당 선결제에서 입력 가능한 최대 차감액을 자동 입력한다.
- 여러 선결제를 동시에 선택해도 합산 차감액이 납품 합계를 넘지 않도록 프론트 저장 전 검증한다.
- 구현/빌드/운영 배포 완료: `70d9eb3`, frontend `6bf4a51e-fe21-4db1-a6fb-707b294c08c3`, web `a691e80d-1776-4488-89e3-10aa8ab41622`.

### 확인된 상태

- `Schedule`에는 이미 `use_prepayment`, `prepayment`, `prepayment_amount` 필드가 있다.
- `Prepayment`와 `PrepaymentUsage` 모델 및 일정 수정 API의 선결제 적용/복구 헬퍼가 이미 존재한다.
- React 일정 상세의 "일정 수정" 폼에는 선결제 사용 UI가 있지만, "납품 품목" 편집 폼에는 선결제 선택/차감 UI가 없다.
- 납품품목 저장 API `/reporting/api/schedules/<id>/delivery-items/update/`는 품목 저장과 견적 일정 완료 처리는 하지만 선결제 적용 요청을 처리하지 않는다.
- AI Workspace 초안/답변 API는 전역 action queue를 다시 구성한 뒤 action id를 찾는데, 부서 상세에서만 보이는 하위순위 액션은 전역 queue 제한 때문에 누락될 수 있다.
- 기존 직접 재구성 fallback은 `email_waiting:<id>`만 지원해 `quote:<id>`, `followup:<id>` 등에서 `action_not_found`가 발생할 수 있다.
- `/ai-workspace/?department_id=14` 형태의 부서 상세에서 왼쪽 실행 목록과 오른쪽 보조 패널의 PainPoint/추천 항목이 중복 노출된다.
- 일정 상세 `견적 불러오기`는 기존 단일 적용 버튼만 있어 여러 견적을 한 번에 가져올 수 없다.
- DB 모델 변경과 migration은 필요 없다.

### 구현 계획

- 기존 `_schedules_apply_prepayments()` / `_schedules_restore_prepayments()` 헬퍼를 납품품목 저장 API에서도 재사용한다.
- 납품품목 저장 payload에 `usePrepayment`와 `prepayments` 선택 목록을 받도록 확장한다.
- React 납품품목 편집 폼에 선결제 차감 체크, 선결제 목록, 차감 금액 입력, 납품 합계/차감/실결제 요약을 추가한다.
- 기존 일정 수정 폼의 선결제 로직, 권한, 같은 부서 선결제 조회 정책은 유지한다.
- 견적 일정(`activity_type=quote`) 품목 편집에는 선결제 차감 UI를 노출하지 않는다.
- AI Workspace action id 직접 재구성 fallback을 `quote`, `quote_schedule`, `delivery`, `followup`, `painpoint`, `weekly_report`까지 확장한다.
- 이미 완료/숨김 처리된 action은 기존 feedback 숨김 정책으로 계속 차단한다.
- AI Workspace 오른쪽 보조 실행/PainPoint 패널은 제거하고 중앙 실행 목록만 남긴다.
- `견적 불러오기` 카드에 체크박스를 추가하고 선택한 여러 견적을 한 번에 적용한다.

### 검증 계획

- 납품품목 저장 API가 품목 저장과 동시에 선결제를 차감하고, 재저장 시 기존 차감을 복구 후 재적용하는 회귀 테스트 추가.
- 부서 상세에는 보이지만 전역 queue에는 밀려난 견적/후속 액션의 초안 생성과 현장 답변 저장이 200으로 처리되는 회귀 테스트 추가.
- 부서 상세에는 보이지만 전역 queue에는 밀려난 PainPoint 액션의 현장 답변 저장이 200으로 처리되는 회귀 테스트 추가.
- `python -m py_compile reporting\views.py reporting\tests.py`
- 관련 일정/선결제/AI Workspace 테스트 실행.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 smoke 확인.

### 현재 상태

- AI 워크스페이스 진행 중 변경은 `wip-ai-workspace-global-question` stash로 보관했다.
- 기존 선결제 헬퍼와 React 일정 상세 구조를 확인했다.
- React 일정 상세 납품품목 선결제 UI/API 구현 완료.
- AI Workspace `action_not_found` fallback 확장 완료.
- AI Workspace 오른쪽 중복 실행 패널 제거 완료.
- React 일정 상세 견적 불러오기 다중 선택 UI 구현 완료.
- DB 모델 변경과 migration 없음 확인.
- 로컬 API 테스트, 타입체크, 빌드, Playwright smoke 통과.
- 커밋/푸시 완료: `4f01d95`, `3b04d91`.
- Railway `web`, `sales-note-frontend` 운영 배포 및 익명 smoke 완료.

---

## Completed task — React CRM legacy frontend migration documentation

**목표**: 기존 Django 레거시 메뉴를 React CRM으로 순차 이관하고, 운영 검수 후 Django 템플릿 프론트를 제거하기 위한 장기 실행 계획을 문서화한다.

### 확인된 상태

- Django 레거시 사용자 메뉴의 원천은 `reporting/templates/reporting/base.html` 사이드바이다.
- React에는 대시보드, 고객, 파이프라인, 영업노트, 일정, 메일, 주간보고, 서류, 제품, 선결제, AI가 이미 있다.
- React에 아직 없는 주요 레거시 메뉴는 ToDo/업무하달, 관리자/직원관리, 리포트, 프로필, 명함 관리이다.
- 기존 지침상 Django 템플릿은 React 대체 구현, Railway 배포, 운영 수동 검수 완료 전 삭제하지 않는다.
- 이번 작업은 문서화만 수행하므로 DB 모델 변경과 Railway 배포는 필요 없다.

### 구현 계획

- `REACT_MIGRATION_PLAN.md`를 새로 만들어 장기 전환 계획의 단일 기준 문서로 보관한다.
- Django 레거시 메뉴, 기존 route, React 목표 route, 1차 작업을 표로 정리한다.
- React 권한 기반 내비게이션, API boundary, backend로 남겨야 하는 route, wave별 이관 순서, 삭제 gate를 명시한다.
- 다음 구현 작업은 Wave 1 누락 메뉴 중 ToDo/업무하달 React v1로 제안한다.

### 검증 계획

- `git diff --check`
- 문서 diff 확인
- 런타임 변경 없음과 배포 불필요 여부 확인

### 현재 상태

- `REACT_MIGRATION_PLAN.md` 작성 완료.
- `git diff --check` 통과.
- 런타임 변경 없음. Railway 배포 불필요.
- `AGENT_REPORT.md` 기록, 커밋/푸시 완료.
- Commit: `debc3f4 docs: add React migration plan`

## Completed task — 견적서 생성 텍스트 잘림 방지 + 내부직원 참조 선택 UX

**목표**: 견적서/거래명세서/납품서 생성 시 엑셀 템플릿의 치환 텍스트가 셀 폭보다 길어 PDF 또는 XLSX에서 잘려 보이지 않도록 한다. React 메일 작성 화면의 내부직원 참조는 긴 전체 이메일 목록 노출 대신 검색해서 한 명씩 선택하거나 전체 선택할 수 있게 한다.

### 확인된 상태

- 서류 생성 경로는 `reporting:generate_document_pdf_format`이며 실제 구현은 `reporting.views.generate_document_pdf`이다.
- 기존 `_expand_xlsx_item_note_rows()`는 `품목N_적요/비고` 변수만 줄바꿈과 행 높이를 보정한다.
- `업체명`, `부서명`, `품목명`, `규격`, `설명`, `메모`, `기타사항`처럼 다른 텍스트 변수가 좁은 셀에 들어가면 잘릴 수 있다.
- React 메일 작성 화면은 `create.internalCcEmails` 전체 이메일 목록을 체크박스 설명으로 그대로 노출한다.
- 현재 내부직원 참조는 전체 포함 여부만 있고, 특정 직원만 검색/선택하는 흐름이 없다.
- DB 모델 변경과 migration은 필요 없다.

### 구현 계획

- XLSX ZIP XML을 직접 수정하는 기존 방식을 유지해 이미지/서식을 최대한 보존한다.
- 치환 대상 변수 전체를 분석하는 일반 헬퍼를 추가하고, 셀 폭보다 긴 텍스트 또는 줄바꿈 포함 텍스트는 `wrapText`와 `vertical=top` 스타일을 적용한다.
- 병합 셀은 병합 범위의 합산 폭을 기준으로 행 높이를 계산한다.
- 기존 `품목N_적요/비고` 전용 헬퍼는 호환 wrapper로 유지한다.
- 견적서 생성 흐름에서 새 일반 헬퍼를 호출한다.
- 메일 API는 내부직원 참조 후보를 `{id, name, email}` 연락처 목록으로 내려준다.
- 메일 발송 API는 `include_internal_cc` 전체 참조와 `internal_cc_emails` 선택 참조를 모두 지원한다.
- React 메일 작성/답장 패널은 내부직원 검색, 선택 칩, 전체 참조 버튼을 제공하고 긴 목록은 최대 8개만 표시한다.

### 검증 계획

- 텍스트 잘림 방지 헬퍼 회귀 테스트 추가.
- 내부직원 전체 참조 기존 동작과 선택 참조 회귀 테스트 추가.
- `python -m py_compile reporting\views.py reporting\tests.py`
- 관련 테스트 클래스 또는 개별 테스트 실행.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `git diff --check`

### 현재 상태

- 백엔드/React 구현, 로컬 검증, 커밋/푸시, Railway `web`/`sales-note-frontend` 배포 완료.
- DB 모델 변경 없음.
- Runtime commit: `c498758 fix: wrap quote text and select internal cc`
- Railway `web`: `65a472f0-5315-49e2-8945-05cb01e82cd8` SUCCESS
- Railway `sales-note-frontend`: `4c2e3ba7-1b97-4d48-8ac7-9b817b4c9b71` SUCCESS
- 운영 smoke OK:
  - 제공된 `/mailbox/?compose=1&schedule_id=899&followup_id=4...` URL 200, 최신 frontend assets 로드 확인.
  - `/reporting/login/` 200.
  - anonymous `/reporting/api/mailbox/?schedule_id=899` 302 login redirect.
- 사용자 수동 검수 완료: 2026-05-13 운영 검수 완료 확인.
- 다음 행동: 사용자가 명시적으로 요청하는 다음 CRM 작업을 진행한다.

---

## Completed task — 견적 일정 연결 납품 노트 금액 보정

**목표**: 운영 `/notes/741/`처럼 `delivery_schedule` 노트가 실제 납품 일정이 아니라 견적 일정에 연결된 경우, 견적 일정의 전체 품목 합계가 납품 금액으로 표시되지 않게 한다. 같은 견적의 실제 납품 일정이 있으면 납품 일정 품목만 표시하고, 앞으로 견적 품목 저장 시 납품 노트가 생성/갱신되지 않게 한다.

### 확인된 상태

- 운영 `History 741`은 `action_type=delivery_schedule`이지만 연결된 `Schedule 880`은 `activity_type=quote`이다.
- `Schedule 880`에는 견적 품목 2개가 있고, `History 741.delivery_amount`에는 두 품목 합계 402,600원이 저장되어 있다.
- 같은 고객의 실제 납품 일정 `Schedule 883`에는 `56722` 1개, 33,000원만 저장되어 있고 `History 743`도 33,000원이다.
- 현재 `_history_effective_delivery_summary()`는 연결 일정이 `delivery`일 때만 실제 일정 품목을 우선하므로, quote 일정에 잘못 연결된 납품 노트는 stale `History.delivery_amount`를 그대로 표시한다.
- 모델/마이그레이션 변경은 필요 없다.

### 구현 계획

- `delivery_schedule` 노트가 quote 일정에 연결된 경우, 같은 고객의 실제 납품 일정 중 견적 품목과 연결되었거나 품목 정체성이 일치하는 납품 품목만 요약에 사용한다.
- 실제 납품 품목을 찾지 못하면 quote 일정의 전체 견적 품목을 납품으로 표시하지 않고 0원/빈 품목으로 처리한다.
- React 일정 품목 저장 API와 legacy 일정 품목 저장 view가 quote 일정 저장 시 `delivery_schedule` History를 생성/갱신하지 않도록 제한한다.
- 기존 납품 일정(`activity_type=delivery`)의 History 동기화와 `/reporting/*` route는 유지한다.

### 검증 계획

- `python -m py_compile reporting\views.py reporting\tests.py`
- 관련 회귀 테스트 추가 후 `python manage.py test reporting.tests.SchedulesSummaryApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npm run build` (프론트 변경이 없더라도 배포 smoke 기준 확인)
- `git diff --check`
- 커밋/푸시 후 Railway `web` 배포, 운영 `/notes/741/` 및 로그인 보호 smoke 확인

### 현재 상태

- 구현, 로컬 검증, 커밋/푸시, Railway `web` 배포 완료.
- 운영 DB 읽기 전용 계산 확인: `History 741` 보정 결과 `56722: 1EA (33,000원)`.
- DB 모델 변경 없음.
- Runtime commit: `7e6a6c5 fix: correct quote-linked delivery note amounts`
- Railway `web`: `ee0976c6-2542-4c87-b8d8-dcfd58f62dee` SUCCESS
- Railway `sales-note-frontend`: 변경 없음, 기존 `de5f5a66-4ff8-4558-812c-1b74f39c2eab` SUCCESS 유지
- 운영 smoke OK:
  - `/notes/741/` 200
  - anonymous `/reporting/api/notes/741/` 401 login-required JSON
  - `/reporting/login/` 200
- 사용자 수동 검수 완료: 2026-05-13 운영 `/notes/741/` 검수 완료 확인.
- 다음 행동: 사용자가 명시적으로 요청하는 다음 CRM 작업을 진행한다.

---

## Previous task — 납품 견적 불러오기 후 원 견적 일정 자동 완료 복구

**목표**: 납품 일정에서 `견적 불러오기`로 품목을 가져와 저장하면, 불러온 원본 견적 일정이 자동으로 `완료됨` 상태가 되도록 React 일정 상세 화면과 Django 레거시 일정 등록/수정 화면을 함께 보강한다.

### 확인된 상태

- `/reporting/api/followups/<id>/quote-items/`는 견적 선택지에 `scheduleId`/`schedule_id`를 내려준다.
- React 납품 품목 저장 요청은 원본 견적 일정 ID를 `/reporting/api/schedules/<id>/delivery-items/update/`로 전달하지 않아 백엔드가 완료 처리 대상을 알 수 없다.
- Django 레거시 일정 폼에는 `from_quote_schedule_id` 히든 필드가 있으나, 견적 선택 JS가 camelCase `scheduleId` fallback을 보장하지 않아 값이 비는 경로가 있다.
- 기존 DB 모델로 해결 가능하며 모델/마이그레이션 변경은 필요 없다.

### 구현 계획

- 납품 품목 저장 API가 `sourceQuoteScheduleIds`와 item-level `sourceQuoteScheduleId`를 받아 원본 견적 일정을 완료 처리하게 한다.
- 완료 처리 대상은 본인이 작성한 견적 일정이며, 납품 일정의 동일 고객 또는 동일 부서/연구실 견적으로 제한한다.
- React 견적 불러오기 적용 시 각 납품 행에 원본 견적 일정 ID를 보존하고 저장 payload에 함께 보낸다.
- Django 레거시 일정 폼의 견적 선택 JS가 `schedule_id`, `scheduleId`, `id`를 모두 인식해 히든 필드를 채우게 한다.
- 견적 불러오기 API는 완료된 견적 일정을 다시 선택지로 노출하지 않도록 `scheduled` 견적만 반환한다.

### 검증 계획

- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.QuoteItemsApiTests reporting.tests.SchedulesSummaryApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 `/schedules/<id>/`, `/reporting/login/`, 관련 API smoke check

### 현재 상태

- 백엔드/React/레거시 템플릿 수정, 로컬 검증, 커밋/푸시, Railway `web`/`sales-note-frontend` 배포 완료.
- DB 모델 변경 없음.
- Runtime commit: `439fe00 fix: complete imported quote schedules`
- Railway `web`: SUCCESS (runtime commit deployed; latest web deployment success verified after docs-only commit)
- Railway `sales-note-frontend`: `2ae20d51-54bf-415b-b6c4-1a094503e8d2` SUCCESS
- 운영 smoke OK:
  - `/schedules/calendar/` 200 with `assets/index-5Pldkc-g.js`
  - `/reporting/login/` 200
  - anonymous `/reporting/api/schedules/999999/` 401 login-required JSON
- 다음 행동: 사용자가 운영에서 테스트 데이터로 견적 불러오기 후 원본 견적 일정 완료 처리를 수동 검수한다.

---

## Previous task — React 개인 일정 등록/수정 API 전환

**목표**: React `/schedules/calendar/`에서 개인 일정을 Django 레거시 화면으로 이동하지 않고 등록, 수정, 삭제할 수 있게 한다. 기존 `/reporting/personal-schedules/*` 화면과 `/reporting/*` route는 fallback으로 보존한다.

### 확인된 상태

- React 캘린더는 고객 일정 등록/수정/삭제/상태변경을 이미 처리한다.
- 개인 일정은 캘린더 목록에 함께 표시되지만 `canEdit=false`로 내려오며, 등록은 Django 링크로 이동한다.
- 기존 `PersonalSchedule` 모델과 legacy create/edit/delete view가 있으므로 DB 모델 변경은 필요 없다.
- React 개인 일정 API는 owner-only 조작으로 제한하고, manager/동료는 기존처럼 조회만 가능하게 하는 것이 안전하다.

### 구현 계획

- `/reporting/api/personal-schedules/create/`, detail, update, delete JSON API를 추가한다.
- 개인 일정 생성 시 기존 legacy 흐름처럼 `History` 메인 기록을 생성한다.
- 캘린더 payload의 개인 일정 item에 owner-only `canEdit`, `deleteHref`, `djangoEditHref`를 제공한다.
- 캘린더 `create` payload에 개인 일정 등록 submit URL과 Django fallback URL을 추가한다.
- React 캘린더 선택일 패널에 개인 일정 등록 폼을 추가한다.
- 개인 일정 카드의 수정/삭제 버튼을 React API로 연결하고, 저장/삭제 후 월간 데이터를 다시 불러온다.
- 고객 일정 흐름, 상태 변경, 기존 Django fallback 링크는 유지한다.

### 검증 계획

- `python -m py_compile reporting\views.py reporting\personal_schedule_views.py reporting\tests.py`
- `python manage.py test reporting.tests.SchedulesSummaryApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 `/schedules/calendar/`, `/reporting/login/`, `/reporting/api/schedules/calendar/` smoke check

### 현재 상태

- 백엔드/React 구현, 로컬 검증, 커밋/푸시, Railway `web`/`sales-note-frontend` 배포 완료.
- DB 모델 변경 없음.
- Runtime commit: `a4b30a4 feat: manage personal schedules in calendar`
- Railway `web`: `391d16e5-dbd8-4d26-a05d-ec18f71ce972` SUCCESS
- Railway `sales-note-frontend`: `d5230ae9-011f-45db-a5a6-b838e01af236` SUCCESS
- 운영 smoke OK:
  - `/schedules/calendar/` 200 with `assets/index-sevkHjR9.js`
  - `/reporting/login/` 200
  - anonymous `/reporting/api/schedules/calendar/` 401 login-required JSON
  - anonymous `/reporting/api/personal-schedules/999999/` 401 login-required JSON
- 로컬 브라우저 smoke 완료:
  - 테스트 계정 `codex_calendar_smoke`와 테스트 개인 일정으로 등록/수정/삭제 확인.
  - 로컬 테스트 계정, 회사, 개인 일정 데이터 삭제 완료.
- 다음 행동: 사용자가 운영에서 테스트 데이터로 개인 일정 등록/수정/삭제를 수동 검수한다.

---

## Previous task — React 일정 캘린더 고급 조작 parity

**목표**: React 일정 캘린더에서 고객 일정을 조회만 하지 않고, 선택한 날짜 기준으로 고객 일정 등록, 상세 수정, 삭제, 상태 변경까지 처리할 수 있게 한다. Django 캘린더와 `/reporting/*` 레거시 화면은 fallback으로 보존한다.

### 확인된 상태

- `/schedules/calendar/` React 화면은 월간 조회, 날짜 선택, 상태 변경, 상세/보고/Django 링크를 제공한다.
- `/reporting/api/schedules/calendar/`는 일정 목록과 필터 payload를 제공하지만, 빠른 등록에 필요한 `create` 설정은 내려주지 않는다.
- 고객 일정 등록/수정/삭제 API와 React 상세 화면의 수정 폼 로직은 이미 존재한다.
- 개인 일정 등록/수정은 아직 Django 레거시 화면을 사용한다. 이번 범위에서는 고객 일정 캘린더 조작을 React 안에서 닫고, 개인 일정은 기존 링크를 유지한다.
- DB 모델 변경 없이 API payload 보강과 React 캘린더 UI 상태/폼 추가로 구현 가능하다.

### 구현 계획

- 캘린더 API에 고객 일정 빠른 등록 설정을 추가한다.
  - `canCreate`, `submitUrl`, 활동 유형, 담당 고객 목록을 일정 목록 API와 동일한 권한 기준으로 제공한다.
- 캘린더 선택 날짜 패널에서 React 고객 일정 등록 폼을 열고, 선택 날짜를 기본 방문일로 채운다.
- 캘린더 일정 카드에서 본인 고객 일정은 React 수정 패널을 열 수 있게 한다.
  - 기존 상세 API를 불러와 수정 권한, 상태/활동 유형/고객 옵션, submit URL을 그대로 사용한다.
  - 수정 저장 후 캘린더 월간 데이터를 다시 불러온다.
- 캘린더 일정 카드에서 본인 고객 일정은 React 삭제 버튼을 제공한다.
  - 기존 AJAX 삭제 엔드포인트를 사용하고, 관련 활동 기록 삭제 경고를 유지한다.
- 상태 변경/등록/수정/삭제 성공 및 오류 메시지를 캘린더 패널 안에서 표시한다.
- 개인 일정은 이번 단계에서 기존 Django 등록/상세/수정 링크를 fallback으로 유지한다.

### 검증 계획

- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.SchedulesSummaryApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 `/schedules/calendar/`, `/reporting/login/`, `/reporting/api/schedules/calendar/` smoke check

### 현재 상태

- 백엔드/React 구현, 로컬 검증, 커밋/푸시, Railway `web`/`sales-note-frontend` 배포 완료.
- DB 모델 변경 없음.
- Runtime commit: `4f3fe64 feat: manage schedules from calendar`
- Railway `web`: `80ec251c-6984-4563-815d-81be2235a253` SUCCESS
- Railway `sales-note-frontend`: `90e461be-5ff3-4617-b6c3-dc499bea6920` SUCCESS
- 운영 smoke OK:
  - `/schedules/calendar/` 200 with `assets/index-BvRdieLP.js` / `assets/index-DC8BCCea.css`
  - `/reporting/login/` 200
  - anonymous `/reporting/api/schedules/calendar/` 401 login-required JSON
- 운영 수동 검수 완료(2026-05-13):
  - 테스트 고객 `466`과 테스트 일정 `886`으로 캘린더 고객 일정 등록/수정/삭제를 확인했다.
  - 등록 후 카드와 월간 집계에 반영됐고, 수정 후 카드 메모가 갱신됐으며, 삭제 후 캘린더 API에서 사라지는 것을 확인했다.
  - 테스트 일정 `886`과 테스트 고객 `466`은 삭제 완료.

---

## Previous task — 일정 메일 거래명세서 자동첨부 및 자동첨부 제거

**목표**: 일정에서 메일을 보낼 때 견적 일정은 견적서 PDF, 납품 일정은 거래명세서 PDF를 자동 첨부하고, React 메일 작성 화면에서 사용자가 자동 첨부 예정 문서를 발송 전에 제거할 수 있게 한다.

### 확인된 상태

- 현재 `mailbox_api_send`와 Django 일정 메일 발송은 `schedule_id`가 있는 경우에도 견적 일정의 견적서 PDF만 자동 첨부한다.
- 거래명세서 PDF 생성과 `DocumentGenerationLog` 등록 기능은 이미 존재한다.
- React 일정 상세의 `메일 발송` 링크는 `/mailbox/?compose=1&schedule_id=...`로 이동하지만 메일 작성 API payload에는 자동 첨부 예정 문서 목록이 없다.
- 현재 React 메일 작성 화면은 업로드 첨부파일만 제거할 수 있고, 견적서 자동 첨부는 안내 문구만 보여준다.
- DB 모델 변경 없이 백엔드 자동첨부 타입 확장, create payload 보강, React 제외 목록 전송으로 구현 가능하다.

### 구현 계획

- 백엔드 자동첨부 로직을 문서 타입 단위로 일반화한다.
  - 견적 일정: `quotation` PDF 자동 첨부
  - 납품 일정: `transaction_statement` PDF 자동 첨부
  - 등록 PDF가 있으면 기존 파일을 첨부하고, 없으면 발송 시 PDF를 생성한다.
- React 메일함 create payload에 `schedule_id` 기준 자동 첨부 예정 목록을 내려준다.
- React 메일 작성 패널에 자동 첨부 예정 문서 목록을 표시하고, 문서별 제거 버튼을 제공한다.
- 제거한 자동 첨부는 `excluded_auto_attachment_keys`로 발송 API에 전달해 백엔드가 해당 등록 문서 또는 생성 예정 문서를 제외한다.
- Django legacy 일정 메일 폼에도 자동 첨부 체크박스를 추가해 견적서/거래명세서 자동첨부를 발송 전에 해제할 수 있게 한다.

### 검증 계획

- `python -m py_compile reporting\gmail_views.py reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.ReactMailboxApiTests reporting.tests.SchedulesSummaryApiTests.test_schedules_detail_api_returns_documents_for_delivery_and_quote reporting.tests.SchedulesSummaryApiTests.test_schedules_detail_api_splits_quotation_documents_by_quote_group --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 `/schedules/882/`, `/mailbox/`, `/reporting/login/` smoke check

### 현재 상태

- 백엔드/React 구현, 로컬 검증, 커밋/푸시, Railway `web`/`sales-note-frontend` 배포 완료.
- DB 모델 변경 없음.
- Runtime commit: `7033da7 feat: auto attach schedule documents in mail`
- Railway `sales-note-frontend`: `1eb864cd-e715-488b-b13d-2391ee1821a3` SUCCESS
- Railway `web`: `f29edf24-7a3f-4d91-af7b-4641211bec7e` SUCCESS
- 운영 smoke OK:
  - `/mailbox/` 200 with `assets/index-C6-0bFJk.js` / `assets/index-BFbWQzPN.css`
  - `/schedules/882/` 200 with `assets/index-C6-0bFJk.js` / `assets/index-BFbWQzPN.css`
  - `/reporting/login/` 200
  - anonymous `/reporting/api/schedules/882/` 401 login-required JSON
- 운영 수동 검수 완료(2026-05-13):
  - 테스트 고객 `466`, 견적 테스트 일정 `884`, 납품 테스트 일정 `885`를 생성해 확인했다.
  - 납품 일정 메일 작성 화면에서 `거래명세서 PDF 자동 생성` 자동첨부 후보와 제거 후 `자동 첨부를 모두 제외했습니다.` 상태를 확인했다.
  - 견적 일정 메일 작성 화면에서 `견적서 PDF 자동 생성` 자동첨부 후보와 제거 후 제외 상태를 확인했다.
  - 실제 메일 발송은 하지 않았다.
  - 테스트 일정 `884`, `885`와 테스트 고객 `466`은 삭제 완료.

---

## Previous task — 제품 삭제 차단 품목 개별 대체 처리

**목표**: React 제품관리에서 사용 중인 제품 삭제가 차단됐을 때 제품 하나 전체를 한 번에 대체하지 않고, 견적/납품에 사용된 개별 품목을 사용자에게 보여준 뒤 각 품목마다 어떤 제품으로 대체할지 선택해 하나씩 옮기게 한다. 마지막 참조가 옮겨져 데이터 무결성이 확인되면 원제품을 삭제한다.

### 확인된 상태

- 현재 React 제품 삭제는 사용 중인 제품이 차단되면 제품 단위 대체 제품을 하나 선택하고, 서버가 해당 제품의 모든 `DeliveryItem`/`QuoteItem` 참조를 한 번에 이동한다.
- 참조가 많은 제품은 처리 시간이 길고, 사용자가 품목별로 대체 제품을 다르게 선택할 수 없다.
- 기존 `products_bulk_delete_api`는 차단 결과에 참조 상세 목록을 내려주지 않는다.
- DB 모델 변경 없이 차단 payload와 개별 참조 이동 API를 추가하면 된다.

### 구현 계획

- 제품 삭제 차단 결과에 참조 목록을 추가한다.
  - React 일정 품목(`DeliveryItem`)은 일정 ID, 활동 유형, 고객명, 품목명, 수량, 단위, 견적서 구분을 표시한다.
  - 레거시 견적 품목(`QuoteItem`)은 견적 ID/번호, 고객명, 품목명, 수량을 표시한다.
- 제품 단위 전체 대체 삭제 UI를 제거하고, 참조 행별 대체 제품 선택 + `이 품목 대체` 버튼으로 바꾼다.
- 새 API `/reporting/api/products/replace-reference/`를 추가해 참조 1건만 대체 제품으로 옮긴다.
- 참조 1건 이동 후 원제품에 참조가 더 남아 있으면 차단 상태를 다시 내려주고, 참조가 없으면 원제품을 삭제한다.
- 기존 제품 일괄 삭제는 사용 중인 제품을 계속 차단만 하고, 대체 처리는 새 개별 API로만 진행한다.

### 검증 계획

- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.ProductManagementReactApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 `/products/`, `/reporting/login/` smoke check

### 현재 상태

- 구현, 로컬 검증, 커밋/푸시, Railway `web`/`sales-note-frontend` 배포 완료.
- DB 모델 변경 예정 없음.

---

## Previous task — React 납품 견적 불러오기 구분별 선택 보강

**목표**: React 납품 일정에서 `견적 불러오기`를 사용할 때, 같은 견적 일정 안에 `보상판매`, `수리`처럼 여러 견적서 구분이 있으면 전체 품목을 한 번에 가져오지 않고 사용자가 가져올 견적서를 선택할 수 있게 한다.

### 확인된 상태

- 현재 `/reporting/api/followups/<id>/quote-items/`는 견적 일정 하나를 선택지 하나로 반환한다.
- 각 품목에는 `quoteGroup`/`quoteGroupLabel`이 이미 내려가지만, 상위 견적 선택지는 구분별로 나뉘지 않는다.
- React UI는 여러 견적 일정 선택 카드는 표시하지만, 같은 일정 안의 여러 견적서 구분은 한 카드 안에 묶어 표시하고 `적용` 시 모든 품목을 가져온다.
- DB 모델 변경 없이 API payload와 React 선택 UI만 보강하면 된다.

### 구현 계획

- 견적 품목 API에서 한 견적 일정의 품목을 `quote_group`별로 묶어 선택지를 만든다.
- 선택지 payload에 `optionId`, `quoteGroup`, `quoteGroupLabel`을 추가하고, 각 선택지의 `items`와 `expectedRevenue`는 해당 구분 품목만 포함한다.
- React API 타입/정규화 함수에 선택지 식별자와 구분 라벨을 추가한다.
- React 견적 불러오기 카드에 견적서 구분 라벨과 고객/일정 정보를 함께 표시하고, 같은 일정 안의 여러 구분도 각각 선택할 수 있게 한다.
- 적용 메시지도 선택한 견적서 구분을 명확히 표시한다.

### 검증 계획

- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.QuoteItemsApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 `/schedules/882/`, `/reporting/login/` smoke check

### 현재 상태

- 구현/로컬 검증/커밋/푸시/운영 배포/익명 smoke 완료.
- DB 모델 변경 없음.
- Runtime commit: `6c041e4 fix: split quote imports by group`
- Railway `web`: `50a1e21c-1197-4a28-83fd-007b3129f740` SUCCESS
- Railway `sales-note-frontend`: `3fd13701-e681-4fed-8614-5c783993ad10` SUCCESS
- 운영 smoke OK:
  - `/schedules/882/` 200 with `assets/index-B6kDhHX8.js` / `assets/index-2AirpMI9.css`
  - `/reporting/login/` 200
  - anonymous `/reporting/api/schedules/882/` 401 login-required JSON
  - anonymous `/reporting/api/followups/1/quote-items/` 302 login redirect
- 다음 행동: 사용자가 운영에서 수동 검수한다. 검수 결과 확인 전에는 다음 구현 작업을 시작하지 않는다.

---

## Previous task — React 납품 일정 견적 품목 불러오기, 일정 삭제, 제품 삭제 대체 처리

**목표**: React 일정 상세에서 납품 일정이 기존 견적 일정의 품목을 끌어와 납품 품목으로 저장할 수 있게 한다. 같은 화면에서 일정 삭제도 가능하게 하고, React 제품관리 목록 깨짐을 수정한다. 제품 일괄 삭제 시 견적/납품에 사용되어 차단된 제품은 대체 제품으로 품목 연결을 옮긴 뒤 데이터 무결성이 확인되면 삭제되게 한다.

### 확인된 상태

- 기존 Django 일정 폼에는 `/reporting/api/followups/<followup_id>/quote-items/` 기반 견적 품목 불러오기가 있으나 React 일정 상세에는 UI가 없었다.
- React 일정 상세는 납품/견적 품목 편집과 저장 API는 갖고 있으므로, 견적 품목 조회 API 응답을 React 편집 행으로 매핑하면 DB 모델 변경 없이 구현 가능하다.
- 기존 `schedule_delete_view()`는 AJAX POST 삭제를 지원하지만 React 상세 payload에는 삭제 URL이 내려오지 않았다.
- React 제품 목록은 표와 사이드 패널이 한 행에 배치되어 운영 화면 폭에서 표가 좁아지고, 일부 table cell 스타일이 표 렌더링을 흔들 수 있었다.
- 기존 제품 일괄 삭제 API는 `DeliveryItem`/`QuoteItem` 참조가 있는 제품을 무조건 차단한다.

### 구현 계획

- 견적 품목 API를 React에서 쓰기 좋게 camelCase 필드, 제품 연결값, 할인단가, 견적서 구분, 적요까지 반환하도록 보강한다.
- React 일정 상세 납품 품목 패널에 `견적 불러오기` 버튼과 견적 선택 패널을 추가한다.
- 선택한 견적의 품목을 납품 품목 편집 행으로 가져오고, 저장 버튼을 눌러 기존 납품 품목 저장 API에 반영한다.
- React 일정 상세 payload에 `deleteSchedule` 링크를 추가하고, 삭제 버튼은 기존 Django AJAX 삭제 뷰를 호출한 뒤 일정 목록으로 이동한다.
- 제품 목록 CSS를 고정 테이블 레이아웃/반응형 사이드 패널 구조로 조정해 운영 화면에서 깨지지 않게 한다.
- 제품 일괄 삭제 API에 `replacements` payload를 추가해 차단 제품의 `DeliveryItem`/`QuoteItem` 참조를 대체 제품으로 옮긴 뒤 참조가 남아 있지 않을 때만 원제품을 삭제한다.
- React 제품 삭제 패널에서 차단된 제품별 대체 제품 선택 UI를 제공한다.

### 검증 계획

- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.QuoteItemsApiTests reporting.tests.SchedulesSummaryApiTests.test_schedules_detail_api_returns_detail_and_edit_config reporting.tests.SchedulesSummaryApiTests.test_schedules_detail_api_manager_read_only_and_other_company_blocked reporting.tests.SchedulesSummaryApiTests.test_schedule_delete_ajax_allows_owner_and_removes_related_history reporting.tests.SchedulesSummaryApiTests.test_schedule_delete_ajax_blocks_non_owner reporting.tests.ProductManagementReactApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- 로컬 React UI smoke: `/products/`, `/schedules/882/` 목 API 기반 렌더링 확인
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 `/products/`, `/schedules/882/`, `/reporting/login/` smoke check

### 현재 상태

- 구현/로컬 검증/커밋/푸시/운영 배포/익명 smoke 완료.
- DB 모델 변경 없음.
- Runtime commit: `f1d7b42 feat: import quote items into deliveries`
- Railway `web`: `2241be62-11b5-472d-92b6-4f469179f61c` SUCCESS
- Railway `sales-note-frontend`: `cba176c5-cebc-4ba7-8989-e298b0cbfb1c` SUCCESS
- 운영 smoke OK:
  - `/products/` 200 with `assets/index-2OWdxLkM.js` / `assets/index-2AirpMI9.css`
  - `/schedules/882/` 200
  - `/reporting/login/` 200
  - anonymous `/reporting/api/products/manage/` 302 login redirect
  - anonymous `/reporting/api/schedules/882/` 401 login-required JSON
- 다음 행동: 사용자가 운영에서 수동 검수한다. 검수 결과 확인 전에는 다음 구현 작업을 시작하지 않는다.

---

## Previous task — 제품관리 React 전환, Ecount upsert, 엑셀 다운로드/일괄삭제, 프로모션 제거

**목표**: 기존 Django 제품관리 화면을 React CRM 화면으로 옮기고, Ecount 제품 데이터를 붙여넣어 신규/기존 제품을 일괄 upsert할 수 있게 한다. 전체 제품 Excel 다운로드와 붙여넣기 기반 일괄 삭제를 제공하고, 제품관리의 프로모션 설정 기능은 제거한다.

### 확인된 상태

- `Product` 모델은 `product_code`, `unit`, `specification`, `standard_price`, `is_active`, `description`, `created_by`를 중심으로 사용한다.
- 기존 Django 제품관리 URL은 `/reporting/products/`, `/reporting/products/create/`, `/reporting/products/bulk-create/`, `/reporting/products/<id>/edit/`, `/reporting/products/<id>/delete/`다.
- 기존 React에는 일정 품목 선택용 `loadProducts()`만 있고, 제품관리 전용 React 화면/API는 없다.
- 기존 `product_bulk_create()`는 중복 제품을 업데이트하려는 의도는 있으나 React 관리 화면에서는 사용할 수 없고, 프로모션 필드도 여전히 노출된다.
- DB 모델 변경 없이 구현 가능하다. 프로모션 컬럼은 호환성을 위해 남기되 제품관리/가격 계산에서는 사용하지 않게 한다.

### 구현 계획

- 제품관리 전용 API를 추가한다.
  - 목록/검색/상태/정렬/페이지네이션
  - 단일 생성/수정
  - Ecount 붙여넣기 일괄 upsert
  - 붙여넣기 기반 일괄 삭제
  - 전체 제품 XLSX 다운로드
- 중복 제품 upsert는 품번 기준으로 기존 제품을 찾고, 설명/규격/단위/기준단가/활성 상태가 달라졌을 때 업데이트한다.
- 삭제는 기존 단일 삭제 규칙을 유지해 견적/납품에 사용된 제품은 삭제하지 않고 차단 내역으로 반환한다.
- `Product.get_current_price()`와 제품 API는 기준단가를 그대로 반환하게 하여 프로모션 가격 기능을 비활성화한다.
- 기존 Django 제품 폼/목록에서도 프로모션 설정/현재가 표시를 제거한다.
- React `/products/` 화면과 사이드바 메뉴를 추가하고, 제품 목록/등록/수정/붙여넣기 upsert/붙여넣기 삭제/Excel 다운로드를 한 화면에서 제공한다.

### 검증 계획

- `python -m py_compile reporting\models.py reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.ProductSpecificationSaveTests reporting.tests.ProductManagementReactApiTests reporting.tests.SchedulesSummaryApiTests.test_product_api_list_returns_accessible_product_master_data --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 `/products/`, `/reporting/products/`, `/reporting/api/products/manage/` smoke check

### 현재 상태

- 구현/로컬 검증/커밋/푸시/운영 배포/익명 smoke 완료.
- Runtime commit: `126fd3b feat: migrate product management to react`
- Railway `web`: `c36d7e71-7379-45f2-9dca-3d7af93525de` SUCCESS
- Railway `sales-note-frontend`: `3bb14e78-8f7d-4d58-8e76-125bf65d8418` SUCCESS
- 운영 smoke OK: `/products/` 200 with latest assets, `/reporting/login/` 200, anonymous `/reporting/api/products/manage/` 302 login redirect, anonymous `/reporting/products/` 302 login redirect.
- 다음 행동: 사용자가 운영 `/products/`에서 제품관리 수동 검수를 완료한다. 검수 결과 확인 전에는 다음 구현 작업을 시작하지 않는다.

### 다음 대기 작업

- 납품 생성/수정 React 화면에서도 기존 견적 품목을 끌어와 납품 품목으로 사용할 수 있게 한다.
- 제품관리 운영 검수 완료 후 시작한다.

---

## Previous task — React 메일 리치 에디터 링크 표시 텍스트 핫픽스

**목표**: 사용자가 링크 버튼을 누를 때 URL 자체가 본문에 들어가는 것이 아니라, 원하는 표시 문구를 링크 텍스트로 넣을 수 있게 한다. 선택한 본문 텍스트가 있으면 해당 텍스트를 기본 표시 문구로 사용하고, URL 입력 후 선택 영역을 링크로 교체한다.

### 확인된 상태

- React 메일 리치 에디터의 기존 링크 버튼은 선택 텍스트가 있을 때 `document.execCommand('createLink')`를 사용한다.
- 선택 텍스트가 없을 때는 URL 문자열 자체를 `<a>` 텍스트로 삽입한다.
- 사용자가 원하는 동작은 “표시할 텍스트”와 “URL”을 분리해서 입력하는 방식이다.

### 구현 계획

- 에디터 내부 현재 selection range를 저장/복원하는 helper를 추가한다.
- 링크 버튼 클릭 시 표시할 텍스트를 먼저 입력받고, 선택 텍스트가 있으면 기본값으로 제공한다.
- URL을 normalize한 뒤 저장한 range를 복원하고 `<a href="...">표시문구</a>`로 삽입한다.

### 검증 계획

- `cd frontend; npm run build`
- `git diff --check`
- 커밋/푸시 후 Railway `sales-note-frontend` 배포 및 운영 `/mailbox/` smoke check

### 현재 상태

- 구현/프론트 빌드/푸시/운영 배포/스모크 완료, 사용자 운영 수동 검수 완료.
- Runtime commit: `9fc5522 fix: insert mail links with custom text`
- Railway `sales-note-frontend`: `e5f407b8-d513-4dcc-82ca-736e9964cf7f` SUCCESS
- Railway `web`: `36758e7b-1f37-4d91-a3a1-2585d5a5eb33` SUCCESS (문서 커밋 자동 배포)
- 운영 smoke OK: `/reporting/login/`, `/mailbox/`
- 수동 검수 결과: 완료. 사용자가 2026-05-12 KST에 확인했다.

---

## Previous task — React 메일 리치 에디터 및 AI Workspace 상세 추천 스코프

**목표**: React 메일 작성/답장 본문을 일반 textarea가 아니라 서식 있는 에디터로 전환한다. 볼드, 기울임, 밑줄, 글씨체/크기/색상, 목록, 링크, 사진 삽입을 지원하고, 발송 API는 HTML 본문을 안전하게 sanitize해서 Gmail/SMTP로 발송한다. 동시에 `/ai-workspace/?department_id=...` 상세 페이지에서는 추천 질문/프롬프트가 해당 부서 고객 기준으로만 나오게 제한한다.

### 확인된 상태

- Django 레거시 메일 작성 화면은 Quill 기반 HTML 에디터와 `body_html` hidden input을 이미 사용한다.
- React 메일 작성/답장 폼은 `textarea`의 plain text만 `body_text`로 전송한다.
- backend `GmailService.send_email()` 및 SMTP 발송 경로는 이미 `body_html`을 받을 수 있다.
- React AI Workspace는 `department_id` 요청 시 featured panel과 추천 목표는 선택 부서를 쓰지만, 추천 질문 `promptTargets`는 전체 painpoint/followup/department 후보를 섞어 만들 수 있다.

### 구현 계획

- React `MailComposePanel` 본문을 contenteditable 기반 rich editor로 교체한다.
- toolbar에 굵게/기울임/밑줄, 글씨체, 크기, 글자색/배경색, 목록, 링크, 이미지, 서식 지우기를 추가한다.
- 기존 `/reporting/upload-image/` endpoint를 React에서도 사용해 본문 이미지를 업로드 후 `<img>`로 삽입한다.
- 메일 발송 payload에 `bodyHtml`을 추가하고 `body_html` FormData로 전송한다.
- server-side HTML sanitize helper를 추가해 script/style/event handler/javascript URL을 제거하고 허용된 이메일 서식만 보낸다.
- AI Workspace API에서 접근 가능한 `department_id`가 요청된 경우 painpoint, followup, department prompt 후보를 해당 부서로만 제한한다.

### 검증 계획

- `python -m py_compile reporting\views.py reporting\gmail_views.py reporting\tests.py`
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests reporting.tests.ReactMailboxApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npm run build`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 `/ai-workspace/?department_id=81`, `/ai-workspace/`, `/mailbox/` smoke check

### 현재 상태

- 구현/로컬 검증/푸시/운영 배포/스모크 완료, 사용자 운영 수동 검수 대기.
- Runtime commit: `eb7e0fc feat: add rich mail editor and scope ai prompts`
- Railway `web`: `fc0b97e2-b144-4133-8171-2ca1be4375cd` SUCCESS
- Railway `sales-note-frontend`: `1053e2a3-603d-472c-8aea-159f0a5cf130` SUCCESS
- 운영 smoke OK: `/reporting/login/`, `/ai-workspace/`, `/ai-workspace/?department_id=81`, `/mailbox/`
- 다음 행동: 사용자가 운영에서 AI Workspace 상세 추천 질문 스코프와 메일 리치 에디터 발송을 수동 검수한다. 검수 전에는 다음 구현 작업을 시작하지 않는다.

---

## Previous task — 견적 구분별 기타사항, 메일 참조 선택, 서류/PDF/메일함 핫픽스

**목표**: 운영 검수 중 확인된 견적/메일 문제를 우선 해결한다. 같은 일정의 견적서 구분마다 기타사항을 따로 저장/치환하고, 메일 발송 시 내부 직원 참조 포함 여부를 사용자가 선택하게 한다. 견적서/거래명세서 생성 시 템플릿의 볼드체를 제거하고, 품목 적요가 긴 경우 PDF에서 잘리지 않도록 행 높이를 보정한다. 받은 메일 상세에서는 CSS 잔여 텍스트가 보이지 않게 하며, 상대가 보낸 첨부파일을 React 메일함에서 확인/다운로드할 수 있게 한다.

### 확인된 상태

- 기존 `Schedule.quote_extra_notes`는 일정 단위 1개 필드라 `보상판매`, `수리`처럼 견적서 구분이 여러 개인 경우 기타사항이 통합되어 표시된다.
- React 일정 상세는 품목별 `quote_group`을 저장하지만, 구분별 기타사항 저장 구조는 없다.
- 메일 작성/답장 API는 수동 CC만 받으며, 같은 회사 내부 직원 이메일을 CC에 넣을지 선택하는 옵션이 없다.
- 받은 메일 본문 표시에서 HTML `<style>` 또는 본문 앞 CSS 조각인 `p{margin-top:0px;margin-bottom:0px;}`가 텍스트로 남을 수 있다.
- Gmail 동기화는 본문과 기본 헤더만 저장하고 첨부파일 메타데이터/다운로드 식별자를 저장하지 않는다. React 스레드 상세도 `attachments` 목록을 렌더링하지 않는다.
- 견적서/거래명세서 PDF 생성은 엑셀 템플릿의 볼드 스타일을 그대로 유지한다.
- 견적서 품목 `적요`가 길면 PDF 변환 시 셀 높이가 늘어나지 않아 텍스트가 잘릴 수 있다.
- 구분별 기타사항 저장을 위해 DB migration이 필요하다.

### 구현 계획

- `ScheduleQuoteGroupNote` 모델과 migration을 추가해 일정+견적서 구분별 기타사항을 저장하고, 기존 일정 단위 기타사항은 기본 구분으로 이관한다.
- 일정 상세/품목 저장 API에 `quoteGroupNotes` payload를 추가하고, 문서 변수 `기타사항`/`견적기타사항`은 선택한 견적서 구분의 기타사항을 사용하게 한다.
- React 일정 상세 품목 편집에 견적서 구분별 기타사항 입력란을 표시하고, 저장/조회/읽기 전용 표시를 구분별로 나눈다.
- 같은 회사 활성 사용자 이메일을 메일 작성 옵션으로 내려주고, React 작성/답장 폼에 “내부 직원 참조 포함” 체크박스를 추가한다. 체크된 경우만 서버에서 내부 직원 이메일을 CC에 병합한다.
- Gmail/IMAP 메일 본문 표시 전에 HTML style/script와 CSS 선언 잔여 텍스트를 제거한다.
- Gmail 메시지 상세 파서가 첨부파일 `attachmentId`, 파일명, MIME, 크기를 수집해 `EmailLog.attachments_info`에 저장하게 하고, 인증된 다운로드 API에서 Gmail attachment API로 원본 파일을 내려준다.
- React 메일 목록/스레드 상세에서 첨부 개수와 다운로드 링크를 표시한다.
- 견적서/거래명세서 XLSX 생성 후 PDF 변환 전 스타일 XML과 rich text에서 `<b>` 노드를 제거한다.
- `{{품목N_적요}}`/`{{품목N_비고}}` 셀에는 줄바꿈 스타일과 계산된 행 높이를 적용해 긴 적요가 PDF에서 잘리지 않게 한다.

### 검증 계획

- `python -m py_compile reporting\models.py reporting\views.py reporting\gmail_views.py reporting\gmail_utils.py reporting\tests.py`
- `python manage.py test reporting.tests.SchedulesSummaryApiTests reporting.tests.DocumentTemplatesReactApiTests reporting.tests.ReactMailboxApiTests --verbosity=1`
- `python manage.py test reporting.tests.DocumentTemplatesReactApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 `/schedules/880/`, `/mailbox/`, `/reporting/login/` smoke check

### 현재 상태

- 구현/로컬 검증/푸시/운영 배포 완료, 사용자 운영 수동 검수 대기.
- Runtime commits: `14606a4 fix: repair quote notes and mailbox attachments`, `97513a5 fix: expand quote item note rows`
- Railway `web`: `f1c117d4-f7cc-41ca-81f1-3630c7238a4e` SUCCESS
- Railway `sales-note-frontend`: `a159b40a-4105-4473-bea3-580e69f08e1d` SUCCESS
- 제품관리 React 전환 WIP는 링크 핫픽스 검수 완료 후 현재 작업으로 적용해 진행 중이다.

---

## Previous task — 견적서 담당자 이름 순서 보정

**목표**: 사용자 이름이 `이름=재현`, `성=안`으로 설정되어 있으면 견적서 서류 변수/PDF에서 `안재현`으로 표시되게 한다. 과거 사용자 생성/수정 화면의 성/이름 라벨이 Django 필드 의미와 반대로 되어 있던 계정도 문서 생성 시 보정한다.

### 확인된 상태

- 견적서 데이터 생성과 PDF 생성은 `schedule.user.last_name + schedule.user.first_name`을 직접 조합한다.
- 프로필 수정 폼은 `first_name=이름`, `last_name=성`으로 정상 저장하지만, 관리자/매니저 사용자 생성 및 편집 폼은 `first_name=성`, `last_name=이름`으로 라벨/placeholder가 반대로 되어 있다.
- 따라서 기존 계정은 필드가 정상이어도, 과거 화면에서 저장된 계정은 필드가 뒤집혀 있을 수 있다.
- DB 모델 변경은 필요하지 않다.

### 구현 계획

- 문서 생성 전용 담당자명 helper를 추가해 정상 저장(`first_name=재현`, `last_name=안`)과 과거 역저장(`first_name=안`, `last_name=재현`)을 모두 `안재현`으로 보정한다.
- `get_document_template_data()`와 `generate_document_pdf()`의 담당자 변수(`실무자`, `영업담당자`, `담당영업`)가 해당 helper를 사용하게 한다.
- 관리자/매니저 사용자 생성/수정 폼의 `first_name`/`last_name` 라벨과 placeholder를 Django 의미에 맞게 `이름`/`성`으로 바로잡아 신규 오입력을 막는다.
- 문서 템플릿 API 테스트에 정상/역저장 한글 이름 회귀 케이스를 추가한다.

### 검증 계획

- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.DocumentTemplatesReactApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- 커밋/푸시 후 Railway `web` 배포 및 운영 `/reporting/login/`, `/reporting/api/documents/` 보호 smoke check

### 완료 상태

- Runtime commit: `9b24fcf fix: normalize quote salesperson name order`
- Railway `web`: `5d6450fb-896a-4e89-b851-c99b083785bf` SUCCESS
- `sales-note-frontend`: 변경 없음.
- 로컬 검증 OK: 문서 템플릿 API 12개 테스트, Django check, migration dry-run, diff check.
- 운영 smoke OK: `/reporting/login/` 200, `/reporting/api/documents/` 401, `/documents/` 200, `/schedules/879/` 200.
- 다음 행동: 사용자가 운영에서 견적서 PDF 담당자명이 `안재현`으로 표시되는지 수동 검수한다. 검수 전에는 다음 구현 작업을 시작하지 않는다.

### 이후 대기 작업

- 모든 현재 작업이 끝난 뒤 제품관리 Django 화면을 React로 전환한다.
- 제품관리 신규 제품 등록 시 Ecount 데이터를 가져오면서 기존 등록 제품과 중복되면 가격/규격 등 변경값을 비교해 기존 제품을 갱신한다.
- 전체 제품 엑셀 다운로드와 엑셀 데이터 붙여넣기 기반 일괄 삭제를 제공한다.
- 제품관리의 프로모션 설정 기능을 제거한다.

---

## Previous task — 일정 내 복수 견적서 구분 등록 및 메일 자동 첨부 보정

**목표**: 한 quote 일정 안에서 `보상판매`, `수리`처럼 서로 다른 견적서 구분을 2개 이상 만들고, 각 구분의 품목만 담은 견적서 PDF를 별도로 등록/다운로드할 수 있게 한다. 일정 메일 발송 시 등록된 견적서 PDF들을 자동 첨부하는 기존 흐름은 유지한다.

### 확인된 상태

- 직전 구현은 `DocumentGenerationLog`에 견적서 PDF 파일을 여러 개 저장할 수 있게 했지만, 모든 PDF가 같은 일정의 전체 품목을 사용한다.
- 사용자가 요구한 것은 같은 일정에서 “보상판매 견적서 1부”, “수리 견적서 1부”처럼 품목 묶음이 다른 견적서 여러 부를 만드는 기능이다.
- 현재 React 일정 품목 편집은 `DeliveryItem` 목록을 저장하므로, 여기에 견적서 구분 필드를 추가하면 기존 일정/품목 흐름을 유지하면서 견적서별 품목 분리가 가능하다.
- 서류 생성 API는 query string으로 견적서 구분을 받아 해당 구분의 품목만 치환하고, 생성 로그에도 구분명을 남겨야 한다.
- DB migration이 필요하다.

### 구현 계획

- `DeliveryItem.quote_group`을 추가해 각 품목이 속한 견적서 구분명을 저장한다.
- `DocumentGenerationLog.quote_group`을 추가해 생성/등록된 견적서 PDF가 어떤 구분의 견적서인지 남긴다.
- 일정 상세 API의 `deliveryItems`, 문서 action, 등록 견적서 payload에 견적서 구분 정보를 포함한다.
- quote 일정의 문서 action은 전체 견적서 1개가 아니라 견적서 구분별 action으로 내려준다.
- `get_document_template_data()`와 `generate_document_pdf()`가 `quote_group` query/post 값을 받아 해당 구분 품목만 사용하도록 한다.
- React 일정 품목 편집 UI에 `견적서 구분` 입력을 추가하고, 문서 패널에서 구분별 `PDF 등록/다운로드` 버튼을 제공한다.
- 메일 자동 첨부는 등록된 구분별 견적서 PDF를 모두 첨부한다. 등록된 PDF가 하나도 없으면 구분별 PDF를 생성해 첨부한다.
- 이어서 사용자가 요청한 등록 서류 삭제 기능을 추가한다. 파일로 등록된 생성 서류는 견적서/거래명세서/납품서 모두 일정 상세에서 삭제할 수 있게 하되, 메일 자동 첨부는 견적서 PDF로만 유지한다.

### 검증 계획

- `python manage.py makemigrations --check --dry-run`
- `python manage.py test reporting.tests.ReactMailboxApiTests reporting.tests.DocumentTemplatesReactApiTests reporting.tests.SchedulesSummaryApiTests --verbosity=1`
- `python -m py_compile reporting\models.py reporting\views.py reporting\gmail_views.py reporting\tests.py`
- `python manage.py check`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 smoke check

### 완료 상태

- Runtime commit: `0384e13 feat: split schedule quote documents by group`
- Railway `web`: `b191502b-10bc-4e9b-973f-756bb2c5b3c0` SUCCESS
- Railway `sales-note-frontend`: `3fb901ec-e5ec-49f8-aa2d-5d568f018ede` SUCCESS
- 운영 migration `reporting.0097_quote_document_groups` 적용 OK.
- 운영 smoke OK: `/schedules/879/`, `/mailbox/`, `/documents/`, 새 JS/CSS asset, `/reporting/login/`, 보호 API/삭제 POST.
- 다음 행동: 사용자가 운영에서 구분별 견적서 등록/삭제/메일 자동첨부를 수동 검수한다. 검수 전에는 다음 구현 작업을 시작하지 않는다.

---

## Previous task — 일정 견적서 PDF 다중 등록 및 메일 자동 첨부

**목표**: 견적 일정에서 견적서 PDF를 여러 개 등록/보관할 수 있게 하고, 해당 일정에서 메일을 보낼 때 등록된 견적서 PDF만 자동 첨부한다. 거래명세서/납품서나 일반 첨부파일은 자동 첨부 대상에서 제외한다.

**상태**: 구현/로컬 검증/푸시/Railway `web` 및 `sales-note-frontend` 운영 배포/스모크 완료. 사용자 운영 수동검수 대기.

### 확인된 상태

- 현재 일정 서류 생성은 `generate_document_pdf()`에서 파일을 즉시 다운로드만 하고, 생성된 PDF를 일정에 보관하지 않는다.
- `DocumentGenerationLog`는 일정/서류종류/거래번호/출력형식 이력을 이미 저장하지만 실제 생성 파일은 저장하지 않는다.
- `Schedule`은 하나의 일정에 여러 `DocumentGenerationLog`를 가질 수 있어, 이 로그에 파일 필드를 추가하면 한 일정에 여러 견적서 PDF를 등록할 수 있다.
- 기존 Django 일정 상세에는 “이메일 발송” 경로가 있고, React 일정 상세에는 서류 다운로드 패널과 메일함이 분리되어 있다.
- 메일 발송 공통 로직 `_handle_email_send()`는 수동 첨부파일만 처리하며, 일정 기반 자동 첨부는 없다.
- DB migration이 필요하다.

### 구현 계획

- `DocumentGenerationLog`에 생성 파일, 원본 파일명, 파일 크기 메타를 추가한다.
- 견적서 PDF 생성 성공 시 생성된 PDF bytes를 `DocumentGenerationLog.file`에 저장해 “등록된 견적서”로 남긴다.
- 일정 상세 API의 `documents` payload에 해당 일정의 등록된 견적서 PDF 목록과 다운로드 링크를 추가한다.
- 등록된 견적서 파일 다운로드 전용 인증/권한 보호 endpoint를 추가한다.
- Django/React 일정 상세의 견적서 PDF 버튼 문구를 “PDF 등록/다운로드” 흐름으로 맞추고, React 일정 상세에서 등록된 견적서 목록을 보여준다.
- React 일정 상세에서 “메일 발송” 진입을 제공하고, 메일 작성 payload에 `schedule_id`를 함께 보낼 수 있게 한다.
- `mailbox_api_send`와 Django 일정 메일 발송에서 quote 일정이면 등록된 견적서 PDF만 자동 첨부한다.
- quote 일정인데 등록된 견적서가 없으면 메일 발송 직전에 견적서 PDF를 한 번 생성/등록한 뒤 첨부한다. PDF 생성이 실패하거나 Excel fallback만 가능하면 메일 발송을 중단하고 오류를 반환한다.
- 답장 메일에는 기존 동작을 유지하고 자동 견적서 첨부를 적용하지 않는다.

### 검증 계획

- `python manage.py makemigrations --check --dry-run`
- `python manage.py test reporting.tests.ReactMailboxApiTests reporting.tests.DocumentTemplatesReactApiTests --verbosity=1`
- `python -m py_compile reporting\models.py reporting\views.py reporting\gmail_views.py reporting\tests.py`
- `python manage.py check`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 `/schedules/`, `/mailbox/`, `/reporting/login/` smoke check

### 완료 상태

- Runtime commit: `95aeec7 feat: auto attach quote pdfs to schedule mail`
- Railway `web`: `2d1dd812-3fe5-4c3b-953e-870ca5c88baf` SUCCESS
- Railway `sales-note-frontend`: `05a56e6c-3067-4500-8ae0-6383ff40d91f` SUCCESS
- Production smoke OK: `/schedules/` 200, `/mailbox/` 200, new JS/CSS assets 200, `/reporting/login/` 200, protected API/download unauthenticated responses OK.
- Next action: user manual production test for quote schedule multiple PDF registration and automatic mail attachment.

---

## Previous task — 견적서 PDF A4 자동 맞춤

**목표**: 견적서 PDF 다운로드 시 엑셀 템플릿 인쇄 영역이 A4보다 크게 잡혀 PDF가 잘리는 문제를 막는다. PDF 변환 직전 생성된 XLSX의 워크시트 인쇄 설정을 A4, 1페이지 너비 맞춤, 축소 여백으로 보정해 LibreOffice/unoconv 변환 결과가 A4에 맞게 나오도록 한다.

### 확인된 상태

- 서류 다운로드는 업로드된 XLSX 템플릿을 ZIP 레벨에서 변수 치환한 뒤 `unoconv`로 PDF 변환한다.
- 기존 변환 경로는 템플릿의 인쇄 설정을 그대로 사용하므로, 템플릿에 큰 인쇄 영역/기본 용지/배율이 남아 있으면 PDF가 A4보다 크게 잘릴 수 있다.
- DB 모델 변경은 필요하지 않다.

### 구현 계획

- PDF/엑셀 반환 직전 생성된 XLSX 내부 `xl/worksheets/sheet*.xml`에 A4 인쇄 설정을 적용한다.
- 각 시트에 `fitToPage=1`, `paperSize=9(A4)`, `fitToWidth=1`, `fitToHeight=0`을 설정하고 기존 `scale`은 제거한다.
- 인쇄 여백을 줄여 템플릿 내용이 A4 PDF에 안정적으로 들어오게 한다.
- XML 레벨 보정 helper를 테스트해 PDF 변환 전 XLSX가 A4 맞춤 설정을 갖는지 회귀 검증한다.

### 검증 계획

- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.DocumentTemplatesReactApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- 커밋/푸시 후 Railway `web` 배포 및 운영 `/reporting/login/`, `/reporting/api/documents/` 보호 smoke check

---

## Current task — 견적 할인단가/적요/기타사항, React 서류 변수 복사, AI 추천목표 고객명/우선순위

**목표**: 견적 품목에서 기준단가는 기존처럼 직접 조절할 수 있게 유지하면서, 별도의 할인율 또는 할인단가를 입력해 최종 견적 단가를 계산할 수 있게 한다. 품목별 적요와 전체 견적 기타사항을 저장하고, 새 변수까지 포함한 사용 가능한 서류 템플릿 변수를 React 서류 등록 화면에서 확인/복사할 수 있게 한다. 이어서 React AI Workspace 추천 목표에 명확한 고객명을 포함하고, AI 분석 실행 때마다 AI 판단 결과로 고객 우선순위를 다시 산정한다.

### 확인된 상태

- 현재 견적/납품 품목은 `DeliveryItem` 모델을 공통으로 사용하며, `unit_price`가 단가와 총액 계산 기준이다.
- 품목별 비고는 기존 `DeliveryItem.notes`에 저장되고 있으므로 새 DB 필드 없이 React/Django UI에서 `적요`로 노출하고 `품목N_적요` 변수로 연결할 수 있다.
- 할인 단가/할인율은 별도 저장 필드가 없고, 사용자는 현재 기준단가를 낮추는 방식으로 할인 효과를 내고 있다.
- 전체 견적 기타사항은 Schedule의 일반 `notes`와 분리된 필드가 없어 새 `Schedule.quote_extra_notes` 필드가 필요하다.
- React 일정 상세의 서류 변수 미리보기는 특정 일정의 실제 변수값만 보여준다. React `/documents/` 서류 템플릿 등록 화면에는 Django 템플릿처럼 사용 가능한 변수 목록/복사 UI가 없다.
- 신규 DB migration이 필요하다.
- AI Workspace 추천 목표는 부서 중심 제목만 내려올 수 있어 실제 실행 대상 고객명이 불명확하다.
- 부서/고객 AI 분석 결과는 다음 액션을 만들지만 CRM `FollowUp.priority`를 분석 결과 기준으로 다시 저장하지 않는다.

### 구현 계획

- `DeliveryItem`에 `discount_rate`, `discount_unit_price` 필드를 추가하고, 총액 계산은 할인단가가 있으면 할인단가, 없으면 할인율, 둘 다 없으면 기준단가를 사용하도록 정리한다.
- `Schedule`에 `quote_extra_notes` 필드를 추가한다.
- React 일정 상세 품목 편집 UI에 기준단가, 할인율, 할인단가, 적요를 표시하고 할인율/할인단가 양방향 입력을 지원한다.
- React 품목 저장 API payload와 Django `save_delivery_items` 파서를 할인 필드/적요/전체 기타사항까지 저장하도록 확장한다.
- 서류 데이터 생성/다운로드 변수에 `기타사항`, `견적기타사항`, `품목N_기준단가`, `품목N_할인율`, `품목N_할인단가`, `품목N_적요` 등을 추가하고 기존 `품목N_단가`/금액은 최종 적용단가 기준으로 유지한다.
- React `/documents/`에 사용 가능한 템플릿 변수 목록과 복사 버튼을 추가하고, Django 변수 도움말 partial에도 새 변수를 추가한다.
- AI 분석 JSON 스키마에 고객별 추천 목표와 고객별 우선순위 추천을 추가하고, 누락 시 고객 단계 컨텍스트로 보정한다.
- 부서 AI 분석 실행 후 해당 부서 고객의 `FollowUp.priority`를 `urgent/followup/scheduled/long_term`으로 다시 산정해 저장한다.
- 개별 고객 AI 분석 실행 후 해당 고객의 우선순위도 AI 결과 또는 거래 가능성/리스크 기준으로 갱신한다.
- React AI Workspace 추천 목표 카드에 고객명/우선순위 라벨을 표시한다.
- 관련 API/문서/React 테스트를 보강한다.

### 검증 계획

- `python manage.py makemigrations --check --dry-run`
- `python manage.py test reporting.tests.SchedulesSummaryApiTests reporting.tests.DocumentTemplatesReactApiTests reporting.tests.AIWorkspaceSummaryApiTests ai_chat.tests.AIDepartmentPromptLogicTests ai_chat.tests.AIDepartmentAnalysisMemoryTests --verbosity=1`
- `python -m py_compile reporting\models.py reporting\views.py reporting\tests.py ai_chat\services.py ai_chat\views.py ai_chat\department_prompt.py ai_chat\tests.py`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `python manage.py check`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 `/documents/`, `/schedules/<id>/`, `/ai-workspace/`/API 보호 smoke check

---

## Current task — React AI 요약/파이프라인/추천질문/메일 컨텍스트 보강

**목표**: React CRM에서 부서 AI 요약이 중간에 잘리지 않게 하고, 파이프라인 선택 고객 패널에서도 고객 상세/AI Workspace 수준의 AI 실행·결과·PainPoint 검증을 사용할 수 있게 한다. 또한 AI 추천 질문을 React에서 별도 목록으로 모두 확인/복사할 수 있게 하고, AI 분석 입력에 고객 답장과 함께 최근 사용자 발신 메일 맥락을 최대 2건까지 포함한다.

### 확인된 상태

- 고객 상세, AI Workspace, 파이프라인의 AI 상단 요약은 Django API에서 `[:180]`으로 잘려 내려가는 지점이 있다.
- React 파이프라인 API의 `aiDepartment` payload는 현재 compact summary/count/link 중심이라, React 파이프라인 안에서 AI 결과 본문, 추천 액션, 추천 질문, PainPoint 검증을 온전히 사용할 수 없다.
- React `CustomerAiResultPanel`은 missing info 질문과 PainPoint 검증 질문을 일부 보여주지만, 질문을 한 곳에서 모두 확인/복사하는 전용 목록은 없다.
- AI 프롬프트용 메일 수집은 수신 메일을 우선하고 발신 메일을 보조로 일부 포함할 수 있으나, “고객 답장 + 사용자가 보낸 최근 메일”을 스레드 세트로 명확히 묶지 않는다.
- 신규 DB 필드나 migration은 필요하지 않다. 기존 `AIDepartmentAnalysis`, `PainPointCard`, `EmailLog` 데이터를 재사용한다.

### 구현 계획

- 고객 상세/AI Workspace/파이프라인 AI top summary payload의 180자 truncation을 제거해 전체 요약을 내려준다.
- 파이프라인 API의 `aiDepartment`에 기존 고객 상세 AI 결과 payload(`meetingInsights`, `quoteDelivery`, `nextActions`, `missingInfo`, `painpoints` 등)를 포함한다.
- React 파이프라인 상세 패널에서 AI 분석 실행, 결과 펼침, PainPoint 검증 메모 저장을 지원하고, 실행/검증 후 파이프라인 데이터를 다시 불러온다.
- AI 결과 payload에 `recommendedQuestions`를 추가해 missing info 질문, 검증 인사이트의 다음 질문, PainPoint 검증 질문을 중복 제거해 전달한다.
- React `CustomerAiResultPanel`에 추천 질문 섹션과 질문 복사 버튼을 추가해 고객 상세, AI Workspace, 파이프라인에서 공통으로 사용한다.
- AI 메일 컨텍스트 수집에서 고객 수신 메일은 유지하고, 같은 스레드의 사용자 발신 메일 또는 최근 사용자 발신 메일을 전체 최대 2건까지 포함한다. 고객 답장에는 관련 발신 메일을 nested context로 묶어 프롬프트에 전달한다.

### 검증 계획

- `python manage.py test reporting.tests.CustomersSummaryApiTests reporting.tests.AIWorkspaceSummaryApiTests reporting.tests.PipelineApiTests ai_chat.tests.AIEmailAndStageActionContextTests --verbosity=1`
- `python -m py_compile reporting\views.py reporting\funnel_views.py ai_chat\services.py reporting\tests.py ai_chat\tests.py`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 `/`, `/ai-workspace/`, `/reporting/api/pipeline/` 보호/응답 smoke check

---

## Current task — 메일 발송 줄바꿈 과다 간격 수정

**목표**: React `/mailbox/`에서 메일을 보낼 때 사용자가 입력한 줄바꿈이 실제 수신 메일에서 2~3배로 벌어지지 않게, plain text 본문을 HTML 메일로 변환하는 공통 발송 로직을 정규화한다.

### 확인된 상태

- React 메일 작성/답장은 `body_text`만 `FormData`로 전송하고 `body_html`은 보내지 않는다.
- Django `_handle_email_send()`는 `body_html`이 없으면 `body_text.replace('\n', '<br>')`로 HTML을 만든 뒤 `white-space: pre-wrap` 스타일을 함께 적용한다.
- multipart/form-data를 거친 textarea 줄바꿈은 `\r\n`으로 들어올 수 있어 현재 변환은 `\r<br>`를 남기며, HTML 메일 클라이언트에서 줄바꿈이 중복될 수 있다.
- 신규 DB 필드나 migration은 필요하지 않다.

### 구현 계획

- 메일 발송 공통 로직에서 `body_text`의 `\r\n`, `\r`을 먼저 `\n`으로 정규화한다.
- plain text → HTML 변환 helper를 추가해 HTML escape 후 `\n`만 `<br>`로 변환한다.
- 변환 HTML에서는 `white-space: pre-wrap`을 제거하고 line-height/margin만 지정해 `<br>`이 줄바꿈을 단독으로 담당하게 한다.
- Gmail API/IMAP SMTP 발송, EmailLog 저장, 첨부파일/명함 서명/답장 흐름은 유지한다.

### 검증 계획

- `python manage.py test reporting.tests.ReactMailboxApiTests --verbosity=1`
- `python -m py_compile reporting\gmail_views.py reporting\tests.py`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- 커밋/푸시 후 Railway `web` 배포 및 운영 `/mailbox/`/메일 API 보호 smoke check

---

## Current task — React 일정 메뉴 캘린더 우선 진입

**목표**: React 공통 사이드바에서 `일정`을 클릭하면 목록 화면(`/schedules/`)이 아니라 캘린더 화면(`/schedules/calendar/`)으로 먼저 진입하게 한다.

### 확인된 상태

- React route metadata의 일정 대표 링크는 이미 캘린더를 가리킨다.
- 공통 사이드바 `NAV_ITEMS`의 `일정` 링크만 `/schedules/`로 남아 있다.
- 일정 목록 화면과 `/schedules/` 라우트는 계속 유지해 기존 목록 접근을 보존한다.

### 구현 계획

- `frontend/src/App.tsx`의 `NAV_ITEMS` 일정 href를 `/schedules/calendar/`로 변경한다.
- 기존 일정 목록, 일정 상세, 캘린더 API, Django fallback은 변경하지 않는다.
- 이전 커밋의 캘린더 보고 내용 표시와 함께 운영 배포한다.

### 검증 계획

- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `python manage.py check`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 `/schedules/calendar/` smoke check

---

## Current task — React 일정 캘린더 보고 내용 표시

**목표**: React `/schedules/calendar/`에서 날짜를 선택해 일정 카드를 볼 때, 해당 일정에 연결된 최근 영업보고 내용도 카드 안에서 바로 확인할 수 있게 한다.

### 확인된 상태

- React 캘린더 선택일 카드에는 일정 메모, 상태, 상세/고객/보고/Django fallback 액션이 표시된다.
- 일정 상세 API는 `relatedNotes`로 연결된 영업보고 기록을 이미 보여주지만, 캘린더 API payload에는 보고 내용이 없다.
- `History` 모델은 일정 연결(`schedule`)과 구조화된 미팅 필드/납품 보고 필드를 이미 가지고 있다.
- 신규 DB 필드나 migration은 필요하지 않다.

### 구현 계획

- 캘린더 API에서 고객 일정 queryset에 연결된 최신 영업보고를 prefetch한다.
- 일정 payload에 최근 보고 요약/본문/미팅 구조화 필드/납품 품목/다음 액션/보고 상세 링크를 포함한 `reports` 배열을 추가한다.
- React `ScheduleItem` 타입을 확장하고 선택일 카드 안에 `보고 내용` 블록을 추가한다.
- 보고가 없으면 기존 카드 크기를 불필요하게 키우지 않고, 보고가 있을 때만 내용을 노출한다.
- 개인 일정과 Django fallback, 기존 상태 변경 동선은 유지한다.

### 검증 계획

- `python manage.py test reporting.tests.SchedulesSummaryApiTests --verbosity=1`
- `python -m py_compile reporting\views.py reporting\tests.py`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 `/schedules/calendar/` smoke check

---

## 프로젝트 개요

**세일즈 노트** — 한국 영업팀을 위한 내부 CRM/SFA 시스템 (Django 5.2.3)

이 시스템은 **공개 마케팅 사이트가 아닙니다**.  
제품 카탈로그, 브랜드 페이지, 공개 홈페이지는 이 프로젝트의 범위 밖입니다.

---

## Current task — React 일정 캘린더 선택일 작업 보강

**목표**: React `/schedules/calendar/` 선택일 패널에서 일정 상세 확인, 고객 이동, 보고 작성, Django fallback뿐 아니라 본인 고객 일정의 상태를 바로 변경할 수 있게 해 Django 캘린더에 남아 있던 핵심 운영 동선을 React로 옮긴다.

### 확인된 상태

- React `/schedules/calendar/`는 월간 grid, 데이터 범위 필터, 선택일 일정 목록, 일정 등록/Django fallback 링크를 제공한다.
- 선택일 목록은 현재 간단한 링크 목록이라 일정 상태 변경이나 관련 작업으로 바로 이어지기 어렵다.
- 기존 Django `schedule_status_update_api`는 `scheduled/completed/cancelled` 상태 변경, 권한 체크, 견적 일정 완료 차단 로직을 이미 제공한다.
- React 일정 상세 API는 편집 권한과 상태 선택지를 제공하지만, 캘린더 API payload에는 상태 변경용 메타가 없다.
- 신규 DB 필드나 migration은 필요하지 않다.

### 구현 계획

- 캘린더/일정 API payload의 고객 일정 항목에 `canEdit`, `statusUpdateHref`, `djangoEditHref`, `statusOptions`를 추가한다.
- 같은 회사 전체/직원 선택 범위에서도 본인 일정만 `canEdit=true`가 되게 하고, Manager/타인 일정은 읽기 전용으로 유지한다.
- React API client에 기존 Django 상태 변경 endpoint를 호출하는 `updateScheduleStatus()`를 추가한다.
- React 캘린더 선택일 패널을 카드형 작업 목록으로 바꾸고, 각 일정에 React 상세, 고객, 보고 작성, Django 상세/수정 fallback, 빠른 상태 버튼을 노출한다.
- 상태 변경 성공 후 캘린더 데이터를 다시 불러와 지표와 월간 grid를 동기화한다.

### 검증 계획

- `python manage.py test reporting.tests.SchedulesSummaryApiTests --verbosity=1`
- `python -m py_compile reporting\views.py reporting\tests.py`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 `/schedules/calendar/` smoke check

---

## Current task — React 서류 생성 이력 노출

**목표**: React `/documents/`에서 서류 템플릿 관리뿐 아니라 최근 서류 생성/다운로드 이력을 확인할 수 있게 해 견적/거래명세서/납품서 생성 workflow의 추적성을 높인다.

### 확인된 상태

- 기존 `DocumentGenerationLog` 모델이 서류 종류, 일정, 생성자, 거래번호, 출력 형식, 생성일을 기록한다.
- 일정 상세 React 화면은 이미 일정 기반 서류 미리보기/다운로드를 제공하고, 다운로드 시 기존 Django 생성 로직이 `DocumentGenerationLog`를 저장한다.
- React `/documents/` API는 현재 템플릿 목록/요약만 반환해 최근 어떤 서류가 생성됐는지 알 수 없다.
- 회사 범위 권한은 템플릿 API와 동일하게 유지하면 되고, 신규 DB 필드나 migration은 필요하지 않다.

### 구현 계획

- `/reporting/api/documents/` payload에 최근 서류 생성 이력 `recentGenerations`를 추가한다.
- 각 이력에는 거래번호, 서류 종류, 출력 형식, 생성일, 생성자, 회사, 연결 일정/고객/부서, React 일정 상세 링크와 Django fallback 링크를 포함한다.
- `type` 필터가 선택되면 생성 이력도 같은 서류 종류로 제한한다.
- React 타입/빈 상태를 확장하고 `/documents/` 오른쪽 패널에 최근 생성 이력 목록을 추가한다.
- 기존 템플릿 등록/수정/삭제/기본 설정, 일정 상세 서류 생성, Django fallback은 유지한다.

### 검증 계획

- `python manage.py test reporting.tests.DocumentTemplatesReactApiTests --verbosity=1`
- `python -m py_compile reporting\views.py reporting\tests.py`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 `/documents/` smoke check

---

## Current task — React 메일 발송 첨부파일 지원

**목표**: React `/mailbox/`의 새 메일 작성과 `/mailbox/thread/<id>/` 답장에서 첨부파일을 선택해 발송할 수 있게 한다.

### 확인된 상태

- Django 메일 작성/답장 템플릿은 이미 `enctype="multipart/form-data"`와 `attachments` file input을 사용한다.
- `_handle_email_send()`는 `request.FILES.getlist('attachments')`를 읽어 Gmail API와 SMTP 발송 양쪽에 첨부파일을 전달하고, `EmailLog.attachments_info`에 파일명/크기/MIME 정보를 저장한다.
- React `MailboxSendPayload`와 `postMailboxForm()`은 현재 `URLSearchParams`만 전송해 파일을 보낼 수 없다.
- React `MailComposePanel`은 새 메일과 답장에 공통 사용되지만 파일 선택 UI가 없다.
- 신규 DB 필드나 migration은 필요하지 않다.

### 구현 계획

- React 메일 작성 상태에 `attachments: File[]`를 추가한다.
- `MailComposePanel`에 다중 파일 선택 input과 선택 파일 목록/삭제 버튼을 추가한다.
- 메일 발송/답장 API client가 payload를 `FormData`로 보내고, 각 파일을 `attachments` 필드로 append하게 한다.
- 발송 성공 후 첨부 상태를 초기화하고, 기존 고객 선택/명함 서명/본문/답장 흐름은 유지한다.
- Django API 회귀 테스트로 multipart 첨부가 `_handle_email_send()`까지 전달되고 `attachments_info`에 기록되는지 검증한다.

### 검증 계획

- `python manage.py test reporting.tests.ReactMailboxApiTests --verbosity=1`
- `python -m py_compile reporting\gmail_views.py reporting\tests.py`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 `/mailbox/` smoke check

---

## Current task — React 일정 캘린더 선택일 등록 동선 보강

**목표**: React `/schedules/calendar/`에서 날짜를 선택한 뒤 `일정 등록`을 누르면 Django 화면으로 이동하지 않고 React `/schedules/?create=1&date=YYYY-MM-DD` 빠른 등록 패널이 열리며, 선택한 날짜가 방문 날짜로 자동 입력되게 한다. 기존 Django 일정 등록/개인 일정 등록 fallback은 선택 날짜를 포함해 유지한다.

### 확인된 상태

- React 일정 캘린더는 월간 grid, 선택일 패널, Django 캘린더 fallback을 이미 제공한다.
- 현재 캘린더 상단 `일정 등록`은 Django `/reporting/schedules/create/`로 이동해 React CRM 전환 흐름이 끊긴다.
- Django 고객 일정 생성과 개인 일정 생성은 이미 `?date=YYYY-MM-DD` 초기값을 지원한다.
- React 일정 빠른 등록은 `?create=1`과 `?customer=`만 처리하고 `?date=`는 읽지 않는다.
- 신규 DB 필드나 migration은 필요하지 않다.

### 구현 계획

- React URL helper에 `date` query 검증 함수를 추가한다.
- React `/schedules/?create=1&date=YYYY-MM-DD`에서 빠른 등록 패널의 방문 날짜를 query 날짜로 초기화한다.
- React 캘린더 상단 `일정 등록`과 선택일 패널의 `고객 일정 등록`은 React 빠른 등록 링크로 연결한다.
- 선택일 패널의 `개인 일정 등록`과 `Django 상세 등록` fallback은 기존 Django URL에 선택 날짜 query를 붙인다.
- `/reporting/*` 일정/개인 일정 fallback과 API 권한 정책은 그대로 유지한다.

### 검증 계획

- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- 커밋/푸시 후 Railway `sales-note-frontend` 배포 및 운영 `/schedules/calendar/`, `/schedules/?create=1&date=YYYY-MM-DD` smoke check

---

## Current task — AI 납품 품목 노출, 리스트 최신순, 주간보고 상세 저장 줄바꿈 보존

**목표**: React `/ai-workspace/?department_id=10`의 Department AI 패널에서 최근 납품 제품/수량을 확인하게 하고, React CRM 주요 리스트의 기본 정렬을 최신순으로 맞춘다. 이어서 `/weekly-reports/<id>/` 수정 저장 시 textarea 줄바꿈이 사라지지 않게 한다.

### 확인된 상태

- 부서 AI 분석 수집 로직은 `quote_delivery_data.deliveries`에 최근 납품 일정과 품목(product, quantity, unit_price, total_price)을 이미 저장한다.
- React 고객형 AI 패널은 총 견적/납품 지표와 제품 통계만 표시하고, 최근 납품 품목 상세는 payload/type/UI에서 빠져 있다.
- `/reporting/api/schedules/`의 기본 일정 목록은 오름차순 날짜 정렬이며, 고객 목록도 우선순위/AI점수 우선 정렬이라 기본 리스트가 최신순으로 느껴지지 않는다.
- React 주간보고 수정 화면은 저장 후 상세로 이동하지만, HTML을 다시 textarea 텍스트로 변환하는 과정에서 일부 줄바꿈이 보존되지 않을 수 있다.
- 신규 DB 필드나 migration은 필요하지 않다.

### 구현 계획

- AI 부서/고객 상세 payload의 `quoteDelivery`에 `recentDeliveries`를 추가한다.
  - 최근 납품일 기준으로 최대 몇 건만 내려주고, 각 납품의 제품명/수량/금액/고객/출처를 포함한다.
  - 기존 총계, 제품 통계, PainPoint 검증 payload는 유지한다.
- React 타입과 빈 payload 정규화를 확장하고 `CustomerAiResultPanel`의 견적/납품 분석 섹션에 `최근 납품 품목` 리스트를 추가한다.
- `/reporting/api/schedules/` 기본 목록과 주요 React 고객 목록을 최신 수정/일자 기준 내림차순으로 조정한다.
  - 캘린더/다가오는 일정처럼 시간 흐름이 중요한 보조 목록은 기존 의도를 훼손하지 않는다.
- 주간보고 HTML→textarea 변환이 `<br>` 및 문단 경계를 안정적으로 줄바꿈으로 복원하게 보강한다.
- 관련 API 회귀 테스트를 추가/보강한다.

### 검증 계획

- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests reporting.tests.CustomersSummaryApiTests reporting.tests.SchedulesSummaryApiTests reporting.tests.WeeklyReportReactApiTests --verbosity=1`
- `python -m py_compile reporting\views.py reporting\tests.py`
- `cd frontend; npm run build`
- `cd frontend; node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 `/ai-workspace/?department_id=10`, `/schedules/`, `/weekly-reports/2/` smoke check

---

## Previous task — React 주간보고 줄바꿈 표시 보존

**목표**: React `/weekly-reports/`에서 주간보고를 저장한 뒤 상세 화면에서 사용자가 입력한 줄바꿈이 그대로 보이게 한다.

### 확인된 상태

- React 주간보고 작성/수정 화면은 일반 `textarea`로 `activityNotes`, `quoteDeliveryNotes`, `otherNotes`를 저장한다.
- Django React API는 plain text 줄바꿈을 `<br>`/`<p>` HTML로 정규화해 저장하고, 상세 payload에 `activityNotesHtml` 등으로 내려준다.
- React 상세 화면은 `dangerouslySetInnerHTML`로 주간보고 본문을 렌더링하지만, CSS가 raw newline text node와 관리자 코멘트 줄바꿈을 보존하도록 명시하지 않는다.
- DB 변경은 필요하지 않다.

### 구현 계획

- 주간보고 본문 표시 CSS에 `white-space: pre-wrap`을 적용해 저장 HTML 안의 raw newline도 접히지 않게 한다.
- 관리자 검토 코멘트 `<p>`도 같은 방식으로 줄바꿈을 보존한다.
- React API 회귀 테스트에 저장 응답/상세 응답의 `<br>` 보존 확인을 추가한다.
- 기존 Django 주간보고 fallback, API 권한, 저장 방식은 유지한다.

### 검증 계획

- `python manage.py test reporting.tests.WeeklyReportReactApiTests --verbosity=1`
- `python -m py_compile reporting\views.py reporting\tests.py`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- 커밋/푸시 후 Railway `sales-note-frontend` 배포 및 운영 `/weekly-reports/` smoke check

---

## Current task — AI Workspace 부서 선택 React 전환

**목표**: React `/ai-workspace/`의 `부서 분석 대상` 클릭이 Django AI 허브로 이동하지 않고, 같은 React 화면 오른쪽 `Department AI` 패널을 해당 부서 분석 결과로 전환하게 한다.

### 확인된 상태

- 현재 `AIWorkspaceDepartmentList`는 부서 행을 `department.hubHref` 링크로 렌더링해 클릭 시 `/ai/?department=...` Django 화면으로 이동한다.
- `/reporting/api/ai-workspace/`는 최신 분석 부서를 `featuredDepartment`로 내려주지만, 특정 부서를 선택하는 query parameter는 없다.
- 부서 데이터 범위는 현재 요청자 본인 FollowUp 기반으로 제한되어 있으며, 이 권한 범위는 유지해야 한다.
- 신규 DB 필드나 migration은 필요하지 않다.

### 구현 계획

- `/reporting/api/ai-workspace/`에 `department_id` query parameter를 추가한다.
  - 요청자가 접근 가능한 부서 ID일 때만 해당 부서를 `featuredDepartment`로 내려준다.
  - 접근 불가/잘못된 ID는 기존 최신 분석 부서 fallback을 유지해 내부 데이터 노출을 막는다.
- React API client `loadAIWorkspaceData`가 선택 부서 ID를 query string으로 전달하게 한다.
- React `/ai-workspace/`가 URL의 `department_id` 초기값을 읽고, 부서 행 클릭 시 `history.replaceState`와 API refresh로 같은 화면에서 오른쪽 패널만 바꾸게 한다.
- 선택된 부서 행은 시각적으로 표시하고, 기존 Django fallback 링크/명시적 실행 버튼은 유지한다.

### 검증 계획

- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests --verbosity=1`
- `python -m py_compile reporting\views.py reporting\tests.py`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 `/ai-workspace/` smoke check

---

## Current task — AI Workspace 작업 큐 보조화

**목표**: React `/ai-workspace/`의 `AI 작업 큐`를 메인 상단에서 내리고, 오른쪽 `Department AI` 결과 패널 중심의 흐름을 유지한다.

### 확인된 상태

- 기존 `AI 작업 큐`는 자동 실행 큐가 아니라 복사해서 활용하는 프롬프트 카드 목록이다.
- 현재는 지표 바로 아래 상단에 크게 노출되어 오른쪽 AI 결과 패널보다 먼저 보인다.
- 사용자는 오른쪽 고객형 AI 환경을 선호하고, 부서 분석 대상은 이미 검색/5개 제한으로 정리했다.
- DB/API 변경은 필요하지 않고 React 배치와 명칭만 조정하면 된다.

### 구현 계획

- 상단의 `AI 작업 큐` 패널을 제거한다.
- 같은 `AIWorkspacePromptQueue` 기능은 왼쪽 본문 하단의 보조 섹션으로 유지한다.
- 표시 명칭을 `추천 질문`으로 바꾸어 복사 프롬프트 성격을 분명히 한다.
- 기존 복사 버튼, 카드 내용, API payload는 유지한다.

### 검증 계획

- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- 커밋/푸시 후 Railway `sales-note-frontend` 배포 및 운영 `/ai-workspace/` smoke check

---

## Current task — AI Workspace 부서 분석 대상 검색/5개 제한

**목표**: React `/ai-workspace/`의 `Department analysis / 부서 분석 대상` 목록을 화면상 5개로 제한하고 검색으로 필요한 부서를 찾게 한다.

### 확인된 상태

- `/reporting/api/ai-workspace/`는 사용자의 AI 분석 대상 부서를 모두 내려준다.
- React `AIWorkspaceDepartmentList`는 현재 전달받은 부서를 전부 렌더링한다.
- DB/API 변경은 필요하지 않고 프론트 표시 로직만 조정하면 된다.

### 구현 계획

- `AIWorkspaceDepartmentList`에 검색 input을 추가한다.
- 회사명, 부서명, 고객 preview, AI 요약을 검색 대상으로 삼는다.
- 검색 결과는 항상 상위 5개만 표시한다.
- 전체/검색 결과/표시 건수를 작은 메타 텍스트로 보여준다.

### 검증 계획

- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- 커밋/푸시 후 Railway `sales-note-frontend` 배포 및 운영 `/ai-workspace/` smoke check

---

## Current task — React AI 업무도구 고객형 AI 패널 정리

**목표**: 운영 `/ai-workspace/` 화면을 고객 상세 오른쪽 AI 패널과 같은 형태로 정리해, 최근 부서 AI 분석 결과와 PainPoint 검증 메모를 한 화면에서 판단하게 한다.

### 확인된 상태

- React `/ai-workspace/`는 현재 AI 작업 큐, 부서 목록, 검증 대기 PainPoint 목록 중심의 업무 대시보드다.
- React 고객 상세 오른쪽 AI 영역은 `CustomerAiResultPanel`로 분석 기간, 미팅/견적/납품 인사이트, 검증 기반 인사이트, 다음 액션, 확인 필요 사항, PainPoint 검증 메모를 한 흐름으로 보여준다.
- `/reporting/api/ai-workspace/`는 부서/작업 큐/검증 대기 목록은 제공하지만 고객 상세 AI 패널에 필요한 대표 부서 분석 상세 payload는 제공하지 않는다.
- 신규 DB 필드나 migration은 필요하지 않다.

### 구현 계획

- `/reporting/api/ai-workspace/` 응답에 최신 부서 AI 분석을 `featuredDepartment`로 추가한다.
  - 기존 고객 상세 AI payload helper를 재사용해 미팅/견적/납품/검증/다음 액션/PainPoint 데이터를 동일한 구조로 내려준다.
  - 최신 분석이 없으면 첫 분석 대상 부서를 빈 AI 결과 payload로 내려주고, AI 권한이 없거나 대상 부서가 없으면 `featuredDepartment: null`을 반환한다.
- React API 타입에 `AIWorkspaceFeaturedDepartment`를 추가하고 `/ai-workspace/` loader에서 정규화한다.
- React `/ai-workspace/` 화면 오른쪽에 고객 상세와 동일한 `CustomerAiResultPanel`을 배치한다.
  - PainPoint 검증은 기존 단일 `확인` 메모 저장 API를 그대로 사용한다.
  - 저장 후 `/ai-workspace/` 데이터를 새로고침해 검증 상태를 즉시 반영한다.
- 기존 부서 목록, 작업 큐, 전체 검증 대기 목록은 보존해 업무 대시보드 기능을 유지한다.

### 검증 계획

- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests --verbosity=1`
- `python -m py_compile reporting\views.py reporting\tests.py`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 `/ai-workspace/` smoke check

---

## Current task — React 서류 템플릿 관리 1차 통합

**목표**: 기존 Django `/reporting/documents/` 서류 템플릿 관리 화면을 fallback으로 유지하면서 React CRM에 `/documents/` 관리 화면을 추가해 일정 상세의 서류 다운로드 workflow를 React 안에서 완결한다.

### 긴급 인터럽트 반영 — AI PainPoint 검증 메모 단일화

- PainPoint 검증 UI/API에서 사용자가 `확인`/`부정`을 고르지 않게 한다.
- 사용자는 검증 메모만 저장하고, AI가 다음 재분석에서 메모 내용을 읽어 사실 확인/반박/대체 원인을 판단한다.
- 기존 DB의 `verification_status` 컬럼은 호환성을 위해 유지하지만, 프롬프트와 서버 fallback은 더 이상 `confirmed`/`denied` 의미를 해석하지 않는다.
- 기존 `denied` 카드도 재분석 메모리에서는 `검증 메모`로 취급해 과거 데이터가 부정/확정 의미로 고정되지 않게 한다.
- React 고객 상세와 Django fallback 부서 분석 화면 모두 버튼을 `확인` 하나로 정리한다.

### 긴급 인터럽트 반영 — AI 부서 미팅 범위

- 확인 결과 `ai_chat.services.gather_meeting_data()`가 `department + user` 조건으로 요청자 개인 담당 고객 미팅만 수집하고 있었다.
- 부서 AI 분석 의도에 맞게 `department` 전체 FollowUp의 고객 미팅을 수집하도록 수정한다.
- 부서 전체 미팅이 프롬프트에 섞일 때 출처가 흐려지지 않도록 미팅 항목 제목에 담당자명을 표시한다.
- 견적/납품/메일 수집 범위는 이번 긴급 요청 범위가 아니므로 기존 정책을 유지한다.
- 회귀 테스트로 같은 부서의 동료 담당 고객 미팅이 수집 및 AI 프롬프트에 포함되는지 검증한다.

### 확인된 상태

- 기존 서류 템플릿은 `DocumentTemplate` 모델을 사용하며 `quotation`, `transaction_statement`, `delivery_note` 3종류를 지원한다.
- 기존 Django 목록/등록/수정/삭제/기본 설정/다운로드 URL은 `/reporting/documents/*`에 있다.
- 등록/수정/삭제는 admin/manager 권한이며, 목록/다운로드는 같은 회사 범위에서 조회한다.
- React 일정 상세는 문서 미리보기와 PDF/Excel 생성을 지원하지만 템플릿 관리는 Django fallback 링크로만 이동한다.
- 신규 DB 필드나 migration은 필요하지 않다.

### 구현 계획

- `/reporting/api/documents/` React용 JSON API를 추가한다.
  - 서류 종류 필터, 회사 범위, 유형별/기본 템플릿 수, 관리 가능 여부, Django fallback 링크를 반환한다.
- `/reporting/api/documents/create/`, `/reporting/api/documents/<id>/update/`, `/reporting/api/documents/<id>/delete/`, `/reporting/api/documents/<id>/toggle-default/` API를 추가한다.
  - 기존 `DocumentTemplate` 파일 업로드, soft delete, 기본 템플릿 단일화 정책을 재사용한다.
  - 인증/회사 범위/역할 권한을 유지한다.
- React API client에 문서 템플릿 타입, 목록 로더, 생성/수정/삭제/기본 설정 mutation을 추가한다.
- React `/documents/` route와 사이드바 메뉴를 추가한다.
  - 유형별 필터, 요약 카드, 템플릿 목록, 다운로드, 기본 설정, 등록/수정 패널, 삭제 버튼을 제공한다.
  - 기존 Django `/reporting/documents/` 링크를 fallback으로 유지한다.
- React 일정 상세의 템플릿 관리 링크는 `/documents/`로 전환하고, React 문서 화면에서 Django fallback을 제공한다.

### 검증 계획

- `python manage.py test reporting.tests.DocumentTemplatesReactApiTests reporting.tests.SchedulesSummaryApiTests --verbosity=1`
- `python -m py_compile reporting\views.py reporting\urls.py reporting\tests.py`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 `/documents/` bundle/API smoke check

---

## Current task — React 일정 상세 문서 생성 1차 통합

**목표**: 기존 Django 일정 상세의 견적서/거래명세서/납품서 생성 workflow를 React 일정 상세(`/schedules/<id>/`)에 추가한다. Django 서류 템플릿 관리와 생성 endpoint는 backend/fallback으로 유지한다.

### 확인된 상태

- 기존 Django 일정 상세(`/reporting/schedules/<id>/`)에는 활동 유형에 따라 견적서, 거래명세서, 납품서 PDF/Excel 생성 버튼과 변수 미리보기가 있다.
- 서류 템플릿은 `DocumentTemplate`, 생성 로그는 `DocumentGenerationLog`, 품목은 `DeliveryItem`을 사용한다.
- 기존 생성 endpoint는 `/reporting/documents/generate/<document_type>/<schedule_id>/<output_format>/`이고, 변수 미리보기 endpoint는 `/reporting/documents/template-data/<document_type>/<schedule_id>/`이다.
- React 일정 상세는 납품 품목/첨부파일/선결제 편집은 지원하지만 서류 생성 UI가 없다.
- 이번 작업은 React UI/API client와 일정 상세 payload 확장이다. DB 모델 변경은 필요하지 않다.

### 구현 계획

- React 일정 상세 API payload에 활동 유형별 문서 생성 action을 추가한다.
  - 견적 일정(`quote`): 견적서
  - 납품 일정(`delivery`): 거래명세서, 납품서
  - 각 문서별 PDF/Excel 생성 URL과 변수 미리보기 URL을 내려준다.
- React API client에 문서 다운로드 POST와 변수 미리보기 GET helper를 추가한다.
- React 일정 상세 오른쪽 패널에 문서 생성 섹션을 추가한다.
  - PDF/Excel 다운로드 버튼을 제공한다.
  - 변수 미리보기는 React 패널에서 템플릿 변수, 값, 품목 개수를 확인하게 한다.
  - 서류 템플릿 관리 Django fallback 링크를 유지한다.
- 기존 Django 서류 생성 endpoint와 템플릿 관리 화면은 유지한다.

### 검증 계획

- `python manage.py test reporting.tests.SchedulesSummaryApiTests --verbosity=1`
- `python -m py_compile reporting\views.py reporting\urls.py reporting\tests.py`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 `/schedules/<id>/` bundle/API smoke check

---

## Current task — React 일정 캘린더 1차 통합

**목표**: 기존 Django `/reporting/schedules/calendar/` 화면을 fallback으로 유지하면서 React CRM에 `/schedules/calendar/` 캘린더 route를 추가해 일정 업무의 프론트 통합 범위를 넓힌다.

### 확인된 상태

- React 일정 목록/상세/빠른 등록 화면은 이미 `/schedules/`와 `/schedules/<id>/`에서 동작한다.
- 기존 Django 캘린더는 `/reporting/schedules/calendar/`와 `/reporting/schedules/api/`를 사용하며 고객 일정과 개인 일정을 함께 표시한다.
- React 일정 목록 API(`/reporting/api/schedules/`)는 목록용 80건 제한 payload라 월간 캘린더에는 별도 날짜 범위 API가 필요하다.
- 기존 모델(`Schedule`, `PersonalSchedule`)로 충분하며 DB 모델 변경은 필요하지 않다.

### 구현 계획

- `/reporting/api/schedules/calendar/` 읽기 API를 추가한다.
  - `start`, `end`, `data_filter`, `filter_user`를 받아 월간 캘린더 날짜 범위의 고객 일정/개인 일정을 반환한다.
  - 기존 Django 캘린더와 동일하게 본인, 같은 회사 전체, 특정 직원 필터를 지원한다.
  - 일정 목록과 동일한 React payload helper를 재사용해 상세/고객/legacy 링크를 유지한다.
- React API client에 캘린더 데이터 타입과 loader를 추가한다.
- React `/schedules/calendar/` route를 추가한다.
  - 월 이동, 오늘 이동, 본인/전체/직원 필터, 월간 grid, 선택 일자 목록을 제공한다.
  - 고객 일정은 React 상세로, 개인 일정은 기존 Django 개인 일정 상세로 연결한다.
  - Django 캘린더 링크는 fallback으로 유지한다.
- 기존 일정 목록의 캘린더 링크를 React route로 전환하되 Django 일정 목록/캘린더 fallback 링크를 함께 보존한다.

### 검증 계획

- `python manage.py test reporting.tests.SchedulesSummaryApiTests --verbosity=1`
- `python -m py_compile reporting\views.py reporting\urls.py reporting\tests.py`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 `/schedules/calendar/`, `/reporting/api/schedules/calendar/` smoke check

---

## Current task — React 주간보고 1차 통합

**목표**: 기존 Django `/reporting/weekly-reports/*` 화면을 유지하면서 React CRM에 주간보고 목록, 상세, 작성, 수정 route를 추가해 프론트 통합 범위를 넓힌다.

### 확인된 상태

- 주간보고 모델(`WeeklyReport`)과 Django 템플릿 목록/작성/수정/상세 화면은 운영 중이다.
- 일정 불러오기, 견적/납품 금액 포함, AI 초안, 관리자 검토 코멘트 API는 이미 Django에 있다.
- React CRM은 대시보드/고객/파이프라인/노트/일정/메일/선결제/AI를 담당하지만 주간보고 독립 route가 없다.
- 이번 작업은 React 통합과 JSON API 추가이며 DB 모델 변경은 필요하지 않다.

### 구현 계획

- `/reporting/api/weekly-reports/` 목록 API를 추가한다.
  - 기존 목록 권한과 동일하게 실무자는 본인 보고서만, 관리자/어드민은 같은 회사 사용자의 보고서를 조회한다.
  - 연도, 월, 작성자 필터와 검토/미검토 지표, 작성자 선택 옵션을 반환한다.
- `/reporting/api/weekly-reports/create/`, `/reporting/api/weekly-reports/<id>/`, `/update/`, `/delete/` API를 추가한다.
  - 작성/수정은 본인 보고서만 허용한다.
  - 관리자 검토 코멘트 API는 기존 경로를 계속 사용한다.
  - React textarea 입력은 서버에서 안전한 HTML 문단으로 변환해 줄바꿈 가독성을 보존한다.
- React에 `/weekly-reports/`, `/weekly-reports/new/`, `/weekly-reports/<id>/`, `/weekly-reports/<id>/edit/` route를 추가한다.
  - 목록 필터, 상세 HTML 렌더링, 관리자 검토, 작성/수정 폼, 일정 불러오기, AI 초안 버튼을 제공한다.
  - 기존 Django 주간보고 화면 링크는 보조/fallback으로 유지한다.
- 대시보드, 영업노트, 일정, AI 업무도구에서 주간보고 링크를 React route로 전환한다.

### 검증 계획

- `python manage.py test reporting.tests.WeeklyReportTests reporting.tests.WeeklyReportReactApiTests reporting.tests.WeeklyReportLoadSchedulesExtendedTests --verbosity=1`
- `python -m py_compile reporting\views.py reporting\urls.py reporting\tests.py`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 `/weekly-reports/` smoke check

---

## Current task — React 고객/부서 검색 선택 UX

**목표**: React CRM의 메일 작성, 고객 등록/수정, 영업노트 작성/수정, 일정 작성/수정, 선결제 등록/수정에서 고객·업체·부서를 Django 화면처럼 검색해서 선택하게 한다.

### 확인된 상태

- 기존 React 주요 작성/수정 폼은 고객·부서 선택에 기본 `<select>`를 사용해 목록이 길어질수록 선택이 어렵다.
- Django 운영 화면은 select2/search 기반 선택 UX가 있어 고객/부서 검색이 가능했다.
- 이번 작업은 React UI 컴포넌트 교체이며, API payload와 DB 모델 변경은 필요하지 않다.

### 구현 계획

- React 공통 `SearchableSelect` 컴포넌트를 추가한다.
- 고객, 업체/학교, 부서/연구실 option 변환 helper를 만들어 화면별 payload 차이를 흡수한다.
- 다음 화면의 고객·업체·부서 선택을 검색형으로 교체한다.
  - 메일 작성의 연결 고객
  - 고객 빠른 등록/고객 상세 수정의 업체·부서
  - 영업노트 빠른 작성/상세 수정의 고객
  - 일정 빠른 등록/상세 수정의 고객
  - 선결제 등록/수정의 고객
- 필터/상태/활동유형처럼 단순 범주 선택은 기존 select를 유지한다.

### 검증 계획

- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- 커밋/푸시 후 Railway `sales-note-frontend` 배포 및 운영 번들 smoke check

---

## Current task — React 메일함 1차 통합

**목표**: 프론트 통합 로드맵의 1단계로 고객 메일함을 React CRM에 추가하고, 기존 Django Gmail/IMAP/EmailLog 로직은 API/backend 역할로 유지한다.

### 확인된 상태

- 기존 메일함은 `reporting.gmail_views`의 Django 템플릿 화면과 `EmailLog` 모델을 중심으로 동작한다.
- Gmail/IMAP 연결, 발송, 답장, 중요표시, 보관, 휴지통, 삭제 로직은 이미 Django에 있다.
- React는 대시보드/고객/노트/일정/선결제/AI/파이프라인을 담당하지만 메일함 route는 없었다.
- DB 모델 변경 및 migration 필요 없음.

### 구현 계획

- `/reporting/api/mailbox/*` JSON API를 추가해 목록, 스레드 상세, 발송, 답장, 동기화, 중요표시/보관/휴지통/복원/삭제 액션을 제공한다.
- API 권한은 본인이 보낸 메일, 본인 고객/일정에 연결된 메일만 대상으로 제한한다.
- React에 `/mailbox/` 목록, `/mailbox/thread/<thread_id>/` 상세/답장 화면을 추가한다.
- 공통 사이드바에 `메일` 메뉴를 추가하고, 메일 작성/동기화/고객 연결/명함 선택을 React에서 처리한다.
- 기존 Django 메일함은 fallback으로 유지하고, 운영 검수 전 강제 redirect는 적용하지 않는다.

### 검증 계획

- `python manage.py test reporting.tests.ReactMailboxApiTests reporting.tests.GmailMailboxThreadRegressionTests --verbosity=2`
- `python -m py_compile reporting\gmail_views.py reporting\urls.py reporting\tests.py`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 `/mailbox/` smoke check

---

## Current urgent task — Railway 메일 스레드 500 복구

**목표**: Railway 운영 로그에서 발생 중인 `/reporting/mailbox/thread/<thread_id>/` 500 오류를 제거해 Gmail/메일함 스레드 상세 화면이 다시 렌더링되게 한다.

### 확인된 상태

- Railway `web`, `sales-note-frontend` 배포 상태는 SUCCESS/Online.
- 실제 오류는 백엔드 Django 템플릿 렌더링 단계의 `TemplateSyntaxError: Unclosed tag on line 321: 'block'`이다.
- 같은 요청 흐름에서 Gmail 스레드 신규 메시지 동기화 시 `reporting.imap_utils.save_email_to_db` import 실패도 반복된다.
- DB 필드 변경 및 migration 필요 없음.
- 구현/로컬 검증/푸시/Railway `web` 운영 배포 완료.
- Railway `web`의 `EMAIL_ENCRYPTION_KEY` 미설정 error 로그도 환경변수 설정으로 제거했다.

### 구현 계획

- `reporting/templates/reporting/gmail/thread_detail.html`의 미종료 JS/template block을 정상 종료한다.
- Gmail thread 동기화용 `save_email_to_db()` helper를 기존 `EmailLog` 모델 필드에 맞게 구현한다.
- Gmail 메시지 본문 저장 시 `body_text`/`snippet` fallback을 사용해 빈 본문 저장을 줄인다.
- 템플릿 컴파일과 Gmail 메시지 저장 회귀 테스트를 추가한다.

### 검증 계획

- `python manage.py test reporting.tests.GmailMailboxThreadRegressionTests --verbosity=2`
- `python -m py_compile reporting\imap_utils.py reporting\gmail_views.py reporting\tests.py`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- 커밋/푸시 후 Railway `web` 배포 및 운영 `/reporting/mailbox/thread/.../` 500 로그 재발 여부 확인

---

## Current urgent task — PainPoint 검수 메모 AI 요약 반영

**목표**: 사용자가 PainPoint 검수 단계에서 남긴 확인/부정 메모가 다음 부서 AI 재분석 결과의 `department_summary`에 반드시 포함되게 한다.

### 확인된 상태

- 기존 구현은 검증 메모리를 GPT 프롬프트, `verification_insights`, `next_actions`, `missing_info`에 반영한다.
- 시스템 프롬프트도 `department_summary`에 검증 메모를 반영하라고 지시한다.
- 다만 GPT가 요약에서 검증 메모를 약하게 반영하거나 누락할 경우 서버 fallback이 `department_summary`까지 보정하지는 않는다.
- DB 변경 필요 없음.
- 구현/로컬 검증/푸시/Railway `web` 운영 배포 완료.
- 운영 anonymous `/ai/`는 `/reporting/login/?next=/ai/`로 redirect되어 인증 보호 유지 확인.

### 구현 계획

- `ai_chat.services.apply_verification_memory_to_analysis_result()`에서 검증 메모 핵심 문장을 `department_summary`에 deterministic fallback으로 추가한다.
- 이미 요약에 해당 검증 메모가 포함되어 있으면 중복으로 덧붙이지 않는다.
- confirmed/denied 상태를 구분해 "확인된 사항" 또는 "부정된 가설"로 요약에 반영한다.
- 기존 `verification_insights`, `next_actions`, `missing_info` 보정 흐름은 유지한다.

### 검증 계획

- `python manage.py test ai_chat.tests.AIDepartmentAnalysisMemoryTests --verbosity=1`
- `python -m py_compile ai_chat/services.py ai_chat/tests.py`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- 커밋/푸시 후 Railway `web` 배포 및 운영 AI API login 보호 smoke check

---

## Current urgent task — 고객 메일 AI 분석 컨텍스트 반영

**목표**: 고객과 주고받은 메일, 특히 고객이 보낸 답장/문의 메일을 부서 AI 분석 근거에 포함해 PainPoint, 요약, 다음 액션 판단에 활용한다.

### 확인할 상태

- 기존 Gmail/IMAP/EmailLog 저장 모델과 FollowUp/Department 연결 방식을 먼저 확인한다.
- 메일 본문은 AI 프롬프트에 넣기 전 제목/방향/발신자/수신자/일시/요약 본문만 제한 길이로 정리한다.
- 내부 영업 데이터와 인증/권한 범위는 기존 부서 AI 권한 정책을 유지한다.
- 신규 DB 필드가 필요한지 확인하되, 우선 기존 메일 로그 저장 데이터를 활용한다.
- 구현/로컬 검증/푸시/Railway `web` 운영 배포 완료. `EmailLog`의 `followup`/`schedule.followup` 연결을 통해 사용자 담당 고객 범위 안에서만 수집한다.

### 구현 계획

- `EmailLog` 또는 기존 메일 저장 모델에서 선택 고객/부서와 연결된 최근 메일을 수집하는 helper를 추가한다.
- 고객 inbound 메일을 우선 정렬/강조하고, outbound 메일은 맥락 보조 자료로 제한한다.
- 부서 AI 프롬프트에 `고객 메일/답장 컨텍스트` 섹션을 추가한다.
- GPT 응답 계약 또는 서버 fallback에 메일 기반 다음 액션이 누락되지 않도록 보정한다.
- 단위 테스트로 inbound 메일 문구가 AI 프롬프트와 다음 액션 판단 근거에 포함되는지 검증한다.

### 검증 계획

- `python manage.py test ai_chat.tests --verbosity=1`
- 필요 시 `python manage.py test reporting.tests.*Email* --verbosity=1`
- `python -m py_compile ai_chat/services.py reporting/models.py`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- 커밋/푸시 후 Railway `web` 배포 및 운영 login 보호 smoke check

---

## Current urgent task — 고객 단계별 다음 액션 AI 보고

**목표**: AI 분석 시 고객 단계에 따라 다음 액션을 다르게 산출한다. 락인 고객은 수주 관련 다음 액션, 견적 고객은 견적/미팅/메일 답장 기반 다음 액션, 미팅만 한 고객은 미팅/메일 답장 기반 다음 액션을 보고한다.

### 구현 계획

- FollowUp `pipeline_stage`와 연결 견적/미팅/메일 기록으로 고객 분석 단계를 판별한다.
- `won`/락인 성격 고객은 수주 이후 확장, 납품, 후속 구매, 리텐션 중심 액션을 우선한다.
- 견적 단계 고객은 견적 내용, 미팅 내용, 고객 메일 답장을 함께 보고 가격/조건/일정/의사결정자 확인 액션을 만든다.
- 미팅만 있는 고객은 미팅 기록과 메일 답장을 기반으로 요구사항 확인, 자료 전달, 다음 미팅/견적화 액션을 만든다.
- 검증 메시지는 분석 이후에도 우선 근거로 활용하며, 기존 검증 메모 summary fallback과 충돌하지 않게 통합한다.
- 구현/로컬 검증/푸시/Railway `web` 운영 배포 완료. 부서 AI는 `next_actions`, 개별 고객 AI는 `next_best_actions`에 단계별 fallback 액션을 보강한다.

### 검증 계획

- 고객 단계별 AI 프롬프트/서버 fallback 테스트 추가
- `python manage.py test ai_chat.tests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

---

## Current urgent task — React 파이프라인 우측 부서 AI 노출

**목표**: React 파이프라인에서 고객 카드를 선택했을 때 우측 상세 패널에 해당 고객의 부서 AI 분석 요약을 표시한다.

### 확인된 상태

- 파이프라인 데이터는 `/reporting/api/pipeline/`의 deal payload로 우측 패널을 구성한다.
- 고객 상세 API에는 이미 부서 AI 분석 권한/요약/링크 payload가 있다.
- 이번 작업은 파이프라인 우측 패널에 compact AI 요약을 추가하는 작업이며, AI 실행/검증 전체 UI는 고객 상세 화면과 AI 허브에 계속 둔다.
- DB 변경 필요 없음.
- 구현/로컬 검증/푸시/Railway `web`, `sales-note-frontend` 운영 배포 완료.
- 운영 번들 `assets/index-CLXRI0TH.js` / `assets/index-AuyH7qvg.css`에서 `Department AI`, `aiDepartment`, `pipeline-ai-card`, `pipeline-ai-alert` 확인 완료.

### 구현 계획

- `pipeline_command_center_api`의 각 deal payload에 `aiDepartment` compact payload를 추가한다.
- 권한은 기존 고객 상세 AI 정책과 동일하게 `can_use_ai`와 본인 담당 부서 여부를 기준으로 한다.
- React `Deal` 타입에 `aiDepartment` 필드를 추가한다.
- React `DetailPanel`에서 고객 선택 시 `Department AI` 카드, 분석 요약, 미팅/견적/납품/PainPoint 카운트, AI 허브/Django 보기 링크를 표시한다.
- 기존 파이프라인 단계 이동, 견적/납품 금액, Django 고객 상세 링크는 유지한다.

### 검증 계획

- `python manage.py test reporting.tests.PipelineApiTests --verbosity=1`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 `/dashboard/`/파이프라인 번들 smoke check

---

## Current urgent task — React 대시보드 로그아웃 버튼 추가

**목표**: 운영 React `/dashboard/` 및 공통 CRM 화면에서 사용자가 바로 로그아웃할 수 있게 한다.

### 확인된 상태

- Django 로그아웃 URL은 기존 `/reporting/logout/`로 제공된다.
- React production frontend는 `/reporting/*` 요청을 같은 프론트 도메인에서 Django backend로 프록시한다.
- Django 5 로그아웃은 GET 링크보다 CSRF 포함 POST가 안전하므로 React 버튼에서 POST 요청으로 처리한다.
- DB 변경 필요 없음.
- 구현/로컬 검증/푸시/Railway `sales-note-frontend` 운영 배포 완료.
- 운영 번들 `assets/index-cLy6Pc7s.js` / `assets/index-D1AABLev.css`에서 `로그아웃`, `/reporting/logout/`, `X-CSRFToken`, `logout-button` 확인 완료.
- 사용자 운영 수동검수 완료: 2026-05-10.

### 구현 계획

- React 공통 `TopBar`에 로그아웃 아이콘 버튼을 추가해 `/dashboard/` 포함 모든 React CRM 화면에서 접근 가능하게 한다.
- `csrftoken` 쿠키를 읽어 `/reporting/logout/`에 `POST` 요청을 보내고, 성공/리다이렉트 후 `/reporting/login/`으로 이동한다.
- 로그아웃 요청 실패 시에도 로그인 페이지로 보내되, 오류는 콘솔에만 남겨 운영 UI를 막지 않는다.
- 기존 Django `/reporting/*` 로그아웃 경로와 인증 흐름은 유지한다.

### 검증 계획

- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `git diff --check`
- 커밋/푸시 후 Railway `sales-note-frontend` 배포 및 운영 `/dashboard/` 번들 smoke check

---

## Current task — React 고객 상세 선결제 요약 통합

**목표**: React 고객 상세(`/customers/<customer_id>/`)에서 해당 고객의 선결제 총액, 사용액, 잔액, 최근 선결제 이력을 바로 확인하게 한다.

### 진행 상태

- 구현, 로컬 검증, GitHub push, Railway `web`/`sales-note-frontend` 운영 배포 완료.
- 배포된 운영 번들: `assets/index-VVc8nVTe.js` / `assets/index-COYknf0t.css`.
- 운영 비로그인 API smoke: `/reporting/api/customers/1/`는 frontend proxy와 backend 모두 `401 login_required`.
- 사용자 운영 수동검수 대기 중.
- 수동검수 확인 전에는 다음 React 전환 구현을 시작하지 않는다.

### 확인된 상태

- React 선결제 목록, 등록, 상세, 수정, 취소, 삭제, 이관, 고객별/부서별 화면은 배포 후 사용자가 수동검수를 완료했다.
- 고객 상세 API는 이미 `can_access_followup()` 권한 확인 후 같은 사용자 범위(`scope_users`)의 노트/일정을 집계한다.
- 고객별 선결제 전체 화면은 `/prepayments/customer/<customer_id>/`로 제공되며 Django fallback `/reporting/prepayment/customer/<customer_id>/`와 엑셀 다운로드는 유지된다.
- 이번 작업은 고객 상세의 요약 노출이며, 선결제 모델/DB 필드 추가는 필요하지 않다.

### 구현 계획

- `/reporting/api/customers/<customer_id>/` payload에 `prepaymentSummary`를 추가한다.
  - 고객 상세에서 이미 검증한 고객만 대상으로 한다.
  - 선결제 데이터는 해당 고객 + `scope_users` 범위로 제한한다.
  - 총액, 잔액, 사용액, 전체/활성/소진/취소 건수와 최근 선결제 목록을 반환한다.
  - React 고객별 선결제, React 선결제 목록, Django 고객별 선결제 링크를 함께 반환한다.
- React `CustomerDetailData` 타입과 fallback 데이터를 확장한다.
- React 고객 상세 우측 영역에 선결제 요약 패널을 추가한다.
  - 총액/잔액/사용액/건수 요약.
  - 최근 선결제 5건, 상태, 결제일, 입금자, 잔액 표시.
  - 고객별 선결제 전체 화면 및 Django fallback 링크 제공.
- 신규 migration은 만들지 않는다.

### 검증 계획

- `python manage.py test reporting.tests.CustomersSummaryApiTests --verbosity=1`
- `python manage.py test reporting.tests.PrepaymentCustomerApiTests reporting.tests.PrepaymentDetailApiTests --verbosity=1`
- `python -m py_compile reporting\views.py reporting\tests.py`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

---

## Previous task — React 고객별/부서별 선결제 화면 전환

**목표**: 기존 Django `/reporting/prepayment/customer/<customer_id>/` 운영 화면을 유지하면서 React CRM에서 고객별(실제로는 같은 부서 전체) 선결제 현황을 확인할 수 있게 한다.

### 확인된 상태

- React 선결제 목록, 등록, 상세, 수정, 취소, 삭제, 이관은 배포 후 사용자가 수동검수를 완료했다.
- 기존 Django `prepayment_customer_view`는 URL의 고객을 기준으로 부서를 찾고, 부서가 있으면 같은 부서 전체 고객의 선결제를 보여준다.
- Salesman 접근 규칙은 고객 담당자이거나 해당 고객에 본인이 등록한 선결제가 있는 경우만 허용한다.
- Admin/Manager는 접근 가능하며, `selected_user_id` 세션 필터가 있으면 해당 접근 가능 사용자의 선결제를 본다.
- 기존 Django 엑셀 다운로드 `/reporting/prepayment/customer/<customer_id>/excel/`은 유지한다.
- DB 필드 추가는 필요하지 않다.

### 구현 계획

- React용 고객별 선결제 API를 추가한다.
  - `/reporting/api/prepayments/customer/<customer_id>/`
  - 권한 규칙은 기존 Django view와 동일하게 유지한다.
  - 기준 고객, 회사/부서, 부서 내 고객 목록, target owner, 상태별/금액별 지표, 선결제 목록, Django fallback/엑셀 링크를 반환한다.
- React 라우팅을 추가한다.
  - `/prepayments/customer/<customer_id>/`
  - 선결제 목록과 상세 화면의 `고객별` 링크를 React 경로로 전환한다.
  - Django 고객별/엑셀 fallback 링크는 별도 유지한다.
- 고객별 화면 UI를 추가한다.
  - 부서/고객 컨텍스트, 총액/사용액/잔액/건수, 상태별 카운트, 같은 부서 고객 목록, 선결제 테이블.
  - 각 선결제는 React 상세와 Django 상세로 이동 가능.
- 신규 migration은 만들지 않는다.

### 검증 계획

- `python manage.py test reporting.tests.PrepaymentCustomerApiTests --verbosity=1`
- `python manage.py test reporting.tests.PrepaymentDetailApiTests reporting.tests.PrepaymentsSummaryApiTests --verbosity=1`
- `python -m py_compile reporting\views.py reporting\tests.py`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

---

## Previous task — React 선결제 삭제/취소/이관 전환

**목표**: 기존 Django `/reporting/prepayment/*` 운영 화면을 유지하면서 React 선결제 상세 화면에서 삭제, 취소, 이관까지 처리할 수 있게 한다.

### 확인된 상태

- React 선결제 목록, 등록, 상세, 수정은 배포 후 사용자가 수동검수를 완료했다.
- 기존 Django `prepayment_delete_view`는 등록자 본인만 취소/삭제 가능하다.
  - `action=cancel`이면 사용 내역 여부와 관계없이 `status=cancelled`, `cancelled_at`, `cancel_reason`을 저장한다.
  - 삭제는 사용 내역이 있으면 차단하고, 사용 내역이 없는 선결제만 hard delete한다.
- 기존 Django `prepayment_transfer_view`는 등록자 본인만 같은 회사 다른 영업사원에게 이관할 수 있다.
- DB 필드 추가는 필요하지 않다.

### 구현 계획

- 선결제 상세 API payload에 React action config를 추가한다.
  - 취소 가능 여부, 삭제 가능 여부, 이관 가능 여부
  - 이관 대상 사용자 목록
  - 각 React API submit URL
- React용 API를 추가한다.
  - `/reporting/api/prepayments/<id>/cancel/`
  - `/reporting/api/prepayments/<id>/delete/`
  - `/reporting/api/prepayments/<id>/transfer/`
- 기존 Django 권한/운영 규칙을 유지한다.
  - 같은 회사 사용자는 조회 가능하지만 수정/취소/삭제/이관은 등록자 본인만 가능
  - 사용 내역이 있으면 hard delete 차단
  - 이관 후 메모에 이관 기록을 남김
- React 상세 화면에 작업 패널을 추가한다.
  - 취소 사유 입력 후 취소
  - 사용 내역 없는 건만 영구 삭제
  - 같은 회사 동료 선택 후 이관
  - Django 삭제/취소/이관 fallback 링크 유지
- 신규 migration은 만들지 않는다.

### 검증 계획

- `python manage.py test reporting.tests.PrepaymentDetailApiTests --verbosity=1`
- `python manage.py test reporting.tests.PrepaymentsSummaryApiTests reporting.tests.SchedulesSummaryApiTests.test_prepayment_api_list_includes_same_department_and_existing_usage --verbosity=1`
- `python -m py_compile reporting\views.py reporting\tests.py`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

---

## Previous task — React 선결제 상세/등록/수정 전환

**목표**: 기존 Django `/reporting/prepayment/*` 화면을 유지하면서 React CRM에서 선결제 상세 조회, 신규 등록, 기본 정보 수정을 처리할 수 있게 한다.

### 확인된 상태

- React `/prepayments/` 목록 화면과 `/reporting/api/prepayments/` 목록 API는 이미 배포되어 있다.
- 기존 Django 선결제 상세/등록/수정/삭제/이관 URL은 운영 fallback으로 유지해야 한다.
- 선결제 모델은 `Prepayment`와 `PrepaymentUsage`이며, 이번 작업에서 DB 필드 추가는 필요하지 않다.
- 기존 Django 수정 정책은 본인이 등록한 선결제만 수정 가능하고, 같은 회사 사용자의 선결제는 조회만 가능하다.

### 구현 계획

- `/reporting/api/prepayments/<id>/` 단건 조회 API를 추가한다.
  - 같은 회사/접근 가능 사용자 범위만 조회 허용.
  - 기본 정보, 금액 요약, 사용 내역, Django fallback 링크, 수정 가능 여부, 폼 옵션을 반환한다.
- `/reporting/api/prepayments/create/` 등록 API를 추가한다.
  - 기존 Django 등록과 동일하게 고객, 금액, 결제일, 결제방법, 입금자, 메모를 저장한다.
  - 초기 잔액은 입금액과 동일하게 설정한다.
  - 고객 선택 범위는 기존 회사/사용자 접근 범위를 유지한다.
- `/reporting/api/prepayments/<id>/update/` 수정 API를 추가한다.
  - 본인이 등록한 선결제만 수정 가능하게 유지한다.
  - 금액, 잔액, 결제일, 결제방법, 상태, 메모를 검증한다.
  - 사용 내역이 있는 선결제도 기존 Django처럼 기본 정보 수정은 허용하되, 잔액이 금액을 초과하지 않게 서버 검증한다.
- React 라우팅을 확장한다.
  - `/prepayments/new/`: React 선결제 등록 화면.
  - `/prepayments/<id>/`: React 선결제 상세 화면.
  - `/prepayments/<id>/edit/`: React 선결제 수정 화면.
  - 목록 행의 `상세`, `수정`, 상단 `선결제 등록`은 React 경로로 이동하고 Django 원본 링크는 별도 fallback으로 유지한다.
- 신규 migration은 만들지 않는다.

### 검증 계획

- `python manage.py test reporting.tests.PrepaymentDetailApiTests reporting.tests.PrepaymentsSummaryApiTests --verbosity=1`
- `python manage.py test reporting.tests.SchedulesSummaryApiTests.test_prepayment_api_list_includes_same_department_and_existing_usage --verbosity=1`
- `python -m py_compile reporting\views.py reporting\tests.py`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

---

## Previous task — React 선결제 목록 전환

**목표**: 기존 Django 선결제 관리 화면을 유지하면서 React CRM에 `/prepayments/` 읽기 전용 선결제 현황 화면을 추가한다.

### 확인된 상태

- Django 선결제 원본 화면은 `/reporting/prepayment/` 이하에서 동작한다.
- 일정 상세 React 편집 패널은 이미 `/reporting/api/prepayments/?customer_id=...&schedule_id=...`를 사용해 고객/일정별 선결제 선택 목록을 불러온다.
- React CRM 좌측 내비게이션에는 아직 선결제 현황 진입점이 없다.

### 구현 계획

- 기존 `/reporting/api/prepayments/` API를 확장한다.
  - `customer_id`가 있으면 기존 일정 편집용 응답을 그대로 유지한다.
  - `customer_id`가 없으면 React 선결제 목록용 요약/필터/목록 payload를 반환한다.
- 목록 API는 기존 Django 선결제 목록의 데이터 범위 규칙을 보존한다.
  - 기본값은 본인 등록 선결제.
  - `data_filter=all` 또는 `data_filter=user`는 기존 Django 화면과 같은 회사 사용자 기준으로 처리한다.
- React `/prepayments/` 화면을 추가한다.
  - 총 선결제 금액, 잔액, 사용 금액, 활성 건수 요약
  - 검색, 상태, 데이터 범위 필터
  - 선결제 행별 고객/부서/업체/입금자/금액/잔액/상태/담당자/원본 상세 링크
  - Django 선결제 등록/목록/엑셀 링크 유지
- 신규 DB 필드와 migration은 추가하지 않는다.

### 검증 계획

- `python manage.py test reporting.tests.PrepaymentsSummaryApiTests --verbosity=1`
- `python manage.py test reporting.tests.SchedulesSummaryApiTests.test_prepayment_api_list_includes_same_department_and_existing_usage --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `git diff --check`

---

## Current urgent task — Django 일정 캘린더 운영 진입점 복구

**목표**: React 통합 완료 전까지 기존 Django 일정 캘린더(`/reporting/schedules/calendar/`)를 운영자가 계속 가장 쉽게 사용할 수 있게 한다.

### 확인된 문제

- Django 일정 캘린더는 존재하지만 공통 사이드바의 `일정` 메뉴가 일정 목록(`/reporting/schedules/`)을 우선 열고 있다.
- 일정 캘린더가 실제 운영에서 가장 많이 쓰이는 화면이므로, 전환 기간에는 Django 메뉴의 일정 주 진입점을 캘린더로 유지해야 한다.

### 구현 계획

- Django 공통 사이드바의 `일정` 주 메뉴를 `schedule_calendar`로 변경한다.
- 상단 빠른 작업에도 `일정 캘린더` 링크를 노출한다.
- 일정 목록 화면에는 캘린더로 돌아가는 버튼을 추가해 목록과 캘린더를 같이 사용할 수 있게 한다.
- 일정 목록 URL과 기존 Django 기능은 유지하고, 인증/권한/DB 모델은 변경하지 않는다.
- 회귀 테스트로 인증된 사용자의 캘린더 접근과 Django 메뉴 링크를 검증한다.

---

## Previous urgent task — 고객 AI 분석 견적/납품 컨텍스트 누락 수정

**목표**: React 고객 상세(`/customers/<id>/`)에서 실행하는 부서 AI 분석이 실제 CRM의 견적/납품 기록을 빠짐없이 입력 컨텍스트로 사용하게 한다.

### 확인된 문제

- 기존 부서 AI 분석 수집 로직은 `Quote` 모델과 `History(action_type='delivery_schedule')` 위주로 견적/납품을 읽는다.
- 운영 데이터에는 견적/납품이 `Schedule(activity_type='quote'/'delivery')`와 `DeliveryItem(schedule=...)` 조합으로 저장되는 경우가 있다.
- 이 경우 고객 상세 AI 분석 프롬프트에 견적/납품 금액과 품목이 누락되어 GPT가 이미 나간 견적을 모르는 문제가 발생한다.

### 구현 계획

- `ai_chat.services.gather_quote_delivery_data()`를 확장해 다음 소스를 함께 수집한다.
  - `Quote` + `QuoteItem`
  - 견적 일정(`Schedule.activity_type='quote'`) + 일정 품목(`DeliveryItem.schedule`)
  - 견적 히스토리(`History.action_type='quote'`) + 히스토리 품목(`DeliveryItem.history`)
  - 납품 히스토리(`History.action_type='delivery_schedule'`) + 히스토리/일정 품목
  - 납품 일정(`Schedule.activity_type='delivery'`) + 일정 품목
- 이미 히스토리와 연결된 납품 일정은 중복 집계하지 않는다.
- 개별 고객 AI 분석(`gather_followup_data`)도 같은 수집 경로를 사용하게 맞춘다.
- DB 모델 변경 및 마이그레이션은 하지 않는다.
- 테스트는 일정 기반 견적/납품 품목이 AI 프롬프트에 포함되는지 검증한다.
- React 통합 완료 전까지 Django 기존 메뉴/페이지는 계속 접근 가능하게 유지한다. Django 사이드바의 고객/일정/영업노트/AI/파이프라인 메뉴는 Django URL을 가리키고, React CRM은 별도 진입 링크로 유지한다.

---

## Phase 0 — 보안 정리 및 잘못된 앱 제거 ✅ 완료

### 완료 내용

- ✅ `public_site` 앱 완전 제거 (디렉터리, INSTALLED_APPS, urls.py)
- ✅ 루트 URL `/` → `reporting:dashboard` 리디렉션
- ✅ `@csrf_exempt` 브라우저 AJAX 뷰 전체 제거
- ✅ `reporting/backup_api.py` — Bearer Token 인증 API는 @csrf_exempt 유지 (적절)

---

## Phase 1+2 — 대시보드 위젯 개선 + 영업보고 UX ✅ 완료

- ✅ 오늘 일정, 미검토 보고서, 지연 후속 조치 위젯
- ✅ `History` 모델: `next_action`, `next_action_date`, `reviewed_at`, `reviewer` 필드 추가
- ✅ 관리자 검토 완료 버튼 (AJAX 토글, `history_toggle_reviewed`)

---

## Phase 3 — 검색/필터/정렬 개선 ✅ 완료

- ✅ 거래처 목록: q, priority, grade, pipeline_stage, company, user 필터
- ✅ 영업보고 목록: 날짜 범위, 거래처, 담당자, 활동 유형 필터
- ✅ 일정 캘린더 뷰 (`/schedules/calendar/`)

---

## Phase 4 — 폼 UX 개선 ✅ 완료

- ✅ 다크모드 CSS 변수 (`var(--primary)`, `var(--surface)`) 전체 템플릿 적용
- ✅ 전역 JS `is-invalid` 클래스 자동 적용 (base.html)
- ✅ 한국어 에러 라벨 (`schedule_form.html`, `user_edit.html` 등)
- ✅ 필수 필드 `*` 빨간 표시 (user_edit.html)

---

## Phase 5 — 보안/개인정보 검토 ✅ 완료

- ✅ `SECRET_KEY` 하드코딩 fallback → RuntimeError
- ✅ 프로덕션 템플릿 `debug: True` 제거
- ✅ `ALLOWED_HOSTS` 와일드카드 `"*"` 제거 (개발환경)
- ✅ `validate_file_upload()` 단일 소스 — `.hwp/.hwpx` 추가, 인라인 코드 통일

---

## Phase 6 — 최종 QA 검토 ✅ 완료

- ✅ `manage.py check` → 0 이슈
- ✅ `manage.py test` → Ran 0 tests (스텁만 존재, 정상)
- ✅ `makemigrations --check` → No changes
- ✅ `collectstatic` → 완료
- 잔여 이슈 7개 기록 (아래 Phase 7에서 해결 예정)

---

## 1. 현재 Django 앱 구조

| 앱          | 설명                                           | 마운트 경로    |
| ----------- | ---------------------------------------------- | -------------- |
| `reporting` | 핵심 CRM 앱 — 영업보고, 거래처, 일정, 히스토리 | `/reporting/*` |
| `todos`     | 할 일 관리                                     | `/todos/*`     |
| `ai_chat`   | AI 채팅 및 분석                                | `/ai/*`        |

**제거된 앱**: `public_site` — Phase 0에서 완전 제거 (INSTALLED_APPS, urls.py, 디렉터리)

---

## 2. 기존 /reporting/\* CRM 기능

### FollowUp (고객/거래처)

- 고객 목록, 상세, 생성, 수정, 삭제
- 고객별 영업 히스토리 연결
- 우선순위, 단계, 등급, AI 점수 관리
- Excel 다운로드

### History (영업보고/활동)

- 영업보고 목록, 상세, 생성, 수정, 삭제
- 매니저 검토 (`reviewed_at`, `reviewer`) 기능
- 구조화된 회의 메모 (상황, 견적, 사실, 장애물, 다음 액션)
- 파일 첨부 (HistoryFile)
- 다음 액션/다음 연락일 필드

### Schedule (일정)

- 일정 목록, 달력, 상세, 생성, 수정, 삭제
- 활동 유형: 방문/통화/이메일/미팅/견적/납품/서비스
- 납품 항목 (DeliveryItem) 관리
- 파일 첨부 (ScheduleFile)

### Company/Department (고객사/부서)

- 고객사 목록, 상세, 생성, 수정
- 부서/연구실 관리
- 메모 기능

### Opportunity/Funnel (영업기회)

- 기회 목록, 상세 조회
- FunnelStage: lead→contact→quote→closing→won→quote_lost→excluded
- ⚠️ 생성/수정 프론트엔드 없음 (admin 전용)

### Quote (견적)

- Quote 모델 존재 (quote_number, stage, amounts)
- 8개 단계: draft→sent→review→negotiation→approved→rejected→expired→converted
- ⚠️ 독립 CRUD 뷰 없음 (API 전용)

### 기타

- 선결제(Prepayment) 관리
- 제품(Product) 목록
- 주간보고(WeeklyReport)
- 문서 템플릿 (PDF 변환 포함)
- Gmail OAuth2 / IMAP 이메일 통합
- 관리자 대시보드, 매니저 대시보드
- AI 고객 등급 분석

---

## 3. 현재 URL 동작

```
/ → reporting:dashboard (미인증 시 /reporting/login/ 리디렉션)
```

| 경로                             | 뷰                      | 역할            |
| -------------------------------- | ----------------------- | --------------- |
| `/reporting/login/`              | CustomLoginView         | 로그인          |
| `/reporting/dashboard/`          | dashboard_view          | 메인 대시보드   |
| `/reporting/followups/`          | followup_list_view      | 거래처 목록     |
| `/reporting/followups/<pk>/`     | followup_detail_view    | 거래처 상세     |
| `/reporting/followups/create/`   | followup_create_view    | 거래처 등록     |
| `/reporting/histories/`          | history_list_view       | 영업보고 목록   |
| `/reporting/histories/<pk>/`     | history_detail_view     | 영업보고 상세   |
| `/reporting/schedules/`          | schedule_list_view      | 일정 목록       |
| `/reporting/schedules/calendar/` | schedule_calendar_view  | 캘린더 뷰       |
| `/reporting/opportunities/`      | opportunity_list_view   | 영업기회 목록   |
| `/reporting/opportunities/<pk>/` | opportunity_detail_view | 영업기회 상세   |
| `/reporting/companies/`          | company_list_view       | 고객사 목록     |
| `/reporting/manager/`            | manager_dashboard       | 관리자 대시보드 |

---

## 4. public_site 영향도

**현황**: ✅ 완전 제거됨 (Phase 0 완료)

- `public_site` 디렉터리 없음
- INSTALLED_APPS에 없음
- `sales_project/urls.py`에서 제거됨
- 루트 `/`는 `reporting:dashboard`로 리디렉션

**영향**: 없음

---

## 5. 기존 모델 및 폼

### 핵심 모델

| 모델                  | 주요 필드                                                                                                     |
| --------------------- | ------------------------------------------------------------------------------------------------------------- |
| `UserProfile`         | role(admin/manager/salesman), company(FK), can_download_excel                                                 |
| `Company`             | name, created_by, created_at                                                                                  |
| `Department`          | company(FK), name, category(FK)                                                                               |
| `FollowUp`            | user, company, department, customer_name, manager, status, priority, pipeline_stage, customer_grade, ai_score |
| `Schedule`            | followup(FK), visit_date, activity_type, status, expected_revenue                                             |
| `History`             | followup(FK), schedule(FK), action_type, content, next_action, next_action_date, reviewed_at, reviewer        |
| `HistoryFile`         | history(FK), file, original_filename, file_size                                                               |
| `Quote`               | followup(FK), quote_number, stage, subtotal, discount_rate, tax_amount, total_amount                          |
| `QuoteItem`           | quote(FK), product(FK), quantity, unit_price, discount_rate, subtotal                                         |
| `OpportunityTracking` | followup(FK), current_stage, backlog_amount, probability, expected_close_date                                 |
| `FunnelStage`         | name, order, color                                                                                            |
| `Prepayment`          | company(FK?), amount, remaining, created_date                                                                 |
| `Product`             | product_code, name, unit, standard_price, is_active                                                           |

### 폼 클래스 (views.py 내)

- `FollowUpForm` — 거래처 생성/수정, `clean_company()` + `clean_department()` 서버 검증
- `HistoryForm` — 영업보고 생성/수정
- `ScheduleForm` — 일정 생성/수정
- `CompanyForm` — 고객사 생성/수정
- `UserEditForm` — 사용자 수정

---

## 6. 기존 영업노트/보고 워크플로우

### 영업보고 작성 흐름

1. 사용자 로그인 → 대시보드
2. 거래처(FollowUp) 선택 또는 일정(Schedule)에서 바로 보고 작성
3. History 생성: 활동 유형, 내용, 결과, 다음 액션, 다음 연락일 입력
4. 파일 첨부 가능 (10MB 이하, `.pdf/.doc/.xls/.hwp/.hwpx` 등 14종)
5. 매니저가 `history_toggle_reviewed`로 검토 완료 표시 (POST, admin/manager 전용)

### 거래처 관리 흐름

1. `/reporting/followups/` 목록에서 검색/필터
2. 상세 페이지: 고객 정보 + 관련 Schedule + History 목록
3. 빠른 새 보고 작성 버튼

---

## 7. 기존 대시보드/목록/상세/생성/수정 페이지

| 페이지             | 템플릿                  | 상태                                              |
| ------------------ | ----------------------- | ------------------------------------------------- |
| 메인 대시보드      | dashboard.html          | ✅ 완비 (역할별 필터링, 통계 카드, 모바일 반응형) |
| 매니저 대시보드    | manager_dashboard.html  | ✅ 완비                                           |
| 거래처 목록        | followup_list.html      | ✅ 완비 (검색+필터+empty-state)                   |
| 거래처 상세        | followup_detail.html    | ✅ 완비                                           |
| 거래처 생성/수정   | followup_form.html      | ✅ 완비                                           |
| 영업보고 목록      | history_list.html       | ⚠️ empty-state 없음                               |
| 영업보고 상세      | history_detail.html     | ✅ 완비                                           |
| 영업보고 작성      | history_form.html       | ✅ 완비                                           |
| 일정 목록          | schedule_list.html      | ⚠️ empty-state 없음                               |
| 일정 달력          | schedule_calendar.html  | ✅ 완비                                           |
| 일정 생성/수정     | schedule_form.html      | ✅ 완비                                           |
| 영업기회 목록      | opportunity_list.html   | ✅ 완비                                           |
| 영업기회 상세      | opportunity_detail.html | ✅ 완비                                           |
| 영업기회 생성/수정 | (없음)                  | ❌ 미구현                                         |
| 고객사 목록        | company_list.html       | ✅ 완비                                           |
| 로그인             | login.html              | ✅ 완비                                           |

---

## 8. 현재 인증/권한 동작

### 인증

- Django `LoginView` 서브클래스 (`CustomLoginView`)
- 모든 내부 뷰: `@login_required` 적용 (100+ 뷰)
- 미인증 접근: `/reporting/login/?next=...` 리디렉션
- 세션 쿠키: 프로덕션에서 `SESSION_COOKIE_SECURE=True`

### 권한 체계

| 역할       | 접근 범위                                              |
| ---------- | ------------------------------------------------------ |
| `admin`    | 전체 — 모든 사용자 데이터, 설정, 사용자 관리           |
| `manager`  | 팀 — 같은 회사 팀원 데이터, 매니저 대시보드, 검토 기능 |
| `salesman` | 본인 — 본인이 작성한 보고서와 담당 거래처              |

### 권한 헬퍼

| 함수                                  | 역할                                 |
| ------------------------------------- | ------------------------------------ |
| `role_required(roles)`                | 뷰 데코레이터 — 역할 기반 접근 제어  |
| `can_access_user_data(user, target)`  | 소속 회사 기반 데이터 접근 허용 여부 |
| `can_modify_user_data(user, target)`  | 수정/삭제 권한                       |
| `can_access_followup(user, followup)` | 거래처 접근 권한                     |
| `can_excel_download(user)`            | Excel 다운로드 권한                  |

### 보안 현황 (Phase 5 완료)

- `SECRET_KEY` 하드코딩 제거 → RuntimeError
- 프로덕션 템플릿 `debug:True` 제거
- `ALLOWED_HOSTS` 와일드카드 제거
- `validate_file_upload()` 단일 소스 (`.hwp/.hwpx` 포함)
- `subprocess.run()`: `shell=False`, 사용자 입력 없음
- CSRF: 미들웨어 전체 적용, `@csrf_exempt` 없음

---

## 9. 권장 다음 단계 — Phase 7

> **주의**: 이 시스템은 내부 영업관리 시스템입니다.  
> 제품 카탈로그, 브랜드 상세, 공개 페이지는 추가하지 않습니다.

### Phase 7C — 잔여 이슈 정리 (빠른 작업, 먼저 권장)

- [ ] `history_list.html` — `{% empty %}` + `.empty-state-card` 추가
- [ ] `schedule_list.html` — `{% empty %}` + `.empty-state-card` 추가
- [ ] `railway.toml` startCommand에서 `fix_quote_770.py`, `reset_ai_chat_tables.py` 제거 또는 one-time job 분리
- [ ] `css/dist/styles.css` 중복 경고 해결 (STATICFILES_DIRS 경로 정리)

### Phase 7A — 영업기회 CRUD 프론트엔드 구현

**목표**: 영업담당자가 Django admin 없이도 영업기회를 생성/수정할 수 있게 한다.

**작업 목록**:

- [ ] `OpportunityForm` 폼 클래스 작성 (views.py 내)
- [ ] `opportunity_create_view` 구현
- [ ] `opportunity_edit_view` 구현
- [ ] 템플릿 `opportunity_form.html` 작성 (다크모드 CSS 변수 적용)
- [ ] `reporting/urls.py`에 create/edit URL 추가
- [ ] `followup_detail.html` — "영업기회 추가" 버튼 연결
- [ ] `opportunity_detail.html` — "편집" 버튼 추가

**폼 필드 (OpportunityTracking)**:

| 필드                | 설명                 | 필수 |
| ------------------- | -------------------- | ---- |
| followup            | 거래처 연결 (FK)     | ✅   |
| current_stage       | FunnelStage 선택     | ✅   |
| backlog_amount      | 예상 금액 (원)       | -    |
| probability         | 수주 가능성 (%)      | -    |
| expected_close_date | 예상 계약일          | -    |
| product             | 연결 제품 (optional) | -    |
| quote               | 연결 견적 (optional) | -    |

**추가 URL**:

```
opportunities/create/          → opportunity_create_view
opportunities/<pk>/edit/       → opportunity_edit_view
```

**DB 변경**: 없음 (`OpportunityTracking` 모델 이미 존재)

### Phase 7B — 기본 자동화 테스트 작성

**목표**: CI 안전망 확보 (현재 `Ran 0 tests`)

**작업 목록**:

- [ ] `reporting/tests.py`:
  - 로그인/로그아웃 smoke test
  - 미인증 시 login 리디렉션 확인
  - `followup_list_view` 200 응답 확인
  - `followup_create` POST 성공 케이스
  - `validate_file_upload()` 단위 테스트 (허용/차단 확장자)
  - 권한 없는 사용자 접근 차단 (salesman→admin 전용 뷰)

---

## 10. 변경 예정 파일

### Phase 7C

| 파일                                               | 변경 | 내용                 |
| -------------------------------------------------- | ---- | -------------------- |
| `reporting/templates/reporting/history_list.html`  | 수정 | empty-state 추가     |
| `reporting/templates/reporting/schedule_list.html` | 수정 | empty-state 추가     |
| `railway.toml`                                     | 수정 | 일회성 스크립트 제거 |

### Phase 7A

| 파일                                                    | 변경 | 내용                                   |
| ------------------------------------------------------- | ---- | -------------------------------------- |
| `reporting/views.py`                                    | 수정 | `OpportunityForm`, create/edit 뷰 추가 |
| `reporting/urls.py`                                     | 수정 | create/edit URL 패턴 추가              |
| `reporting/templates/reporting/opportunity_form.html`   | 신규 | 생성/수정 폼 템플릿                    |
| `reporting/templates/reporting/followup_detail.html`    | 수정 | "영업기회 추가" 버튼                   |
| `reporting/templates/reporting/opportunity_detail.html` | 수정 | "편집" 버튼                            |

### Phase 7B

| 파일                 | 변경 | 내용            |
| -------------------- | ---- | --------------- |
| `reporting/tests.py` | 수정 | smoke test 추가 |

---

## 11. 검증 명령어

```bash
# 기본 체크
python manage.py check
python manage.py makemigrations --check --dry-run

# 테스트 (Phase 7B 이후)
python manage.py test

# 정적 파일
python manage.py collectstatic --noinput

# 배포 사전 체크
python pre_deployment_check.py
```

---

## 완료된 Phase 이력

| Phase     | 내용                                              | 날짜       |
| --------- | ------------------------------------------------- | ---------- |
| Phase 0   | 보안 정리 — public_site 제거, @csrf_exempt 제거   | 2026-04-25 |
| Phase 1+2 | 대시보드 위젯 개선 + 영업보고 UX                  | 2026-04-25 |
| Phase 3   | 검색/필터/정렬 개선                               | 2026-04-25 |
| Phase 4   | 폼 UX 개선 — 다크모드, 한국어 에러 라벨           | 2026-04-25 |
| Phase 5   | 보안/개인정보 검토 — SECRET_KEY, 파일 업로드 통일 | 2026-04-25 |
| Phase 6   | 최종 QA 검토                                      | 2026-04-25 |

---

## 기술 스택

| 항목      | 값                                                       |
| --------- | -------------------------------------------------------- |
| Framework | Django 5.2.3                                             |
| DB (prod) | PostgreSQL (Railway)                                     |
| DB (dev)  | SQLite                                                   |
| CSS       | Bootstrap 5.3.0 (CDN), Font Awesome 6.4.0                |
| 다크모드  | CSS 변수 (`var(--primary)`, `var(--surface)` 등)         |
| Async     | Celery + Redis                                           |
| Media     | Cloudinary (prod) / FileSystem (dev)                     |
| Email     | Gmail OAuth2 + IMAP/SMTP (Fernet 암호화)                 |
| AI        | OpenAI GPT                                               |
| Deploy    | Railway (nixpacks.toml, gunicorn)                        |
| Python    | `C:\Users\AnJaehyun\anaconda3\envs\sales-env\python.exe` |

---

## 현재 단계

**Phase 6.5-1 완료** (2026-04-27)

### Phase 6.5-1 — 모달 클릭/입력 버그 수정

**목표**: Bootstrap 중첩 모달 및 stacking context 문제로 인한 입력 불가/모달 소멸 문제 해결.

**작업 범위**:

- 캘린더 일정 상세 모달의 고객 활동 기록: 중첩 Bootstrap Modal 제거, Offcanvas/인라인 패널 방식 사용
- 캘린더 일정 상세 모달의 부서 메모: 일정 상세 모달을 유지한 상태로 메모 입력 가능하게 처리
- 대시보드 영업노트 작성 모달: backdrop/z-index/focus 문제로 필드 클릭이 막히지 않게 처리

**DB 변경 필요 여부**: 없음. 기존 `Schedule`, `History`, `DepartmentMemo` 모델과 API를 그대로 사용.

**검증 계획**:

- `python manage.py check` — 완료
- `python manage.py makemigrations --check --dry-run` — 완료, 변경 없음
- `python manage.py test` — 완료, 9개 통과
- 템플릿 정적 점검 — 완료: 중첩 모달 제거, 중복 ID 없음, 전역 backdrop 숨김 없음, CSRF 제출 유지
- Playwright 브라우저 점검 — 완료: 캘린더 일정 모달 유지 상태에서 부서 메모/고객 활동기록 Offcanvas 입력 및 닫기 가능, 대시보드 영업노트 모달 필드 입력 가능

---

**다음 권장 단계**: Phase 7 계획 재개

권장 실행 순서: Phase 7C (빠른 정리) → Phase 7A (영업기회 CRUD) → Phase 7B (테스트)

---

## Phase 10 — 서버 응답 속도 개선 1차

**목표**: 모델 변경 없이 현재 주요 화면의 반복 쿼리를 줄여 개발/운영 서버 응답 시간을 안정화한다.

**작업 범위**:

- `/ai/` 부서 선택 허브의 부서별 팔로우업 조회 N+1 제거
- `/reporting/followups/` 업체 필터 목록의 업체별 팔로우업 카운트 N+1 제거
- `/reporting/dashboard/` 반복 집계 일부를 날짜/월 단위 grouped query로 축소

**DB 변경 필요 여부**: 없음. 이번 단계는 view/query 최적화만 수행하며 migration은 만들지 않는다.

**검증 계획**:

- 최적화 전후 URL별 응답 시간/쿼리 수 비교: `/ai/`, `/reporting/followups/`, `/reporting/dashboard/`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `python manage.py test ai_chat`
- `python manage.py test reporting`
- `python manage.py test`
- `git diff --check`

**2차 추가 범위**:

- 대시보드 월간/연간 일정 카운트를 `aggregate()` 결과로 재사용
- 대시보드 선결제 통계를 단일 aggregate로 축소
- 오늘/이번 주 일정 목록은 리스트 평가 결과 길이를 사용해 추가 count 제거
- 고객사별 매출 분포의 전체 합계를 별도 aggregate 없이 기존 grouped query 결과에서 계산

---

## Phase 11 — 주요 CRM 조회 경로 DB 인덱스 추가

**목표**: Phase 10에서 남은 체감 지연 가능 구간을 줄이기 위해 대시보드, 팔로우업, AI 부서 허브에서 반복적으로 사용하는 필터 조합에 복합 인덱스를 추가한다.

**작업 범위**:

- `Schedule`: 사용자/방문일/상태/활동유형 기반 대시보드 집계와 오늘·이번 주 일정 조회 최적화
- `History`: 사용자/작성일/활동유형/다음 액션 기반 최근 활동, 지연 후속, 팀 활동 조회 최적화
- `FollowUp`: 사용자/생성일/파이프라인/부서 기반 고객 목록, 대시보드, AI 부서 허브 조회 최적화
- `Prepayment`: 등록자/결제일/상태 기반 선결제 월간·요약 조회 최적화
- `PersonalSchedule`: 사용자/일정일/시간 기반 대시보드 개인 일정 조회 최적화

**DB 변경 필요 여부**: 있음. 신규 필드 없이 `models.Index`만 추가하며 migration을 생성한다.

**검증 계획**:

- `python manage.py makemigrations --check --dry-run`로 migration 상태 확인
- `python manage.py migrate --plan`으로 적용 계획 확인
- `python manage.py check`
- `python manage.py test reporting`
- `python manage.py test`
- 주요 URL 쿼리 수 재측정: `/reporting/dashboard/`, `/reporting/followups/`, `/ai/`
- `git diff --check`

**추가 확인된 병목**:

- `/reporting/dashboard/` 첫 요청 지연은 쿼리 수가 아니라 URL resolver가 `ai_chat.services`, Gmail/IMAP view 모듈을 한꺼번에 import하는 cold start 비용이 큼.
- `ai_chat.services`는 OpenAI 관련 의존성을 포함하므로 `/reporting/dashboard/` 요청에서는 즉시 필요하지 않음.
- Gmail/IMAP view는 대시보드 요청과 무관하므로 URL 매칭 시점까지 lazy import로 늦춘다.

**추가 작업 범위**:

- `ai_chat.views`: AI 분석 실행 함수에서만 `ai_chat.services`를 import하도록 변경
- `reporting.urls`: Gmail/IMAP view callable을 lazy wrapper로 연결해 대시보드 cold start import 비용 축소

---

## Hotfix — 영업기회 목록 기본 데이터 범위 제한

**목표**: `/reporting/opportunities/`에서 기본 목록은 현재 로그인 사용자 담당 영업기회만 보여주고, 같은 회사 직원의 영업기회는 사용자가 담당자를 명시 선택했을 때만 보여준다.

**작업 범위**:

- `opportunity_list_view` 기본 필터를 접근 가능 사용자 전체가 아니라 `request.user`로 변경
- 같은 회사/접근 가능 사용자 선택 드롭다운 제공
- `data_filter=all` 우회 요청도 영업기회 목록에서는 기본 `me`로 처리
- 단계/마감/페이지네이션 링크가 선택된 데이터 범위를 유지하도록 수정
- 회귀 테스트 추가

**DB 변경 필요 여부**: 없음. view/template/test 변경만 수행한다.

**검증 계획**:

- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `python manage.py test reporting.tests.OpportunityListDataScopeTests`
- `python manage.py test`
- `git diff --check`

---

## Hotfix — 별도 영업기회 화면 제거 및 상단 파이프라인 진입점 정리

**목표**: 최종 영업 흐름을 `/reporting/funnel/` 파이프라인 화면으로 단일화하고, 별도 `/reporting/opportunities/` 화면과 관련 UI를 제거한다.

**작업 범위**:

- `/reporting/opportunities/` 및 하위 생성/상세/수정 URL 제거
- 영업기회 전용 view/form/template 제거
- 상단 quick action의 `견적` 버튼을 `/reporting/funnel/`로 이동하는 `파이프라인` 버튼으로 변경
- 팔로우업 상세의 영업기회 생성/상세/수정 링크를 제거하고 파이프라인 목록 안내로 대체
- `/reporting/opportunities/` 제거와 상단 파이프라인 링크 회귀 테스트 추가/수정

**DB 변경 필요 여부**: 없음. `OpportunityTracking` 데이터/모델은 파이프라인 및 기존 자동 동기화에서 사용할 수 있으므로 삭제하지 않는다.

**검증 계획**:

- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `python manage.py test reporting.tests.AuthenticationSmoke reporting.tests.DashboardSmokeTests`
- `python manage.py test`
- `git diff --check`

---

## Frontend Pilot — React 파이프라인 Command Center 시안

**목표**: Django template의 디자인 자유도 한계를 줄이기 위해 별도 `/frontend` Vite React 파일럿을 만들고, `/reporting/funnel/` 대체 후보가 될 파이프라인 Command Center mock 화면을 구현한다.

**작업 범위**:

- `/frontend` 독립 Vite + React + TypeScript 프로젝트 생성
- Django API 연결 전 mock data 기반 파이프라인 화면 구현
- 좌측 CRM 내비게이션, 상단 검색/액션, KPI strip, 파이프라인 board/list 전환, 고객 상세 패널 구성
- 내부 CRM 업무툴 기준의 밝고 정돈된 디자인 시스템 적용
- 기존 Django 라우트/DB/권한/모델은 변경하지 않음

**DB 변경 필요 여부**: 없음. 이번 단계는 프론트 시안 프로젝트만 추가한다.

**검증 계획**:

- `npm install`
- `npm run build`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

---

## React Schedule Prepayment Editing — 일정 선결제 입력 전환

**목표**: React `/schedules/<id>/` 일정 상세 수정 패널에서 납품 일정의 선결제 선택과 차감 금액을 저장하게 만들어 Django 일정 수정 폼 왕복을 줄인다.

**시간 단위 진행 루트**:

- 0~1시간: 기존 `Schedule`, `Prepayment`, `PrepaymentUsage` 모델과 Django 일정 생성/수정 폼의 선결제 복원/차감 흐름을 확인한다.
- 1~2시간: 작업 범위, DB 변경 여부, 검증 계획을 `AGENT_PLAN.md`에 기록한다.
- 2~4시간: 일정 상세/수정 API에 선결제 사용 여부, 선택 목록, 잔액 검증, 기존 사용분 복원 후 재차감 로직을 추가한다.
- 4~6시간: React 일정 상세 수정 패널에 선결제 사용 체크, 선택 가능한 선결제 목록, 차감 금액 입력, 합계 표시를 연결한다.
- 6~7시간: Django API 테스트, React build, Django check, migration check, diff check를 실행한다.
- 7~8시간: `AGENT_REPORT.md`를 갱신하고 커밋/푸시 후 Railway `web`과 `sales-note-frontend` 운영 배포 및 번들/API 보호 상태를 확인한다.

**작업 범위**:

- `/reporting/api/prepayments/` 응답에 React 편집에 필요한 기존 선택 금액과 사용 가능 잔액을 추가한다.
- `/reporting/api/schedules/<id>/` 상세 API에 선결제 사용 내역과 선결제 목록 URL을 제공한다.
- `/reporting/api/schedules/<id>/update/`가 `usePrepayment`, `prepayments` payload를 받아 기존 사용분을 복원한 뒤 선택 금액을 재차감한다.
- 선결제는 기존 정책대로 납품 일정에서만 사용하고, 같은 부서 고객의 활성 선결제 및 현재 일정에서 이미 사용 중인 선결제만 선택 가능하게 한다.
- React 수정 패널은 선결제 사용 체크박스, 선택 목록, 금액 입력, 납품 합계 대비 차감/실결제 금액을 표시한다.
- 기존 Django 선결제 목록/상세/일정 수정 화면과 `/reporting/*` 경로는 유지한다.

**DB 변경 필요 여부**: 없음. 기존 `Schedule`, `Prepayment`, `PrepaymentUsage`, `DeliveryItem` 모델만 사용한다.

**검증 계획**:

- `python manage.py test reporting.tests.SchedulesSummaryApiTests --verbosity=1`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

---

## React Customer Department AI Analysis — 고객 상세 부서 AI 분석 연결

**목표**: React `/customers/<id>/` 고객 상세 화면에서 해당 고객의 부서 AI 분석 상태를 확인하고, 권한이 있는 사용자는 고객 화면에서 바로 분석을 실행하거나 결과 화면으로 이동할 수 있게 한다.

**시간 단위 진행 루트**:

- 0~1시간: 기존 고객 상세 API/UI와 `ai_chat` 부서 분석 조회/실행 URL을 확인한다.
- 1~2시간: 작업 범위, DB 변경 여부, 검증 계획을 `AGENT_PLAN.md`에 기록한다.
- 2~4시간: 고객 상세 API에 부서 AI 분석 가능 여부, 분석 요약, 실행 URL, 결과 URL을 추가한다.
- 4~6시간: React 고객 상세 사이드 영역에 부서 AI 분석 카드, 실행 버튼, 결과 이동 링크, 실행 상태 메시지를 추가한다.
- 6~7시간: 고객 상세 API 테스트, React build, Django check, migration check, diff check를 실행한다.
- 7~8시간: `AGENT_REPORT.md`를 갱신하고 커밋/푸시 후 Railway `web`과 `sales-note-frontend` 운영 배포 및 번들/API 보호 상태를 확인한다.

**작업 범위**:

- 기존 `ai_chat:department_analysis`, `ai_chat:run_analysis`, `ai_chat:department_list` URL을 재사용한다.
- 고객 상세 API가 고객의 `department` 기준으로 AI 분석 상태와 링크를 내려준다.
- 기존 AI 권한 정책을 유지해 `can_use_ai` 권한이 없거나 해당 부서에 본인 담당 고객이 없는 사용자는 실행 버튼을 비활성화한다.
- React 고객 상세에 부서명, 분석 여부, 최근 요약, 미팅/견적/납품/PainPoint 카운트, 분석 실행/결과 보기 액션을 표시한다.
- 기존 Django AI 분석 화면, 고객 상세 화면, `/reporting/*` 경로는 유지한다.

**DB 변경 필요 여부**: 없음. 기존 `FollowUp`, `Department`, `AIDepartmentAnalysis`, `PainPointCard` 모델만 조회/사용한다.

**검증 계획**:

- `python manage.py test reporting.tests.CustomersSummaryApiTests --verbosity=1`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

---

## Frontend Pilot — 파이프라인 읽기 API 연결

**목표**: React 파일럿이 mock data만 사용하는 상태에서 벗어나, 기존 Django 권한 정책을 타는 읽기 전용 파이프라인 API를 우선 조회하도록 연결한다.

**작업 범위**:

- `/reporting/api/pipeline/` GET API 추가
- `funnel_views._get_accessible_followups()`를 재사용해 현재 사용자 권한 범위만 반환
- API 응답에 stages, deals, metrics, priorityTasks 포함
- Vite dev server에서 `/reporting/*` 요청을 Django `127.0.0.1:8000`으로 proxy
- React 파일럿은 API 성공 시 실제 데이터, 실패/미로그인/서버 미실행 시 mock fallback 사용
- API 회귀 테스트 추가

**DB 변경 필요 여부**: 없음. 읽기 전용 endpoint와 프론트 연결만 수행한다.

**검증 계획**:

- `npm run build`
- `npm audit --audit-level=moderate`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `python manage.py test reporting.tests.PipelineApiTests`
- `git diff --check`

---

## Frontend Pilot — 잠재 고객 컬럼 밀도 축소

**목표**: 파이프라인 보드에서 `잠재` 고객이 과도하게 많아지는 문제를 줄이기 위해, DB 단계 변경 없이 API/프론트에서 우선순위 높은 잠재 고객만 먼저 보여준다.

**작업 범위**:

- API deal payload에 `attentionScore`, `attentionReason`, `isPotentialOverflow` 추가
- 잠재 고객은 점수순으로 정렬하고 보드에서는 TOP 10만 기본 노출
- React 보드의 `잠재` 컬럼은 기본 접힘 상태로 표시
- 접힌 상태에서는 우선 대응 잠재 고객 요약과 펼치기 버튼 제공
- 리스트 탭에서는 전체 잠재 고객 유지

**DB 변경 필요 여부**: 없음. 기존 `pipeline_stage` 값을 그대로 사용하고 화면/API 표현만 조정한다.

**검증 계획**:

- `npm run build`
- `python manage.py test reporting.tests.PipelineApiTests --verbosity=1`
- `python manage.py test --verbosity=1`
- `git diff --check`

---

## Frontend Pilot — 파이프라인 상세 패널 확장

**목표**: 카드 클릭 시 우측 상세 패널이 단순 금액/다음 액션을 넘어서, 실제 영업 판단에 필요한 최근 활동·견적·일정 요약과 기존 Django 상세 바로가기를 제공하도록 개선한다.

**작업 범위**:

- API deal payload에 `recentActivities`, `latestQuote`, `nextSchedule`, `stageLabel` 추가
- 우측 상세 패널에 핵심 상태, 다음 액션, 최근 활동, 최근 견적, 다음 일정, 기존 고객 상세 링크 표시
- mock data에도 상세 패널용 필드 추가
- API 테스트에서 상세 필드 응답 검증

**DB 변경 필요 여부**: 없음. 기존 prefetch된 History/Quote/Schedule 데이터만 읽는다.

**검증 계획**:

- `npm run build`
- `python manage.py test reporting.tests.PipelineApiTests --verbosity=1`
- `python manage.py test --verbosity=1`
- `git diff --check`

---

## Frontend Pilot — 파이프라인 단계 변경 API 연결

**목표**: React 파일럿 상세 패널에서 기존 Django 파이프라인 단계 이동 API를 호출해, 선택 고객의 영업 단계를 변경하고 최신 파이프라인 데이터를 다시 불러온다.

**작업 범위**:

- React API helper에 CSRF 토큰 포함 POST 함수 추가
- 상세 패널에 단계 변경 버튼과 저장 상태/오류 메시지 표시
- Django API 데이터 연결 상태에서만 단계 변경 활성화, mock fallback 상태에서는 비활성 안내
- 기존 `reporting:funnel_pipeline_move` 권한 정책과 수동 단계 설정 로직 재사용
- 파이프라인 이동 API 회귀 테스트 추가

**DB 변경 필요 여부**: 없음. 기존 `FollowUp.pipeline_stage`, `pipeline_manually_set` 필드만 갱신한다.

**검증 계획**:

- `npm run build`
- `npm audit --audit-level=moderate`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `python manage.py test reporting.tests.PipelineApiTests --verbosity=1`
- `python manage.py test --verbosity=1`
- `git diff --check`

---

## Frontend Pilot — Railway 프론트 서비스 배포 준비

**목표**: React 파일럿을 Railway 별도 프론트 서비스로 배포할 수 있도록, 정적 파일 서빙과 기존 Django `/reporting/*` proxy를 제공하는 최소 Node 서버를 추가한다.

**작업 범위**:

- `frontend/server.mjs` 추가
- `npm start`로 Railway `$PORT`에서 React `dist` 정적 파일 서빙
- `/reporting/*` 요청은 기존 Django Railway 서버로 proxy
- 프론트 README에 Railway build/start/env 설정 기록
- Railway CLI 인증 상태 확인 및 서비스 생성 시도

**DB 변경 필요 여부**: 없음.

**검증 계획**:

- `npm run build`
- `node --check server.mjs`
- `npm audit --audit-level=moderate`
- 로컬 `node server.mjs`로 `/`, `/reporting/login/` 200 확인
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `python manage.py test reporting.tests.PipelineApiTests --verbosity=1`
- `git diff --check`

---

## Frontend Pilot — Django 대시보드 디자인 톤 정렬

**목표**: React 파이프라인 파일럿이 기존 `/reporting/dashboard/`와 다른 별도 제품처럼 보이지 않도록, Django 대시보드의 다크 CRM 디자인 시스템을 따라간다.

**작업 범위**:

- `reporting/base.html` 및 `dashboard.html`의 핵심 토큰을 기준으로 프론트 색상 체계 정리
- 다크 남색 배경, 다크 사이드바, 표면 카드, 파란색/보라색 그라데이션 포인트 반영
- KPI 카드, 필터 rail, 파이프라인 보드, 우측 상세 패널의 border/shadow/hover 톤 정렬
- 기존 클릭 동작, Django proxy, 파이프라인 API 연결은 유지

**DB 변경 필요 여부**: 없음. CSS 중심의 프론트 디자인 변경이다.

**검증 계획**:

- `npm run build`
- `node --check server.mjs`
- 로컬 또는 배포 URL smoke 확인
- `git diff --check`

---

## Frontend Pilot — 라이트 CRM 톤 재정렬 및 백엔드 복귀 링크

**목표**: React 파이프라인 화면을 운영 `/reporting/dashboard/`에 적용된 CRM light UI 토큰과 맞추고, Django 백엔드 화면에서 React 파이프라인으로 돌아오는 명확한 동선을 추가한다.

**작업 범위**:

- React 파이프라인 CSS를 `crm-ui.css` 기준의 화이트 모드로 재정렬
- 카드, 사이드바, 보드, 상세 패널, 상태 배지의 white-on-light/low contrast 여부 점검
- Django 공통 context에 프론트 파이프라인 URL 제공
- Django 사이드바와 상단 빠른 액션에 `신규 파이프라인` 링크 추가
- 기존 `/reporting/*` 라우트, 인증, CSRF, 파이프라인 API는 유지

**DB 변경 필요 여부**: 없음. UI/CSS와 template/context 설정 변경만 수행한다.

**검증 계획**:

- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- 배포 URL smoke 확인

---

## Frontend Hotfix — 프록시된 Django 정적 자산 라우팅

**목표**: 프론트 Railway 도메인에서 `/reporting/*` Django 화면으로 이동했을 때 `crm-ui.css` 라이트 테마가 정상 로드되어 모든 CRM 화면이 화이트 모드로 보이게 한다.

**원인**:

- `frontend/server.mjs`는 `/reporting/*`와 `/ai/*` HTML/API 요청만 Django로 proxy한다.
- Django 템플릿이 참조하는 `/static/reporting/css/crm-ui.css` 요청은 프론트 React fallback으로 처리되어 CSS 대신 `index.html`이 내려간다.
- 그 결과 `base.html`의 기존 inline dark token만 적용되고 schedules 화면이 다크 모드로 보인다.

**작업 범위**:

- 프론트 Node 서버에서 `/static/*` 요청을 Django 백엔드로 proxy한다.
- 첨부/업로드 자산을 위해 `/media/*` 요청도 Django 백엔드로 proxy한다.
- React 빌드 자산인 `/assets/*`는 기존처럼 프론트 서비스가 직접 서빙한다.
- DB, migration, Django 인증/CSRF 정책은 변경하지 않는다.

**검증 계획**:

- `cd frontend && node --check server.mjs`
- `cd frontend && npm run build`
- 로컬 프론트 서버에서 `/static/reporting/css/crm-ui.css`가 HTML이 아니라 CSS로 반환되는지 확인
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- Railway 프론트 배포 후 운영 프론트 도메인의 `/static/reporting/css/crm-ui.css`와 `/reporting/login/` smoke 확인

---

## UI Hotfix — 프로필 화면 라이트 CRM 테마 정리

**목표**: `/reporting/profile/`와 `/reporting/profile/edit/`가 공통 CRM 라이트 테마를 따르도록 페이지 전용 다크 CSS를 제거한다.

**원인**:

- `profile.html`과 `profile_edit.html`에 `hsl(222, 47%, 14%)`, `hsl(210, 40%, 98%)` 기반의 페이지 전용 다크 모드 CSS가 남아 있다.
- 이 스타일이 공통 `crm-ui.css` 라이트 토큰보다 늦게 적용되어 프로필 카드/입력 필드가 다크 모드로 보인다.

**작업 범위**:

- 프로필 보기 화면의 카드, 본문, 읽기 전용 필드, 이메일 연동 카드, alert 스타일을 라이트 CRM 토큰으로 변경한다.
- 프로필 수정 화면의 카드, 폼 필드, 안내 alert, 계정 정보 필드를 라이트 CRM 토큰으로 변경한다.
- 인증/권한, view, model, migration은 변경하지 않는다.

**검증 계획**:

- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `python manage.py test reporting --verbosity=1`
- 로그인된 로컬 클라이언트로 `/reporting/profile/`, `/reporting/profile/edit/` 200 확인
- 템플릿에 프로필 전용 다크 HSL 토큰이 남지 않았는지 확인
- `git diff --check`

---

## UI Hotfix — 화이트 모드 잔여 흰 텍스트/다크 토큰 정리

**목표**: CRM이 화이트 모드로 확정된 상태에서 라이트 배경 위 흰 텍스트 또는 다크 모드 잔여 토큰이 보이는 화면을 정리한다.

**작업 범위**:

- `base.html`의 기본 CSS 변수와 Bootstrap 변수 기본값을 라이트 CRM 토큰으로 정규화한다.
- `crm-ui.css`에 페이지별 다크 CSS, Select2, Quill, 파일 input, 인라인 다크 HSL 스타일을 라이트 표면/텍스트로 보정하는 공통 규칙을 추가한다.
- 팔로우업 삭제/상세 화면처럼 인라인 다크 스타일이 강한 템플릿은 직접 라이트 스타일로 교체한다.
- 버튼, 배지, 위험/성공 헤더처럼 색상 배경 위에서 흰 텍스트가 필요한 요소는 유지한다.

**DB 변경 필요 여부**: 없음. CSS/template 표시 수정만 수행한다.

**검증 계획**:

- 흰 텍스트/다크 HSL 패턴 재스캔
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `python manage.py test reporting --verbosity=1`
- `python manage.py test --verbosity=1`
- `git diff --check`

---

## UI Hotfix — 고객 리포트 흰 텍스트 정리

**목표**: `/reporting/customer-report/` 화면의 고객명 배지에서 라이트 배경 위 흰 텍스트가 남는 문제를 수정한다.

**원인**:

- `customer_report_list.html`에 `.badge.bg-secondary.text-decoration-none { color: #ffffff !important; }` 규칙이 남아 있다.
- 공통 `crm-ui.css`는 `bg-secondary` 배지를 라이트 배경으로 바꾸지만, 페이지 전용 selector의 specificity가 더 높아 흰 텍스트가 유지된다.

**작업 범위**:

- 고객명 링크 배지를 라이트 회색 배경/슬레이트 텍스트/hover 상태로 변경한다.
- 버튼/활성 드롭다운처럼 색상 배경 위 흰 텍스트가 필요한 요소는 유지한다.

**DB 변경 필요 여부**: 없음. 템플릿 CSS 수정만 수행한다.

**검증 계획**:

- `customer_report_list.html` 흰 텍스트 패턴 재확인
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `python manage.py test reporting --verbosity=1`
- `git diff --check`

---

## Frontend Migration — CRM Shell 단일 진입점 1차 정리

**목표**: React 프론트를 CRM의 메인 진입점으로 세우고, 대시보드/고객/파이프라인/영업노트/일정/AI 핵심 메뉴를 프론트 Shell에서 소유하게 한다.

**작업 범위**:

- React 앱에 `/dashboard/`, `/customers/`, `/pipeline/`, `/notes/`, `/schedules/`, `/ai-workspace/` 라우트형 화면을 추가한다.
- 아직 완전 이관 전인 기능은 프론트 Shell 안에서 운영 Django 화면으로 이어지는 명확한 작업 버튼을 제공한다.
- Django context에 프론트 핵심 메뉴 URL을 공통 제공한다.
- Django sidebar의 핵심 CRM 메뉴는 프론트 URL로 연결하고, 중복되는 Django 메뉴 노출을 줄인다.
- 기존 Django `/reporting/*`, `/ai/*` route, 인증, CSRF, API, DB 모델은 유지한다.

**DB 변경 필요 여부**: 없음. 프론트 라우팅/UI와 Django template/context 변경만 수행한다.

**검증 계획**:

- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `python manage.py test reporting --verbosity=1`
- `python manage.py test --verbosity=1`
- `git diff --check`

---

## Frontend Migration — React Dashboard 실제 데이터 연결

**목표**: React `/dashboard/` placeholder를 Django CRM 데이터 기반 업무 대시보드로 교체한다.

**작업 범위**:

- Django에 인증이 필요한 읽기 전용 `/reporting/api/dashboard/` JSON API를 추가한다.
- API는 기존 `FollowUp`, `Schedule`, `History`, `PersonalSchedule` 데이터를 사용해 KPI, 오늘 일정, 이번 주 일정, 지연 후속조치, 최근 영업노트, 우선순위 고객, 파이프라인 요약을 반환한다.
- 권한 범위는 기존 대시보드/파이프라인 패턴을 따른다. Salesman은 본인 데이터, Manager는 같은 회사 실무자, Admin은 기존 관리자 필터가 있으면 필터를 반영하고 없으면 전체 데이터를 본다.
- React `/dashboard/`는 새 API를 호출해 실제 KPI/오늘 일정/최근 활동/우선 고객을 표시하고, 저장/상세 작업은 기존 Django 운영 화면 링크로 연결한다.
- `/customers/`, `/notes/`, `/schedules/`, `/ai-workspace/`는 이번 작업에서 확장하지 않는다.
- 기존 `/reporting/*`, `/ai/*`, 파이프라인 API, 인증, CSRF 정책은 유지한다.

**DB 변경 필요 여부**: 없음. 기존 모델 필드만 조회하므로 migration은 만들지 않는다.

**검증 계획**:

- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `python manage.py test reporting --verbosity=1`
- `python manage.py test --verbosity=1`
- `git diff --check`

---

## Frontend Migration — React Customers 실제 데이터 연결

**목표**: React `/customers/` placeholder를 Django CRM 고객 데이터 기반 화면으로 교체한다.

**작업 범위**:

- 대시보드 API의 미로그인 HTML 200 문제를 방지하기 위해 React용 JSON API는 미인증 시 401 JSON을 반환하도록 보정한다.
- Django에 인증이 필요한 읽기 전용 `/reporting/api/customers/` JSON API를 추가한다.
- API는 기존 `FollowUp`, `Company`, `Department`, `History` 데이터를 사용해 고객 목록, 우선순위 고객, 검색/담당자/우선순위 필터 옵션, 기본 KPI를 반환한다.
- 권한 범위는 기존 dashboard API와 동일하게 유지한다.
- React `/customers/`는 고객 검색, 담당자 필터, 우선순위 필터, 우선 고객 리스트, 실제 고객 리스트를 표시하고 기존 Django 상세/등록/리포트 화면으로 연결한다.
- 기존 `/reporting/*`, `/ai/*`, 파이프라인 API, 인증, CSRF 정책은 유지한다.

**DB 변경 필요 여부**: 없음. 기존 모델 필드만 조회하므로 migration은 만들지 않는다.

**검증 계획**:

- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `python manage.py test reporting --verbosity=1`
- `python manage.py test --verbosity=1`
- `git diff --check`

---

## Frontend Migration — React Notes 실제 데이터 연결

**목표**: React `/notes/` placeholder를 Django CRM 영업노트/활동 히스토리 데이터 기반 화면으로 교체한다.

**작업 범위**:

- Django에 인증이 필요한 읽기 전용 `/reporting/api/notes/` JSON API를 추가한다.
- API는 기존 `History`, `FollowUp`, `Schedule`, `User` 데이터를 사용해 영업노트 목록, 지연/예정 다음 액션, 미검토 노트, 활동 유형/담당자 필터 옵션, 기본 KPI를 반환한다.
- 권한 범위는 dashboard/customers API와 동일하게 유지한다.
- React `/notes/`는 키워드 검색, 담당자 필터, 활동 유형 필터, 검토 상태 필터, 다음 액션 필터와 실제 영업노트 목록을 표시하고 기존 Django 상세/작성 화면으로 연결한다.
- 기존 `/reporting/*`, `/ai/*`, 파이프라인 API, 인증, CSRF 정책은 유지한다.

**DB 변경 필요 여부**: 없음. 기존 모델 필드만 조회하므로 migration은 만들지 않는다.

**검증 계획**:

- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `python manage.py test reporting --verbosity=1`
- `python manage.py test --verbosity=1`
- `git diff --check`

---

## Frontend Migration — React Schedules 실제 데이터 연결

**목표**: React `/schedules/` placeholder를 Django CRM 일정 데이터 기반 화면으로 교체한다.

**작업 범위**:

- Django에 인증이 필요한 읽기 전용 `/reporting/api/schedules/` JSON API를 추가한다.
- API는 기존 `Schedule`, `PersonalSchedule`, `FollowUp`, `History`, `User` 데이터를 사용해 일정 목록, 오늘 일정, 이번 주 일정, 지연 일정, 상태/활동유형/담당자 필터 옵션, 기본 KPI를 반환한다.
- 권한 범위는 dashboard/customers/notes API와 동일하게 유지한다.
- React `/schedules/`는 키워드 검색, 담당자 필터, 상태 필터, 활동 유형 필터, 기간 필터와 실제 일정 목록을 표시하고 기존 Django 상세/등록/캘린더/보고 작성 화면으로 연결한다.
- 기존 `/reporting/*`, `/ai/*`, 파이프라인 API, 인증, CSRF 정책은 유지한다.

**DB 변경 필요 여부**: 없음. 기존 모델 필드만 조회하므로 migration은 만들지 않는다.

**예상 소요**:

- 현재 `/schedules/` 실제 데이터 연결 및 검증: 약 1~2시간.
- 로그인된 운영 브라우저 왕복 동선 확인과 배포까지 포함하면 추가 20~40분.
- `/schedules/` 이후 남은 React shell 전환 핵심 작업은 `/ai-workspace/`이며, 범위 확정 후 약 2~4시간 예상.

**검증 계획**:

- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `python manage.py test reporting --verbosity=1`
- `python manage.py test --verbosity=1`
- `git diff --check`

---

## Frontend Migration — React AI Workspace 실제 데이터 연결

**목표**: React `/ai-workspace/` placeholder를 기존 Django AI 운영 기능 상태를 보여주는 실제 업무 화면으로 교체한다.

**작업 범위**:

- Django에 인증이 필요한 읽기 전용 `/reporting/api/ai-workspace/` JSON API를 추가한다.
- API는 기존 `ai_chat`의 `AIDepartmentAnalysis`, `PainPointCard`, `AIFollowUpAnalysis`와 reporting의 `FollowUp`, `WeeklyReport` 데이터를 사용한다.
- 권한은 기존 AI 정책을 유지한다. 로그인은 필수이며, `can_use_ai=False` 사용자는 AI 데이터 없이 권한 없음 상태만 받는다.
- React `/ai-workspace/`는 AI 권한 상태, 부서 분석 대상, 분석 완료 현황, 미검증 PainPoint, 고객 분석 대상, 주간보고 AI 초안 링크를 표시하고 기존 Django AI 운영 화면으로 연결한다.
- 새 AI 생성/외부 API 호출은 하지 않는다. 분석 실행, 프롬프트 생성, 주간보고 초안 생성은 기존 Django 운영 화면/API로 연결한다.
- 기존 `/ai/*`, `/reporting/*`, 인증, CSRF 정책은 유지한다.

**DB 변경 필요 여부**: 없음. 기존 모델 필드만 조회하므로 migration은 만들지 않는다.

**예상 소요**:

- 현재 `/ai-workspace/` 실제 데이터 연결 및 검증: 약 2~4시간.
- 운영 로그인 세션에서 AI 권한 사용자/비권한 사용자 육안 확인과 배포까지 포함하면 추가 30~60분.
- 이 작업 완료 후 목표한 React shell 핵심 메뉴 실제 데이터 연결은 1차 완료 상태로 볼 수 있다.

**검증 계획**:

- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `python manage.py test ai_chat --verbosity=1`
- `python manage.py test reporting --verbosity=1`
- `python manage.py test --verbosity=1`
- `git diff --check`

---

## Pipeline Pricing — 견적/협상/수주 단계 가격 반영

**목표**: React 파이프라인과 Django 파이프라인 보드에서 견적 제출, 협상, 수주 단계 고객의 금액을 기존 Quote 데이터에서 정확히 끌어온다.

**작업 범위**:

- `/reporting/api/pipeline/`가 파이프라인 단계에 맞는 Quote를 가격 기준으로 선택하도록 보정한다.
- `quote` 단계는 발송/검토/초안 등 진행 중 견적을 우선 사용한다.
- `negotiation` 단계는 협상중 견적을 우선 사용한다.
- `won` 단계는 계약전환/승인/납품전환 견적을 우선 사용한다.
- 최신 견적이 거절/만료 등 현재 단계와 맞지 않아도 단계에 맞는 견적 금액이 있으면 그 금액을 우선 반영한다.
- 기존 `/reporting/funnel/pipeline/` Django 보드도 같은 가격 기준을 사용한다.
- 인증, 권한 범위, 기존 `/reporting/*` 기능은 유지한다.

**DB 변경 필요 여부**: 없음. 기존 `Quote` 필드만 조회하므로 migration은 만들지 않는다.

**예상 소요**:

- 구현 및 테스트: 약 1~2시간.
- 운영 배포 및 미로그인/로그인 smoke 포함: 추가 20~40분.

**검증 계획**:

- `python manage.py test reporting.tests.PipelineApiTests --verbosity=1`
- `python manage.py test reporting --verbosity=1`
- `cd frontend && npm run build`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

---

## Schedules Navigation — 일정 캘린더 우선 동선

**목표**: 프론트 `/schedules/` 진입 시 목록 화면 대신 기존 Django 일정 캘린더를 기본 업무 화면으로 연다.

**작업 범위**:

- 프론트 운영 서버에서 `/schedules/`와 `/schedules` 요청을 `/reporting/schedules/calendar/`로 리디렉션한다.
- React 런타임에서도 `/schedules/` 진입 시 일정 캘린더로 이동하게 보정한다.
- 일정 메뉴의 문구와 README를 캘린더 우선 동선으로 정리한다.
- 기존 Django 일정 목록, 일정 API, 일정 등록/상세/캘린더 기능은 유지한다.

**DB 변경 필요 여부**: 없음.

**예상 소요**:

- 구현 및 검증: 약 30~60분.
- 운영 배포 및 smoke 포함: 추가 20~40분.

**검증 계획**:

- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- 운영/로컬에서 `/schedules/`가 `/reporting/schedules/calendar/`로 이동하는지 확인

---

## Pipeline Pricing — 실제 견적/납품 품목 기준 보강

**목표**: React 파이프라인과 Django 파이프라인 보드의 카드 금액을 운영에서 실제 입력하는 견적/납품 품목 데이터 기준으로 표시한다.

**작업 범위**:

- `quote`, `negotiation` 단계는 `Schedule(activity_type='quote')`의 `DeliveryItem` 금액을 우선 사용한다.
- 견적 일정에 품목 금액이 없으면 `History(action_type='quote')`에 직접 연결된 `DeliveryItem` 금액을 사용한다.
- 위 실제 업무 품목 데이터가 없을 때만 기존 `Quote` 모델 금액으로 fallback한다.
- `won` 단계는 완료된 납품 일정의 `DeliveryItem` 금액을 우선 합산한다.
- 납품 일정 품목이 없으면 연결된 납품 히스토리의 `DeliveryItem` 또는 `delivery_amount`를 사용한다.
- 일정 없이 등록된 납품 히스토리 품목/금액도 실제 납품 매출로 합산한다.
- 기존 `/reporting/*` 운영 화면, 인증/권한, CSRF 정책은 유지한다.

**DB 변경 필요 여부**: 없음. 기존 `Schedule`, `History`, `DeliveryItem`, `Quote` 필드만 조회한다.

**예상 소요**:

- 구현 및 회귀 테스트: 약 1~2시간.
- 전체 테스트와 운영 배포/smoke 포함: 추가 40~80분.

**검증 계획**:

- `python manage.py test reporting.tests.PipelineApiTests --verbosity=1`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `python manage.py test reporting --verbosity=1`
- `python manage.py test --verbosity=1`
- `git diff --check`

---

## Pipeline Won Cards — 견적 대비 실제 납품 매출 차이 표시

**목표**: 수주 단계 카드에서 대표 금액은 실제 납품 매출로 유지하되, 기준 견적 금액과 차액/차이율을 함께 보여준다.

**작업 범위**:

- `won` 단계 카드에 실제 납품 매출과 비교할 기준 견적 데이터를 계산한다.
- 기준 견적은 기존 운영 데이터 우선순위를 따른다: 견적 일정 품목 → 견적 히스토리 품목 → 승인/전환된 Quote → 진행/최근 Quote fallback.
- React `/` 파이프라인 상세 패널과 리스트, Django `/reporting/funnel/pipeline/` 보드에 견적 대비 차이를 표시한다.
- API 응답에 `quoteComparison`을 추가해 `quotedAmount`, `actualAmount`, `deltaAmount`, `deltaRate`, `status`, `source`를 내려준다.
- 기존 파이프라인 대표 금액, 단계 이동, 인증/권한 정책은 유지한다.

**DB 변경 필요 여부**: 없음. 기존 `Schedule`, `History`, `DeliveryItem`, `Quote` 조회만 사용한다.

**예상 소요**:

- 구현 및 회귀 테스트: 약 1~2시간.
- 배포와 운영 smoke까지 포함하면 추가 30~60분.

**검증 계획**:

- `python manage.py test reporting.tests.PipelineApiTests --verbosity=1`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `python manage.py test reporting --verbosity=1`
- `python manage.py test --verbosity=1`
- `git diff --check`

---

## Customers Page — 실제 고객 데이터 연결 보강

**목표**: React `/customers/` 화면을 기존 Django 고객/팔로우업 운영 데이터에 더 직접 연결해, 검색/담당자/우선순위 필터뿐 아니라 실제 활동 이력과 예정 일정까지 한 화면에서 확인한다.

**작업 범위**:

- `/reporting/api/customers/` payload에 고객별 활동 수, 일정 수, 예정 일정 수, 지연 후속 수, 다음 예정 일정 정보를 추가한다.
- 고객 목록에서 연락처, 최근 활동, 다음 액션, 예정 일정, 활동/일정 카운트를 함께 표시한다.
- 우선 고객 패널에서 지연 후속과 예정 일정 정보를 바로 볼 수 있게 한다.
- 기존 고객 상세, 고객 등록, 일정 등록, 고객 리포트 링크는 Django 운영 화면으로 유지한다.
- 인증/권한 범위는 기존 대시보드 scope 규칙을 유지한다.

**DB 변경 필요 여부**: 없음. 기존 `FollowUp`, `History`, `Schedule` 조회와 annotate/prefetch만 사용한다.

**예상 소요**:

- 구현 및 회귀 테스트: 약 1~2시간.
- 전체 테스트와 운영 배포/smoke 포함: 추가 40~80분.

**검증 계획**:

- `python manage.py test reporting.tests.CustomersSummaryApiTests --verbosity=1`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `python manage.py test reporting --verbosity=1`
- `python manage.py test --verbosity=1`
- `git diff --check`

---

## Quote Loading — 부서 내 여러 견적 누락 보정

**목표**: 같은 부서/연구실에 견적이 여러 건 있을 때 한 건만 불러오는 문제를 해결한다.

**작업 범위**:

- 납품 일정 작성의 `견적에서 품목 불러오기` API가 선택 고객 1명 기준이 아니라 같은 부서의 접근 가능한 본인 견적 일정 전체를 반환하게 한다.
- 같은 부서의 여러 견적을 구분할 수 있도록 고객명, 업체/부서명, 일정 ID, 견적일, 금액을 payload와 모달에 표시한다.
- 고객 기록 API도 `Quote` 모델뿐 아니라 견적 일정의 품목/예상금액까지 포함해 부서 기준 견적 목록을 누락 없이 보여준다.
- 파이프라인 가격 기준은 동일 고객에 여러 견적 일정/견적 활동/Quote가 있으면 대표 1건이 아니라 같은 우선순위 소스의 금액을 합산해 표시한다.

**DB 변경 필요 여부**: 없음. 기존 `Schedule`, `History`, `DeliveryItem`, `Quote` 조회만 사용한다.

**예상 소요**:

- 구현 및 회귀 테스트: 약 1~2시간.
- 고객 화면 배포와 함께 운영 smoke까지 포함하면 추가 40~80분.

**검증 계획**:

- `python manage.py test reporting.tests.PipelineApiTests reporting.tests.QuoteItemsApiTests --verbosity=1`
- `python manage.py test reporting.tests.CustomersSummaryApiTests --verbosity=1`
- `cd frontend && npm run build`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `python manage.py test reporting --verbosity=1`
- `python manage.py test --verbosity=1`
- `git diff --check`

---

## Notes Page — 미검토/지연 노트 검토 동선 보강

**목표**: React `/notes/` 화면에서 단순 조회를 넘어, 관리자/매니저가 미검토 영업노트를 빠르게 확인하고 검토 완료 처리까지 할 수 있게 한다.

**작업 범위**:

- `/reporting/api/notes/` payload에 검토 가능 여부, 검토자/검토 시각, 검토 토글 URL, 첨부/댓글 수를 추가한다.
- React 노트 목록에 첨부/댓글 수, 검토 상태 상세, 검토 처리 버튼을 표시한다.
- 관리자/매니저 권한이 있는 경우에만 React에서 검토 완료/해제 POST를 노출한다.
- 검토 처리 후 현재 필터 조건으로 노트 데이터를 다시 불러와 미검토/지연 지표를 갱신한다.
- 기존 Django 영업노트 상세, 작성, 관리자 메모 기능은 유지한다.

**DB 변경 필요 여부**: 없음. 기존 `History`, `HistoryFile`, `reply_memos`, `reviewed_at`, `reviewer` 조회와 기존 검토 토글 view만 사용한다.

**예상 소요**:

- 구현 및 회귀 테스트: 약 1~2시간.
- 전체 테스트와 운영 배포/smoke 포함: 추가 40~80분.

**검증 계획**:

- `python manage.py test reporting.tests.NotesSummaryApiTests --verbosity=1`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `python manage.py test reporting --verbosity=1`
- `python manage.py test --verbosity=1`
- `git diff --check`

---

## Notes Review Permission — 회사별 매니저 기준 보정

**목표**: React `/notes/` 검토 완료/해제 권한을 최고권한자/admin이 아니라 각 소속 회사의 `manager` 계정 기준으로 제한한다.

**작업 범위**:

- `/reporting/api/notes/`의 `scope.canReview`, 노트별 `canReview`, `reviewToggleHref`를 `UserProfile.is_manager()` 기준으로 보정한다.
- `history_toggle_reviewed` POST도 `manager` 역할만 허용하고, 기존 같은 회사 접근 검사를 유지한다.
- React 문구 중 노트 검토 저장 뷰의 "관리자 검토" 표현을 "매니저 검토"로 수정한다.
- admin, salesman, 타회사 manager 차단 테스트를 추가한다.

**DB 변경 필요 여부**: 없음. 권한 조건과 테스트만 수정한다.

**예상 소요**:

- 구현 및 회귀 테스트: 약 30~60분.
- 배포와 운영 smoke 포함: 추가 30~60분.

**검증 계획**:

- `python manage.py test reporting.tests.NotesSummaryApiTests --verbosity=1`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

---

## AI Workspace — 실제 대상 기반 프롬프트 큐 추가

**목표**: React `/ai-workspace/`가 단순 현황판이 아니라, 실제 부서/고객/PainPoint 데이터를 골라 외부 AI 작업에 바로 사용할 수 있는 프롬프트 큐를 제공하게 한다.

**작업 범위**:

- `/reporting/api/ai-workspace/`에 `promptTargets` payload를 추가한다.
- 부서 분석, 고객 분석, 미검증 PainPoint를 실제 데이터 기반 프롬프트 후보로 생성한다.
- React `/ai-workspace/`에 프롬프트 큐 패널과 복사 버튼을 추가한다.
- AI 권한이 없는 사용자는 기존처럼 빈 상태와 권한 안내만 받게 유지한다.
- 기존 `ai_chat` 분석 화면, 주간보고 AI 초안 API, 고객/노트 링크는 유지한다.

**DB 변경 필요 여부**: 없음. 기존 `FollowUp`, `AIDepartmentAnalysis`, `AIFollowUpAnalysis`, `PainPointCard` 조회 결과만 사용한다.

**예상 소요**:

- 구현 및 회귀 테스트: 약 1.5~3시간.
- 전체 빌드/check와 운영 배포 포함: 추가 40~80분.

**검증 계획**:

- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests --verbosity=1`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

---

## AI Workspace — 프롬프트 문맥 확장

**목표**: `/ai-workspace/`의 AI 작업 큐 프롬프트가 실제 최근 활동과 금액 맥락을 더 잘 반영하도록 보강한다.

**작업 범위**:

- 부서/고객/PainPoint 프롬프트에 최근 영업노트 최대 3건을 추가한다.
- 열린 견적 건수/금액과 수주 금액 요약을 프롬프트에 추가한다.
- 열린 견적은 기존 `Quote`와 견적 일정의 `expected_revenue`를 사용하되, 동일 `Quote`가 있는 일정 금액은 중복 집계하지 않는다.
- 수주 금액은 `OpportunityTracking.current_stage='won'`의 실제 매출을 우선 사용하고, 없으면 전환 견적/납품 기록을 fallback으로 사용한다.
- React 화면 구조와 기존 AI 분석/주간보고 링크는 유지한다.

**DB 변경 필요 여부**: 없음. 기존 `History`, `Quote`, `Schedule`, `OpportunityTracking` 조회만 사용한다.

**검증 계획**:

- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests --verbosity=1`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

---

## Frontend Auth Redirect — 미로그인 루트 진입 차단

**목표**: `https://sales-note-frontend-production.up.railway.app/`에 미로그인 상태로 접속하면 React mock/fallback 화면을 보여주지 않고 Django 로그인 화면으로 이동시킨다.

**작업 범위**:

- 프론트 API 호출이 Django 로그인 페이지로 리다이렉트된 HTML 응답을 받으면 `/reporting/login/`으로 이동한다.
- JSON API가 `401 {"error": "login_required"}`를 반환해도 동일하게 로그인 화면으로 이동한다.
- 루트 파이프라인뿐 아니라 dashboard/customers/notes/schedules/AI workspace API에도 같은 인증 처리 helper를 적용한다.
- 백엔드 인증/권한 정책은 변경하지 않는다.

**DB 변경 필요 여부**: 없음. 프론트 인증 응답 처리만 변경한다.

**검증 계획**:

- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

---

## CRM Shell Navigation — 프론트 중심 동선 안정화

**목표**: React 프론트와 Django 템플릿을 오가며 사용자가 길을 잃는 문제를 줄이고, 프론트를 주 CRM Shell로 고정한다.

**작업 범위**:

- 로그인 성공 기본 이동지를 Django 대시보드가 아니라 프론트 `/dashboard/`로 변경한다.
- Django 백엔드 루트(`/`)도 인증된 사용자는 프론트 대시보드로 보낸다.
- Django 공통 상단 바에 "프론트 CRM" 복귀 버튼과 "Django 작업 화면" 표시를 추가한다.
- React 상단/route 액션에서 Django 대시보드로 불필요하게 이동시키는 링크를 프론트 화면 중심으로 정리한다.
- 기존 Django 작성/상세/관리 화면은 유지하고, 저장/작성 작업에 필요한 링크만 Django로 남긴다.

**DB 변경 필요 여부**: 없음. URL/템플릿/프론트 링크 정리만 수행한다.

**검증 계획**:

- `python manage.py test reporting.tests.AuthenticationSmoke reporting.tests.DashboardSmokeTests --verbosity=1`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

---

## React Notes Create — 영업노트 빠른 작성

**목표**: React `/notes/` 화면에서 기본 영업노트를 바로 작성하게 만들어 Django 대시보드 모달 왕복을 줄인다.

**작업 범위**:

- `/reporting/api/notes/`에 React 작성 폼용 고객/활동유형/저장 URL 정보를 추가한다.
- `/reporting/api/notes/create/` POST API를 추가한다.
- 작성 권한은 기존 정책을 보존해 manager는 차단하고, salesman/admin은 본인 담당 고객에만 작성 가능하게 제한한다.
- React `/notes/`에 빠른 작성 패널을 추가하고 저장 후 목록/지표를 새로고침한다.
- 첨부파일, 납품 품목, 상세 일정 기반 작성은 기존 Django 화면을 계속 사용한다.

**DB 변경 필요 여부**: 없음. 기존 `History`, `FollowUp` 모델만 사용한다.

**검증 계획**:

- `python manage.py test reporting.tests.NotesSummaryApiTests --verbosity=1`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

---

## React Schedules List — 일정 화면 프론트 전환

**목표**: `/schedules/`를 기존 Django 캘린더로 즉시 이동시키지 않고 React 일정 목록 화면으로 열어 프론트 중심 CRM Shell을 강화한다.

**작업 범위**:

- React `SchedulesPage`가 이미 가진 필터/목록/오늘 일정/지연 일정 UI를 실제 `/reporting/api/schedules/` 데이터에 연결한다.
- 프론트 서버의 `/schedules/` 강제 Django 캘린더 리다이렉트를 제거한다.
- 기존 Django 일정 캘린더, 일정 등록, 개인 일정 등록, 일정 상세/보고 작성 링크는 React 화면의 보조 작업 링크로 유지한다.
- `/reporting/*` 경로와 기존 Django 일정 기능은 삭제하지 않는다.

**DB 변경 필요 여부**: 없음. 기존 `Schedule`, `PersonalSchedule`, `History`, `FollowUp` 조회 API만 사용한다.

**검증 계획**:

- `python manage.py test reporting.tests.SchedulesSummaryApiTests --verbosity=1`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

---

## React Schedules Quick Create — 일정 빠른 등록

**목표**: React `/schedules/` 화면에서 기본 고객 일정을 바로 등록하게 만들어 Django 일정 생성 폼 왕복을 줄인다.

**작업 범위**:

- `/reporting/api/schedules/`에 React 빠른 등록 폼용 고객/활동유형/저장 URL 정보를 추가한다.
- `/reporting/api/schedules/create/` POST API를 추가한다.
- 작성 권한은 기존 정책을 보존해 manager는 차단하고, salesman/admin은 본인 담당 고객 일정만 빠르게 등록하게 제한한다.
- React `/schedules/`에 빠른 등록 패널을 추가하고 저장 후 일정 목록/지표를 새로고침한다.
- 납품 품목, 선결제, 첨부, 고급 편집은 기존 Django 일정 폼을 계속 사용한다.

**DB 변경 필요 여부**: 없음. 기존 `Schedule`, `FollowUp` 모델만 사용한다.

**검증 계획**:

- `python manage.py test reporting.tests.SchedulesSummaryApiTests --verbosity=1`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

---

## React Customer Detail — 고객 상세/이력 프론트 전환

**목표**: 고객 목록에서 Django 상세 화면으로 바로 넘어가지 않고 React 안에서 고객별 최근 영업노트, 예정 일정, 지연 후속을 확인하게 만든다.

**작업 범위**:

- `/reporting/api/customers/<id>/` 고객 상세 요약 API를 추가한다.
- API는 기존 권한 규칙을 유지해 로그인/회사/담당자 범위 밖 고객 데이터 노출을 막는다.
- React `/customers/<id>/` route를 추가하고 고객 요약, 최근 노트, 예정 일정, 지연 후속, Django 상세 링크를 표시한다.
- 고객 목록/우선 고객 링크를 React 상세 route로 변경한다.
- 일정 빠른 등록 저장 후 Django 일정 상세로 들어갈 수 있는 링크를 성공 메시지에 표시한다.

**DB 변경 필요 여부**: 없음. 기존 `FollowUp`, `History`, `Schedule` 조회만 사용한다.

**검증 계획**:

- `python manage.py test reporting.tests.CustomersSummaryApiTests reporting.tests.SchedulesSummaryApiTests --verbosity=1`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

---

## React Notes Customer Prefill — 고객 상세 노트 작성 연결

**목표**: React 고객 상세에서 영업노트 작성으로 바로 이동하고, `/notes/?create=1&customer=<id>` 진입 시 해당 고객을 빠른 작성 폼에 자동 선택한다.

**작업 범위**:

- React 고객 상세 상단 작업에 `노트 작성` 링크를 추가한다.
- React 노트 빠른 작성 폼이 `customer` query parameter를 읽어 허용된 고객이면 우선 선택한다.
- 저장 후 폼 초기화에서도 고객 상세에서 넘어온 고객 선택을 유지한다.
- 기존 Django 영업노트 상세/작성 기능과 `/reporting/*` 경로는 유지한다.

**DB 변경 필요 여부**: 없음. 기존 `History`, `FollowUp` 모델과 노트 생성 API만 사용한다.

**검증 계획**:

- `python manage.py test reporting.tests.CustomersSummaryApiTests reporting.tests.NotesSummaryApiTests --verbosity=1`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

---

## React Customer Quick Create — 고객 빠른 등록

**목표**: React `/customers/` 목록에서 Django 고객 생성 폼으로 빠지지 않고 기본 고객 정보를 바로 등록한다.

**작업 범위**:

- `/reporting/api/customers/`에 고객 빠른 등록용 업체/부서/우선순위/저장 URL 정보를 추가한다.
- 기존 `/reporting/api/followups/create/` AJAX 생성 API를 React에서 재사용한다.
- Manager 생성 차단과 업체 접근 권한 검증은 기존 정책을 유지한다.
- React 고객 화면에 빠른 등록 패널을 추가하고 저장 후 고객 목록/지표를 새로고침한다.
- 업체/부서 신규 생성, 고급 필드, 삭제/수정은 기존 Django 화면을 보조 경로로 유지한다.

**DB 변경 필요 여부**: 없음. 기존 `Company`, `Department`, `FollowUp` 모델만 사용한다.

**검증 계획**:

- `python manage.py test reporting.tests.CustomersSummaryApiTests --verbosity=1`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

---

## React Customer Inline Company/Department Create — 고객 등록 업체/부서 연결

**목표**: React 고객 빠른 등록 화면에서 기존 업체/부서가 없을 때 Django 관리 화면으로 이동하지 않고 바로 업체와 부서를 추가한다.

**작업 범위**:

- 기존 `/reporting/api/companies/create/`, `/reporting/api/departments/create/` API를 React에서 호출한다.
- 회사/부서 생성 API도 Manager 생성 차단과 업체 접근 권한을 보강한다.
- React 고객 빠른 등록 패널에 새 업체/학교, 새 부서/연구실 입력과 추가 버튼을 배치한다.
- 업체/부서 추가 후 고객 등록 폼 선택값을 방금 만든 항목으로 자동 갱신한다.
- 기존 Django 업체/부서 관리 화면은 유지한다.

**DB 변경 필요 여부**: 없음. 기존 `Company`, `Department` 모델만 사용한다.

**검증 계획**:

- `python manage.py test reporting.tests.CustomersSummaryApiTests --verbosity=1`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

---

## React Customer Detail Edit — 고객 상세 수정 전환

**목표**: React `/customers/<id>/` 상세 화면에서 Django 고객 수정 화면으로 이동하지 않고 고객 기본정보를 바로 수정한다.

**작업 범위**:

- `/reporting/api/customers/<id>/` 상세 API에 수정 가능 여부, 저장 URL, 업체/부서/상태/우선순위/파이프라인 옵션을 추가한다.
- `/reporting/api/customers/<id>/update/` POST API를 추가해 고객명, 업체, 부서, 책임자, 연락처, 이메일, 주소, 메모, 상태, 우선순위, 파이프라인 단계를 저장한다.
- 기존 권한 정책을 유지해 manager는 수정 불가, salesman은 본인 고객만 수정 가능, admin은 수정 가능하게 한다.
- React 고객 상세에 수정 패널을 추가하고 저장 후 상세 데이터를 다시 불러온다.
- 기존 Django `/reporting/followups/<id>/edit/` 화면은 보조 경로로 유지한다.

**DB 변경 필요 여부**: 없음. 기존 `FollowUp`, `Company`, `Department` 모델만 사용한다.

**검증 계획**:

- `python manage.py test reporting.tests.CustomersSummaryApiTests --verbosity=1`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

---

## React Sales Note Detail Edit — 영업노트 상세/수정 전환

**목표**: React `/notes/<id>/`에서 영업노트 상세를 확인하고, 권한이 있는 사용자는 Django 수정 화면으로 이동하지 않고 주요 노트 내용을 바로 수정한다.

**작업 범위**:

- `/reporting/api/notes/<id>/` 상세 API를 추가해 기존 `History` 기반 영업노트 상세, 고객/일정 연결, 검토 상태, 첨부/댓글 요약, 수정 옵션을 제공한다.
- `/reporting/api/notes/<id>/update/` POST API를 추가해 활동 유형, 고객, 활동일, 내용, 다음 액션, 다음 예정일, 미팅/납품/서비스 관련 필드를 저장한다.
- 기존 권한 정책을 유지해 manager는 상세 조회와 검토만 가능하고 수정은 차단하며, salesman은 본인 노트만 수정 가능하게 한다.
- React `/notes/<id>/` route를 추가하고 목록/고객 상세의 영업노트 링크가 React 상세로 이어지게 한다.
- 기존 Django `/reporting/histories/<id>/` 상세/수정 화면은 보조 경로로 유지한다.

**DB 변경 필요 여부**: 없음. 기존 `History`, `FollowUp`, `Schedule`, `HistoryFile` 모델만 사용한다.

**검증 계획**:

- `python manage.py test reporting.tests.NotesSummaryApiTests --verbosity=1`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

---

## React Schedule Detail Edit — 일정 상세/수정 전환

**목표**: React `/schedules/<id>/`에서 고객 일정 상세를 확인하고, 권한이 있는 사용자는 Django 수정 화면으로 이동하지 않고 주요 일정 정보를 바로 수정한다.

**작업 범위**:

- `/reporting/api/schedules/<id>/` 상세 API를 추가해 기존 `Schedule` 기반 일정 상세, 연결 고객/영업노트/납품 항목, 수정 옵션을 제공한다.
- `/reporting/api/schedules/<id>/update/` POST API를 추가해 고객 연결, 일정일/시간, 활동 유형, 상태, 장소, 메모, 예상 매출, 확률, 예상 종료일을 저장한다.
- 기존 권한 정책을 유지해 manager는 상세 조회만 가능하고 수정은 차단하며, salesman은 본인 일정만 수정 가능하게 한다.
- React `/schedules/<id>/` route를 추가하고 일정 목록의 고객 일정 링크가 React 상세로 이어지게 한다.
- 기존 Django `/reporting/schedules/<id>/` 상세/수정 화면은 보조 경로로 유지한다.

**DB 변경 필요 여부**: 없음. 기존 `Schedule`, `FollowUp`, `History`, `DeliveryItem` 모델만 사용한다.

**검증 계획**:

- `python manage.py test reporting.tests.SchedulesSummaryApiTests --verbosity=1`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

---

## React Schedule Attachments — 일정 상세 첨부파일 전환

**목표**: React `/schedules/<id>/` 상세 화면에서 일정 첨부파일을 업로드하고 삭제하게 만들어 Django 상세 화면 왕복을 줄인다.

**작업 범위**:

- 일정 상세 API에 첨부파일 업로드 URL과 파일별 삭제 URL을 제공한다.
- 기존 일정 파일 업로드/삭제 뷰의 권한을 React 일정 수정 정책과 맞춰 manager는 조작 불가, 담당자는 본인 일정만 조작 가능하게 보강한다.
- React 일정 상세의 첨부파일 섹션에 다중 파일 업로드, 삭제 버튼, 진행/성공/오류 상태를 추가한다.
- 기존 Django `/reporting/schedules/<id>/files/upload/`, 다운로드, 삭제 URL과 `/reporting/*` 상세 기능은 유지한다.

**DB 변경 필요 여부**: 없음. 기존 `ScheduleFile` 모델과 파일 저장 정책만 사용한다.

**검증 계획**:

- `python manage.py test reporting.tests.SchedulesSummaryApiTests --verbosity=1`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

---

## React Note Attachments — 영업노트 상세 첨부파일 전환

**목표**: React `/notes/<id>/` 상세 화면에서 영업노트 첨부파일을 업로드하고 삭제하게 만들어 Django 영업노트 수정 화면 왕복을 줄인다.

**작업 범위**:

- 영업노트 상세 API에 첨부파일 업로드 URL과 파일별 삭제 URL을 제공한다.
- `/reporting/api/notes/<id>/files/upload/` POST API를 추가해 기존 `HistoryFile` 모델로 다중 파일 업로드를 처리한다.
- 기존 파일 다운로드/삭제 URL은 유지하고 React 파일 목록에서 다운로드 링크와 삭제 버튼을 분리한다.
- 권한은 기존 영업노트 수정 정책을 유지해 manager는 파일 조작 불가, salesman은 본인 노트만 조작 가능하게 한다.
- 기존 Django `/reporting/histories/<id>/` 상세/수정과 `/reporting/*` 경로는 유지한다.

**DB 변경 필요 여부**: 없음. 기존 `HistoryFile` 모델과 파일 검증 정책만 사용한다.

**검증 계획**:

- `python manage.py test reporting.tests.NotesSummaryApiTests --verbosity=1`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

---

## React Note Replies — 영업노트 댓글/매니저 메모 전환

**목표**: React `/notes/<id>/` 상세 화면에서 댓글과 매니저 메모를 작성·삭제하게 만들어 Django 영업노트 상세 화면 왕복을 줄인다.

**작업 범위**:

- 영업노트 상세 API에 댓글 작성 URL, 댓글별 삭제 URL, 삭제 가능 여부를 제공한다.
- 기존 `/reporting/api/histories/<id>/add-manager-memo/`, `/reporting/api/histories/<id>/delete-manager-memo/` API를 React에서 호출한다.
- 기존 권한 정책을 유지해 manager는 같은 회사 노트에 매니저 메모를 작성할 수 있고, 실무자는 본인 노트에 댓글을 작성할 수 있게 한다.
- 댓글 삭제는 기존 정책대로 작성자 본인만 가능하게 유지한다.
- 기존 Django `/reporting/histories/<id>/` 상세와 `/reporting/*` 경로는 유지한다.

**DB 변경 필요 여부**: 없음. 기존 `History.parent_history` 댓글 구조를 사용한다.

**검증 계획**:

- `python manage.py test reporting.tests.NotesSummaryApiTests --verbosity=1`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

---

## React Schedule Delivery Items — 일정 납품 품목 편집 전환

**목표**: React `/schedules/<id>/` 상세 화면에서 납품 품목을 추가/수정/삭제하게 만들어 Django 일정 상세 모달 왕복을 줄인다.

**작업 범위**:

- `/reporting/api/schedules/<id>/delivery-items/update/` POST API를 추가해 기존 `DeliveryItem` 모델을 저장한다.
- 기존 권한 정책을 유지해 manager는 편집 불가, salesman은 본인 일정만 편집 가능하게 한다.
- 납품 품목 저장 후 연결된 납품 History의 `delivery_items`/`delivery_amount` 요약도 기존 Django 흐름처럼 동기화한다.
- React 일정 상세 API에 납품 품목 저장 URL을 내려준다.
- React `/schedules/<id>/` 납품 품목 섹션에 편집 패널, 품목 추가, 행 삭제, 세금계산서 체크, 저장 상태를 추가한다.
- 기존 Django `/reporting/schedules/<id>/update-delivery-items/`, 상세/수정 화면과 `/reporting/*` 경로는 유지한다.

**DB 변경 필요 여부**: 없음. 기존 `DeliveryItem`, `Schedule`, `History` 모델만 사용한다.

**검증 계획**:

- `python manage.py test reporting.tests.SchedulesSummaryApiTests --verbosity=1`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

---

## React Schedule Delivery Product Selection — 납품 품목 제품 마스터 선택 전환

**목표**: React `/schedules/<id>/` 납품 품목 편집 패널에서 기존 제품 마스터를 검색·선택해 품번, 단위, 현재 단가를 자동 반영하게 만든다.

**작업 범위**:

- 기존 `/reporting/api/products/` 응답에 React 납품 품목 편집에 필요한 단위와 규격 정보를 포함한다.
- 제품 목록 조회와 저장 권한은 기존 회사/부서/담당자 접근 범위를 유지한다.
- `/reporting/api/schedules/<id>/delivery-items/update/` 저장 payload에 `productId`를 허용하고 접근 가능한 제품만 연결한다.
- 제품을 선택한 납품 품목은 기존 `DeliveryItem.product` 관계를 저장하고, 모델의 기존 저장 정책대로 품번/단위/현재 단가를 반영한다.
- React 납품 품목 편집 행에 제품 검색/선택 UI를 추가하고, 수기 품목 입력 흐름은 유지한다.
- 기존 Django `/reporting/schedules/<id>/update-delivery-items/`, 제품 관리 화면, `/reporting/*` 경로는 유지한다.

**DB 변경 필요 여부**: 없음. 기존 `Product`와 `DeliveryItem.product` 필드를 사용한다.

**검증 계획**:

- `python manage.py test reporting.tests.SchedulesSummaryApiTests --verbosity=1`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

---

## React Customer AI Result Verification — 고객 상세 AI 결과/검증 전환

**목표**: React `/customers/<id>/` 고객 상세 화면에서 부서 AI 분석 실행 후 결과 요약, 추천 액션, PainPoint 카드 검증까지 이어서 처리하게 만든다.

**작업 범위**:

- 기존 `AIDepartmentAnalysis`, `PainPointCard` 모델만 사용하고 신규 DB 필드는 추가하지 않는다.
- 고객 상세 API의 `aiDepartment` payload에 분석 기간, 미팅/견적/납품 인사이트, 추천 액션, 확인 필요 사항, PainPoint 카드 목록을 추가한다.
- PainPoint 검증 저장은 기존 `ai_chat:verify_card` POST API를 React에서 호출하도록 연결한다.
- 검증 권한은 기존 `can_use_ai` + 본인 담당 부서 분석 소유자 정책을 유지한다.
- React 고객 상세의 부서 AI 카드에서 결과를 펼쳐보고 미검증 PainPoint를 확인/부정 처리할 수 있게 한다.
- 기존 Django `/ai/department/<id>/`, `/ai/card/<id>/verify/`, `/reporting/*` 경로는 유지한다.

**DB 변경 필요 여부**: 없음. 기존 AI 분석/카드 모델과 검증 상태 필드를 사용한다.

**검증 계획**:

- `python manage.py test reporting.tests.CustomersSummaryApiTests --verbosity=1`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

---

## AI PainPoint Verification Memory — 재분석 검증 메모리 반영

**목표**: 부서 AI 재분석 시 기존 PainPoint 검증 상태와 검증 메모를 GPT 입력 컨텍스트에 포함해 이미 확인/부정한 내용을 다시 묻지 않게 한다.

**작업 범위**:

- 기존 `PainPointCard.verification_status`, `verification_note`, `verified_at` 필드를 메모리 소스로 사용한다.
- 기존 `AIDepartmentAnalysis.analysis_data` JSON에 검증 메모리 사본을 저장해 재분석 후에도 다음 분석에서 사용할 수 있게 한다.
- 부서 분석 프롬프트에 `기존 PainPoint 검증 메모리` 섹션을 추가한다.
- 재분석 시 미검증 카드만 교체하고, 확인됨/부정됨 카드는 기존 검증 결과와 메모를 보존한다.
- GPT가 같은 가설/질문을 다시 반환해도 기존 검증 메모리와 중복되는 카드는 저장하지 않는다.
- 신규 DB 필드나 migration은 추가하지 않는다.

**DB 변경 필요 여부**: 없음. 기존 모델 필드와 JSON payload만 사용한다.

**검증 계획**:

- `python manage.py test ai_chat.tests.AIDepartmentAnalysisMemoryTests --verbosity=1`
- `python manage.py test reporting.tests.CustomersSummaryApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- 커밋/푸시 후 Railway `web` 배포 및 운영 `/reporting/api/customers/454/` login 보호 smoke check

---

## AI Verification-Based Insights — 검증 메모 분석 반영 강화

**목표**: 사용자가 PainPoint 검증 때 남긴 메모를 단순 저장/중복 방지용이 아니라 GPT의 요약, PainPoint, 다음 액션, 추가 검증 질문에 반영되는 분석 근거로 승격한다.

**작업 범위**:

- 기존 `PainPointCard.verification_status`, `verification_note`, `verified_at`와 `AIDepartmentAnalysis.analysis_data` JSON만 사용한다.
- 부서 AI 프롬프트에서 검증 메모리를 미팅 기록과 동급의 분석 근거로 명시한다.
- GPT 응답 계약에 `verification_insights`를 추가하고, GPT가 누락해도 서버에서 검증 메모 기반 fallback 인사이트/다음 액션/추가 질문을 저장한다.
- 고객 상세 API의 `aiDepartment` payload에 `verificationInsights`를 추가한다.
- React 고객 상세 AI 결과에 `검증 기반 인사이트` 섹션을 추가해 검증 메모가 다음 검증/액션으로 이어지는지 확인할 수 있게 한다.
- 기존 Django `/ai/*`, React 고객 상세, `/reporting/*` 인증/권한 정책은 유지한다.

**DB 변경 필요 여부**: 없음. 기존 모델 필드와 JSON payload만 사용한다.

**검증 계획**:

- `python manage.py test ai_chat.tests.AIDepartmentAnalysisMemoryTests --verbosity=1`
- `python manage.py test reporting.tests.CustomersSummaryApiTests --verbosity=1`
- `python manage.py test ai_chat.tests --verbosity=1`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 smoke check

---

## Project Direction Documentation — React 단일 CRM 프론트 목표 문서화

**목표**: 프로젝트의 최종 방향을 "React 단일 CRM 프론트 + Django 백엔드/API"로 명확히 문서화하고, 작업마다 Railway 배포 후 사용자 수동검수를 받는 운영 방식을 표준화한다.

**작업 범위**:

- `AGENTS.md`, `.github/copilot-instructions.md`에 최종 아키텍처와 작업 후 Railway 배포/수동검수 규칙을 추가한다.
- `PROJECT_BRIEF.md`에 React CRM 통일, Django backend-only, Django 템플릿 최종 삭제 방향을 추가한다.
- `SALES_CRM_SPEC.md`에 React 마이그레이션 요구사항과 UI 방향을 명시한다.
- `QA_CHECKLIST.md`에 React migration, React build, Railway deployment, manual server test 항목을 추가한다.
- `AGENT_REPORT.md`에 문서 업데이트와 배포 상태를 기록한다.

**DB 변경 필요 여부**: 없음. 문서 변경만 수행한다.

**검증 계획**:

- `git diff --check`
- `python manage.py check`
- `cd frontend && npm run build` (현재 작업 트리에 React runtime 변경도 포함되어 있어 함께 확인)
- Railway 배포가 필요한 runtime 변경이 포함된 경우 `web`, `sales-note-frontend` 배포 후 운영 smoke check

---

## Urgent Weekly Report Quote/Delivery Amount Loading — 주간보고 견적/납품 금액 포함

**목표**: 운영 주간보고 작성 화면(`/reporting/weekly-reports/create/`)에서 `일정 불러오기`로 견적 제출 및 납품 기록을 가져올 때 금액도 카드와 삽입 텍스트에 함께 포함한다.

**작업 범위**:

- 기존 `weekly_report_load_schedules` JSON API에 견적/납품 일정 금액 필드를 추가한다.
- 견적 금액은 연결 `Quote.total_amount`를 우선 사용하고, 견적 일정에 Quote가 없으면 `DeliveryItem` 합계 또는 `Schedule.expected_revenue`를 fallback으로 사용한다.
- 납품 금액은 연결 `DeliveryItem.total_price` 합계를 우선 사용하고, 없으면 연결 `History.delivery_amount`, 없으면 `Schedule.expected_revenue`를 fallback으로 사용한다.
- 기존 인증 조건(`@login_required`)과 본인 일정만 조회하는 데이터 범위를 유지한다.
- 기존 Django 템플릿 화면에서 API로 받은 금액을 카드에 표시하고, 선택 삽입 시 `견적 금액`/`납품 금액` 줄을 포함한다.
- 페이지 최초 진입 시에도 최신 API 기반 카드가 렌더링되도록 초기 로드에서 `loadSchedules()`를 실행한다.

**DB 변경 필요 여부**: 없음. 기존 `Quote`, `DeliveryItem`, `History`, `Schedule.expected_revenue`만 사용한다.

**검증 계획**:

- `python manage.py test reporting.tests.WeeklyReportLoadSchedulesExtendedTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- 커밋/푸시 후 Railway `web` 서비스 배포 및 운영 `/reporting/weekly-reports/create/` 수동검수 절차 제공

---

## Urgent Weekly Report Rich Text HTML Normalization — 주간보고 HTML 이중 escape 방지

**목표**: 주간보고 작성/수정 저장 시 Quill HTML이 `<p>&lt;p&gt;...` 형태로 이중 escape되어 저장/표시되는 문제를 막는다.

**작업 범위**:

- 주간보고 HTML 정화 유틸에 escaped rich text 입력을 정상 HTML로 되돌리는 정규화 단계를 추가한다.
- `<p>&lt;p&gt;...&lt;/p&gt;</p>`처럼 이미 깨진 저장값도 상세 렌더링 시 정상 문단으로 보정한다.
- `bleach` fallback 환경에서도 HTML 태그 문자열이 그대로 보이지 않도록 plain text 문단으로 변환한다.
- 주간보고 생성 POST 회귀 테스트로 저장값과 상세 렌더링에 `&lt;p&gt;`가 남지 않는지 검증한다.

**DB 변경 필요 여부**: 없음. 기존 `WeeklyReport` 텍스트 필드와 HTML 정화 유틸만 수정한다.

**검증 계획**:

- `python manage.py test reporting.tests.WeeklyReportTests reporting.tests.WeeklyReportLoadSchedulesExtendedTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- 커밋/푸시 후 Railway `web` 서비스 배포 및 운영 `/reporting/weekly-reports/create/` 수동검수 절차 제공

---

## M1 Commercial Schedule Consistency Panel — 일정 상세 정합성 패널

**목표**: React 일정 상세 화면에서 견적/납품/서류/메일 자동첨부 상태를 한눈에 확인할 수 있는 읽기 전용 정합성 패널을 추가한다.

**작업 범위**:

- 기존 `/reporting/api/schedules/<id>/` 응답에 `commercialChecks` 객체를 추가한다.
- `commercialChecks`는 기존 `Schedule`, `DeliveryItem`, `DocumentGenerationLog`, `DocumentTemplate`, `EmailLog` 데이터를 읽어 계산한다.
- 견적 일정은 견적서 구분별 품목 수/금액, 등록 견적서 PDF 수, 자동첨부 후보 상태, 납품 반영 금액/잔여 금액, 완료 견적의 재불러오기 후보 잔류 여부를 표시한다.
- 납품 일정은 납품 품목 총액, 연결된 원본 견적 수, 등록 거래명세서 PDF, 자동첨부 후보 상태, 납품 노트 금액 불일치 가능성을 표시한다.
- React 일정 상세에 경고/정상/정보 상태를 표시하는 별도 내부 CRM 패널을 추가한다.
- 기존 품목 저장, 서류 생성, 메일 발송 링크와 `/reporting/*` legacy fallback은 유지한다.

**DB 변경 필요 여부**: 없음. 기존 모델과 생성 로그/첨부 상태만 읽어 계산한다.

**검증 계획**:

- `python manage.py test reporting.tests.SchedulesSummaryApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 API/React 일정 상세 smoke check

---

## M2 Quote Import and Partial Delivery Guards — 견적 불러오기/부분 납품 방어 강화

**목표**: React 일정 상세의 `견적 불러오기`에서 남은 견적 품목과 부분 납품 상태를 더 명확히 보여주고, 서버 저장 단계에서 같은 견적 품목이 중복 또는 초과 납품으로 저장되지 않도록 막는다.

**작업 범위**:

- 기존 `Schedule`, `DeliveryItem`, `History`, `ScheduleQuoteGroupNote` 모델만 사용하고 신규 DB 필드는 추가하지 않는다.
- `/reporting/api/followups/<id>/quote-items/` 응답에 원 견적 수량, 이미 납품 반영된 수량, 남은 수량, 부분 납품 여부를 품목/견적 구분 단위로 추가한다.
- React `견적 불러오기` 카드에서 남은 수량 기준임을 표시하고, 부분 납품/남은 품목 상태를 사용자가 저장 전 확인할 수 있게 한다.
- `/reporting/api/schedules/<id>/delivery-items/update/` 저장 시 `sourceQuoteItemId` 기준으로 이미 다른 납품 일정에 반영된 수량과 현재 저장 요청 수량의 합이 원 견적 수량을 넘으면 400으로 차단한다.
- 같은 저장 요청 안에서 동일 `sourceQuoteItemId`가 중복 행으로 들어오면 400으로 차단하고, 부분 납품은 한 행의 수량 조정으로 처리하게 안내한다.
- 기존 납품 일정의 견적 연결 품목을 제거하거나 수동 품목으로 바꾸는 경우에도 기존 원본 견적 일정 상태를 재계산해 미납 품목이 남으면 `scheduled`로 되돌린다.
- 기존 `/reporting/*` legacy fallback, 인증/권한 정책, 문서 생성/메일 발송 흐름은 유지한다.

**DB 변경 필요 여부**: 없음. 기존 `DeliveryItem.source_quote_schedule`, `DeliveryItem.source_quote_item`, `quantity`, `status` 필드와 계산 로직만 사용한다.

**검증 계획**:

- `python manage.py test reporting.tests.SchedulesSummaryApiTests --verbosity=1`
- `python manage.py test reporting.tests.QuoteItemsApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 API/React 일정 상세 smoke check

---

## AI Workspace 2.0 Action Center — AI 영업 지휘석 1단계

**목표**: React `/ai-workspace/`를 단순 AI 분석/프롬프트 허브에서 매일 실행할 영업 우선순위, 근거, AI 초안 생성을 한 화면에서 처리하는 내부 CRM 액션센터로 확장한다.

**작업 범위**:

- 기존 `/reporting/api/ai-workspace/` 응답에 `dailyBrief`와 `actionQueue`를 추가하고 기존 필드는 유지한다.
- `actionQueue`는 기존 `FollowUp`, `History`, `Schedule`, `Quote`, `DeliveryItem`, `WeeklyReport`, `PainPointCard`만 읽어 계산한다.
- 우선순위 후보는 미전환 견적 후속, 부분 납품/납품 예정 리스크, 지연 또는 날짜 미정 후속조치, 미검증 PainPoint, 이번 주 주간보고 누락으로 구성한다.
- 각 액션은 고객/회사/부서, 금액 영향, 기한, 우선순위 점수, 추천 행동, 근거, 관련 React/Django 링크, 생성 가능한 초안 유형을 포함한다.
- 신규 `POST /reporting/api/ai-workspace/actions/draft/` API를 추가해 action id와 draft type 기준으로 메일/영업노트/질문/주간보고 초안을 생성한다.
- 초안 API는 사용자가 승인하기 전에는 CRM 데이터를 저장하거나 메일을 발송하지 않는다.
- OpenAI 호출 실패 또는 키 미설정 시에는 입력 근거 기반의 안전한 로컬 fallback 초안을 반환한다.
- React `/ai-workspace/` 상단에 Daily Brief와 Action Queue를 추가하고, 액션 카드에서 초안 생성/복사/관련 화면 이동을 지원한다.
- 기존 Django AI 허브, 부서 분석 실행, PainPoint 검증, `/reporting/*` 인증/권한 정책은 유지한다.

**DB 변경 필요 여부**: 없음. 1단계는 계산형 action queue와 비저장 초안 API만 추가한다. AI 사용 로그/ROI 추적용 `AIActionLog`는 다음 단계에서 별도 migration으로 검토한다.

**검증 계획**:

- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `git diff --check`
- 커밋/푸시 후 Railway `web`, `sales-note-frontend` 배포 및 운영 `/ai-workspace/`, `/reporting/api/ai-workspace/`, `/reporting/api/ai-workspace/actions/draft/` smoke check

---

## AI Workspace Sold Quote Exclusion Hotfix — 완료/판매 견적 지휘석 제외

**목표**: 이미 완료/판매 처리된 견적 일정이 AI 지휘석의 `견적 후속` 액션으로 다시 표시되지 않게 한다.

**작업 범위**:

- `Quote.converted_to_delivery=False`가 남아 있어도 연결 견적 일정 `Schedule.status='completed'`이면 AI action queue의 견적 후속 후보에서 제외한다.
- Quote 객체가 없는 fallback 견적 일정 후보도 `status='scheduled'`인 경우만 AI action queue에 포함한다.
- AI 프롬프트용 열린 견적 금액 계산에서도 완료된 견적 일정과 완료 일정에 연결된 Quote를 제외한다.
- schedule `415`처럼 이미 판매 완료된 견적이 다시 후속 대상으로 뜨는 회귀 케이스를 테스트로 고정한다.

**DB 변경 필요 여부**: 없음. 기존 상태 필터만 보정한다.

**검증 계획**:

- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- 커밋/푸시 후 Railway `web` 배포 및 운영 `/reporting/api/ai-workspace/` 비로그인 401 smoke check

---

## AI Workspace Action Feedback Loop — 추천실행목록 현장 답변 기록

**목표**: React `/ai-workspace/`의 `AI 추천 실행 목록`에서 사용자가 현장 답변을 직접 남기면, CRM 이력에 기록하고 AI가 다음 액션 유지/정리 여부를 판단해 추천 목록을 갱신한다.

**작업 범위**:

- 추천 액션별 사용자 답변, AI 판단 결과, 액션 스냅샷, 연결 영업노트 이력을 저장하는 `AIWorkspaceActionFeedback` 모델과 migration을 추가한다.
- 기존 action queue 생성 payload에 `followupId`와 저장된 feedback 요약을 포함한다.
- 저장된 feedback이 `resolved` 또는 `dismissed`로 판단된 액션은 다음 `/reporting/api/ai-workspace/` 조회에서 추천 목록에서 제외한다.
- 신규 `POST /reporting/api/ai-workspace/actions/feedback/` API를 추가한다.
- feedback API는 기존 `can_use_ai` 권한을 유지하고, action id가 현재 사용자 큐에 있는지 확인한 뒤 처리한다.
- API는 사용자가 입력한 답변을 `History(action_type='memo')`로 남기고, AI 판단 결과를 feedback 모델에 저장한다.
- OpenAI 호출 실패 또는 키 미설정 시에도 로컬 규칙으로 `종료/다음 액션`을 판단한다.
- React 액션 카드에 `현장 답변 기록` 입력창과 `기록하고 AI 판단` 버튼을 추가하고, 기존 `질문/메일/노트/고객/AI` 같은 짧은 버튼명은 `질문 초안`, `고객 보기`, `AI 분석`처럼 의미가 드러나게 바꾼다.
- 기존 초안 생성 API는 유지하되, 답변 저장 흐름이 기본 동작이 되도록 배치를 조정한다.
- 기존 `/reporting/*`, AI 허브, PainPoint 검증, 초안 생성, 로그인/권한 정책은 유지한다.

**DB 변경 필요 여부**: 있음. 추천 액션 응답을 운영 이력으로 재사용하기 위해 `AIWorkspaceActionFeedback` 신규 모델과 migration을 추가한다. 기존 `History` 모델에는 필드를 추가하지 않는다.

**검증 계획**:

- `python manage.py makemigrations reporting`
- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `git diff --check`
- 로컬 브라우저 smoke check 후 커밋/푸시
- Railway `web`, `sales-note-frontend` 배포 및 운영 `/ai-workspace/`, feedback API login 보호 smoke check

---

## AI Workspace Feedback Performance View — AI 실행 피드백 이력/성과

**목표**: React `/ai-workspace/`에서 추천 실행 목록에 남긴 현장 답변이 `기록됨`, `종료됨`, `다음 액션 전환됨` 중 어디로 갔는지 볼 수 있게 하고, AI 추천이 실제 영업노트/후속조치로 이어지는 흐름을 확인한다.

**작업 범위**:

- 기존 `AIWorkspaceActionFeedback` 모델만 읽어 계산한다. 신규 DB 필드는 추가하지 않는다.
- `/reporting/api/ai-workspace/` 응답에 `feedbackHistory` 객체를 추가하고 기존 응답 필드는 유지한다.
- `feedbackHistory`는 현재 사용자 기준으로 최근 30일/누적 답변 수, 종료/다음 액션/단순 기록/목록 제외 수, 영업노트 연결 수, 액션 유형별 건수를 포함한다.
- Manager/Admin은 기존 React dashboard scope 규칙을 사용해 접근 가능한 사용자 범위의 feedback을 볼 수 있게 하고, salesman은 본인 feedback만 본다.
- 최근 feedback 이력에는 담당자, 고객/회사/부서, 액션 유형/제목, 사용자가 남긴 답변, AI 요약, 다음 액션, CRM 메모 링크를 포함한다.
- React `/ai-workspace/`에 `AI 실행 피드백` 패널을 추가해 성과 지표와 최근 이력을 한 화면에서 볼 수 있게 한다.
- 기존 action queue, feedback 저장 API, 초안 생성 API, AI 허브, `/reporting/*` 인증/권한 정책은 유지한다.

**DB 변경 필요 여부**: 없음. 기존 `AIWorkspaceActionFeedback`, `History`, `FollowUp`, `UserProfile`만 조회한다.

**검증 계획**:

- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `git diff --check`
- 로컬 browser/Playwright smoke check 후 커밋/푸시
- Railway `web`, `sales-note-frontend` 배포 및 운영 `/ai-workspace/` bundle/API smoke check

---

## AI Situation Sync / CRM State Reconciliation — AI 상황 입력 기반 CRM 상태 동기화

**인수인계 우선순위**: 사용자가 다음 작업으로 명시했습니다. 기존 권장 작업인 `M2 Quote Import and Partial Delivery Guards`보다 먼저 검토/구현합니다. 단, 새 구현을 시작하기 전에는 기존 규칙대로 `git status --short`, `git log --oneline -3` 확인 후 진행합니다.

**사용자 의도**:

- 사용자가 AI에게 “이런 상황입니다”라고 말하면, AI는 단순히 메모만 남기는 것이 아니라 CRM의 실제 상태를 같이 정리해야 합니다.
- 예: “홍철화 연구원은 견적을 줬지만 아직 안산대요”라고 입력하면 해당 견적/고객 관련 후속조치가 계속 `팔로우업`이나 `AI 추천 실행 목록`에 떠 있으면 안 됩니다.
- 예: “관심 있다고 하고 다음주에 다시 연락달래요”라면 기존 후속조치를 종료하지 말고 다음주 후속조치를 만들거나 갱신해야 합니다.
- 예: “메일 보냈는데 아직 답장이 안왔어요”라면 고객/견적/메일 대기 상태를 기록하고, 일정 기간 후 미응답 follow-up 추천으로 이어져야 합니다.

**목표**: `AI 추천 실행 목록`의 현장 답변 저장 흐름을 `CRM 상태 동기화`로 확장해, 사용자의 자연어 상황 입력이 `History`, `FollowUp`, AI 추천 숨김/유지, 알림/대시보드 노출 상태에 일관되게 반영되게 한다.

**작업 범위 1단계 — 수동 상황 입력 기반 동기화**:

- 기존 `POST /reporting/api/ai-workspace/actions/feedback/` 저장 후 AI 판단 결과를 실제 CRM 객체에 적용한다.
- AI 판단 결과를 표준 intent/status로 정규화한다.
  - `resolved_no_purchase`: 구매 의사 없음/당분간 안 삼/실패/보류. 기존 관련 FollowUp 종료 또는 보류, 추천실행목록 숨김.
  - `follow_up_needed`: 다음 연락/자료 요청/다음달 검토. 기존 FollowUp 갱신 또는 신규 FollowUp 생성.
  - `positive_buying_signal`: 긍정/구매 의향/승인 예정. FollowUp 우선순위 유지 또는 높은 우선순위 다음 액션 생성.
  - `email_waiting`: 메일 발송 후 답장 대기. 답장 대기 FollowUp 생성 또는 갱신.
  - `needs_human_review`: AI 확신 부족. CRM 메모만 남기고 자동 상태 변경은 하지 않음.
- 같은 고객/견적/action에 이미 열린 FollowUp이 있으면 새로 만들지 않고 갱신한다.
- 관련 FollowUp을 종료/보류/갱신할 때는 삭제하지 말고 audit 가능한 기록을 남긴다.
- `History(action_type='memo')`에는 사용자의 원문, AI 요약, 적용된 CRM 변경사항을 남긴다.
- AI가 적용한 변경 결과를 feedback 응답 payload에 포함해 React에서 “무엇이 바뀌었는지” 보여준다.
- React 액션 카드 저장 성공 메시지에 `후속조치 종료됨`, `다음 후속조치 생성됨`, `메일 답장 대기 등록됨`, `검토 필요` 같은 적용 결과를 표시한다.
- 기존 추천실행목록 생성 로직은 동기화 결과를 반영해 종료/보류된 항목을 다시 띄우지 않는다.
- 기존 `/reporting/*`, 인증/권한, CSRF, 영업노트, AI 초안 생성, feedback 이력 패널은 유지한다.

**작업 범위 2단계 — 메일 미응답 자동 감지 준비**:

- 현재는 Gmail/Microsoft 365 실메일 자동 조회가 제품 런타임에 붙어 있다는 전제가 없습니다. 1단계에서는 사용자가 “메일 보냈는데 답장 없음”이라고 입력한 상황을 기반으로 `email_waiting` 상태를 만든다.
- 코드베이스에 기존 메일 발송 로그, 수신 메일 모델, Gmail/Microsoft 365 연동 흔적이 있는지 먼저 확인한다.
- 기존 메일 데이터가 있으면 고객/이메일/견적 기준으로 “발송 후 N일 무응답” 후보를 AI action queue에 추가한다.
- 기존 메일 데이터가 없으면 이번 단계에서 외부 메일 연동을 새로 만들지 말고, `email_waiting` FollowUp/History 구조만 안정화한다.

**DB 변경 필요 여부**:

- 시작 전 반드시 `FollowUp`, `History`, `AIWorkspaceActionFeedback`, 알림/대시보드 관련 모델을 확인합니다.
- 1단계는 가능한 한 기존 `FollowUp` 상태/날짜/메모 필드와 `AIWorkspaceActionFeedback.ai_result` 또는 유사 JSON 저장 구조를 사용합니다.
- 기존 모델에 “AI가 어떤 FollowUp을 닫거나 만들었는지”를 충분히 추적할 필드가 없으면 migration을 검토합니다. 단, 필드를 추가하기 전 AGENT_PLAN에 구체 사유를 갱신하고 테스트 범위를 확정합니다.

**구현 시작 전 확인할 파일/로직**:

- `reporting/models.py`: `FollowUp`, `History`, `AIWorkspaceActionFeedback`, 고객/일정/견적 연결 구조
- `reporting/views.py`: `_build_ai_workspace_action_queue`, feedback 저장 API, followup 생성/수정 view, dashboard/alarm API
- `reporting/tests.py`: `AIWorkspaceSummaryApiTests`, followup/schedule 관련 테스트
- `frontend/src/api.ts`: feedback API 응답 타입
- `frontend/src/App.tsx`: AI action card 저장 UI, feedback performance panel
- `frontend/src/styles.css`: action card 상태 표시 스타일

**검증 계획**:

- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests --verbosity=1`
- 필요 시 FollowUp 관련 테스트 클래스 추가 실행
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- migration 추가 시 `python manage.py makemigrations reporting` 후 migration 파일 검토
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `git diff --check`
- 로컬 browser/Playwright smoke check 후 커밋/푸시
- Railway `web`, `sales-note-frontend` 배포 및 운영 `/ai-workspace/`, feedback API, followup 반영 smoke check

**수동검수 시나리오**:

1. `AI 추천 실행 목록`에서 견적 후속 액션을 고릅니다.
2. `홍철화 연구원은 견적을 줬지만 아직 안산대요`처럼 구매 의사 없음 답변을 저장합니다.
3. 해당 추천 액션이 사라지고, 관련 열린 FollowUp이 종료/보류 처리되며, 고객 영업노트에 적용 내용이 남는지 확인합니다.
4. 같은 고객/견적이 새로고침 후 다시 후속조치로 뜨지 않는지 확인합니다.
5. 다른 액션에 `관심 있다고 하고 다음주에 다시 연락달래요`라고 저장합니다.
6. 기존 FollowUp이 갱신되거나 다음주 FollowUp이 생성되는지 확인합니다.
7. `메일 보냈는데 아직 답장이 안왔어요`라고 저장합니다.
8. 답장 대기 FollowUp/History가 생성되고, 이후 AI 추천에서 미응답 follow-up으로 이어질 수 있는지 확인합니다.
9. AI 확신이 낮은 표현은 자동 변경 없이 `검토 필요`로 남는지 확인합니다.

### 2026-05-14 구현 계획 갱신

**확인 결과**:

- `FollowUp`은 고객/거래처 레코드이고, 실제 후속 할 일은 `History.next_action`, `History.next_action_date`, `History.reviewed_at` 조합으로 관리된다.
- `AIWorkspaceActionFeedback`에는 `ai_result` JSON 필드가 있어 intent, CRM 동기화 결과, audit 정보를 migration 없이 저장할 수 있다.
- 메일 런타임에는 `EmailLog`가 있으며 Gmail/IMAP 발송·수신 동기화 모델과 API가 존재한다. 단, 외부 메일 자동 조회를 새로 붙이지 않고 기존 저장 로그를 읽는 범위로 제한한다.
- 기존 AI feedback API는 메모 `History`를 만들고 추천 숨김만 처리하며, 원래 후속 History/Quote/Schedule/FollowUp 상태는 정리하지 않는다.

**DB 변경 필요 여부**: 없음. 기존 `History.reviewed_at/reviewer`, `History.next_action/next_action_date`, `FollowUp.status/priority/pipeline_stage`, `Schedule.status`, `Quote.stage`, `AIWorkspaceActionFeedback.ai_result`만 사용한다.

**구현 범위**:

- feedback 판단 결과를 `intent`로 정규화한다.
  - `resolved_no_purchase`, `follow_up_needed`, `positive_buying_signal`, `email_waiting`, `needs_human_review`.
- `resolved_no_purchase`는 관련 열린 `History` 후속조치를 검토 완료 처리하고, 견적/견적 일정은 거절 또는 취소 상태로 정리하며, 고객은 보류/장기 또는 lost 단계로 낮춘다.
- `follow_up_needed`, `positive_buying_signal`, `email_waiting`은 기존 열린 후속 History를 갱신하거나 새 후속 History를 생성한다.
- `needs_human_review`는 audit 메모만 남기고 상태 자동 변경을 하지 않는다.
- 적용된 변경사항을 `ai_result.crmSync`와 생성 메모 내용, React feedback 응답에 포함한다.
- 기존 `EmailLog`의 발신 후 미수신 스레드를 읽어 `email_waiting` AI action 후보를 추가한다.
- dashboard/API/AI action queue에서 `reviewed_at`으로 종료된 후속조치가 열린 할 일처럼 다시 뜨지 않도록 관련 필터를 보강한다.

**검증 계획**:

- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests --verbosity=1`
- 필요 시 dashboard/mailbox 관련 회귀 테스트 일부 실행
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `git diff --check`
- 로컬 smoke 후 커밋/푸시, Railway `web`/`sales-note-frontend` 배포 및 운영 smoke

**현재 상태 (2026-05-14)**:

- 백엔드/React 구현, 로컬 검증, 커밋/푸시, Railway `web`/`sales-note-frontend` 배포 완료.
- DB 모델 변경 없음.
- Runtime commit: `6cae206 feat: sync AI situation feedback with CRM state`
- Railway `web`: `272ceafc-98a7-484c-9f7d-e282378eb339` SUCCESS
- Railway `sales-note-frontend`: `e528a8b0-4edd-4a36-a8e0-735384f6b8cf` SUCCESS
- 운영 smoke OK:
  - `/ai-workspace/` 200 with `assets/index-gjBpo90j.js` / `assets/index-Dztpo0tz.css`
  - `/reporting/login/` 200
  - anonymous `/reporting/api/ai-workspace/` 401 login-required JSON on frontend proxy and backend
  - anonymous feedback POST 403 CSRF
- 다음 행동: 사용자가 운영에서 AI 상황 입력 기반 CRM 상태 동기화를 수동 검수한다.

## 2026-05-14 레거시 AI 피드백 소급 동기화 계획

**배경**:

- 운영에서 홍철화 고객의 `quote_schedule:870` AI 피드백은 `resolved`로 저장되어 있었지만, 이번 CRM 동기화 배포 전에 생성된 기록이라 `ai_result.intent`와 `ai_result.crmSync`가 없다.
- 대시보드 지연 후속조치는 같은 고객의 과거 `History.reviewed_at IS NULL` 행에서 나오므로, 기존 레거시 피드백을 새 동기화 규칙으로 소급 적용해야 한다.
- 사용자가 AI에 상황을 보고하면 시스템 전체의 고객 긴급도도 함께 조정되어야 한다. 소급 처리도 현재 AI CRM 동기화 함수의 `FollowUp.priority/status/pipeline_stage` 갱신 경로를 그대로 사용한다.

**DB 변경 필요 여부**: 없음.

- 기존 `AIWorkspaceActionFeedback.ai_result` JSON에 `intent`/`crmSync`를 보강한다.
- 기존 `History.reviewed_at/reviewer`, `FollowUp.status/priority/pipeline_stage`, `Schedule.status`, `Quote.stage`만 갱신한다.

**구현 범위**:

- `reporting` 관리 명령을 추가해 `ai_result.crmSync`가 없는 기존 `AIWorkspaceActionFeedback`을 탐색한다.
- 기본 실행은 dry-run으로 하며, `--apply`가 있을 때만 실제 CRM 상태와 feedback JSON을 갱신한다.
- action snapshot 또는 저장된 followup/action id를 기반으로 동기화 action payload를 재구성한다.
- 기존 `ai_result`가 intent를 갖고 있지 않으면 현재 정규화 규칙으로 intent/status를 보강한다.
- 소급 대상은 기본적으로 `status`가 `resolved`, `next_action`, `answered`인 레거시 기록이며, `dismissed`는 CRM 자동 변경 없이 필요한 경우 JSON 보강만 검토한다.
- 운영 실행 전 dry-run 결과를 확인하고, 실제 적용 후 홍철화 고객의 지연 후속조치가 사라지는지 확인한다.

**검증 계획**:

- 레거시 resolved feedback이 열린 후속조치를 닫고 고객 긴급도를 `long_term`으로 낮추는 테스트 추가.
- 레거시 positive/next_action feedback이 고객 긴급도를 `urgent` 또는 `followup`으로 조정하는 테스트 추가.
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `python -m py_compile reporting\views.py reporting\management\commands\backfill_ai_feedback_crm_sync.py reporting\tests.py`
- `git diff --check`
- 커밋/푸시 후 Railway `web` 배포.
- 운영에서 `backfill_ai_feedback_crm_sync --dry-run --feedback-id 1`로 홍철화 대상 변경 내역 확인 후 `--apply --feedback-id 1` 적용, 필요 시 전체 레거시 건 dry-run 검토.

## 2026-05-14 메일 답장 HTML 원문 노출 수정 계획

**배경**:

- React 메일 스레드/답장 화면에서 수신 메일 본문이 `<html><head><style>...</style></head><body>...` 형태로 그대로 표시되는 사례가 남아 있다.
- 기존 `_email_body_text()`는 `EmailLog.body_html`이 있을 때만 HTML을 제거하고, HTML 문서가 일반 `EmailLog.body`에 저장된 경우에는 plain text로 간주해 그대로 내려보낼 수 있다.
- 답장 작성 중 HTML 문서 원문이 텍스트로 섞여 발송되는 경우도 같은 증상으로 이어질 수 있다.

**DB 변경 필요 여부**: 없음.

**구현 범위**:

- 메일 본문 표시 helper에서 일반 `body` 필드에 들어온 실제/escaped HTML 문서를 감지해 스타일/스크립트/태그를 제거한 표시용 텍스트로 변환한다.
- outgoing 메일 처리에서 `body_text`에 HTML 문서가 들어온 경우 표시용 텍스트로 정리하고, escaped HTML이 `body_html`에 같이 들어온 경우 plain HTML로 다시 생성한다.
- React 스레드 API와 legacy Django 스레드/답장 화면 모두 정리된 표시용 본문을 사용하도록 한다.
- 기존 rich HTML 편집 본문은 유지하고, script/style/unsafe attribute 제거 로직은 그대로 보존한다.

**검증 계획**:

- `EmailLog.body`에 HTML 문서가 저장된 케이스에서 React thread API `bodyText`가 태그 없이 본문만 반환하는 테스트 추가.
- escaped HTML 문서가 `body`에 저장된 케이스도 태그 없이 표시되는 테스트 추가.
- 답장 API에 HTML 문서가 `body_text`로 들어와도 Gmail 발송 payload와 저장 로그가 정리되는 테스트 추가.
- `python manage.py test reporting.tests.ReactMailboxApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `python -m py_compile reporting\gmail_views.py reporting\tests.py`
- `git diff --check`
- React 코드 변경 시 `cd frontend && npx tsc --noEmit --pretty false && npm run build`

## 2026-05-14 AI 보고 기반 고객 긴급도 세분화 계획

**배경**:

- 사용자가 AI 추천 실행 목록에 현장 상황을 보고하면 `FollowUp.priority`가 대시보드, 고객 목록, 파이프라인의 공통 고객 긴급도 기준이 된다.
- 이전 동기화는 intent 단위로 일부 긴급도를 조정하지만, 사용자가 직접 “긴급”, “오늘 처리”, “급하지 않음”, “장기”, “보류”처럼 말한 긴급도 신호를 별도 구조로 저장하지 않는다.
- 특히 기존 고객이 `urgent`인 상태에서 “나중에/장기/급하지 않음”으로 보고하면 후속조치 내용은 바뀌어도 고객 긴급도가 계속 높게 남을 수 있다.

**DB 변경 필요 여부**: 없음.

- 기존 `AIWorkspaceActionFeedback.ai_result` JSON에 `prioritySignal`을 저장한다.
- 기존 `FollowUp.priority` 필드만 갱신한다.

**구현 범위**:

- AI feedback fallback/OpenAI 판단 결과에 `prioritySignal`을 추가한다.
  - 지원 값: `urgent`, `followup`, `scheduled`, `long_term`, 없음.
- fallback 키워드로 명시적 긴급도 신호를 감지한다.
  - 긴급/오늘/즉시/빨리 → `urgent`
  - 후속/다음주/재연락/확인 필요 → `followup`
  - 예정/일정 확정 → `scheduled`
  - 장기/보류/나중/급하지 않음/다음달/내년 → `long_term`
- `_ai_workspace_update_followup_for_sync()`가 intent 기본값보다 명시적 `prioritySignal`을 우선 반영하게 한다.
- `crmSync.changes`에 고객 우선순위 변경 내역을 남겨 프론트의 AI feedback 응답과 감사 메모에서 확인 가능하게 한다.
- `needs_human_review`는 이전처럼 CRM 상태를 자동 변경하지 않는다.
- `/ai-workspace/?department_id=<id>`처럼 부서 상세 컨텍스트가 있는 경우 `AI 추천 실행 목록`은 해당 부서의 고객/견적/일정/메일/후속/PainPoint 액션만 반환한다.
- `/ai-workspace/`처럼 부서 파라미터가 없는 일반 화면은 기존 전체 action queue를 유지한다.

**검증 계획**:

- AI 보고에 “긴급/오늘 처리”가 들어오면 `follow_up_needed`라도 고객 `FollowUp.priority`가 `urgent`로 올라가는 테스트 추가.
- AI 보고에 “장기/보류/급하지 않음”이 들어오면 기존 `urgent` 고객도 `long_term`으로 내려가고 대시보드 우선 고객 목록에서 빠지는 테스트 추가.
- 부서 상세 `department_id` 요청에서는 다른 부서 action이 `actionQueue`에 섞이지 않고, 일반 요청에서는 기존처럼 전체 action이 유지되는 테스트 추가.
- 기존 positive/resolved/email_waiting 테스트가 깨지지 않는지 `AIWorkspaceSummaryApiTests` 전체 실행.
- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests --verbosity=1`
- `python manage.py test reporting.tests.DashboardSummaryApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- 프론트 타입/빌드는 API shape 후방 호환이면 변경 없음. 필요 시 `cd frontend && npx tsc --noEmit --pretty false && npm run build`.

## 2026-05-14 AI 워크스페이스 부서 검색 UI 개선 계획

**배경**:

- 운영 `/ai-workspace/` 화면에서 `Department analysis / 부서 분석 대상` 섹션이 `AI 추천 실행 목록` 아래에 있어, 부서 상세 탐색보다 추천 실행 목록이 먼저 보인다.
- 부서 분석 대상 리스트가 기본으로 전체 부서를 모두 보여줘 화면이 길어지고, 사용자는 검색한 결과만 보고 싶어 한다.

**DB 변경 필요 여부**: 없음.

**구현 범위**:

- React AI 워크스페이스 화면에서 `부서 분석 대상` 섹션을 `AI 추천 실행 목록`보다 위로 이동한다.
- `AIWorkspaceDepartmentList`는 검색어가 없으면 전체 부서 리스트를 렌더링하지 않고 검색 안내만 표시한다.
- 검색어가 있을 때만 필터링된 부서 결과를 보여준다.
- 검색 결과가 없을 때는 빈 상태 문구를 표시한다.
- 백엔드 API shape와 `/reporting/*` 경로는 변경하지 않는다.

**검증 계획**:

- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`
- Railway `sales-note-frontend` 배포 후 운영 `/ai-workspace/` smoke 확인.

## 2026-05-14 AI 추천 실행 답변 action_not_found 수정 계획

**배경**:

- 운영 `AI 추천 실행 목록`의 `메일 답장 대기` 카드에서 사용자가 현장 답변을 입력하면 `action_not_found`가 반환되는 케이스가 발생했다.
- 부서 상세 화면은 `department_id` 기준으로 해당 부서의 오래된 메일 답장 대기 액션을 보여줄 수 있지만, 답변 저장 API는 전역 action queue만 다시 만들어 action id를 찾는다.
- 전역 queue에는 메일 답장 대기 액션이 최근 발송 메일 상위/최대 5건으로 제한되어 있어, 부서 상세에 보였던 오래된 액션이 저장 시점에 누락될 수 있다.
- 사용자의 답변처럼 “보상판매는 장기, 현재 팁 불만 해결이 급선무”인 경우 장기/긴급 신호가 함께 들어와도 고객의 현재 긴급도와 다음 액션이 잘 반영되어야 한다.

**DB 변경 필요 여부**: 없음.

**구현 범위**:

- `_ai_workspace_find_action()`가 현재 queue에서 action을 못 찾으면 action id prefix와 소유권을 기준으로 액션 스냅샷을 직접 재구성하는 fallback을 추가한다.
- 우선 `email_waiting:<EmailLog.id>` 직접 재구성을 지원해, 부서 상세/오래된 메일 액션도 답변 저장과 초안 생성이 가능하게 한다.
- 직접 재구성은 반드시 `EmailLog.user == request.user`, `email_type='sent'`, `status='sent'`, `sent_at` 존재, 관련 `followup` 존재를 검증한다.
- fallback 판단 키워드에 `장기`, `허락 못받음`, `불만`, `클레임`, `급선무` 등 실제 현장 표현을 보강한다.
- 장기 보류와 현재 긴급 이슈가 함께 적힌 답변은 “현재/급선무/불만” 신호를 우선해 고객 긴급도를 `urgent`로 반영하도록 한다.

**검증 계획**:

- 부서 상세 action queue에는 보이지만 전역 queue에는 누락되는 오래된 `email_waiting` 액션에 답변을 저장하면 200이 반환되고 CRM sync가 적용되는 테스트 추가.
- “보상판매는 장기, 현재 팁 불만 해결이 급선무” 답변이 fallback에서도 `follow_up_needed` + `urgent` prioritySignal로 처리되는 테스트 추가.
- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests --verbosity=1`
- `python manage.py test reporting.tests.DashboardSummaryApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

## 2026-05-14 AI 추천 실행 피드백 구체화 계획

**배경**:

- `문새롬 메일 답장 확인` 답변 저장은 정상 동작했지만, AI가 생성한 다음 액션이 “팁에 대한 불만 사항을 해결하기 위한 조치를 취하세요”처럼 너무 일반적이었다.
- 운영자가 바로 실행하려면 고객 불만의 확인 항목, 해결안 선택지, 회신 기준, 장기 이슈 분리 기준이 함께 나와야 한다.

**DB 변경 필요 여부**: 없음.

**구현 범위**:

- 불만/클레임/급선무 유형의 사용자 답변에서 핵심 이슈명을 추출한다. 예: `팁에대한 불만` → `팁`.
- `보상판매 : ... 장기`처럼 장기 분리 대상이 함께 적힌 경우 별도 장기 후속으로 분리하라는 실행문을 포함한다.
- OpenAI가 일반적인 `nextAction`을 반환하더라도 서버 정규화 단계에서 더 구체적인 실행문으로 보정한다.
- OpenAI system rule에도 “조치를 취하세요” 수준의 일반 문장을 피하고 확인 항목/회신 기준을 포함하라는 지시를 추가한다.

**검증 계획**:

- OpenAI가 일반적인 다음 액션을 반환하는 테스트 더블을 넣어도 API 응답의 `nextAction`이 `팁`, `제품 규격`, `처리 예정 시간`, `보상판매`를 포함하는지 확인한다.
- 기존 fallback/부서 scoped email feedback 테스트가 같은 구체 실행문을 반환하는지 확인한다.
- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests --verbosity=1`
- `python manage.py test reporting.tests.DashboardSummaryApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

## 2026-05-14 AI 실행 피드백 표시/상세 스코프 수정 계획

**배경**:

- React `/ai-workspace/`의 `AI 실행 피드백` 섹션에서 답변/판단/다음 액션 문구가 API excerpt 기준으로 짧게 잘려 보인다.
- `department_id`가 있는 상세 진입 화면에서도 피드백 히스토리는 전체 범위 기준으로 내려와, 해당 부서/고객 맥락과 다른 피드백이 함께 보일 수 있다.

**DB 변경 필요 여부**: 없음.

**구현 범위**:

- `AI 실행 피드백` API payload에서 답변/판단/다음 액션/근거를 240~260자 단위로 자르지 않고 표시용 정제만 적용한다.
- `/reporting/api/ai-workspace/?department_id=<id>` 요청에서 선택 부서가 유효하면 `feedbackHistory`도 해당 부서에 연결된 고객 피드백만 집계/노출한다.
- React `AI 실행 피드백` 카드 제목과 본문이 한 줄 말줄임/좁은 영역 때문에 잘리지 않도록 줄바꿈 스타일을 보강한다.
- 일반 `/ai-workspace/`는 기존처럼 사용자/팀 범위의 피드백 히스토리를 유지한다.

**검증 계획**:

- 상세 `department_id` 요청에서 다른 부서 피드백이 제외되는 테스트 추가.
- 긴 답변/판단/다음 액션 문구가 API에서 잘리지 않고 내려오는 테스트 추가.
- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests --verbosity=1`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

## 2026-05-14 AI 추천 질문 프롬프트 절단 수정 계획

**배경**:

- `/ai-workspace/`의 `추천 질문` 카드에서 복사되는 프롬프트의 `최근 영업노트` 내용이 `...`로 잘려 나온다.
- 원인은 `_ai_workspace_recent_note_context()`가 영업노트 본문을 150자, 다음 액션을 80자로 줄여 promptTargets의 `prompt` 자체에 축약문을 넣는 구조다.
- 프론트 카드 제목/컨텍스트 칩도 말줄임 처리와 낮은 preview 높이 때문에 사용자가 prompt가 잘린 것으로 보기 쉽다.

**DB 변경 필요 여부**: 없음.

**구현 범위**:

- AI workspace prompt context의 최근 영업노트와 다음 액션은 prompt용 표시 정제만 하고 길이 절단을 제거한다.
- 이메일/연락처/HTML 태그 제거는 유지한다.
- `추천 질문` 프론트 카드 제목과 컨텍스트 칩은 줄바꿈되도록 수정한다.
- prompt preview 영역은 더 넓게 보여주되, 과도하게 긴 경우 스크롤 가능한 상태를 유지한다.

**검증 계획**:

- 긴 최근 영업노트가 있는 고객의 promptTargets `prompt`에 끝문장이 포함되고 `...` 축약이 들어가지 않는 테스트 추가.
- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests --verbosity=1`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

## 2026-05-14 AI/CRM stale 견적 제출 후속조치 정리 계획

**배경**:

- 운영 대시보드의 `Follow-up 지연 후속조치`에 이미 견적서/비교표가 제출된 고객의 과거 `견적서 및 비교표 제출` 후속조치가 계속 남는 케이스가 확인됐다.
- React 대시보드 API와 AI 워크스페이스 액션 큐가 모두 `History.next_action_date`와 `reviewed_at`만 보고 미처리 후속조치를 노출해, 견적 일정/견적서 생성/견적 모델 상태가 이미 제출 완료를 가리켜도 과거 할 일이 남을 수 있다.
- 이전 AI 상황 동기화는 사용자가 AI에게 보고한 이후 고객 상태와 우선순위를 쓰기 동기화하지만, 이번 케이스처럼 기존 데이터의 완료 증거가 이미 있는 경우 읽기 화면에서도 같은 기준으로 stale 액션을 제외해야 한다.

**DB 변경 필요 여부**: 없음.

**구현 범위**:

- `견적서/비교표 제출/발송/송부/전달`류의 `History.next_action`을 제출형 견적 후속조치로 판정하는 공통 helper를 추가한다.
- 해당 History 이후 같은 고객/담당자의 견적 모델(`Quote.stage != draft/rejected/expired`) 또는 견적서 생성 로그(`DocumentGenerationLog.document_type='quotation'`)가 있으면 stale 완료 증거로 본다.
- React 대시보드 API의 지연 후속조치 목록/카운트/우선 고객 overdue 판정에서 stale 제출 후속조치를 제외한다.
- React 고객 목록/상세 API의 `지연 후속` 카운트와 overdue 액션 목록에서도 같은 stale 제출 후속조치를 제외한다.
- AI 워크스페이스 액션 큐의 `customer_followup` 액션에서도 같은 stale 제출 후속조치를 제외한다.
- 실제 데이터는 GET 요청에서 자동 수정하지 않고, 화면/추천 목록의 노출 기준을 일관화한다.

**검증 계획**:

- 대시보드 API에서 견적서 생성 로그가 있는 과거 `견적서 및 비교표 제출` 후속조치가 `overdueActions`와 metric에서 제외되는 테스트 추가.
- AI 워크스페이스 actionQueue에서 같은 stale History가 `followup:<history_id>` 액션으로 나오지 않는 테스트 추가.
- 일반 `견적 검토 여부 확인`처럼 제출 이후 확인해야 하는 후속조치는 계속 노출되는지 테스트로 보존한다.
- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.DashboardSummaryApiTests reporting.tests.CustomersSummaryApiTests reporting.tests.AIWorkspaceSummaryApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

## 2026-05-14 AI 현장 답변 이슈별 후속조치 분리 계획

**배경**:

- AI 추천 실행 답변에서 “보상판매는 장기, 현재 팁 불만 해결이 급선무”처럼 서로 다른 주제가 한 번에 보고될 수 있다.
- 현재 로직은 고객 긴급도는 `urgent`로 잘 반영하지만, CRM 후속조치는 하나의 `History.next_action`에 긴급 이슈와 장기 이슈를 함께 적는다.
- 운영자가 실제로 실행하려면 “오늘 처리할 긴급 불만”과 “다음 확인일만 잡을 장기 보상판매”가 별도 후속조치로 보여야 한다.

**DB 변경 필요 여부**: 없음.

- 기존 `History` 후속조치를 사용한다.
- 기존 `AIWorkspaceActionFeedback.ai_result.crmSync` JSON에 생성된 이슈별 후속조치 ID를 저장해 같은 답변을 다시 저장해도 중복 생성하지 않는다.

**구현 범위**:

- 불만/클레임/급선무 답변에서 기존처럼 긴급 이슈명과 장기 분리 주제를 추출한다.
- 긴급 이슈는 기존 메인 AI 상황 동기화 후속조치로 저장하되, 메인 `next_action`은 오늘 처리할 긴급 불만 중심으로 유지한다.
- 장기 주제가 함께 있으면 별도 `History`를 생성해 장기 후속조치로 저장하고, 예정일은 장기 확인용으로 여유 있게 지정한다.
- 같은 `action_id`에 다시 답변을 저장하는 경우 기존 장기 후속조치를 갱신하고 중복 생성하지 않는다.
- `crmSync.changes`에 메인 후속조치와 이슈별 장기 후속조치 생성/갱신 내역을 모두 남긴다.

**검증 계획**:

- “보상판매는 장기, 현재 팁 불만 해결이 급선무” 답변 저장 시 메인 후속조치는 `팁` 긴급 대응만 담고, 별도 장기 후속조치가 `보상판매` 내용으로 생성되는 테스트 추가.
- 같은 action에 다시 답변을 저장해도 장기 후속조치가 중복 생성되지 않고 기존 항목이 갱신되는 테스트 추가.
- 기존 AI workspace feedback 테스트 전체 실행.
- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests --verbosity=1`
- `python manage.py test reporting.tests.DashboardSummaryApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

## 2026-05-14 AI 추천 실행 메일 답장 대기 중복 제거 계획

**배경**:

- 운영 AI 추천 실행 목록에서 같은 김미선 고객의 `메일 답장 확인` 카드가 3개 표시됐다.
- 원인은 같은 메일 대화의 원문/답장/재답장이 각각 `EmailLog(email_type='sent')`로 저장되어 있고, AI action queue가 이를 모두 독립 `email_waiting` 액션으로 생성하기 때문이다.
- 같은 고객, 같은 메일 thread 또는 같은 답장 제목의 미회신 메일은 운영자 입장에서는 하나의 “회신 여부 확인” 액션이다.

**DB 변경 필요 여부**: 없음.

**구현 범위**:

- AI workspace `email_waiting` action 생성 단계에서 대화 단위 중복 제거를 추가한다.
- 우선 `gmail_thread_id`/`thread_id`가 있으면 같은 고객 + 같은 thread 기준으로 하나만 표시한다.
- thread id가 없으면 `Re:`, `[RE]`, `FW:` 같은 답장 접두어를 제거한 제목과 수신자 기준으로 하나만 표시한다.
- 같은 대화에서는 최신 발송 메일만 action으로 남기고 이전 발송 로그는 추천 목록에서 제외한다.
- 기존 수신 회신 존재 여부 검사는 유지한다.

**검증 계획**:

- 같은 고객/같은 thread에 원문, `Re:`, `[RE]` 발송 로그가 3개 있어도 `email_waiting` action은 1개만 내려오는 테스트 추가.
- 서로 다른 thread 또는 다른 수신자는 기존처럼 별도 action으로 남는지 기존 테스트를 유지한다.
- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests.test_ai_workspace_action_queue_dedupes_email_waiting_by_thread --verbosity=2`
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

## 2026-05-14 AI 추천 실행 메일 답장 대기 제목 중복 제거 보강 계획

**배경**:

- 1차 중복 제거 후에도 김미선 고객의 `메일 답장 확인` 카드가 2개 남았다.
- 남은 중복은 원문 제목과 `Re: [RE]...` 답장 제목이 같은 견적 안내임에도 서로 다른 Gmail thread id로 저장된 케이스다.
- 기존 구현은 thread id가 있으면 thread 기준으로만 우선 판단하고, 제목/수신자 기준은 thread id 없는 보조 케이스처럼 동작해 운영 화면의 실제 중복을 완전히 제거하지 못했다.

**DB 변경 필요 여부**: 없음.

**구현 범위**:

- `email_waiting` 중복 키를 단일 키가 아니라 복수 키 목록으로 만든다.
- 각 발송 메일에 대해 thread 키와 `정규화 제목 + 수신자 + 고객` 키를 모두 등록한다.
- 최신 발송 메일을 먼저 처리하므로, 같은 견적 안내 묶음에서는 최신 1건만 action으로 남긴다.
- 같은 고객의 별도 제목/별도 주제 메일은 기존처럼 별도 action으로 유지한다.

**검증 계획**:

- 원문과 `Re: [RE]...` 발송 로그가 서로 다른 Gmail thread id를 가져도 `email_waiting` action은 1개만 내려오는 테스트로 보강한다.
- 별도 납품 일정 확인 메일은 같은 고객이라도 별도 action으로 유지되는지 확인한다.
- `python -m py_compile reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests.test_ai_workspace_action_queue_dedupes_email_waiting_by_thread_or_subject --verbosity=2`
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

## 2026-05-15 AI 워크스페이스 부서 실행 요약 계획

**배경**:

- 최근 AI Workspace 작업으로 `/ai-workspace/?department_id=<id>` 상세 화면의 `AI 추천 실행 목록`은 해당 부서 기준으로 필터링된다.
- 다만 운영자가 부서 상세로 들어갔을 때 카드 목록을 훑기 전까지 이 부서에 긴급/메일대기/견적후속/고객후속이 몇 건인지, 금액 영향이 있는지 한눈에 보기 어렵다.

**DB 변경 필요 여부**: 없음.

- 기존 `/reporting/api/ai-workspace/`의 `actionQueue`, `feedbackHistory.scope`, `week`, `featuredDepartment` payload만 사용한다.
- 새 모델, migration, 외부 연동은 추가하지 않는다.

**구현 범위**:

- React AI Workspace에 부서 상세 범위에서만 표시되는 `부서 실행 요약` 패널을 추가한다.
- 현재 부서 `actionQueue`를 기준으로 전체 액션 수, 긴급 액션 수, 이번 주 기한 액션 수, 예상 금액 영향 합계를 계산해 표시한다.
- 액션 유형별 건수/비중과 우선 처리 액션 상위 3개를 함께 보여준다.
- action이 없으면 부서 범위에 처리할 추천 실행 항목이 없다는 빈 상태를 표시한다.
- 기존 `AI 추천 실행 목록`, 답변 저장, 초안 생성, 부서 검색, `/reporting/*` fallback, 인증/권한 정책은 유지한다.

**검증 계획**:

- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

## 2026-05-15 AI 워크스페이스 부서 질문 답변 계획

**배경**:

- 운영자가 `/ai-workspace/?department_id=<id>`처럼 특정 부서 상세 화면에 들어갔을 때 “해당 연구실에서 우리에게 마지막으로 주문한 날짜가 언제지?” 같은 즉석 질문을 하고 싶다.
- 현재 화면에는 부서 실행 요약과 AI 분석/프롬프트는 있지만, 선택 부서의 CRM 데이터에 대해 자연어 질문을 바로 던지는 입력 흐름은 없다.

**DB 변경 필요 여부**: 없음.

- 기존 `FollowUp`, `History`, `Schedule`, `Quote`, `DeliveryItem` 데이터만 읽는다.
- 질문/응답은 영구 저장하지 않고 즉시 응답 payload로만 반환한다.
- 새 모델, migration, 파일 저장은 추가하지 않는다.

**구현 범위**:

- `/reporting/api/ai-workspace/department-question/` POST API를 추가한다.
- 기존 AI workspace와 동일하게 로그인, CSRF, `UserProfile.can_use_ai` 권한을 요구한다.
- `departmentId`는 현재 로그인 사용자가 담당 중인 `FollowUp.department` 범위에 있을 때만 접근 가능하게 한다.
- 부서별 고객, 최근 영업노트, 일정, 견적/납품 요약을 제한된 컨텍스트로 수집한다.
- OpenAI 사용이 가능하면 수집한 CRM 컨텍스트만 근거로 답변하고, 사용 불가/실패 시 deterministic fallback으로 마지막 납품/주문일 같은 핵심 질문에 답한다.
- React `/ai-workspace/?department_id=<id>` 화면에 부서 질문 입력 패널과 답변/evidence 표시를 추가한다.
- 기존 `/reporting/*` 라우트, AI 추천 실행 목록, 답변 저장, 초안 생성, 부서 분석 실행은 변경하지 않는다.

**검증 계획**:

- 접근 가능한 부서에 “마지막 주문 날짜” 질문 시 최신 납품 일정/활동 날짜가 응답되는 테스트 추가.
- AI 권한 없는 사용자는 403, 담당하지 않는 부서는 404로 차단되는 테스트 추가.
- `python -m py_compile reporting\views.py reporting\urls.py reporting\tests.py`
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `git diff --check`

## 2026-05-15 납품 품목 선결제 저장/할인단가 0 수정 계획

**배경**:

- `/schedules/903/`에서 견적 품목을 불러오면 할인단가가 사용자가 입력하지 않은 `0`으로 표시된다.
- 같은 화면에서 선결제 차감과 함께 납품 품목 저장 시 `납품 품목 저장 중 오류가 발생했습니다.`가 표시된다.
- 운영 로그 확인 결과 저장 실패의 직접 원인은 PostgreSQL에서 `FOR UPDATE`와 `DISTINCT`를 함께 쓴 쿼리(`FOR UPDATE is not allowed with DISTINCT clause`)다.
- 할인단가 0은 과거/레거시 데이터의 `discount_unit_price=0, discount_rate=0` 조합이 “할인 없음”이 아니라 “0원 할인단가”로 해석되는 문제다.

**DB 변경 필요 여부**: 없음.

- 기존 `DeliveryItem.discount_unit_price` 값을 마이그레이션하지 않고, 읽기/저장/계산 단계에서 `할인율 0 + 할인단가 0 + 기준단가 있음`은 할인 없음으로 정규화한다.

**구현 범위**:

- React 납품 품목 저장 API에서 기존 원본 견적 일정 ID 수집 시 `select_for_update().distinct()` 조합을 제거하고 Python에서 중복 제거한다.
- `DeliveryItem` 계산/저장 로직에서 할인율 없는 0원 할인단가를 빈 할인단가로 취급한다.
- 견적 품목 불러오기 API와 일정 상세 API의 payload도 같은 기준으로 `discountUnitPrice: null`, 정상 기준단가/총액을 내려준다.
- React 견적 품목 정규화와 import row 생성에서도 방어적으로 같은 값을 할인 없음으로 처리한다.
- 선결제 차감 저장 시 납품 품목 합계보다 큰 선결제 차감액은 서버에서도 차단한다.

**검증 계획**:

- 견적 품목 API가 레거시 `discount_unit_price=0`을 빈 할인단가로 반환하는 테스트 추가.
- 납품 품목 저장 API가 `discountUnitPrice: "0"` 입력을 빈 할인단가로 저장하고 정상 총액을 계산하는 테스트 추가.
- PostgreSQL 오류 원인이 된 `DISTINCT` 원본 견적 ID 잠금 쿼리가 사라졌는지 쿼리 캡처 테스트 추가.
- `python -m py_compile reporting\models.py reporting\views.py reporting\tests.py`
- `python manage.py test reporting.tests.QuoteItemsApiTests reporting.tests.SchedulesSummaryApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `git diff --check`
## 2026-05-16 Schedule-linked notes and AI workspace answer upgrade plan

**Background**:

- User requested that `/schedules/907/` and other React schedule detail pages allow writing a sales note directly from the schedule.
- Sales note editing currently exposes structured meeting fields (`오늘 상황`, `연구원 발언`, `확인한 사실`, `장애물/반대`, `미팅 다음 액션`) that should be removed from the user-facing React format. The remaining note format should be `활동 내용` and `다음 액션`.
- AI Workspace department Q&A is currently too terse, department-only, and does not include the recent field-feedback records that can supersede older schedule/note context.
- User also requested whole-department/global AI questions such as finding departments that need next action.

**DB change required**: No.

- Reuse existing `History.schedule`, `History.content`, `History.next_action`, `History.next_action_date`, `Schedule`, `FollowUp`, and `AIWorkspaceActionFeedback`.
- Keep legacy structured meeting fields in the model for backwards compatibility and legacy Django screens, but stop exposing them as separate React editing fields.

**Implementation scope**:

- Backend notes API:
  - Allow `notes_create_api` to accept an optional `scheduleId`.
  - Validate that the schedule belongs to the current user and matches the selected followup before linking the created `History`.
  - Keep managers read-only and preserve current customer ownership checks.
  - Require `content` for all React note edits, including customer meetings.
  - On React note update, clear legacy structured meeting fields so edited notes use the simplified format.
  - Use legacy structured field text only as a read/display fallback for old notes whose `content` is empty.
- Backend schedules API:
  - Point schedule note creation links to React note creation with `customer` and `schedule` query parameters while keeping Django schedule/detail routes intact.
- React notes UI:
  - Remove structured meeting fields from the note edit form and note detail display.
  - Keep `활동 내용`, `다음 액션`, and next action date as the visible note format.
  - Carry optional `scheduleId` through quick note creation when opened from a schedule link.
- React schedule detail UI:
  - Add an inline schedule-fixed `영업노트 작성` panel.
  - Prefill activity type and activity date from the schedule.
  - Submit through the React note create API and link the created note back to the schedule.
- AI Workspace:
  - Add all-department/global question support when no department is selected.
  - Include recent `AIWorkspaceActionFeedback` in question context so newer “done/resolved/gave sample” feedback can override older action suggestions.
  - Make answers longer and operational: direct judgment, why, next step, timing, and evidence.
  - Use OpenAI Responses API web search when the user explicitly asks for latest/current/external information, with a fallback to the existing Chat Completions path and deterministic fallback.
  - Avoid sending internal CRM details as web-search query instructions; CRM context remains the answer basis.

**Validation plan**:

- Add/update focused tests for:
  - Creating a React note linked to a schedule.
  - Blocking schedule-linked note creation when the schedule does not belong to the current user or does not match the selected followup.
  - React note update clearing structured meeting fields while preserving simplified content/next action.
  - AI question API accepting all-department scope.
  - AI question context using recent AI feedback to avoid stale sample/action duplication.
- Run:
  - `python -m py_compile reporting\views.py reporting\tests.py`
  - `python manage.py test reporting.tests.NotesSummaryApiTests reporting.tests.SchedulesSummaryApiTests reporting.tests.AIWorkspaceSummaryApiTests --verbosity=1`
  - `python manage.py check`
  - `python manage.py makemigrations --check --dry-run`
  - `cd frontend && npx tsc --noEmit --pretty false`
  - `cd frontend && npm run build`
  - `cd frontend && node --check server.mjs`
  - `git diff --check`

## 2026-05-17 AI Workspace CRM strategy prompt and answer direction plan

**Background**:

- The previous AI Workspace deployment was manually verified in production.
- The user provided a default CRM strategy architect prompt that should guide department Q&A answers.
- The `현재 답변 방향` UI currently stores only the user's free-form direction and is blank when no direction has been saved.
- The desired behavior is that the current answer direction is always stated briefly: default direction when no user preference exists, and a modified/current direction when the user saves a preference.

**DB change required**: No.

- Reuse `AIWorkspaceAnswerDirection.direction` for the user's saved direction text.
- Add computed API fields only, such as an effective/current direction label, without migrations.

**Implementation scope**:

- Backend AI Workspace question generation:
  - Add the provided CRM strategy architect prompt as the default role/process/style guidance for department Q&A.
  - Preserve the existing JSON-only response contract so React parsing and history snapshots remain stable.
  - Keep existing CRM-data-only safety rules and permission boundaries.
- Answer direction API payload:
  - Return a default `effectiveDirection` when no saved direction exists.
  - Return an `effectiveDirection` that explicitly incorporates the saved user direction when one exists.
  - Include this effective direction in the prompt context so the model sees the exact current direction.
- React AI Workspace:
  - Display the effective/current answer direction as a short read-only statement above the editable direction textarea.
  - Keep the textarea for the user's desired adjustment, not as the only source of the current direction.
  - After saving, refresh and show the updated effective direction.

**Validation plan**:

- Add/update focused tests for:
  - Default answer direction payload includes a non-empty effective direction.
  - Saved direction payload includes both the raw saved direction and the computed current direction.
  - OpenAI department Q&A system prompt includes the CRM strategy architect guidance while preserving JSON output.
- Run:
  - `python -m py_compile reporting\views.py reporting\tests.py`
  - `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests --verbosity=1`
  - `python manage.py check`
  - `python manage.py makemigrations --check --dry-run`
  - `cd frontend && npx tsc --noEmit --pretty false`
  - `cd frontend && npm run build`
  - `cd frontend && node --check server.mjs`
  - `git diff --check`

## 2026-05-17 AI Workspace fixed system prompt and direction removal plan

**Background**:

- User clarified that the CRM strategy architect prompt must be fixed exactly as the system prompt.
- The answer-direction free-form control makes the workflow harder to use and should be removed.

**DB change required**: No.

- Do not delete existing `AIWorkspaceAnswerDirection` table/migration in this runtime task.
- Stop using answer-direction data in the API context and React UI.

**Implementation scope**:

- Backend:
  - Replace the AI Workspace department Q&A system prompt with the user-provided fixed prompt text.
  - Keep JSON response parsing stable by moving the app's JSON response contract into the user payload rules instead of modifying the system prompt.
  - Remove `answerDirection` from department/global question context, summary payload, question response context, and prompt rules.
  - Remove the answer-direction API route/view from active runtime routes.
- Frontend:
  - Remove the `현재 답변 방향` UI section, state, save handler, API client, and related CSS.
  - Keep department selection, model selection, question execution, question history, and pagination.
- Tests:
  - Update prompt tests to assert the fixed system prompt and absence of answer-direction context.
  - Remove answer-direction API/UI payload expectations.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\urls.py reporting\tests.py`
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- Local Playwright smoke for `/ai-workspace/`
- `git diff --check`

## 2026-05-17 AI Workspace question history detail plan

**Background**:

- User manually confirmed the fixed prompt and answer-direction removal deployment.
- Next queued task: clicking a question/answer history item should open a detail page that shows the full chat in `질문` / `답변` format, not only the list summary.

**DB change required**: No.

- Reuse `AIWorkspaceQuestionLog.question` and `AIWorkspaceQuestionLog.answer_snapshot`.
- Improve new question-log snapshots to preserve richer answer fields in the existing JSON column.

**Implementation scope**:

- Backend:
  - Add an owner-scoped AI Workspace question-log detail API.
  - Return the selected log with full answer snapshot and an AI Workspace back link.
  - Keep permission checks aligned with existing AI Workspace APIs.
- Frontend:
  - Add `/ai-workspace/questions/<id>/` React detail route.
  - Make history list items clickable links to the detail route.
  - Render exactly two main sections: `질문` and `답변`.
- Tests:
  - Add API tests for owner access, full answer payload, and cross-user blocking.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\urls.py reporting\tests.py`
- `python manage.py test reporting.tests.AIWorkspaceSummaryApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- Local Playwright smoke for history click/detail route
- `git diff --check`

## 2026-05-20 Sales Note MCP full read-only access plan

**Background**:

- Codex currently sees only five `salesnote-readonly` MCP tools: dashboard, reports, pipeline, followups, and customer summary.
- The MCP server is a local fixed read-only bridge at `C:\Users\AnJaehyun\Documents\Codex\2026-05-19\crm\salesnote-readonly-mcp`.
- Django already has a `SALES_NOTE_READONLY_TOKEN` bearer-token path, but its allowlist only covers a small API surface.

**DB change required**: No.

- This task only changes read-only API authentication allowlists and local MCP endpoint exposure.
- No model fields or migrations are needed.

**Implementation scope**:

- Backend:
  - Expand the read-only bearer allowlist to cover safe GET JSON APIs for navigation, customers, customer detail, assets, notes, note detail, schedules, calendar, schedule detail, AI workspace, prepayments, documents, weekly reports, products, tasks, business cards, and mailbox list.
  - Keep write/upload/export/sync/delete/mail-send endpoints unavailable to the readonly token.
  - Preserve normal session login behavior for existing React/Django users.
- Local MCP server:
  - Add a `salesnote_list_endpoints` tool to show all available read-only Sales Note resources.
  - Add a `salesnote_read_endpoint` tool that can fetch a fixed allowlisted endpoint by key with optional id/query params.
  - Keep existing specific tools working for backward compatibility.
  - Keep redaction and response-size limits enabled by default.
- Codex MCP config:
  - Register the two new MCP tools so Codex can discover them after restart.

**Validation plan**:

- `node .\scripts\smoke-test.mjs` in the MCP server directory.
- `python -m py_compile reporting\readonly_api.py reporting\views.py reporting\gmail_views.py todos\views.py reporting\tests.py`
- Focused Django tests for readonly bearer access and POST rejection.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

## 2026-05-21 React customer detail address/detail visibility plan

**Background**:

- User reported that production React customer detail `/customers/471/` does not show customer address and detail content.
- Django `FollowUp` already has `address` and `notes` fields.
- The React customer detail API already includes `address`, `notes`, and `notesFull` in the customer payload.
- Current React detail page only displays contact summary, next action, and latest activity in the customer summary area.

**DB change required**: No.

- No model fields or migrations are needed.
- This is a scoped React rendering fix for an existing API payload.

**Implementation scope**:

- Frontend:
  - Add a visible customer basic/detail information panel on `/customers/<id>/`.
  - Show company, department, customer name, owner, manager, phone, email, address, and full detail notes.
  - Preserve existing edit form, notes, schedules, assets, prepayments, and `/reporting/*` fallback links.
  - Add CSS for responsive basic information rows and multiline detail text.

**Validation plan**:

- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

## 2026-05-22 Schedule service removal and service list menu plan

**Background**:

- User requested that the schedules area should not contain a service schedule item, and that it should not be renamed to memo there.
- Schedules should expose only customer meeting, quote, and delivery.
- Memo should remain in the sales note flow.
- Service work should have its own menu where service records can be listed.

**DB change required**: No.

- Reuse the existing `ServiceCase` model for service records.
- Do not add or migrate schedule fields.
- Do not delete legacy `activity_type='service'` rows; hide them from schedule list/calendar APIs and block new service schedule creation through React APIs.

**Implementation scope**:

- Backend:
  - Add a schedule activity type helper that returns only meeting, quote, and delivery for React schedules.
  - Exclude `activity_type='service'` from React schedule list/calendar APIs and related counts.
  - Keep direct legacy detail/read behavior for existing records unless explicitly removed later.
  - Add a read-only `/reporting/api/services/` API that lists `ServiceCase` records with filters and counts.
  - Add the services API to readonly bearer safe GET allowlist.
- Frontend:
  - Add `서비스` to the React navigation and `/services/` route.
  - Render a service records list with search, status, priority, type, and owner filters.
  - Keep service creation/editing linked through the existing `/assets/` asset/service flow.
  - Adjust schedule copy so the visible schedule scope is meeting, quote, and delivery.
- Tests:
  - Update schedule API tests so service schedule rows and service activity options are absent.
  - Add service list API tests for login, filtering, payload, and same-company scoping.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\urls.py reporting\readonly_api.py reporting\tests.py`
- Focused Django tests for navigation, schedule APIs, service API, and readonly allowlist
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `git diff --check`

## 2026-05-22 Account-based prepayment module completion plan

**Background**:

- User requested task `3-2. 선결제 모듈 계정 기준 완성`.
- Current `Prepayment` records are primarily linked to a contact-level `FollowUp`; account scope is derived indirectly through `FollowUp.department`.
- Existing React routes already include `/prepayments/account/<department_id>/`, but create/edit still starts from a customer/contact selector.
- Existing usage records (`PrepaymentUsage`) cover delivery deductions, while transfer/cancel/adjustment activity is only partially represented through memo/cancel fields.

**DB change required**: Yes.

- Add a canonical `Prepayment.department` foreign key to store the account/department directly while preserving existing `customer` compatibility.
- Backfill existing rows from `Prepayment.customer.department`.
- Add a `PrepaymentLedgerEntry` audit model for deposit, delivery deduction, adjustment, transfer, cancellation, restore, and deletion events.
- Keep `Prepayment.customer` required for compatibility in this phase; React registration will select account first and then a contact as auxiliary information.

**Implementation scope**:

- Backend:
  - Add account and ledger fields/models with migrations.
  - Update prepayment payloads, filters, list/detail/account APIs, and schedule prepayment option queries to prefer the account field with contact fallback.
  - Record ledger entries for create, update adjustment, delivery deduction, restore, cancel, transfer, and delete attempts where mutation code runs.
  - Add account-level Excel route keyed by `department_id`; preserve existing customer Excel URL as a compatibility route.
  - Return account balance rows, delivery deduction drilldown rows, and ledger rows in the account prepayment API.
  - Keep authentication and same-company scoping unchanged.
- Frontend:
  - Change the React prepayment create/edit form to choose `계정` first and filter `담당자` options by account.
  - Show account balance drilldown, delivery deduction drilldown, and ledger/event history on the account prepayment page.
  - Link account Excel from `/prepayments/account/<department_id>/`.
- Tests:
  - Extend prepayment API tests for account-first create/update, department persistence, account API drilldown payloads, ledger recording, and account Excel export.

**Validation plan**:

- `python -m py_compile reporting\models.py reporting\views.py reporting\urls.py reporting\admin.py reporting\tests.py`
- `python manage.py makemigrations --check --dry-run` before migration generation when useful
- `python manage.py makemigrations reporting`
- `python manage.py test reporting.tests.PrepaymentsSummaryApiTests reporting.tests.PrepaymentDetailApiTests reporting.tests.PrepaymentCustomerApiTests --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `git diff --check`

## 2026-05-23 Reports account operations enhancement plan

**Background**:

- User requested task `3-3. /reports/ 고도화`.
- Current `/reports/` direction is a customer/account operations table.
- Existing backend already provides `/reporting/api/reports/`, account-based operations rows, data cleanup candidates, and account operations Excel export.
- Existing React reports screen already renders date/user filters, account operations rows, cleanup candidate cards, and Excel download.

**DB change required**: No.

- Use existing `Company`, `Department`, `FollowUp`, `Schedule`, `DeliveryItem`, `Quote`, `Prepayment`, `PrepaymentUsage`, and cleanup preview APIs.
- Add query-level filters and payload fields only.
- No new model fields or migrations are planned.

**Implementation scope**:

- Backend:
  - Add reports filter parsing for keyword, company, department, delivery presence, prepayment balance, and Excel export scope.
  - Keep existing salesperson filter and permission scoping intact.
  - Add previous-period comparison metrics for account operations.
  - Add per-account drilldown payloads: contact links, recent delivery/quote/prepayment/service summary, account/prepayment/cleanup links, and cleanup candidate markers.
  - Connect data cleanup candidates to account operation rows through department/contact IDs.
  - Apply the same filters and export scope to the account operations XLSX export.
- Frontend:
  - Add filters for 업체/부서/담당자 keyword, 납품 있음/없음, 선결제 잔액, and Excel range.
  - Show period comparison signals.
  - Add expandable account drilldown rows inside the operations table.
  - Show cleanup badges/actions inside account rows where cleanup candidates exist.
  - Build the Excel download URL from the selected export scope and active filters.
- Tests:
  - Extend reports API tests for new filters, comparison payloads, drilldown payloads, cleanup linkage, and scoped Excel exports.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\tests.py`
- Focused Django tests for `ReactReportsProfileBusinessCardApiTests`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- Local `/reports/` smoke where feasible
- `git diff --check`

## 2026-05-23 Asset, service, calibration operations audit plan

**Background**:

- User requested task `3-4. 장비, A/S, 교정 모듈 운영 검수`.
- `CustomerAsset`, `ServiceCase`, and `CalibrationRecord` models already exist.
- React `/assets/` and `/services/` screens already exist, but current creation flow still leans on individual customer/contact options.
- Operational direction is that equipment must belong stably to a `Department` account, with a contact only as auxiliary information.

**DB change required**: No.

- Existing `CustomerAsset.company`, `CustomerAsset.department`, and optional `CustomerAsset.primary_followup` already support account-first ownership.
- Existing `ServiceCase` and `CalibrationRecord` already link through `asset`, so service and calibration records can inherit account context without adding fields.
- This task will add API payloads/routes and frontend workflow changes only.

**Implementation scope**:

- Backend:
  - Add account autocomplete for `/assets/` create/search flows using accessible `Department` accounts.
  - Add an account-first asset create API that accepts `department_id` and optional `primary_followup_id`.
  - Preserve existing customer-based asset create/update APIs as compatibility paths.
  - Return account/search metadata, contacts, account links, service lifecycle labels, report/certificate indicators, and calibration alert state in asset payloads.
  - Keep manager read-only behavior and same-company/user-scope protections.
- Frontend:
  - Replace the `/assets/` create panel selector with account autocomplete first, then optional 담당자 selection.
  - Surface account-level links and contact context in the asset table/drawer.
  - Make A/S reception/status/service report and calibration alert/certificate state easier to verify in the drawer/history.
  - Keep `/services/` list available as the service ledger.
- Tests:
  - Add focused API tests for account search, account-first asset creation, same-company scoping, payload account metadata, and service/calibration alert flags.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\urls.py reporting\tests.py`
- Focused Django tests for customer asset and service APIs
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && node --check server.mjs`
- `cd frontend && npm run build`
- Browser/local smoke for `/assets/` when feasible
- `git diff --check`

## 2026-06-18 Reports product-name search plan

**Background**:

- User asked for the React `/reports/` analysis tab search to find accounts by products sold.
- Current `/reporting/api/reports/` keyword search filters account/contact fields only.
- The reports operations table already displays recent delivery items, so the missing part is query matching against product/item fields before rows are built.

**DB change required**: No.

- Use existing `Schedule`, `DeliveryItem`, `Quote`, `QuoteItem`, and `Product` relations.
- No model fields or migrations are planned.

**Implementation scope**:

- Backend:
  - Extend reports keyword filtering so `q` matches delivery schedule item names and linked product code/description/specification.
  - Include quote/quote-schedule item product fields as supporting commercial record matches.
  - Respect the existing selected date range and salesperson/company permission scope when matching product records.
  - Preserve existing account/company/department/contact keyword behavior.
- Frontend:
  - Update the reports search label and placeholder to mention product search.
- Tests:
  - Add a focused reports API regression test proving a product/item keyword returns the account that sold the product.

**Validation plan**:

- `python -m py_compile reporting\api\reports.py reporting\tests.py`
- Focused Django reports API tests.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `git diff --check`

## 2026-06-18 Reports recent quote items plan

**Background**:

- User asked for the React `/reports/` analysis tab to show recent quoted items too.
- Current operations rows already show `recentDeliveryItems`, while quote records are only available in drilldown and metrics.
- The account operational ledger already includes `quoteRecords`, so this can be added without schema changes.

**DB change required**: No.

- Use existing quote and quote-schedule ledger payloads.
- No model fields or migrations are planned.

**Implementation scope**:

- Backend:
  - Add `recentQuoteItems` to customer operation rows.
  - Summarize quote record items with the same item summary helper used by delivery records.
  - Include recent quote item details in the customer operations XLSX export.
- Frontend:
  - Add the `recentQuoteItems` type and response normalization.
  - Display a `최근 견적 품목` column next to recent delivery items in the reports operations table.
- Tests:
  - Extend the reports customer operations API regression coverage so quote item payloads are verified.

**Validation plan**:

- `python -m py_compile reporting\api\reports.py reporting\tests.py`
- Focused Django reports API tests.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `git diff --check`

## 2026-06-22 Schedule-to-pipeline synchronization plan

**Background**:

- User reported that a delivery schedule can be completed while the related customer remains in the `견적 제출` pipeline column.
- The desired rule is one-way synchronization: schedule changes must update pipeline state, while manual pipeline moves must remain possible and must not write back to schedules.
- Existing code already syncs quote schedules partially, but only quote active/cancel states are covered.

**DB change required**: No.

- Existing `FollowUp.pipeline_stage` and `FollowUp.pipeline_manually_set` fields are sufficient.
- No model fields or migrations are planned.

**Implementation scope**:

- Backend:
  - Generalize the existing quote schedule pipeline sync helper into a schedule pipeline sync helper.
  - Apply exact schedule-driven stage targets:
    - Customer meeting scheduled/completed -> `contact`
    - Quote scheduled/current -> `quote`
    - Quote cancelled -> `lost`
    - Delivery scheduled/completed -> `won`
    - Delivery cancelled -> `lost`
  - Clear `pipeline_manually_set` when a schedule change applies a pipeline stage, so future schedule changes remain authoritative.
  - Preserve manual pipeline moves as a pipeline-only operation; do not update schedules from pipeline moves.
- Tests:
  - Add focused API regression tests for delivery completion moving a manually moved quote card to `won`.
  - Add status-button coverage for delivery completion moving a quote-stage card to `won`.
  - Preserve existing quote cancellation to `lost` coverage.
  - Confirm manual pipeline moves do not rewrite schedule type or status.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\tests.py`
- Focused Django schedule/pipeline sync tests.
- `python manage.py test reporting.tests.ReactSchedulesNotesApiTests --keepdb --verbosity=1`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `cd frontend && npx tsc --noEmit --pretty false`
- `cd frontend && npm run build`
- `cd frontend && node --check server.mjs`
- `git diff --check`

## 2026-06-22 Pipeline won value backfill plan

**Background**:

- User reported that schedule `936` is completed as a delivery/won case, but the React pipeline shows `0원`.
- Production read-only DB check showed schedule `936` has:
  - `activity_type=delivery`
  - `status=completed`
  - one delivery item totaling `184,800원`
  - delivery history amount `184,800원`
  - linked followup `489` still at `pipeline_stage=potential`
- Therefore the amount exists, but the pipeline card never entered the `won` pricing path because this was an already-completed schedule that predated the schedule-to-pipeline sync deployment.

**DB change required**: No.

- Existing `Schedule`, `DeliveryItem`, `History`, and `FollowUp.pipeline_stage` fields are sufficient.
- No migration is planned.

**Implementation scope**:

- Backend management command:
  - Add a dry-run-first command to sync existing schedules into pipeline stages.
  - Support `--apply`, `--schedule-id`, `--followup-id`, `--limit`, and `--json` options.
  - Pick the latest schedule signal per followup by `updated_at`, `visit_date`, and `id`.
  - Apply the same schedule-driven mapping as the live schedule save/update flow.
  - Set `pipeline_manually_set=False` when applying a schedule-derived stage.
- Tests:
  - Add dry-run coverage proving a completed delivery schedule would move a stale `potential` pipeline card to `won`.
  - Add apply coverage proving the pipeline API then reports the completed delivery amount.

**Operational fix**:

- After deployment, repair schedule `936` with the command where remote execution is available, or the equivalent constrained SQL through `railway connect Postgres`.
- Check `/reporting/api/pipeline/` behavior with production smoke and provide manual verification steps.

**Validation plan**:

- `python -m py_compile reporting\management\commands\sync_schedule_pipeline.py reporting\tests.py`
- Focused management-command regression tests.
- Existing schedule/pipeline sync regression tests.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `git diff --check`

## 2026-06-23 Transaction statement discounted unit price plan

**Background**:

- User reported schedule `936` 거래명세서 shows unit price `110,000원` even though the item was discounted to `84,000원`.
- Document preview variables already expose both:
  - `품목1_기준단가 = 110,000`
  - `품목1_할인단가 = 84,000`
  - `품목1_단가 = 84,000`
- The likely production failure path is that the transaction statement template's visible unit-price cell uses `{{품목1_기준단가}}` instead of `{{품목1_단가}}`.
- For transaction statements and delivery notes, visible unit prices should represent the billable/effective unit price, not the product base/list price.

**DB change required**: No.

- Existing `DeliveryItem.unit_price`, `discount_rate`, and `discount_unit_price` already contain all required pricing data.
- No migration is planned.

**Implementation scope**:

- Backend:
  - Keep quotation documents unchanged: `품목N_기준단가` remains the product/base unit price.
  - For `transaction_statement` and `delivery_note`, render `품목N_기준단가` as the effective/billable unit price so legacy templates using that token in the unit price cell do not show the list price.
  - Keep `품목N_단가`, `품목N_할인단가`, amounts, VAT, and totals based on effective unit price.
- Tests:
  - Update document preview test expectations for transaction statements.
  - Add/generated-XLSX coverage where a transaction statement template contains `{{품목1_기준단가}}` in a visible price cell and must output the discounted unit price.

**Validation plan**:

- `python -m py_compile reporting\views.py reporting\tests.py`
- Focused document template data/generation tests.
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- Frontend type/build checks if frontend files change. Otherwise skip build and note no frontend runtime changes.
- `git diff --check`

## 2026-07-10 Write MCP proxy — 설계 + Phase 0 하드닝 plan

**Background**:

- User wants Claude Code to fully control the CRM (read + write) via MCP. Only `salesnote-readonly` (GET-only bearer, `SALES_NOTE_READONLY_TOKEN`) exists today; there is no write path.
- Decision: **full write proxy**, but authentication/authorization must NOT be weakened; high-risk actions gated behind confirmation/audit/rate-limit. Design-first.

**Design deliverable**: `WRITE_PROXY_DESIGN.md`

- Write-surface inventory (~190 mutating views, all POST + session + CSRF + role/scope), auth model, business-rule invariants, tiered exposure (A auto / B confirm / C excluded), and un-inventoried risk surfaces (Django admin, backup_api, cron mail, write-on-GET).

**DB change required**: No. No model or migration changes in Phase 0.

**Phase 0 scope (pre-exposure hardening — correct regardless of the proxy)**:

- `reporting/signals.py`: guard the quote-cancel demotion so a `won`/`lost` `OpportunityTracking` is not downgraded to `quote_lost`.
- `reporting/views.py` `department_memo_api`: add `_can_access_department_account` gate (was any-authenticated → cross-tenant overwrite).
- `reporting/views.py` `department_assign_category`: add access gate when the department has no contacts.
- `reporting/personal_schedule_views.py` `personal_schedule_add_comment`: add owner/`can_view_all_users` gate.
- `todos/views.py` `todo_request_to_peer`/`todo_delegate`: restrict assignee to same-company peers.

**Validation plan**:

- `py -3.13 -m py_compile reporting/signals.py reporting/views.py reporting/personal_schedule_views.py reporting/tests.py todos/views.py`
- `py -3.13 manage.py check`
- `py -3.13 manage.py makemigrations --check --dry-run`
- `py -3.13 manage.py test reporting.tests.WriteProxyPhase0HardeningTests --keepdb` + related (ManagerRole, Pipeline, SchedulePipeline, PermissionIsolation, todos).

**Deploy**: Done. Commit `7d6193f` on `origin/main`. Railway `web` deploy `4ab0bacf-0c26-4199-bac4-a89bb788f00e` SUCCESS; frontend `3249648d-4b9f-47c9-84b5-55e3951993dd` SKIPPED (no frontend change). `post_deploy_smoke.py` → ok.

**Next phases** (not started): Phase 1 write-auth infra (`reporting/write_api.py` + `WriteBearerMiddleware` + `SALES_NOTE_WRITE_TOKEN`/`SALES_NOTE_WRITE_USER_ID` non-staff), Phase 2 Tier-A allowlist, Phase 3 Tier-B confirm/audit/rate-limit, Phase 4 hosted write MCP connector.

## 2026-07-10 Write MCP proxy — Phase 1 (쓰기 인증 인프라)

**Scope**: machine write-auth path mirroring readonly_api.py. Dormant in prod until env vars are set.

- `reporting/write_api.py`: `WRITE_ALLOWED_URL_NAMES` (initial Tier A: notes_create_api, schedules_create_api, schedule_move_api), `authenticate_write_bearer`, `get_write_api_user` (active + non-staff + non-superuser + non-admin only; NO admin fallback), `WriteBearerMiddleware` (sets `request._dont_enforce_csrf_checks` only for a validated write token), `write_bearer_or_login_required` decorator.
- Middleware registered in both settings after AuthenticationMiddleware, before CompanyFilterMiddleware.

**DB change required**: No.

**Validation**: py_compile + `manage.py check` + `WriteBearerAuthTests` (12) + readonly/manager/phase0 regression → 32 tests OK.

**Runtime activation (user, Railway `web`)**: set `SALES_NOTE_WRITE_USER_ID` (a dedicated salesman, not staff/admin) and `SALES_NOTE_WRITE_TOKEN` (strong secret held by the write MCP connector). Until then the write path is fully inert.

**Deploy**: Done. Commit `c3a0180` on `origin/main`. Railway `web` deploy `2ad8b75b-5f74-4950-935e-65a9e4f34a60` SUCCESS; frontend unchanged. `post_deploy_smoke.py` → ok. Dormancy verified in prod (bogus bearer POST to an allowlisted url → 403).

**Next**: Phase 2 expand Tier-A allowlist; Phase 3 Tier-B confirm/audit/rate-limit; Phase 4 hosted write MCP connector.
