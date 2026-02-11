"use client";

import { motion } from "framer-motion";
import { Sparkles, Clock, CheckCircle2, XCircle, Download } from "lucide-react";
import { cn, formatMs } from "@/lib/utils";
import type { TaskResponse } from "@/lib/types";

interface FinalAnswerProps {
  task: TaskResponse | null;
}

export function FinalAnswer({ task }: FinalAnswerProps) {
  if (!task || !task.final_answer) return null;

  const isCompleted = task.status === "completed";
  const hasBase64Image =
    task.final_answer.includes("data:image") ||
    task.final_answer.match(/^[A-Za-z0-9+/=]{100,}/);

  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.35 }}
      className={cn(
        "rounded-xl border p-5 mx-4 mb-4",
        isCompleted
          ? "border-emerald-500/40 bg-emerald-500/5"
          : "border-red-500/40 bg-red-500/5"
      )}
    >
      {/* Header */}
      <div className="flex items-center gap-2 mb-3">
        {isCompleted ? (
          <CheckCircle2 size={18} className="text-emerald-400" />
        ) : (
          <XCircle size={18} className="text-red-400" />
        )}
        <span className="font-semibold text-sm">
          {isCompleted ? "Task Completed" : "Task Failed"}
        </span>
        <span className="ml-auto flex items-center gap-1 text-xs text-muted-foreground">
          <Clock size={12} />
          {formatMs(task.total_execution_time_ms)}
        </span>
      </div>

      {/* Answer */}
      <div className="text-sm leading-relaxed whitespace-pre-wrap">
        {task.final_answer}
      </div>

      {/* Image preview if base64 detected */}
      {hasBase64Image && (
        <div className="mt-3">
          <img
            src={
              task.final_answer.startsWith("data:")
                ? task.final_answer
                : `data:image/png;base64,${task.final_answer}`
            }
            alt="Generated chart"
            className="rounded-lg border border-border max-w-full"
          />
        </div>
      )}

      {/* Download */}
      <div className="mt-3 flex gap-2">
        <button
          onClick={() => {
            const blob = new Blob([task.final_answer], { type: "text/plain" });
            const url = URL.createObjectURL(blob);
            const a = document.createElement("a");
            a.href = url;
            a.download = `neuropilot-${task.task_id.slice(0, 8)}.txt`;
            a.click();
            URL.revokeObjectURL(url);
          }}
          className={cn(
            "flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-medium",
            "bg-muted hover:bg-muted/80 transition-colors"
          )}
        >
          <Download size={13} />
          Download Result
        </button>
      </div>
    </motion.div>
  );
}
