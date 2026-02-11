/* ─── Domain types mirroring backend Pydantic schemas ─── */

export type StepType =
  | "thought"
  | "action"
  | "observation"
  | "plan"
  | "error"
  | "final";

export type TaskStatus = "pending" | "running" | "completed" | "failed";

export interface ToolCall {
  tool_name: string;
  tool_input: Record<string, unknown>;
}

export interface ToolResult {
  tool_name: string;
  output: unknown;
  error: string | null;
  execution_time_ms: number;
  success: boolean;
}

export interface ReasoningStep {
  step_number: number;
  step_type: StepType;
  content: string;
  tool_call: ToolCall | null;
  tool_result: ToolResult | null;
  timestamp: string;
}

export interface PlanStep {
  step_number: number;
  description: string;
  tool_hint: string | null;
}

export interface ExecutionPlan {
  goal: string;
  steps: PlanStep[];
  estimated_tool_count: number;
}

export interface TaskResponse {
  task_id: string;
  query: string;
  status: TaskStatus;
  plan: ExecutionPlan | null;
  steps: ReasoningStep[];
  final_answer: string;
  total_execution_time_ms: number;
  created_at: string;
}

export interface TaskSummary {
  task_id: string;
  query: string;
  status: TaskStatus;
  final_answer: string;
  created_at: string;
}
