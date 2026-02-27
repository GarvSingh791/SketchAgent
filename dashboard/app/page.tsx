"use client";

/**
 * Main page orchestrator — manages UPLOAD, PROCESSING, and RESULTS states.
 * Coordinates SketchUpload, PipelineProgress, CodePreview, AppPreview, and ResultsHeader.
 */

import { useCallback, useEffect, useRef, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { Confetti } from "./components/Confetti";
import { PipelineProgress } from "./components/PipelineProgress";
import { SketchUpload } from "./components/SketchUpload";
import { CodePreview } from "./components/CodePreview";
import { AppPreview } from "./components/AppPreview";
import { ResultsHeader } from "./components/ResultsHeader";
import { connectWebSocket, getStatus } from "@/lib/api";
import { unescapeFileContent } from "@/lib/preview-utils";
import type {
  AppState,
  ArchitectResult,
  DeployResult,
  GeneratedFile,
  GeneratorWSResult,
  StatusResponse,
  VisionResult,
  WebSocketMessage,
} from "@/lib/types";

export default function Home() {
  const [appState, setAppState] = useState<AppState>("upload");
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [currentStep, setCurrentStep] = useState("pending");
  const [stepStatus, setStepStatus] = useState("pending");
  const [visionResult, setVisionResult] = useState<VisionResult | null>(null);
  const [architectResult, setArchitectResult] = useState<ArchitectResult | null>(null);
  const [generatorResult, setGeneratorResult] = useState<GeneratorWSResult | null>(null);
  const [deployResult, setDeployResult] = useState<DeployResult | null>(null);
  const [generatedFiles, setGeneratedFiles] = useState<GeneratedFile[]>([]);
  const [deploymentUrl, setDeploymentUrl] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [sketchPreview, setSketchPreview] = useState<string | null>(null);
  const [showConfetti, setShowConfetti] = useState(false);

  const wsRef = useRef<ReturnType<typeof connectWebSocket> | null>(null);
  const sessionIdRef = useRef<string | null>(null);

  /** Sanitize file contents — unescape any JSON-encoded content from backend */
  const sanitizeFiles = useCallback((files: GeneratedFile[]): GeneratedFile[] => {
    return files.map((f) => ({
      ...f,
      content: unescapeFileContent(f.content),
    }));
  }, []);

  const fetchStatus = useCallback(async (sid: string) => {
    const data = await getStatus(sid);
    if (data.vision_result) setVisionResult(data.vision_result);
    if (data.architecture_spec) setArchitectResult(data.architecture_spec);
    if (data.generated_project?.files) setGeneratedFiles(sanitizeFiles(data.generated_project.files));
    if (data.deployment_url) setDeploymentUrl(data.deployment_url);
    if (data.error) setError(data.error);
    return data;
  }, [sanitizeFiles]);

  const handleWsMessage = useCallback(
    async (msg: WebSocketMessage) => {
      const { step, status, result } = msg;

      setCurrentStep(step);
      setStepStatus(status);

      if (status === "failed" && result?.error) {
        setError(String(result.error));
      }

      if (step === "vision" && status === "complete") {
        const sid = sessionIdRef.current;
        if (sid) {
          const data = await fetchStatus(sid);
          if (data.vision_result) setVisionResult(data.vision_result);
        }
      } else if (step === "architect" && status === "complete") {
        const sid = sessionIdRef.current;
        if (sid) {
          const data = await fetchStatus(sid);
          if (data.architecture_spec) setArchitectResult(data.architecture_spec);
        }
      } else if (step === "generator" && status === "complete" && result) {
        setGeneratorResult(result as unknown as GeneratorWSResult);
      } else if (step === "deploy" && status === "complete" && result) {
        setDeployResult(result as unknown as DeployResult);
        const url = (result as unknown as DeployResult).deployment_url;
        if (typeof url === "string") setDeploymentUrl(url);
      } else if (step === "complete") {
        // Pipeline finished — extract files from WS payload first
        let gotFiles = false;
        if (result) {
          const data = result as Partial<StatusResponse>;
          if (data.generated_project?.files && data.generated_project.files.length > 0) {
            setGeneratedFiles(sanitizeFiles(data.generated_project.files));
            gotFiles = true;
          }
          if (data.deployment_url) setDeploymentUrl(data.deployment_url);
        }
        // Always fetch from REST as backup to ensure files are available
        const sid = sessionIdRef.current;
        if (sid) {
          try {
            const statusData = await fetchStatus(sid);
            if (statusData.generated_project?.files && statusData.generated_project.files.length > 0) {
              setGeneratedFiles(sanitizeFiles(statusData.generated_project.files));
              gotFiles = true;
            }
            if (statusData.deployment_url) setDeploymentUrl(statusData.deployment_url);
          } catch (e) {
            console.warn("Failed to fetch status on complete:", e);
          }
        }
        if (!gotFiles) {
          console.warn("Pipeline completed but no files received from WS or REST");
        }
        setAppState("results");
      } else if (step === "error") {
        setError(result?.error ? String(result.error) : "Pipeline failed");
      }
    },
    [fetchStatus, sanitizeFiles]
  );

  const handleStart = useCallback(
    (sid: string) => {
      sessionIdRef.current = sid;
      setSessionId(sid);
      setAppState("processing");
      setCurrentStep("vision");
      setStepStatus("running");
      setVisionResult(null);
      setArchitectResult(null);
      setGeneratorResult(null);
      setDeployResult(null);
      setError(null);

      wsRef.current = connectWebSocket(
        sid,
        handleWsMessage,
        () => setError("WebSocket connection error"),
        () => {}
      );
    },
    [handleWsMessage]
  );

  useEffect(() => {
    if (appState === "results") {
      setShowConfetti(true);
      const t = setTimeout(() => setShowConfetti(false), 2000);
      return () => clearTimeout(t);
    }
  }, [appState]);

  const handleStartOver = useCallback(() => {
    wsRef.current?.close();
    wsRef.current = null;
    sessionIdRef.current = null;
    setAppState("upload");
    setSessionId(null);
    setCurrentStep("pending");
    setStepStatus("pending");
    setVisionResult(null);
    setArchitectResult(null);
    setGeneratorResult(null);
    setDeployResult(null);
    setGeneratedFiles([]);
    setDeploymentUrl(null);
    setError(null);
    setSketchPreview(null);
  }, []);

  return (
    <div className="relative min-h-screen overflow-x-hidden">
      {/* Animated background for UPLOAD state */}
      {appState === "upload" && (
        <div
          className="pointer-events-none fixed inset-0 -z-10 opacity-30"
          aria-hidden
        >
          <div className="absolute inset-0 bg-[radial-gradient(ellipse_80%_80%_at_50%_-20%,rgba(59,130,246,0.15),transparent)]" />
          <div className="absolute inset-0 bg-[radial-gradient(ellipse_60%_60%_at_80%_50%,rgba(139,92,246,0.1),transparent)]" />
          <div className="absolute inset-0 bg-[radial-gradient(ellipse_60%_60%_at_20%_80%,rgba(59,130,246,0.08),transparent)]" />
        </div>
      )}

      <AnimatePresence mode="wait">
        {appState === "upload" && (
          <motion.div
            key="upload"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="flex min-h-screen flex-col items-center justify-center px-6 py-16"
          >
            <h1 className="mb-2 bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-5xl font-bold text-transparent">
              SketchAgent
            </h1>
            <p className="mb-12 text-xl text-gray-400">
              Transform hand-drawn wireframes into deployed web apps
            </p>
            <SketchUpload onStart={handleStart} onPreviewChange={setSketchPreview} />
          </motion.div>
        )}

        {appState === "processing" && (
          <motion.div
            key="processing"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="relative flex min-h-screen flex-col items-center px-6 py-16"
          >
            {sketchPreview && (
              <div className="absolute left-6 top-6 z-10 rounded-lg border border-gray-600 bg-gray-900/90 p-2">
                <p className="mb-1 text-xs font-medium text-gray-400">Your Sketch</p>
                <img
                  src={sketchPreview}
                  alt="Your sketch"
                  className="h-24 w-auto rounded object-contain"
                />
              </div>
            )}
            <h1 className="mb-2 bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-4xl font-bold text-transparent">
              SketchAgent
            </h1>
            <p className="mb-8 text-lg text-gray-400">Building your app...</p>
            <div className="flex w-full max-w-2xl flex-col gap-4">
              <PipelineProgress
                currentStep={currentStep}
                stepStatus={stepStatus}
                visionResult={visionResult}
                architectResult={architectResult}
                generatorResult={generatorResult}
                deployResult={deployResult}
                error={error}
                onRetry={handleStartOver}
              />
            </div>
          </motion.div>
        )}

        {appState === "results" && sessionId && (
          <motion.div
            key="results"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="flex min-h-screen flex-col"
          >
            <ResultsHeader
              deploymentUrl={deploymentUrl}
              sessionId={sessionId}
              onStartOver={handleStartOver}
            />
            <div className="flex flex-1 gap-4 overflow-hidden p-4">
              <div className="flex w-1/2 flex-col overflow-hidden rounded-lg border border-gray-700 bg-gray-900">
                <CodePreview files={generatedFiles} sessionId={sessionId} />
              </div>
              <div className="flex w-1/2 flex-col overflow-hidden rounded-lg border border-gray-700 bg-gray-900">
                <AppPreview
                  files={generatedFiles}
                  deploymentUrl={deploymentUrl}
                  sessionId={sessionId}
                />
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      <Confetti active={showConfetti} />
    </div>
  );
}
