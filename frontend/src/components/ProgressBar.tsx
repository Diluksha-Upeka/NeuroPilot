"use client";

import { motion } from "framer-motion";
import { cn } from "@/lib/utils";

interface ProgressBarProps {
  current: number;
  max: number;
  isRunning: boolean;
}

export function ProgressBar({ current, max, isRunning }: ProgressBarProps) {
  const pct = max > 0 ? Math.min((current / max) * 100, 100) : 0;

  return (
    <div className="px-4 py-2 border-b border-border">
      <div className="flex items-center justify-between text-[11px] text-muted-foreground mb-1">
        <span>
          {isRunning ? "Executing…" : current > 0 ? "Done" : "Idle"}
        </span>
        <span>
          {current} / {max} steps
        </span>
      </div>
      <div className="h-1 w-full rounded-full bg-muted overflow-hidden">
        <motion.div
          className={cn(
            "h-full rounded-full",
            isRunning ? "bg-primary" : "bg-emerald-500"
          )}
          initial={{ width: 0 }}
          animate={{ width: `${pct}%` }}
          transition={{ duration: 0.4, ease: "easeOut" }}
        />
      </div>
    </div>
  );
}
