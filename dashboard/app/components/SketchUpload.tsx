"use client";

/**
 * SketchUpload — Drag-and-drop zone for sketch images with preview and Generate App button.
 * Accepts PNG, JPEG, WEBP. Validates file size (max 10MB). On Generate, uploads to backend
 * and calls onStart(sessionId) to transition parent to PROCESSING state.
 */

import { motion } from "framer-motion";
import { Image, Loader2, Upload } from "lucide-react";
import { useCallback, useState } from "react";
import { uploadSketch } from "@/lib/api";

const MAX_FILE_SIZE = 10 * 1024 * 1024; // 10MB
const ACCEPTED_TYPES = ["image/png", "image/jpeg", "image/webp"];

export interface SketchUploadProps {
  /** Called when upload succeeds and pipeline starts. Parent should transition to PROCESSING. */
  onStart: (sessionId: string) => void;
  /** Called when preview URL changes (e.g. when user selects a file). Used to show sketch thumbnail during processing. */
  onPreviewChange?: (url: string | null) => void;
}

export function SketchUpload({ onStart, onPreviewChange }: SketchUploadProps) {
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<string | null>(null);
  const [isDragging, setIsDragging] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const validateFile = useCallback((f: File): string | null => {
    const validType = ACCEPTED_TYPES.includes(f.type) || /\.(png|jpe?g|webp)$/i.test(f.name);
    if (!validType) return "Invalid file type. Use PNG, JPEG, or WEBP.";
    if (f.size > MAX_FILE_SIZE) return "File too large. Maximum size is 10MB.";
    return null;
  }, []);

  const handleFile = useCallback(
    (f: File | null) => {
      if (preview) URL.revokeObjectURL(preview);
      setPreview(null);
      setFile(null);
      setError(null);
      onPreviewChange?.(null);
      if (!f) return;
      const err = validateFile(f);
      if (err) {
        setError(err);
        return;
      }
      const url = URL.createObjectURL(f);
      setFile(f);
      setPreview(url);
      onPreviewChange?.(url);
    },
    [preview, validateFile, onPreviewChange]
  );

  const handleDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      setIsDragging(false);
      const f = e.dataTransfer.files[0];
      if (f) handleFile(f);
    },
    [handleFile]
  );

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  }, []);

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
  }, []);

  const handleInputChange = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      const f = e.target.files?.[0];
      if (f) handleFile(f);
      e.target.value = "";
    },
    [handleFile]
  );

  const handleGenerate = useCallback(async () => {
    if (!file || isUploading) return;
    setIsUploading(true);
    setError(null);
    try {
      const { session_id } = await uploadSketch(file);
      onStart(session_id);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed");
    } finally {
      setIsUploading(false);
    }
  }, [file, isUploading, onStart]);

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className="flex flex-col items-center gap-6"
    >
      <div
        role="button"
        tabIndex={0}
        onKeyDown={(e) => e.key === "Enter" && (document.getElementById("file-input") as HTMLInputElement)?.click()}
        onClick={() => document.getElementById("file-input")?.click()}
        onDrop={handleDrop}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        aria-label="Drop sketch image or click to browse"
        className={`
          relative flex min-h-[300px] min-w-[400px] cursor-pointer flex-col items-center justify-center
          rounded-xl border-2 border-dashed transition-all duration-200
          ${isDragging ? "border-blue-500 bg-blue-500/10" : "border-gray-600 hover:border-gray-500"}
          ${preview ? "p-2" : "p-8"}
        `}
      >
        <input
          id="file-input"
          type="file"
          accept="image/png,image/jpeg,image/webp"
          onChange={handleInputChange}
          className="hidden"
        />
        {preview ? (
          <img
            src={preview}
            alt="Sketch preview"
            className="max-h-[280px] max-w-full object-contain"
            onClick={(e) => e.stopPropagation()}
          />
        ) : (
          <>
            <Upload className="mb-4 h-16 w-16 text-gray-500" aria-hidden />
            <p className="text-center text-lg text-gray-400">
              Drag and drop your wireframe here, or click to browse
            </p>
            <p className="mt-2 text-sm text-gray-500">PNG, JPEG, or WEBP — max 10MB</p>
          </>
        )}
      </div>

      {error && (
        <p className="text-sm text-red-400" role="alert">
          {error}
        </p>
      )}

      <motion.button
        whileHover={{ scale: file ? 1.02 : 1 }}
        whileTap={{ scale: file ? 0.98 : 1 }}
        onClick={handleGenerate}
        disabled={!file || isUploading}
        className={`
          flex items-center gap-2 rounded-lg px-8 py-4 text-lg font-semibold
          bg-gradient-to-r from-blue-500 to-purple-600 text-white
          shadow-lg transition-opacity
          ${!file || isUploading ? "cursor-not-allowed opacity-60" : "hover:opacity-90"}
        `}
      >
        {isUploading ? (
          <>
            <Loader2 className="h-5 w-5 animate-spin" />
            Starting...
          </>
        ) : (
          <>
            <Image className="h-5 w-5" />
            Generate App
          </>
        )}
      </motion.button>
    </motion.div>
  );
}
