import React, { useState, useRef } from "react";

interface ResumeUploaderProps {
  onUploadSuccess?: (file: File) => void;
}

export default function ResumeUploader({ onUploadSuccess }: ResumeUploaderProps) {
  // states
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [error, setError] = useState<string>("");
  const [isDragging, setIsDragging] = useState<boolean>(false);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  // Allowed Media types and extensions for PDF and DOCX
  const allowedTypes = [
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
  ];
  
  const validateAndSetFile = (file: File | undefined) => {
    setError("");
    if (!file) {
      setSelectedFile(null);
      return;
    }

    // Validate file type
    if (!allowedTypes.includes(file.type)) {
      setError("Invalid file type. Please upload only PDF or DOCX files.");
      setSelectedFile(null);
      if (fileInputRef.current) fileInputRef.current.value = "";
      return;
    }

    // Validate file size (max 10MB)
    const maxSize = 10 * 1024 * 1024;
    if (file.size > maxSize) {
      setError("File size exceeds 10MB limit.");
      setSelectedFile(null);
      if (fileInputRef.current) fileInputRef.current.value = "";
      return;
    }
    // set state
    setSelectedFile(file);
  };
  
  // event handlers
  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    validateAndSetFile(e.target.files?.[0]);
  };

  const handleDragOver = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = () => {
    setIsDragging(false);
  };

  const handleDrop = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    setIsDragging(false);
    validateAndSetFile(e.dataTransfer.files?.[0]);
  };

  const clearFile = (e: React.MouseEvent) => {
    e.stopPropagation();
    setSelectedFile(null);
    setError("");
    if (fileInputRef.current) fileInputRef.current.value = "";
  };

  const handleMatchJobs = async () => {
    if (!selectedFile) return;
    setIsLoading(true);
    setError("");

    try {
      // Ready to connect to your FastAPI endpoint (e.g., http://localhost:8000/upload)
      const formData = new FormData();
      formData.append("file", selectedFile);

      // Simulated delay for UI preview — replace with fetch("http://localhost:8000/...", ...)
      await new Promise((resolve) => setTimeout(resolve, 1200));

      if (onUploadSuccess) {
        onUploadSuccess(selectedFile);
      }
    } catch (err) {
      setError("Failed to connect to the matching server.");
    } finally {
      setIsLoading(false);
    }
  };

  const formatBytes = (bytes: number) => {
    if (bytes === 0) return "0 Bytes";
    const k = 1024;
    const sizes = ["Bytes", "KB", "MB"];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + " " + sizes[i];
  };
  
  // what app.jsx gets
  return (
    <div className="uploader-card">
      <div
        className={`dropzone ${isDragging ? "dragging" : ""} ${
          selectedFile ? "has-file" : ""
        }`}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        onClick={() => fileInputRef.current?.click()}
      >
        <input
          ref={fileInputRef}
          type="file"
          accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document"
          onChange={handleFileChange}
          hidden
        />

        {!selectedFile ? (
          <div className="dropzone-prompt">
            <div className="upload-icon-circle">
              <svg
                width="28"
                height="28"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
              >
                <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
                <polyline points="17 8 12 3 7 8" />
                <line x1="12" y1="3" x2="12" y2="15" />
              </svg>
            </div>
            <h3>Drag & drop your resume here</h3>
            <p>
              or <span className="browse-link">browse files</span> from your computer
            </p>
            <span className="file-hint">Supports PDF or DOCX (Max 10MB)</span>
          </div>
        ) : (
          <div className="file-preview-box" onClick={(e) => e.stopPropagation()}>
            <div className="file-info">
              <div className="file-badge">
                {selectedFile.name.endsWith(".pdf") ? "PDF" : "DOCX"}
              </div>
              <div className="file-meta">
                <span className="file-name">{selectedFile.name}</span>
                <span className="file-size">{formatBytes(selectedFile.size)}</span>
              </div>
            </div>
            <button
              type="button"
              className="remove-btn"
              onClick={clearFile}
              title="Remove file"
            >
              ✕
            </button>
          </div>
        )}
      </div>

      {error && (
        <div className="error-banner">
          <span>⚠️ {error}</span>
        </div>
      )}

      <button
        type="button"
        className="primary-match-btn"
        disabled={!selectedFile || isLoading}
        onClick={handleMatchJobs}
      >
        {isLoading ? "Analyzing Resume..." : "Find Matching Jobs"}
      </button>
    </div>
  );
}