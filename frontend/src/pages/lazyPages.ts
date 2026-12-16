import { lazy } from 'react';

export const CompanyManagementPage = lazy(() =>
  import('./companies/CompanyManagementPage').then((module) => ({ default: module.CompanyManagementPage })),
);

export const ReceivablesPage = lazy(() =>
  import('./receivables/ReceivablesPage').then((module) => ({ default: module.ReceivablesPage })),
);

export const PipelineSheetPage = lazy(() =>
  import('./pipelineSheet/PipelineSheetPage').then((module) => ({ default: module.PipelineSheetPage })),
);

export const ServicesPage = lazy(() =>
  import('./services/ServicesPage').then((module) => ({ default: module.ServicesPage })),
);

export const StocksPage = lazy(() =>
  import('./stocks/StocksPage').then((module) => ({ default: module.StocksPage })),
);

export const RevenueDetailPage = lazy(() =>
  import('./revenueDetail/RevenueDetailPage').then((module) => ({ default: module.RevenueDetailPage })),
);
