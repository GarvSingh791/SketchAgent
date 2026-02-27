"use client";

/**
 * AppPreview — Live preview of the generated app in a sandboxed iframe with browser chrome.
 * Supports two modes:
 *   1. "Code Preview" (default) — renders components client-side via Babel + React CDN
 *   2. "Live Preview" — loads the actual deployment URL in the iframe (when available)
 */

import { useCallback, useEffect, useMemo, useState } from "react";
import { ExternalLink, Code2, Globe } from "lucide-react";
import { buildPreviewHtml } from "@/lib/preview-utils";
import type { GeneratedFile } from "@/lib/types";

export interface AppPreviewProps {
  files: GeneratedFile[];
  deploymentUrl: string | null;
  sessionId: string;
}

function isRealUrl(url: string | null): boolean {
  if (!url) return false;
  return url.startsWith("http://") || url.startsWith("https://");
}

export function AppPreview({
  files,
  deploymentUrl,
}: AppPreviewProps) {
  const [loading, setLoading] = useState(true);
  // Always default to code preview — Vercel blocks iframe embedding via X-Frame-Options
  const [mode, setMode] = useState<"code" | "live">("code");

  // Memoize srcdoc so it only rebuilds when files change
  const { srcdoc, previewError } = useMemo(() => {
    if (!files || files.length === 0) {
      return { srcdoc: "", previewError: "No files generated yet" };
    }
    try {
      const html = buildPreviewHtml(files);
      if (!html || html.includes("No page component found")) {
        return { srcdoc: "", previewError: "Preview unavailable — download the code and run locally" };
      }
      return { srcdoc: html, previewError: null };
    } catch {
      return { srcdoc: "", previewError: "Preview unavailable — download the code and run locally" };
    }
  }, [files]);

  // Stop showing the loading overlay when we already know there's no preview
  useEffect(() => {
    if (previewError || !srcdoc) {
      setLoading(false);
      return;
    }
    if (mode === "code") {
      setLoading(false);
    }
  }, [mode, previewError, srcdoc]);

  const handleLoad = useCallback(() => {
    setLoading(false);
  }, []);

  const displayUrl = isRealUrl(deploymentUrl)
    ? deploymentUrl
    : "localhost:3000";

  const hasRealUrl = isRealUrl(deploymentUrl);

  return (
    <div className="flex h-full flex-col">
      {/* Browser chrome */}
      <div className="flex shrink-0 items-center gap-2 rounded-t-lg border border-b-0 border-gray-700 bg-gray-800/80 px-4 py-3">
        <div className="flex gap-1.5">
          <div className="h-3 w-3 rounded-full bg-red-500/80" />
          <div className="h-3 w-3 rounded-full bg-yellow-500/80" />
          <div className="h-3 w-3 rounded-full bg-green-500/80" />
        </div>
        <div className="ml-4 flex flex-1 items-center gap-2 rounded-md bg-gray-900 px-3 py-1.5">
          <span className="text-sm text-gray-500">https://</span>
          <span className="text-sm text-gray-300 truncate">{displayUrl}</span>

          {/* Mode toggle */}
          {hasRealUrl && (
            <div className="ml-auto flex items-center gap-1 rounded-md border border-gray-600 bg-gray-800 p-0.5">
              <button
                onClick={() => { setMode("code"); setLoading(true); }}
                className={`flex items-center gap-1 rounded px-2 py-1 text-xs font-medium transition-colors ${
                  mode === "code" ? "bg-gray-600 text-white" : "text-gray-400 hover:text-gray-300"
                }`}
              >
                <Code2 className="h-3 w-3" /> Preview
              </button>
              <button
                onClick={() => { setMode("live"); setLoading(true); }}
                className={`flex items-center gap-1 rounded px-2 py-1 text-xs font-medium transition-colors ${
                  mode === "live" ? "bg-blue-600 text-white" : "text-gray-400 hover:text-gray-300"
                }`}
              >
                <Globe className="h-3 w-3" /> Live
              </button>
            </div>
          )}

          {hasRealUrl && deploymentUrl && (
            <a
              href={deploymentUrl}
              target="_blank"
              rel="noopener noreferrer"
              className={`flex items-center gap-1 text-sm text-blue-400 hover:underline ${hasRealUrl ? '' : 'ml-auto'}`}
            >
              <ExternalLink className="h-4 w-4" />
              <span className="hidden sm:inline">Open</span>
            </a>
          )}
        </div>
      </div>

      {/* Preview area */}
      <div className="relative flex-1 overflow-hidden rounded-b-lg border border-gray-700 bg-white">
        {loading && (
          <div className="absolute inset-0 z-10 flex items-center justify-center bg-gray-100">
            <div className="flex flex-col items-center gap-3">
              <div className="h-8 w-8 animate-spin rounded-full border-2 border-gray-300 border-t-blue-500" />
              <p className="text-sm text-gray-500">Loading preview...</p>
            </div>
          </div>
        )}

        {mode === "live" && hasRealUrl && deploymentUrl ? (
          <div className="flex h-full items-center justify-center p-8 bg-gradient-to-b from-blue-50 to-white">
            <div className="flex flex-col items-center gap-5 text-center max-w-md">
              <div className="rounded-full bg-green-100 p-4">
                <Globe className="h-10 w-10 text-green-600" />
              </div>
              <h3 className="text-xl font-bold text-gray-800">App Deployed Successfully!</h3>
              <p className="text-sm text-gray-500">
                Your app is live at:
              </p>
              <code className="rounded-md bg-gray-100 px-4 py-2 text-sm text-blue-600 font-mono break-all select-all">
                {deploymentUrl}
              </code>
              <a
                href={deploymentUrl}
                target="_blank"
                rel="noopener noreferrer"
                className="rounded-lg bg-blue-500 px-8 py-3 text-base font-semibold text-white hover:bg-blue-600 flex items-center gap-2 shadow-lg shadow-blue-500/25 transition-transform hover:scale-105"
              >
                <ExternalLink className="h-5 w-5" />
                Open Live App
              </a>
              <button
                onClick={() => { setMode("code"); setLoading(false); }}
                className="text-sm text-gray-400 hover:text-gray-600 underline mt-2"
              >
                ← Back to code preview
              </button>
            </div>
          </div>
        ) : previewError ? (
          <div className="flex h-full items-center justify-center p-8 text-center">
            <div className="flex flex-col items-center gap-3">
              <Code2 className="h-10 w-10 text-gray-400" />
              <p className="text-gray-600">{previewError}</p>
              {hasRealUrl && deploymentUrl && (
                <a
                  href={deploymentUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="mt-2 rounded-lg bg-blue-500 px-4 py-2 text-sm font-medium text-white hover:bg-blue-600"
                >
                  Open deployed app instead
                </a>
              )}
            </div>
          </div>
        ) : (
          <iframe
            sandbox="allow-scripts allow-same-origin"
            srcDoc={srcdoc}
            onLoad={handleLoad}
            title="App preview"
            className="h-full w-full border-0"
          />
        )}
      </div>
    </div>
  );
}
