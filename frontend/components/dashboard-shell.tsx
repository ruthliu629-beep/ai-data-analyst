"use client";

import { useEffect, useState, useTransition } from "react";

import { analyzeCsv, createCheckoutSession, createPortalSession, fetchBillingPlans, fetchBillingStatus } from "@/lib/api";
import type { AnalysisResponse, BillingPlan, BillingState } from "@/lib/types";
import { ChartCard } from "@/components/chart-card";

const DEFAULT_USER_ID = "demo_user_001";
const DEFAULT_EMAIL = "demo@example.com";

export function DashboardShell() {
  const [file, setFile] = useState<File | null>(null);
  const [question, setQuestion] = useState(
    "Which segment performs best and what should we do next?",
  );
  const [userId, setUserId] = useState(DEFAULT_USER_ID);
  const [email, setEmail] = useState(DEFAULT_EMAIL);
  const [analysis, setAnalysis] = useState<AnalysisResponse | null>(null);
  const [plans, setPlans] = useState<BillingPlan[]>([]);
  const [billingState, setBillingState] = useState<BillingState | null>(null);
  const [billingEnabled, setBillingEnabled] = useState(false);
  const [errorMessage, setErrorMessage] = useState("");
  const [isPending, startTransition] = useTransition();

  useEffect(() => {
    startTransition(async () => {
      try {
        const plansResponse = await fetchBillingPlans();
        setPlans(plansResponse.plans);
        setBillingEnabled(plansResponse.enabled);
      } catch (error) {
        setErrorMessage(
          error instanceof Error ? error.message : "Unable to load billing plans.",
        );
      }
    });
  }, []);

  useEffect(() => {
    const trimmedUserId = userId.trim();
    if (!trimmedUserId) {
      return;
    }

    startTransition(async () => {
      try {
        const status = await fetchBillingStatus(trimmedUserId);
        setBillingState(status.state ?? null);
      } catch {
        setBillingState(null);
      }
    });
  }, [userId]);

  function handleAnalyzeSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (!file) {
      setErrorMessage("Please select a CSV file before starting analysis.");
      return;
    }

    setErrorMessage("");

    startTransition(async () => {
      try {
        const result = await analyzeCsv(file, question);
        setAnalysis(result);
      } catch (error) {
        setErrorMessage(
          error instanceof Error ? error.message : "Analysis request failed.",
        );
      }
    });
  }

  function handleCheckout(planKey: string) {
    setErrorMessage("");

    startTransition(async () => {
      try {
        const session = await createCheckoutSession({
          userId: userId.trim(),
          email: email.trim(),
          planKey,
        });
        window.location.href = session.checkout_url;
      } catch (error) {
        setErrorMessage(
          error instanceof Error ? error.message : "Unable to create checkout session.",
        );
      }
    });
  }

  function handlePortal() {
    setErrorMessage("");

    startTransition(async () => {
      try {
        const session = await createPortalSession({
          userId: userId.trim(),
        });
        window.location.href = session.portal_url;
      } catch (error) {
        setErrorMessage(
          error instanceof Error ? error.message : "Unable to open billing portal.",
        );
      }
    });
  }

  return (
    <main className="min-h-screen bg-[radial-gradient(circle_at_top_left,_rgba(249,115,22,0.18),_transparent_28%),radial-gradient(circle_at_top_right,_rgba(15,118,110,0.16),_transparent_32%),linear-gradient(180deg,#fffaf5_0%,#f6f3ee_55%,#f4f1eb_100%)] px-4 py-10 text-stone-900 sm:px-6 lg:px-8">
      <div className="mx-auto flex w-full max-w-7xl flex-col gap-8">
        <section className="overflow-hidden rounded-[2rem] border border-stone-200/80 bg-white/80 p-8 shadow-[0_30px_80px_rgba(28,25,23,0.12)] backdrop-blur xl:p-10">
          <div className="grid gap-8 lg:grid-cols-[1.4fr_0.9fr]">
            <div className="space-y-6">
              <div className="flex flex-wrap gap-3">
                <span className="rounded-full bg-orange-100 px-4 py-1 text-xs font-semibold uppercase tracking-[0.2em] text-orange-700">
                  AI Data Analyst SaaS
                </span>
                <span className="rounded-full bg-teal-100 px-4 py-1 text-xs font-semibold uppercase tracking-[0.2em] text-teal-700">
                  Next.js + FastAPI + Stripe
                </span>
              </div>
              <div className="space-y-4">
                <h1 className="max-w-3xl font-[family-name:var(--font-space-grotesk)] text-4xl font-semibold tracking-tight text-stone-950 sm:text-5xl lg:text-6xl">
                  Upload a CSV, ask a business question, and turn it into charts,
                  insights, and monetized analytics.
                </h1>
                <p className="max-w-2xl text-base leading-8 text-stone-600 sm:text-lg">
                  This workspace is now split into backend, frontend, and DevOps
                  tracks. The frontend below already talks to the FastAPI analysis
                  and Stripe billing endpoints.
                </p>
              </div>
              <div className="grid gap-4 md:grid-cols-3">
                <StatCard
                  label="Backend APIs"
                  value="Analysis + Billing"
                  hint="Structured JSON responses"
                />
                <StatCard
                  label="Frontend Scope"
                  value="Upload + ECharts"
                  hint="Checkout and portal entry"
                />
                <StatCard
                  label="DevOps Scope"
                  value="Docker + CI"
                  hint="Compose and GitHub Actions"
                />
              </div>
            </div>

            <aside className="rounded-[1.75rem] bg-stone-950 p-6 text-stone-50 shadow-[0_18px_50px_rgba(28,25,23,0.25)]">
              <p className="text-sm uppercase tracking-[0.22em] text-stone-400">
                Team Split
              </p>
              <div className="mt-5 space-y-4">
                <RoleItem
                  title="Backend Engineer"
                  body="Own FastAPI, pandas analysis, usage limit logic, Supabase persistence, and LLM orchestration."
                />
                <RoleItem
                  title="Frontend Engineer"
                  body="Own upload flow, results dashboard, ECharts views, auth UI, and Stripe checkout UX."
                />
                <RoleItem
                  title="DevOps Engineer"
                  body="Own Docker, CI/CD, secret management, deployment, observability, and webhook reliability."
                />
              </div>
              <p className="mt-6 rounded-2xl border border-white/10 bg-white/5 p-4 text-sm leading-7 text-stone-300">
                Detailed role checklists live under <code>docs/roles/</code>.
              </p>
            </aside>
          </div>
        </section>

        <section className="grid gap-8 xl:grid-cols-[1.15fr_0.85fr]">
          <div className="rounded-[2rem] border border-stone-200 bg-white p-6 shadow-[0_18px_50px_rgba(28,25,23,0.08)]">
            <div className="mb-6 flex items-center justify-between gap-4">
              <div>
                <p className="text-sm font-medium uppercase tracking-[0.24em] text-stone-400">
                  Analysis Workspace
                </p>
                <h2 className="font-[family-name:var(--font-space-grotesk)] text-2xl font-semibold text-stone-950">
                  Run CSV analysis
                </h2>
              </div>
              <span className="rounded-full bg-stone-100 px-4 py-1 text-xs font-semibold uppercase tracking-[0.16em] text-stone-500">
                API {process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1"}
              </span>
            </div>

            <form className="space-y-5" onSubmit={handleAnalyzeSubmit}>
              <div className="grid gap-4 md:grid-cols-2">
                <Field label="Demo user id">
                  <input
                    value={userId}
                    onChange={(event) => {
                      const nextValue = event.target.value;
                      setUserId(nextValue);
                      if (!nextValue.trim()) {
                        setBillingState(null);
                      }
                    }}
                    className="w-full rounded-2xl border border-stone-200 bg-stone-50 px-4 py-3 text-sm text-stone-900 outline-none transition focus:border-orange-400 focus:bg-white"
                    placeholder="demo_user_001"
                  />
                </Field>
                <Field label="Demo billing email">
                  <input
                    value={email}
                    onChange={(event) => setEmail(event.target.value)}
                    className="w-full rounded-2xl border border-stone-200 bg-stone-50 px-4 py-3 text-sm text-stone-900 outline-none transition focus:border-orange-400 focus:bg-white"
                    placeholder="demo@example.com"
                    type="email"
                  />
                </Field>
              </div>

              <Field label="CSV file">
                <input
                  type="file"
                  accept=".csv"
                  onChange={(event) => setFile(event.target.files?.[0] ?? null)}
                  className="block w-full rounded-2xl border border-dashed border-stone-300 bg-stone-50 px-4 py-5 text-sm text-stone-600 file:mr-4 file:rounded-full file:border-0 file:bg-orange-500 file:px-4 file:py-2 file:text-sm file:font-semibold file:text-white"
                />
              </Field>

              <Field label="Business question">
                <textarea
                  value={question}
                  onChange={(event) => setQuestion(event.target.value)}
                  className="min-h-32 w-full rounded-2xl border border-stone-200 bg-stone-50 px-4 py-3 text-sm leading-7 text-stone-900 outline-none transition focus:border-orange-400 focus:bg-white"
                  placeholder="Which region performs best, what trends matter, and what should we do next?"
                />
              </Field>

              <div className="flex flex-wrap gap-3">
                <button
                  type="submit"
                  disabled={isPending}
                  className="rounded-full bg-stone-950 px-6 py-3 text-sm font-semibold text-white transition hover:bg-orange-600 disabled:cursor-not-allowed disabled:bg-stone-400"
                >
                  {isPending ? "Analyzing..." : "Analyze CSV"}
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setQuestion(
                      "Which product group or customer segment should receive the next growth investment?",
                    );
                  }}
                  className="rounded-full border border-stone-300 px-6 py-3 text-sm font-semibold text-stone-700 transition hover:border-stone-950 hover:text-stone-950"
                >
                  Use another prompt
                </button>
              </div>
            </form>

            {errorMessage ? (
              <div className="mt-5 rounded-2xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
                {errorMessage}
              </div>
            ) : null}

            {analysis ? (
              <div className="mt-8 space-y-6">
                <div className="rounded-[1.75rem] bg-stone-950 p-6 text-stone-50">
                  <p className="text-sm uppercase tracking-[0.22em] text-stone-400">
                    Summary
                  </p>
                  <p className="mt-3 text-base leading-8 text-stone-100">
                    {analysis.summary}
                  </p>
                </div>

                <div className="grid gap-5 lg:grid-cols-2">
                  <ListCard title="Insights" items={analysis.insights} />
                  <ListCard title="Suggestions" items={analysis.suggestions} />
                </div>

                <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-4">
                  <MetricChip label="Rows" value={String(analysis.dataset.rows)} />
                  <MetricChip
                    label="Columns"
                    value={String(analysis.dataset.columns)}
                  />
                  <MetricChip
                    label="Numeric"
                    value={String(analysis.dataset.numeric_columns.length)}
                  />
                  <MetricChip
                    label="Datetime"
                    value={String(analysis.dataset.datetime_columns.length)}
                  />
                </div>

                <div className="grid gap-5 xl:grid-cols-3">
                  {analysis.charts.map((chart) => (
                    <ChartCard key={chart.title} chart={chart} />
                  ))}
                </div>

                <div className="grid gap-5 xl:grid-cols-[0.9fr_1.1fr]">
                  <div className="rounded-3xl border border-stone-200 bg-stone-50 p-5">
                    <p className="text-sm font-medium uppercase tracking-[0.22em] text-stone-400">
                      Columns
                    </p>
                    <div className="mt-4 flex flex-wrap gap-2">
                      {analysis.dataset.column_names.map((column) => (
                        <span
                          key={column}
                          className="rounded-full bg-white px-3 py-2 text-sm text-stone-700 shadow-sm"
                        >
                          {column}
                        </span>
                      ))}
                    </div>
                  </div>

                  <div className="rounded-3xl border border-stone-200 bg-stone-50 p-5">
                    <p className="text-sm font-medium uppercase tracking-[0.22em] text-stone-400">
                      Preview
                    </p>
                    <div className="mt-4 overflow-x-auto">
                      <table className="min-w-full border-separate border-spacing-y-2 text-left text-sm text-stone-700">
                        <thead>
                          <tr>
                            {analysis.dataset.column_names.map((column) => (
                              <th
                                key={column}
                                className="px-3 py-2 text-xs font-semibold uppercase tracking-[0.16em] text-stone-400"
                              >
                                {column}
                              </th>
                            ))}
                          </tr>
                        </thead>
                        <tbody>
                          {analysis.dataset.preview.map((row, index) => (
                            <tr key={`${index}-${analysis.dataset.filename}`}>
                              {analysis.dataset.column_names.map((column) => (
                                <td
                                  key={`${index}-${column}`}
                                  className="rounded-xl bg-white px-3 py-3"
                                >
                                  {String(row[column] ?? "-")}
                                </td>
                              ))}
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </div>
                </div>
              </div>
            ) : (
              <div className="mt-8 rounded-[1.75rem] border border-dashed border-stone-300 bg-stone-50 px-6 py-10 text-center text-sm leading-7 text-stone-500">
                Upload a CSV to populate the analysis dashboard, preview table, and
                ECharts visualizations.
              </div>
            )}
          </div>

          <div className="space-y-8">
            <section className="rounded-[2rem] border border-stone-200 bg-white p-6 shadow-[0_18px_50px_rgba(28,25,23,0.08)]">
              <div className="flex items-start justify-between gap-4">
                <div>
                  <p className="text-sm font-medium uppercase tracking-[0.24em] text-stone-400">
                    Billing
                  </p>
                  <h2 className="font-[family-name:var(--font-space-grotesk)] text-2xl font-semibold text-stone-950">
                    Stripe subscription flow
                  </h2>
                </div>
                <span
                  className={`rounded-full px-3 py-1 text-xs font-semibold uppercase tracking-[0.16em] ${
                    billingEnabled
                      ? "bg-teal-100 text-teal-700"
                      : "bg-stone-100 text-stone-500"
                  }`}
                >
                  {billingEnabled ? "Configured" : "Needs Stripe env"}
                </span>
              </div>

              <div className="mt-5 rounded-2xl bg-stone-50 p-4 text-sm leading-7 text-stone-600">
                {billingState?.is_active
                  ? `Current plan: ${billingState.plan_key} (${billingState.subscription_status})`
                  : "No active subscription is linked to this demo user yet."}
              </div>

              <div className="mt-5 space-y-4">
                {plans.length > 0 ? (
                  plans.map((plan) => (
                    <div
                      key={plan.key}
                      className="rounded-3xl border border-stone-200 bg-stone-50 p-5"
                    >
                      <div className="flex items-center justify-between gap-4">
                        <div>
                          <h3 className="text-lg font-semibold text-stone-950">
                            {plan.name}
                          </h3>
                          <p className="mt-1 text-sm text-stone-600">
                            {plan.description}
                          </p>
                        </div>
                        <span className="rounded-full bg-white px-3 py-1 text-xs font-semibold uppercase tracking-[0.16em] text-stone-500">
                          {plan.interval}
                        </span>
                      </div>
                      <div className="mt-4 flex flex-wrap gap-2">
                        {plan.features.map((feature) => (
                          <span
                            key={feature}
                            className="rounded-full bg-white px-3 py-2 text-xs font-medium text-stone-600"
                          >
                            {feature}
                          </span>
                        ))}
                      </div>
                      <div className="mt-5 flex flex-wrap gap-3">
                        <button
                          type="button"
                          disabled={!billingEnabled || isPending}
                          onClick={() => handleCheckout(plan.key)}
                          className="rounded-full bg-orange-500 px-5 py-3 text-sm font-semibold text-white transition hover:bg-orange-600 disabled:cursor-not-allowed disabled:bg-stone-300"
                        >
                          Start {plan.name}
                        </button>
                        <button
                          type="button"
                          disabled={!billingState?.customer_id || isPending}
                          onClick={handlePortal}
                          className="rounded-full border border-stone-300 px-5 py-3 text-sm font-semibold text-stone-700 transition hover:border-stone-950 hover:text-stone-950 disabled:cursor-not-allowed disabled:border-stone-200 disabled:text-stone-400"
                        >
                          Manage billing
                        </button>
                      </div>
                    </div>
                  ))
                ) : (
                  <div className="rounded-3xl border border-dashed border-stone-300 bg-stone-50 px-5 py-8 text-sm leading-7 text-stone-500">
                    Add Stripe price IDs to `backend/.env` to activate subscription
                    plans in the UI.
                  </div>
                )}
              </div>
            </section>

            <section className="rounded-[2rem] border border-stone-200 bg-white p-6 shadow-[0_18px_50px_rgba(28,25,23,0.08)]">
              <p className="text-sm font-medium uppercase tracking-[0.24em] text-stone-400">
                Role handoff
              </p>
              <div className="mt-5 space-y-4">
                <TaskBlock
                  title="Backend engineer"
                  items={[
                    "Connect Supabase user, billing, usage, and analysis history tables.",
                    "Add OpenAI or Claude orchestration on top of the pandas profile.",
                    "Enforce the free-tier limit of 3 analyses per day.",
                  ]}
                />
                <TaskBlock
                  title="Frontend engineer"
                  items={[
                    "Swap demo identity inputs for real Google login state.",
                    "Build analysis history and saved result views.",
                    "Add polished billing success and cancel routes.",
                  ]}
                />
                <TaskBlock
                  title="DevOps engineer"
                  items={[
                    "Provision production secrets and deployment targets.",
                    "Wire CI to protected branches and preview deployments.",
                    "Add monitoring and webhook reliability alerts.",
                  ]}
                />
              </div>
            </section>
          </div>
        </section>
      </div>
    </main>
  );
}

function StatCard({
  label,
  value,
  hint,
}: {
  label: string;
  value: string;
  hint: string;
}) {
  return (
    <div className="rounded-[1.5rem] border border-stone-200 bg-stone-50 p-5">
      <p className="text-xs font-semibold uppercase tracking-[0.18em] text-stone-400">
        {label}
      </p>
      <p className="mt-3 text-xl font-semibold text-stone-950">{value}</p>
      <p className="mt-2 text-sm leading-6 text-stone-500">{hint}</p>
    </div>
  );
}

function RoleItem({ title, body }: { title: string; body: string }) {
  return (
    <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
      <h3 className="text-base font-semibold text-white">{title}</h3>
      <p className="mt-2 text-sm leading-7 text-stone-300">{body}</p>
    </div>
  );
}

function Field({
  label,
  children,
}: {
  label: string;
  children: React.ReactNode;
}) {
  return (
    <label className="block">
      <span className="mb-2 block text-sm font-semibold text-stone-700">
        {label}
      </span>
      {children}
    </label>
  );
}

function ListCard({ title, items }: { title: string; items: string[] }) {
  return (
    <div className="rounded-3xl border border-stone-200 bg-stone-50 p-5">
      <p className="text-sm font-medium uppercase tracking-[0.22em] text-stone-400">
        {title}
      </p>
      <div className="mt-4 space-y-3">
        {items.map((item) => (
          <div
            key={item}
            className="rounded-2xl bg-white px-4 py-4 text-sm leading-7 text-stone-700"
          >
            {item}
          </div>
        ))}
      </div>
    </div>
  );
}

function MetricChip({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-3xl border border-stone-200 bg-stone-50 p-5">
      <p className="text-xs font-semibold uppercase tracking-[0.18em] text-stone-400">
        {label}
      </p>
      <p className="mt-3 text-2xl font-semibold text-stone-950">{value}</p>
    </div>
  );
}

function TaskBlock({ title, items }: { title: string; items: string[] }) {
  return (
    <div className="rounded-3xl border border-stone-200 bg-stone-50 p-5">
      <h3 className="text-base font-semibold text-stone-950">{title}</h3>
      <div className="mt-4 space-y-3">
        {items.map((item) => (
          <div
            key={item}
            className="rounded-2xl bg-white px-4 py-3 text-sm leading-7 text-stone-700"
          >
            {item}
          </div>
        ))}
      </div>
    </div>
  );
}
