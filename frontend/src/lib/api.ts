import type { TaskResponse, TaskSummary } from "@/lib/types";

const BASE = "/api";

class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message);
    this.name = "ApiError";
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!res.ok) {
    const body = await res.text().catch(() => "");
    throw new ApiError(res.status, body || res.statusText);
  }
  return res.json() as Promise<T>;
}

/* ─── Endpoints ──────────────────────────────────────── */

export async function submitTask(query: string): Promise<TaskResponse> {
  return request<TaskResponse>("/task", {
    method: "POST",
    body: JSON.stringify({ query }),
  });
}

export async function getTask(taskId: string): Promise<TaskResponse> {
  return request<TaskResponse>(`/task/${taskId}`);
}

export async function listTasks(limit = 50): Promise<TaskSummary[]> {
  return request<TaskSummary[]>(`/tasks?limit=${limit}`);
}
