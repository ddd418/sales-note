import {
  Archive,
  Bell,
  Building2,
  CalendarDays,
  CircleDollarSign,
  Columns3,
  FileSpreadsheet,
  FileText,
  LayoutDashboard,
  LogOut,
  Plus,
  Search,
  ShieldCheck,
  Package,
  Presentation,
  Table2,
  Users,
  Wrench,
  type LucideIcon,
} from 'lucide-react';
import { type MouseEvent, type ReactNode, useEffect, useState } from 'react';
import { loadNavigationData, type NavigationData, type NavigationItem } from '../../api/dashboard';
import { getCookie } from '../../api/shared';
import { CRM_CLIENT_NAVIGATION_EVENT } from '../../navigationEvents';

export type MainView =
  | 'dashboard'
  | 'customers'
  | 'companies'
  | 'demos'
  | 'services'
  | 'stocks'
  | 'pipeline'
  | 'pipelineSheet'
  | 'revenue'
  | 'notes'
  | 'schedules'
  | 'employees'
  | 'documents'
  | 'products'
  | 'receivables'
  | 'prepayments'
  | 'profile'
  | 'notFound';

type ShellNavigationItem = NavigationItem & { icon?: LucideIcon };

const reactRoutePrefixes = [
  '/dashboard/',
  '/companies/',
  '/accounts/',
  '/customers/',
  '/demos/',
  '/services/',
  '/stocks/',
  '/pipeline/',
  '/pipeline-sheet/',
  '/revenue/',
  '/notes/',
  '/schedules/',
  '/employees/',
  '/documents/',
  '/products/',
  '/receivables/',
  '/prepayments/',
  '/profile/',
];

const fallbackNavItems: ShellNavigationItem[] = [
  { id: 'dashboard', label: '대시보드', icon: LayoutDashboard, href: '/dashboard/' },
  { id: 'customers', label: '고객', icon: Users, href: '/customers/' },
  { id: 'companies', label: '업체/부서', icon: Building2, href: '/companies/' },
  { id: 'demos', label: '데모관리', icon: Archive, href: '/demos/' },
  { id: 'services', label: '서비스', icon: Wrench, href: '/services/' },
  { id: 'stocks', label: '고객 재고', icon: Package, href: '/stocks/' },
  { id: 'pipeline', label: '파이프라인', icon: Columns3, href: '/pipeline/' },
  { id: 'pipelineSheet', label: '파이프라인 시트', icon: Table2, href: '/pipeline-sheet/' },
  { id: 'pipelineMeeting', label: '아침회의', icon: Presentation, href: '/pipeline-meeting/' },
  { id: 'notes', label: '영업노트', icon: FileText, href: '/notes/' },
  { id: 'schedules', label: '일정', icon: CalendarDays, href: '/schedules/calendar/' },
  { id: 'documents', label: '서류', icon: FileSpreadsheet, href: '/documents/' },
  { id: 'products', label: '제품', icon: Archive, href: '/products/' },
  { id: 'receivables', label: '외상고객', icon: CircleDollarSign, href: '/receivables/' },
  { id: 'prepayments', label: '선결제', icon: CircleDollarSign, href: '/prepayments/' },
  { id: 'profile', label: '프로필', icon: Users, href: '/profile/' },
];

const navIconMap: Record<string, LucideIcon> = {
  dashboard: LayoutDashboard,
  customers: Users,
  companies: Building2,
  demos: Archive,
  services: Wrench,
  stocks: Package,
  pipeline: Columns3,
  pipelineSheet: Table2,
  pipelineMeeting: Presentation,
  notes: FileText,
  schedules: CalendarDays,
  employees: ShieldCheck,
  userAdmin: ShieldCheck,
  documents: FileSpreadsheet,
  products: Archive,
  receivables: CircleDollarSign,
  prepayments: CircleDollarSign,
  profile: Users,
};

const routeShellMeta: Record<MainView, { eyebrow: string; title: string }> = {
  dashboard: { eyebrow: 'Sales CRM / Dashboard', title: '대시보드' },
  customers: { eyebrow: 'Sales CRM / Customers', title: '고객' },
  companies: { eyebrow: 'Sales CRM / Companies', title: '업체/부서' },
  demos: { eyebrow: 'Sales CRM / Demos', title: '데모관리' },
  services: { eyebrow: 'Sales CRM / Service', title: '서비스' },
  stocks: { eyebrow: 'Sales CRM / Customer Stock', title: '고객 재고' },
  pipeline: { eyebrow: 'Sales CRM / Pipeline', title: '파이프라인' },
  pipelineSheet: { eyebrow: 'Sales CRM / Pipeline Sheet', title: '파이프라인 시트' },
  revenue: { eyebrow: 'Sales CRM / Revenue', title: '매출 내역' },
  notes: { eyebrow: 'Sales CRM / Notes', title: '영업노트' },
  schedules: { eyebrow: 'Sales CRM / Schedule', title: '일정' },
  employees: { eyebrow: 'Sales CRM / Employees', title: '직원관리' },
  documents: { eyebrow: 'Sales CRM / Documents', title: '서류' },
  products: { eyebrow: 'Sales CRM / Products', title: '제품' },
  receivables: { eyebrow: 'Sales CRM / Receivables', title: '외상고객' },
  prepayments: { eyebrow: 'Sales CRM / Prepayment', title: '선결제' },
  profile: { eyebrow: 'Sales CRM / Profile', title: '프로필' },
  notFound: { eyebrow: 'Sales CRM', title: '페이지 없음' },
};

async function handleLogout() {
  const csrfToken = getCookie('csrftoken');
  try {
    await fetch('/reporting/logout/', {
      method: 'POST',
      credentials: 'same-origin',
      headers: {
        'X-Requested-With': 'XMLHttpRequest',
        ...(csrfToken ? { 'X-CSRFToken': csrfToken } : {}),
      },
    });
  } catch (error) {
    console.error('Logout request failed', error);
  } finally {
    window.location.href = '/reporting/login/';
  }
}

function isActiveNavItem(item: NavigationItem, activeView: MainView) {
  return item.id === activeView;
}

function isReactClientRoute(pathname: string) {
  const normalizedPathname = pathname.endsWith('/') ? pathname : `${pathname}/`;
  return reactRoutePrefixes.some((prefix) => normalizedPathname.startsWith(prefix));
}

function handleClientNavigation(event: MouseEvent<HTMLAnchorElement>, href: string) {
  if (
    event.defaultPrevented ||
    event.button !== 0 ||
    event.altKey ||
    event.ctrlKey ||
    event.metaKey ||
    event.shiftKey
  ) {
    return;
  }
  let targetUrl: URL;
  try {
    targetUrl = new URL(href, window.location.href);
  } catch {
    return;
  }
  if (targetUrl.origin !== window.location.origin || !isReactClientRoute(targetUrl.pathname)) {
    return;
  }
  event.preventDefault();

  const nextLocation = `${targetUrl.pathname}${targetUrl.search}${targetUrl.hash}`;
  const currentLocation = `${window.location.pathname}${window.location.search}${window.location.hash}`;
  if (nextLocation !== currentLocation) {
    window.history.pushState(null, '', nextLocation);
    window.dispatchEvent(new Event(CRM_CLIENT_NAVIGATION_EVENT));
  }
  window.scrollTo({ top: 0, left: 0, behavior: 'auto' });
}

export function AppShell({ activeView, children }: { activeView: MainView; children: ReactNode }) {
  const [navigation, setNavigation] = useState<NavigationData | null>(null);

  useEffect(() => {
    let mounted = true;
    loadNavigationData().then((data) => {
      if (mounted) setNavigation(data);
    });
    return () => {
      mounted = false;
    };
  }, []);

  const items = navigation?.items?.length
    ? navigation.items.map((item) => ({ ...item, icon: navIconMap[item.id] || LayoutDashboard }))
    : fallbackNavItems;
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark">SN</div>
          <div>
            <strong>영업 보고 시스템</strong>
            <span>Sales CRM</span>
          </div>
        </div>
        <nav className="nav-list" aria-label="CRM navigation">
          {items.map((item) => {
            const Icon = item.icon || navIconMap[item.id] || LayoutDashboard;
            return (
              <a
                className={`nav-item ${isActiveNavItem(item, activeView) ? 'active' : ''}`}
                href={item.href}
                key={`${item.id}-${item.href}`}
                onClick={(event) => handleClientNavigation(event, item.href)}
              >
                <Icon size={18} />
                <span>{item.label}</span>
              </a>
            );
          })}
        </nav>
        {navigation?.currentUser.name ? (
          <div className="sidebar-note">
            <span>{navigation.currentUser.roleLabel}</span>
            <strong>{navigation.currentUser.name}</strong>
            {navigation.currentUser.company ? <p>{navigation.currentUser.company}</p> : null}
          </div>
        ) : null}
      </aside>
      <main className="workspace">{children}</main>
    </div>
  );
}

export function TopBar({
  activeView,
  searchQuery = '',
  onSearchChange,
}: {
  activeView: MainView;
  searchQuery?: string;
  onSearchChange?: (value: string) => void;
}) {
  const meta = routeShellMeta[activeView];
  const showSearch = activeView === 'pipeline' && Boolean(onSearchChange);
  return (
    <header className="topbar">
      <div>
        <div className="eyebrow">{meta.eyebrow}</div>
        <h1>{meta.title}</h1>
      </div>
      <div className="topbar-actions">
        {showSearch ? (
          <label className="search-box">
            <Search size={17} />
            <input
              onChange={(event) => onSearchChange?.(event.target.value)}
              placeholder="고객, 담당자, 품목, 다음 액션 검색"
              value={searchQuery}
            />
          </label>
        ) : null}
        <a className="icon-button" aria-label="영업노트" href="/notes/">
          <Bell size={18} />
        </a>
        <a className="primary-button" href="/notes/?create=1">
          <Plus size={17} />
          새 영업노트
        </a>
        <button className="logout-button" onClick={handleLogout} type="button">
          <LogOut size={17} />
          로그아웃
        </button>
      </div>
    </header>
  );
}
