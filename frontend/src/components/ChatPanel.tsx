"use client";

import { useState, type FormEvent } from "react";
import { motion } from "framer-motion";
import {
  Send,
  Loader2,
  History,
  ChevronRight,
} from "lucide-react";
import { cn, truncate } from "@/lib/utils";
import type { TaskSummary } from "@/lib/types";

interface ChatPanelProps {
  onSubmit: (query: string) => void;
  isLoading: boolean;
  history: TaskSummary[];
  onSelectTask: (taskId: string) => void;
}

export function ChatPanel({
  onSubmit,
  isLoading,
  history,
  onSelectTask,
}: ChatPanelProps) {
  const [input, setInput] = useState("");

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    const q = input.trim();
    if (!q || isLoading) return;
    onSubmit(q);
    setInput("");
  };

  return (
    <div className="flex h-full flex-col">
      {/* ── Header ─────────────────────────────────── */}
      <div className="flex items-center gap-2 border-b border-border px-4 py-3">
        <div className="h-2 w-2 rounded-full bg-emerald-400 animate-pulse" />
        <h2 className="text-sm font-semibold tracking-wide uppercase text-muted-foreground">
          NeuroPilot
        </h2>
      </div>

      {/* ── History ─────────────────────────────────── */}
      <div className="flex-1 overflow-y-auto px-3 py-3 space-y-1">
        {history.length === 0 && (
          <div className="flex flex-col items-center justify-center h-full text-muted-foreground text-sm gap-2">
            <History size={28} strokeWidth={1.5} />
            <p>No tasks yet</p>
          </div>
        )}
        {history.map((task) => (
          <motion.button
            key={task.task_id}
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            whileHover={{ x: 4 }}
            onClick={() => onSelectTask(task.task_id)}
            className={cn(
              "w-full text-left rounded-lg px-3 py-2.5 text-sm transition-colors",
              "hover:bg-accent group flex items-center gap-2"
            )}
          >
            <div className="flex-1 min-w-0">
              <p className="truncate font-medium text-foreground">
                {truncate(task.query, 48)}
              </p>
              <p className="text-xs text-muted-foreground mt-0.5">
                {task.status === "completed" ? "✓" : "✗"}{" "}
                {new Date(task.created_at).toLocaleString()}
              </p>
            </div>
            <ChevronRight
              size={14}
              className="text-muted-foreground opacity-0 group-hover:opacity-100 transition-opacity"
            />
          </motion.button>
        ))}
      </div>

      {/* ── Input ──────────────────────────────────── */}
      <form
        onSubmit={handleSubmit}
        className="border-t border-border p-3"
      >
        <div className="relative">
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter" && !e.shiftKey) {
                e.preventDefault();
                handleSubmit(e);
              }
            }}
            placeholder="Describe your task…"
            rows={3}
            disabled={isLoading}
            className={cn(
              "w-full resize-none rounded-xl bg-card px-4 py-3 pr-12 text-sm",
              "border border-border focus:border-primary focus:ring-1 focus:ring-primary",
              "placeholder:text-muted-foreground outline-none transition-colors",
              "disabled:opacity-50"
            )}
          />
          <button
            type="submit"
            disabled={isLoading || !input.trim()}
            className={cn(
              "absolute right-2 bottom-2 rounded-lg p-2 transition-colors",
              "text-primary hover:bg-primary/10 disabled:opacity-30"
            )}
          >
            {isLoading ? (
              <Loader2 size={18} className="animate-spin" />
            ) : (
              <Send size={18} />
            )}
          </button>
        </div>
      </form>
    </div>
  );
}
