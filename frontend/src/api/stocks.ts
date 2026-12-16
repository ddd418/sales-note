import { assertSuccessfulJsonPayload, csrfHeaders, fetchJson } from './shared';

const API = '/reporting/api/stocks/';

export type StockCustomer = {
  id: number;
  name: string;
  company: string;
  department: string;
  label: string;
  href: string;
};

export type StockSummary = {
  id: number;
  title: string;
  reference: string;
  customer: StockCustomer;
  owner: string;
  itemCount: number;
  quantity: number;
  released: number;
  remaining: number;
  emptyItems: number;
  lastReleasedOn: string | null;
  createdAt: string;
  canEdit: boolean;
  href: string;
};

export type StockItem = {
  id: number;
  productId: number | null;
  code: string;
  name: string;
  unit: string;
  quantity: number;
  released: number;
  remaining: number;
  unitPrice: number | null;
};

export type StockRelease = {
  id: number;
  itemId: number;
  code: string;
  name: string;
  unit: string;
  quantity: number;
  date: string;
  note: string;
  createdBy: string;
};

export type StockDetail = StockSummary & {
  note: string;
  items: StockItem[];
  releases: StockRelease[];
  exportUrl: string;
};

export type StockPayload = {
  customerId: number | null;
  title: string;
  reference: string;
  note: string;
  items: {
    id?: number;
    productId: number | null;
    code: string;
    name: string;
    unit: string;
    quantity: number;
    unitPrice: string;
  }[];
};

async function getJson<T>(href: string, label: string): Promise<T> {
  const { response, payload } = await fetchJson<T & { success?: boolean }>(href, {}, label);
  assertSuccessfulJsonPayload(response, payload, label);
  return payload;
}

async function postJson<T>(href: string, body: unknown, label: string): Promise<T> {
  const { response, payload } = await fetchJson<T & { success?: boolean }>(
    href,
    {
      method: 'POST',
      headers: csrfHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify(body ?? {}),
    },
    label,
  );
  assertSuccessfulJsonPayload(response, payload, label);
  return payload;
}

export async function loadStocks(q: string): Promise<StockSummary[]> {
  const params = q.trim() ? `?q=${encodeURIComponent(q.trim())}` : '';
  const data = await getJson<{ items: StockSummary[] }>(`${API}${params}`, '고객 재고 목록을 불러오지 못했습니다.');
  return data.items;
}

export async function loadStock(id: number): Promise<StockDetail> {
  const data = await getJson<{ item: StockDetail }>(`${API}${id}/`, '고객 재고를 불러오지 못했습니다.');
  return data.item;
}

export async function createStock(body: StockPayload): Promise<StockDetail> {
  const data = await postJson<{ item: StockDetail }>(`${API}create/`, body, '고객 재고를 저장하지 못했습니다.');
  return data.item;
}

export async function updateStock(id: number, body: StockPayload): Promise<StockDetail> {
  const data = await postJson<{ item: StockDetail }>(`${API}${id}/update/`, body, '고객 재고를 저장하지 못했습니다.');
  return data.item;
}

export async function deleteStock(id: number): Promise<void> {
  await postJson(`${API}${id}/delete/`, {}, '고객 재고를 삭제하지 못했습니다.');
}

export async function releaseStock(
  id: number,
  body: { itemId: number; quantity: number; date: string; note: string },
): Promise<StockDetail> {
  const data = await postJson<{ item: StockDetail }>(`${API}${id}/releases/create/`, body, '수량을 빼지 못했습니다.');
  return data.item;
}

export async function undoStockRelease(id: number, releaseId: number): Promise<StockDetail> {
  const data = await postJson<{ item: StockDetail }>(`${API}${id}/releases/${releaseId}/delete/`, {}, '뺀 기록을 지우지 못했습니다.');
  return data.item;
}
