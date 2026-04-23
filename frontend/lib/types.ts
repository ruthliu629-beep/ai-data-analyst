export type ApiResponse<T> = {
  code: number;
  message: string;
  data: T;
};

export type ApiErrorResponse = {
  code: number;
  message: string;
  detail: string | Array<Record<string, unknown>>;
};

export type ChartSeries = {
  label: string;
  data: number[];
};

export type ChartPayload = {
  title: string;
  chart_type: string;
  x: string[];
  y: ChartSeries[];
};

export type ColumnProfile = {
  name: string;
  dtype: string;
  non_null_count: number;
  null_count: number;
  sample_values: unknown[];
};

export type DatasetProfile = {
  filename: string;
  rows: number;
  columns: number;
  column_names: string[];
  numeric_columns: string[];
  categorical_columns: string[];
  datetime_columns: string[];
  missing_values: Record<string, number>;
  column_profiles: ColumnProfile[];
  preview: Array<Record<string, unknown>>;
};

export type AnalysisResponse = {
  summary: string;
  insights: string[];
  suggestions: string[];
  charts: ChartPayload[];
  dataset: DatasetProfile;
  question: string | null;
};

export type BillingPlan = {
  key: string;
  name: string;
  price_id: string;
  amount: number | null;
  currency: string;
  interval: "month" | "year";
  description: string;
  features: string[];
  enabled: boolean;
};

export type BillingState = {
  user_id: string;
  email?: string | null;
  customer_id?: string | null;
  subscription_id?: string | null;
  subscription_status?: string | null;
  plan_key?: string | null;
  price_id?: string | null;
  current_period_end?: number | null;
  cancel_at_period_end: boolean;
  is_active: boolean;
  last_event_id?: string | null;
  last_event_type?: string | null;
};

export type BillingPlansResponse = {
  provider: string;
  enabled: boolean;
  publishable_key?: string | null;
  plans: BillingPlan[];
};

export type BillingStatusResponse = BillingPlansResponse & {
  state?: BillingState | null;
};

export type CheckoutSessionResponse = {
  session_id: string;
  checkout_url: string;
  customer_id: string;
  plan_key: string;
  price_id: string;
};

export type PortalSessionResponse = {
  customer_id: string;
  portal_url: string;
};
