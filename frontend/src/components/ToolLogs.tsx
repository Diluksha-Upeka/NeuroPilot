"use client";

import { motion, AnimatePresence } from "framer-motion";
import { Terminal, CheckCircle2, XCircle, Clock } from "lucide-react";
import { cn, formatMs } from "@/lib/utils";
import type { ReasoningStep } from "@/lib/types";

interface ToolLogsProps {
  steps: ReasoningStep[];
}

export function ToolLogs({ steps }: ToolLogsProps) {
  const toolSteps = steps.filter((s) => s.tool_result);

  return (
    <div className="flex h-full flex-col">
      {/* Header */}
      <div className="flex items-center gap-2 border-b border-border px-4 py-3">
        <Terminal size={16} className="text-amber-400" />
        <h2 className="text-sm font-semibold tracking-wide uppercase text-muted-foreground">
          Tool Execution Logs
        </h2>
        {toolSteps.length > 0 && (
          <span className="ml-auto rounded-full bg-muted px-2 py-0.5 text-[10px] font-medium text-muted-foreground">
            {toolSteps.length} call{toolSteps.length !== 1 ? "s" : ""}
          </span>
        )}
      </div>

      {/* Logs */}
      <div className="flex-1 overflow-y-auto px-4 py-3 space-y-2">
        {toolSteps.length === 0 && (
          <div className="flex h-full items-center justify-center text-muted-foreground text-sm">
            No tool executions yet
          </div>
        )}

        <AnimatePresence initial={false}>
          {toolSteps.map((step) => {
            const tr = step.tool_result!;
            return (
              <motion.div
                key={step.step_number}
                initial={{ opacity: 0, y: 8 }}
                animate={{ opacity: 1, y: 0 }}
                className={cn(
                  "rounded-lg border bg-card px-4 py-3 font-mono text-xs",
                  tr.success ? "border-border" : "border-red-500/30"
                )}
              >
                <div className="flex items-center gap-2 mb-1.5">
                  {tr.success ? (
                    <CheckCircle2 size={13} className="text-emerald-400" />
                  ) : (
                    <XCircle size={13} className="text-red-400" />
                  )}
                  <span className="font-semibold text-foreground">
                    {tr.tool_name}
                  </span>

                  <span className="ml-auto flex items-center gap-1 text-muted-foreground">
                    <Clock size={11} />
                    {formatMs(tr.execution_time_ms)}
                  </span>
                </div>

                {/* Input */}
                {step.tool_call && (
                  <div className="text-muted-foreground mb-1 truncate">
                    <span className="text-blue-400 mr-1">▸ input:</span>
                    {JSON.stringify(step.tool_call.tool_input)}
                  </div>
                )}

                {/* Output */}
                <div className={cn("whitespace-pre-wrap break-all", tr.success ? "text-foreground" : "text-red-400")}>
                  <span className="text-emerald-400 mr-1">▸ output:</span>
                  {tr.success
                    ? String(tr.output).slice(0, 500)
                    : tr.error}
                </div>
              </motion.div>
            );
          })}
        </AnimatePresence>
      </div>
    </div>
  );
}
