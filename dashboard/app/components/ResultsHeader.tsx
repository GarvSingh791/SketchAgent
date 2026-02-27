"use client";

/**
 * ResultsHeader — Top bar for RESULTS state with deployment URL, Download ZIP, Open Live App, Start Over.
 */

import { Download, ExternalLink, RotateCcw } from "lucide-react";
import { getDownloadUrl } from "@/lib/api";

export interface ResultsHeaderProps {
  deploymentUrl: string | null;
  sessionId: string;
  onStartOver: () => void;
}

function isRealUrl(url: string | null): boolean {
  if (!url) return false;
  return url.startsWith("http://") || url.startsWith("https://");
}

export function ResultsHeader({
  deploymentUrl,
  sessionId,
  onStartOver,
}: ResultsHeaderProps) {
  const hasDeployment = isRealUrl(deploymentUrl);
  const isLocalPath = !!deploymentUrl && deploymentUrl.startsWith("local://");

  const handleDownload = async () => {
    try {
      const res = await fetch(getDownloadUrl(sessionId));
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `sketchagent-${sessionId}.zip`;
      a.click();
      URL.revokeObjectURL(url);
    } catch {
      window.open(getDownloadUrl(sessionId), "_blank");
    }
  };

  return (
    <header className="flex h-16 shrink-0 items-center justify-between border-b border-gray-800 bg-gray-900/80 px-6">
      <span className="bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-xl font-bold text-transparent">
        SketchAgent
      </span>

      <div className="flex items-center gap-4">
        <span
          className={`
            rounded-full px-4 py-2 text-sm font-medium
            ${hasDeployment ? "bg-blue-500/20 text-blue-400" : "bg-gray-700 text-gray-400"}
          `}
        >
          {hasDeployment && deploymentUrl ? (
            <a
              href={deploymentUrl}
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center gap-2 hover:underline"
            >
              {deploymentUrl}
              <ExternalLink className="h-4 w-4" />
            </a>
          ) : (
            "Local Preview"
          )}
        </span>

        <button
          onClick={handleDownload}
          className="flex items-center gap-2 rounded-lg border border-gray-600 px-4 py-2 text-sm text-gray-300 hover:bg-gray-700"
        >
          <Download className="h-4 w-4" />
          Download ZIP
        </button>

        <button
          onClick={() => {
            if (hasDeployment && deploymentUrl) {
              window.open(deploymentUrl, "_blank");
            } else {
              handleDownload();
            }
          }}
          className={`
            flex items-center gap-2 rounded-lg px-4 py-2 text-sm font-medium
            ${hasDeployment
              ? "bg-blue-500 text-white hover:bg-blue-600"
              : isLocalPath
                ? "bg-green-600 text-white hover:bg-green-700"
                : "bg-green-600 text-white hover:bg-green-700"}
          `}
        >
          <ExternalLink className="h-4 w-4" />
          {hasDeployment ? "Open Live App" : "Download & Run Locally"}
        </button>

        <button
          onClick={onStartOver}
          className="flex items-center gap-2 rounded-lg border border-gray-600 px-4 py-2 text-sm text-gray-300 hover:bg-gray-700"
        >
          <RotateCcw className="h-4 w-4" />
          Start Over
        </button>
      </div>
    </header>
  );
}
