"use client";

/**
 * CodePreview — Tabbed code viewer with syntax highlighting, line numbers, copy and download.
 * Typewriter effect on first load: streams code at ~3000 chars/sec for dramatic reveal.
 */

import { useCallback, useEffect, useRef, useState } from "react";
import { Check, Copy, Download } from "lucide-react";
import hljs from "highlight.js/lib/core";
import javascript from "highlight.js/lib/languages/javascript";
import typescript from "highlight.js/lib/languages/typescript";
import json from "highlight.js/lib/languages/json";
import css from "highlight.js/lib/languages/css";
import xml from "highlight.js/lib/languages/xml";
import { getDownloadUrl } from "@/lib/api";
import type { GeneratedFile } from "@/lib/types";

hljs.registerLanguage("javascript", javascript);
hljs.registerLanguage("typescript", typescript);
hljs.registerLanguage("json", json);
hljs.registerLanguage("css", css);
hljs.registerLanguage("html", xml);

export interface CodePreviewProps {
  files: GeneratedFile[];
  sessionId: string;
}

function getLanguage(path: string): string {
  const ext = path.split(".").pop()?.toLowerCase() ?? "";
  if (["ts", "tsx"].includes(ext)) return "typescript";
  if (ext === "js" || ext === "jsx") return "javascript";
  if (ext === "json") return "json";
  if (ext === "css") return "css";
  if (ext === "html") return "html";
  return "plaintext";
}

const CHARS_PER_FRAME = 50;
const FRAME_MS = 16;

export function CodePreview({ files, sessionId }: CodePreviewProps) {
  const [activeIndex, setActiveIndex] = useState(0);
  const [copied, setCopied] = useState(false);
  const [displayedLength, setDisplayedLength] = useState(0);
  const hasAnimatedRef = useRef(false);

  const activeFile = files[activeIndex] ?? files[0];
  const [highlighted, setHighlighted] = useState("");

  const fullContent = activeFile?.content ?? "";
  const isFirstLoad = files.length > 0 && !hasAnimatedRef.current;
  const displayContent =
    isFirstLoad && activeIndex === 0
      ? fullContent.slice(0, displayedLength)
      : fullContent;

  useEffect(() => {
    if (files.length === 0) return;
    if (hasAnimatedRef.current) return;
    if (activeIndex !== 0) return;

    const content = files[0]?.content ?? "";
    if (content.length === 0) {
      hasAnimatedRef.current = true;
      return;
    }

    setDisplayedLength(0);
    const start = performance.now();
    let rafId: number;

    const tick = () => {
      const elapsed = performance.now() - start;
      const targetLen = Math.min(
        Math.floor((elapsed / FRAME_MS) * CHARS_PER_FRAME),
        content.length
      );
      setDisplayedLength(targetLen);
      if (targetLen < content.length) {
        rafId = requestAnimationFrame(tick);
      } else {
        hasAnimatedRef.current = true;
      }
    };
    rafId = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(rafId);
  }, [files.length, activeIndex]);

  useEffect(() => {
    if (!activeFile) return;
    const contentToHighlight = displayContent;
    try {
      const lang = getLanguage(activeFile.path);
      if (lang !== "plaintext" && hljs.getLanguage(lang)) {
        const result = hljs.highlight(contentToHighlight, {
          language: lang,
          ignoreIllegals: true,
        });
        setHighlighted(result.value);
      } else {
        setHighlighted("");
      }
    } catch {
      setHighlighted(contentToHighlight);
    }
  }, [activeFile, displayContent]);

  const handleCopy = useCallback(async () => {
    if (!activeFile) return;
    try {
      await navigator.clipboard.writeText(activeFile.content);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      // Ignore
    }
  }, [activeFile]);

  const handleDownload = useCallback(async () => {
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
  }, [sessionId]);

  const lines = activeFile ? displayContent.split("\n") : [];

  if (files.length === 0) {
    return (
      <div className="flex h-full items-center justify-center text-gray-500">
        No files generated
      </div>
    );
  }

  return (
    <div className="flex h-full flex-col">
      {/* Tab bar */}
      <div className="flex shrink-0 gap-1 overflow-x-auto border-b border-gray-700 bg-gray-900/50 p-2">
        {files.map((f, i) => (
          <button
            key={f.path}
            onClick={() => setActiveIndex(i)}
            className={`
              shrink-0 rounded px-3 py-2 text-sm font-medium transition-colors
              ${i === activeIndex ? "bg-gray-700 text-white" : "text-gray-400 hover:text-gray-300"}
            `}
          >
            {f.path.split("/").pop() ?? f.path}
          </button>
        ))}
      </div>

      {/* Toolbar */}
      <div className="flex shrink-0 items-center justify-between border-b border-gray-700 bg-gray-900/50 px-4 py-2">
        <span className="text-sm text-gray-400">{activeFile?.path}</span>
        <div className="flex gap-2">
          <button
            onClick={handleDownload}
            className="flex items-center gap-2 rounded-lg border border-gray-600 px-3 py-1.5 text-sm text-gray-300 hover:bg-gray-700"
          >
            <Download className="h-4 w-4" />
            Download All
          </button>
          <button
            onClick={handleCopy}
            className="flex items-center gap-2 rounded-lg border border-gray-600 px-3 py-1.5 text-sm text-gray-300 hover:bg-gray-700"
          >
            {copied ? (
              <>
                <Check className="h-4 w-4 text-green-400" />
                Copied!
              </>
            ) : (
              <>
                <Copy className="h-4 w-4" />
                Copy Code
              </>
            )}
          </button>
        </div>
      </div>

      {/* Code area */}
      <div className="relative flex flex-1 overflow-hidden">
        <div className="w-12 shrink-0 border-r border-gray-700 bg-gray-900/80 py-4 pl-2 pr-2 text-right font-mono text-sm text-gray-500">
          {lines.map((_, i) => (
            <div key={i} className="leading-6">
              {i + 1}
            </div>
          ))}
        </div>
        <pre className="flex-1 overflow-auto p-4 font-mono text-sm">
          <code
            className="hljs"
            dangerouslySetInnerHTML={{ __html: highlighted || displayContent }}
          />
        </pre>
      </div>
    </div>
  );
}
