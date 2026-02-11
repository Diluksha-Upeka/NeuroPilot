"use client";

import { motion, AnimatePresence } from "framer-motion";
import {
  Brain,
  Wrench,
  Eye,
  ListChecks,
  AlertTriangle,
  Sparkles,
} from "lucide-react";
import { cn, formatMs } from "@/lib/utils";
import type { ReasoningStep, StepType } from "@/lib/types";

/* ── Icon + colour mapping ──────────────────────────── */

const STEP_META: Record<StepType, { icon: React.ElementType; color: string; label: string }> = {
  thought:     { icon: Brain,          color: "text-blue-400",    label: "Thought" },
  action:      { icon: Wrench,         color: "text-amber-400",   label: "Action" },
  observation: { icon: Eye,            color: "text-purple-400",  label: "Observation" },
  plan:        { icon: ListChecks,     color: "text-cyan-400",    label: "Plan" },
  error:       { icon: AlertTriangle,  color: "text-red-400",     label: "Error" },
  final:       { icon: Sparkles,       color: "text-emerald-400", label: "Final Answer" },
};

interface ReasoningTraceProps {
  steps: ReasoningStep[];
  isRunning: boolean;
}

export function ReasoningTrace({ steps, isRunning }: ReasoningTraceProps) {
  return (
    <div className="flex h-full flex-col">
      {/* Header */}
      <div className="flex items-center gap-2 border-b border-border px-4 py-3">
        <Brain size={16} className="text-primary" />
        <h2 className="text-sm font-semibold tracking-wide uppercase text-muted-foreground">
          Reasoning Trace
        </h2>
        {isRunning && (
          <span className="ml-auto flex items-center gap-1.5 text-xs text-primary">
            <span className="h-1.5 w-1.5 rounded-full bg-primary animate-pulse" />
            Processing
          </span>
        )}
      </div>

      {/* Steps */}
      <div className="flex-1 overflow-y-auto px-4 py-3 space-y-3">
        {steps.length === 0 && !isRunning && (
          <div className="flex h-full items-center justify-center text-muted-foreground text-sm">
            Submit a task to see reasoning steps
          </div>
        )}

        <AnimatePresence initial={false}>
          {steps.map((step, idx) => {
            const meta = STEP_META[step.step_type] ?? STEP_META.thought;
            const Icon = meta.icon;
            const isLast = idx === steps.length - 1;

            return (
              <motion.div
                key={`${step.step_number}-${step.step_type}`}
                initial={{ opacity: 0, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0 }}
                transition={{ duration: 0.25 }}
                className={cn(
                  "rounded-xl border bg-card p-4",
                  isLast && isRunning && "pulse-glow border-primary/40",
                  step.step_type === "final" && "border-emerald-500/40 bg-emerald-500/5"
                )}
              >
                {/* Badge row */}
                <div className="flex items-center gap-2 mb-2">
                  <Icon size={14} className={meta.color} />
                  <span className={cn("text-xs font-semibold uppercase tracking-wider", meta.color)}>
                    {meta.label}
                  </span>
                  <span className="text-[10px] text-muted-foreground ml-auto">
                    Step {step.step_number}
                    {step.tool_result?.execution_time_ms
                      ? ` · ${formatMs(step.tool_result.execution_time_ms)}`
                      : ""}
                  </span>
                </div>

                {/* Content */}
                <p className="text-sm leading-relaxed whitespace-pre-wrap">
                  {step.content}
                </p>

                {/* Tool call detail */}
                {step.tool_call && (
                  <div className="mt-2 rounded-lg bg-muted/50 px-3 py-2 text-xs font-mono">
                    <span className="text-amber-400">{step.tool_call.tool_name}</span>
                    <span className="text-muted-foreground ml-1">
                      ({JSON.stringify(step.tool_call.tool_input)})
                    </span>
                  </div>
                )}
              </motion.div>
            );
          })}
        </AnimatePresence>

        {/* Typing indicator */}
        {isRunning && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="flex items-center gap-2 px-1 text-sm text-muted-foreground cursor-blink"
          >
            Agent is thinking
          </motion.div>
        )}
      </div>
    </div>
  );
}
