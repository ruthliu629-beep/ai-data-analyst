import type {
  AnalysisResponse,
  ApiErrorResponse,
  ApiResponse,
  BillingPlansResponse,
  BillingStatusResponse,
  CheckoutSessionResponse,
  PortalSessionResponse,
} from "@/lib/types";

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

async function parseResponse<T>(response: Response): Promise<T> {
  const payload = (await response.json()) as ApiResponse<T> | ApiErrorResponse;

  if (!response.ok) {
    const detailValue = (payload as ApiErrorResponse).detail;
    const detail =
      typeof detailValue === "string"
        ? detailValue
        : Array.isArray(detailValue)
          ? JSON.stringify(detailValue)
          : "Request failed.";
    throw new Error(detail);
  }

  return (payload as ApiResponse<T>).data;
}

export async function analyzeCsv(
  file: File,
  question: string,
): Promise<AnalysisResponse> {
  const formData = new FormData();
  formData.append("file", file);
  if (question.trim()) {
    formData.append("question", question.trim());
  }

  const response = await fetch(`${API_BASE_URL}/analysis`, {
    method: "POST",
    body: formData,
  });

  return parseResponse<AnalysisResponse>(response);
}

export async function fetchBillingPlans(): Promise<BillingPlansResponse> {
  const response = await fetch(`${API_BASE_URL}/billing/plans`, {
    cache: "no-store",
  });
  return parseResponse<BillingPlansResponse>(response);
}

export async function fetchBillingStatus(
  userId: string,
): Promise<BillingStatusResponse> {
  const response = await fetch(
    `${API_BASE_URL}/billing/status?user_id=${encodeURIComponent(userId)}`,
    { cache: "no-store" },
  );
  return parseResponse<BillingStatusResponse>(response);
}

export async function createCheckoutSession(input: {
  userId: string;
  email: string;
  planKey: string;
}): Promise<CheckoutSessionResponse> {
  const response = await fetch(`${API_BASE_URL}/billing/checkout-session`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      user_id: input.userId,
      email: input.email,
      plan_key: input.planKey,
    }),
  });

  return parseResponse<CheckoutSessionResponse>(response);
}

export async function createPortalSession(input: {
  userId: string;
}): Promise<PortalSessionResponse> {
  const response = await fetch(`${API_BASE_URL}/billing/portal-session`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      user_id: input.userId,
    }),
  });

  return parseResponse<PortalSessionResponse>(response);
}
