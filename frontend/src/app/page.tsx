"use client";

import { useState, useEffect, useCallback } from "react";
import { motion } from "framer-motion";
import { Cpu } from "lucide-react";

import { ChatPanel } from "@/components/ChatPanel";
import { ReasoningTrace } from "@/components/ReasoningTrace";
import { ToolLogs } from "@/components/ToolLogs";
import { FinalAnswer } from "@/components/FinalAnswer";
import { ProgressBar } from "@/components/ProgressBar";

import { submitTask, getTask, listTasks } from "@/lib/api";
import type { TaskResponse, TaskSummary, ReasoningStep } from "@/lib/types";

export default function DashboardPage() {
  /* ── state ──────────────────────────────────────────── */
  const [isLoading, setIsLoading] = useState(false);
  const [currentTask, setCurrentTask] = useState<TaskResponse | null>(null);
  const [steps, setSteps] = useState<ReasoningStep[]>([]);
  const [history, setHistory] = useState<TaskSummary[]>([]);

  /* ── load history on mount ──────────────────────────── */
  useEffect(() => {
    listTasks(30)
      .then(setHistory)
      .catch(() => {}); // graceful if backend is down
  }, []);

  /* ── submit a new task ──────────────────────────────── */
  const handleSubmit = useCallback(async (query: string) => {
    setIsLoading(true);
    setSteps([]);
    setCurrentTask(null);

    try {
      const result = await submitTask(query);
      setCurrentTask(result);
      setSteps(result.steps);

      // Refresh history
      listTasks(30).then(setHistory).catch(() => {});
    } catch (err) {
      console.error("Task failed:", err);
      setCurrentTask({
        task_id: "error",
        query,
        status: "failed",
        plan: null,
        steps: [],
        final_answer: err instanceof Error ? err.message : "Unknown error",
        total_execution_time_ms: 0,
        created_at: new Date().toISOString(),
      });
    } finally {
      setIsLoading(false);
    }
  }, []);

  /* ── load a past task ───────────────────────────────── */
  const handleSelectTask = useCallback(async (taskId: string) => {
    try {
      const result = await getTask(taskId);
      setCurrentTask(result);
      setSteps(result.steps);
    } catch {
      console.error("Failed to load task");
    }
  }, []);

  const maxSteps = currentTask?.plan?.estimated_tool_count
    ? currentTask.plan.estimated_tool_count * 2 + 2
    : 15;

  /* ── render ─────────────────────────────────────────── */
  return (
    <div className="flex h-screen flex-col overflow-hidden">
      {/* ── Top bar ──────────────────────────────────── */}
      <header className="flex items-center gap-3 border-b border-border px-6 py-3">
        <motion.div
          animate={{ rotate: isLoading ? 360 : 0 }}
          transition={{ duration: 2, repeat: isLoading ? Infinity : 0, ease: "linear" }}
        >
          <Cpu size={22} className="text-primary" />
        </motion.div>
        <h1 className="text-lg font-bold tracking-tight">NeuroPilot</h1>
        <span className="text-xs text-muted-foreground">
          Autonomous Multi-Tool AI Agent
        </span>
      </header>

      {/* ── Main grid ────────────────────────────────── */}
      <div className="flex flex-1 overflow-hidden">
        {/* Left panel – Chat + History */}
        <aside className="w-80 flex-shrink-0 border-r border-border overflow-hidden">
          <ChatPanel
            onSubmit={handleSubmit}
            isLoading={isLoading}
            history={history}
            onSelectTask={handleSelectTask}
          />
        </aside>

        {/* Center – Reasoning trace + Final answer */}
        <main className="flex flex-1 flex-col overflow-hidden">
          <ProgressBar
            current={steps.length}
            max={maxSteps}
            isRunning={isLoading}
          />

          <div className="flex-1 overflow-hidden">
            <ReasoningTrace steps={steps} isRunning={isLoading} />
          </div>

          <FinalAnswer task={currentTask} />
        </main>

        {/* Right panel – Tool logs */}
        <aside className="w-96 flex-shrink-0 border-l border-border overflow-hidden">
          <ToolLogs steps={steps} />
        </aside>
      </div>
    </div>
  );
}
