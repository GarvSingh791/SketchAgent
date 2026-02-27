"use client";

/**
 * PipelineProgress — Four-stage vertical pipeline showing Vision → Architect → Generator → Deploy.
 * Displays waiting/running/complete states with Framer Motion animations, connecting line,
 * per-stage timers, total elapsed time, and brief result summaries per stage.
 */

import { motion } from "framer-motion";
import {
  AlertCircle,
  CheckCircle2,
  Circle,
  Loader2,
  RefreshCw,
  Search,
  Code2,
  Rocket,
  Layout,
} from "lucide-react";
import clsx from "clsx";
import { useCallback, useEffect, useRef, useState } from "react";
import type {
  VisionResult,
  ArchitectResult,
  GeneratorWSResult,
  DeployResult,
} from "@/lib/types";

export interface PipelineProgressProps {
  currentStep: string;
  stepStatus: string;
  visionResult: VisionResult | null;
  architectResult: ArchitectResult | null;
  generatorResult: GeneratorWSResult | null;
  deployResult: DeployResult | null;
  error: string | null;
  /** Called when user clicks Retry after an error. Resets to upload so user can re-upload. */
  onRetry?: () => void;
}

const STAGES = [
  { key: "vision", label: "Vision Agent", icon: Search },
  { key: "architect", label: "Architect Agent", icon: Layout },
  { key: "generator", label: "Code Generator", icon: Code2 },
  { key: "deploy", label: "Deploy", icon: Rocket },
] as const;

function getFailedStage(
  visionResult: VisionResult | null,
  architectResult: ArchitectResult | null,
  generatorResult: GeneratorWSResult | null
): string {
  if (!visionResult) return "vision";
  if (!architectResult) return "architect";
  if (!generatorResult) return "generator";
  return "deploy";
}

function getStageState(
  stageKey: string,
  currentStep: string,
  stepStatus: string,
  failedStage: string
): "waiting" | "running" | "complete" | "error" {
  const stepOrder = ["vision", "architect", "generator", "deploy"];
  const currentIdx = stepOrder.indexOf(currentStep);
  const stageIdx = stepOrder.indexOf(stageKey);

  if (currentStep === "error") {
    const failedIdx = stepOrder.indexOf(failedStage);
    if (stageIdx < failedIdx) return "complete";
    if (stageIdx === failedIdx) return "error";
    return "waiting";
  }

  if (stageIdx < currentIdx) return "complete";
  if (stageIdx === currentIdx) {
    if (stepStatus === "complete" || stepStatus === "done") return "complete";
    if (stepStatus === "failed") return "error";
    return "running";
  }
  return "waiting";
}

function getFileBreakdown(files: string[]): string {
  const counts: Record<string, number> = {};
  for (const p of files) {
    const ext = p.split(".").pop() || "other";
    counts[ext] = (counts[ext] || 0) + 1;
  }
  return Object.entries(counts)
    .map(([ext, n]) => `${n} .${ext}`)
    .join(", ");
}

export function PipelineProgress({
  currentStep,
  stepStatus,
  visionResult,
  architectResult,
  generatorResult,
  deployResult,
  error,
  onRetry,
}: PipelineProgressProps) {
  const failedStage = getFailedStage(visionResult, architectResult, generatorResult);
  const [stageDurations, setStageDurations] = useState<Record<string, number>>({});
  const [liveElapsed, setLiveElapsed] = useState(0);
  const [totalElapsed, setTotalElapsed] = useState<number | null>(null);
  const runningStageStartRef = useRef<number | null>(null);
  const totalStartRef = useRef<number | null>(null);
  const prevStepRef = useRef(currentStep);
  const prevStatusRef = useRef(stepStatus);

  const stepOrder = ["vision", "architect", "generator", "deploy"];

  useEffect(() => {
    const now = Date.now() / 1000;
    const isRunning = stepStatus === "running" && currentStep !== "error";
    const justCompleted =
      (stepStatus === "complete" || stepStatus === "done") && prevStatusRef.current === "running";

    if (isRunning) {
      if (!totalStartRef.current) totalStartRef.current = now;
      if (!runningStageStartRef.current || prevStepRef.current !== currentStep) {
        runningStageStartRef.current = now;
      }
    }

    if (justCompleted && prevStepRef.current) {
      const stage = prevStepRef.current;
      const start = runningStageStartRef.current ?? now;
      setStageDurations((d) => ({ ...d, [stage]: Math.round(now - start) }));
      runningStageStartRef.current = null;
    }

    if (currentStep === "complete" || currentStep === "error") {
      if (totalStartRef.current) {
        setTotalElapsed(Math.round(now - totalStartRef.current));
      }
    }

    prevStepRef.current = currentStep;
    prevStatusRef.current = stepStatus;
  }, [currentStep, stepStatus]);

  useEffect(() => {
    if (currentStep === "error" || currentStep === "complete") return;
    if (stepStatus !== "running") return;

    const interval = setInterval(() => {
      const now = Date.now() / 1000;
      if (runningStageStartRef.current) {
        setLiveElapsed(Math.round(now - runningStageStartRef.current));
      }
      if (totalStartRef.current) {
        setTotalElapsed(Math.round(now - totalStartRef.current));
      }
    }, 1000);
    return () => clearInterval(interval);
  }, [currentStep, stepStatus]);

  const getStageTimeDisplay = useCallback(
    (stageKey: string): string => {
      const state = getStageState(stageKey, currentStep, stepStatus, failedStage);
      if (state === "running") {
        return `${liveElapsed}s`;
      }
      if (state === "complete" && stageDurations[stageKey] !== undefined) {
        return `in ${stageDurations[stageKey]}s`;
      }
      return "";
    },
    [currentStep, stepStatus, failedStage, stageDurations, liveElapsed]
  );

  return (
    <div className="relative flex flex-col gap-0">
      {STAGES.map((stage, idx) => {
        const state = getStageState(stage.key, currentStep, stepStatus, failedStage);
        const Icon = stage.icon;

        return (
          <motion.div
            key={stage.key}
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: idx * 0.05 }}
            className="relative flex"
          >
            {/* Connecting line to next stage */}
            {idx < STAGES.length - 1 && (
              <div
                className="absolute left-5 top-14 h-full w-0.5 -translate-x-1/2"
                style={{ height: "calc(100% + 8px)" }}
              >
                <div
                  className={clsx(
                    "h-full w-full transition-colors duration-300",
                    state === "complete"
                      ? "bg-gradient-to-b from-green-500 to-blue-500"
                      : "bg-gray-700"
                  )}
                />
              </div>
            )}

            <div
              className={clsx(
                "relative z-10 flex w-full flex-col gap-2 rounded-lg border p-4 transition-all",
                state === "waiting" && "border-gray-700 bg-gray-900/50 opacity-60",
                state === "running" && "animate-pulse-glow border-blue-500/50 bg-blue-500/5",
                state === "complete" && "border-green-500/30 bg-green-500/5",
                state === "error" && "border-red-500/50 bg-red-500/5"
              )}
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  {state === "waiting" && (
                    <Circle className="h-6 w-6 text-gray-500" aria-hidden />
                  )}
                  {state === "running" && (
                    <Loader2 className="h-6 w-6 animate-spin text-blue-400" aria-hidden />
                  )}
                  {state === "complete" && (
                    <CheckCircle2 className="h-6 w-6 text-green-500" aria-hidden />
                  )}
                  {state === "error" && (
                    <AlertCircle className="h-6 w-6 text-red-500" aria-hidden />
                  )}
                  {state !== "waiting" && state !== "running" && state !== "complete" && state !== "error" && (
                    <Icon className="h-6 w-6 text-gray-500" aria-hidden />
                  )}
                  <span
                    className={clsx(
                      "text-lg font-medium",
                      state === "waiting" && "text-gray-500",
                      state === "running" && "text-blue-400",
                      state === "complete" && "text-green-400",
                      state === "error" && "text-red-400"
                    )}
                  >
                    {stage.label}
                  </span>
                </div>
                <span
                  className={clsx(
                    "text-sm",
                    state === "waiting" && "text-gray-500",
                    state === "running" && "text-blue-400",
                    state === "complete" && "text-green-400",
                    state === "error" && "text-red-400"
                  )}
                >
                  {state === "waiting" && "Waiting"}
                  {state === "running" && `Running ${getStageTimeDisplay(stage.key)}`}
                  {state === "complete" &&
                    (stageDurations[stage.key] !== undefined
                      ? `Complete in ${stageDurations[stage.key]}s`
                      : "Complete")}
                  {state === "error" && "Error"}
                </span>
              </div>

              <div className="ml-9 text-sm text-gray-400">
                {state === "waiting" && (
                  <span>
                    {stage.key === "vision" && "Ready to analyze wireframe components"}
                    {stage.key === "architect" && "Ready to design application structure"}
                    {stage.key === "generator" && "Ready to generate code"}
                    {stage.key === "deploy" && "Ready to deploy"}
                  </span>
                )}
                {state === "running" && (
                  <span>
                    {stage.key === "vision" && "Analyzing wireframe components..."}
                    {stage.key === "architect" && "Designing application structure..."}
                    {stage.key === "generator" && "Generating code..."}
                    {stage.key === "deploy" && "Deploying..."}
                  </span>
                )}
                {state === "complete" && (
                  <span className="text-gray-300">
                    {stage.key === "vision" && visionResult && (
                      <>
                        Found {visionResult.components?.length ?? 0} components •{" "}
                        {visionResult.page_type ?? "page"} •{" "}
                        {Math.round((visionResult.metadata?.confidence_score ?? 0) * 100)}% confidence
                      </>
                    )}
                    {stage.key === "architect" && architectResult && (
                      <>
                        {architectResult.components?.length ?? 0} components •{" "}
                        {architectResult.pages?.length ?? 0} pages
                        {architectResult.styling && (
                          <span className="ml-2 inline-flex gap-1">
                            {[
                              architectResult.styling.primary_color,
                              architectResult.styling.secondary_color,
                              architectResult.styling.accent_color,
                            ]
                              .filter(Boolean)
                              .map((c, i) => (
                                <span
                                  key={i}
                                  className="inline-block h-3 w-3 rounded-full"
                                  style={{ backgroundColor: c }}
                                  aria-hidden
                                />
                              ))}
                          </span>
                        )}
                      </>
                    )}
                    {stage.key === "generator" && generatorResult && (
                      <>
                        {generatorResult.file_count} files: {getFileBreakdown(generatorResult.files ?? [])}
                      </>
                    )}
                    {stage.key === "deploy" && deployResult && (
                      <>
                        {deployResult.deployment_url?.startsWith("local://") ? (
                          "Local preview available"
                        ) : (
                          <a
                            href={deployResult.deployment_url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="text-blue-400 hover:underline"
                          >
                            {deployResult.deployment_url}
                          </a>
                        )}
                      </>
                    )}
                  </span>
                )}
                {state === "error" && error && (
                  <div className="flex flex-col gap-2">
                    <span className="text-red-400">{error}</span>
                    {onRetry && (
                      <button
                        onClick={onRetry}
                        className="flex w-fit items-center gap-2 rounded-lg border border-red-500/50 bg-red-500/10 px-3 py-1.5 text-sm text-red-400 hover:bg-red-500/20"
                      >
                        <RefreshCw className="h-4 w-4" />
                        Retry
                      </button>
                    )}
                  </div>
                )}
              </div>
            </div>
          </motion.div>
        );
      })}
      {totalElapsed !== null && (
        <div className="mt-4 text-center text-sm text-gray-500">
          Total: {totalElapsed}s
        </div>
      )}
    </div>
  );
}
