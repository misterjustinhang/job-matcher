import React, { useState } from "react";

export default function ResumeUploader() {
  // States
  const [selectedFile, setSelectedFile] = useState(null);
  const [error, setError] = useState("");

  // Allowed Media types and extensions for PDF and DOCX
  const allowedTypes = [
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
  ];

  // Event Handlers
  const handleFileChange = (e) => {
    const file = e.target.files[0];
    setError("");

    if (!file) {
      setSelectedFile(null);
      return;
    }

    // Validate file type
    if (!allowedTypes.includes(file.type)) {
      setError("Invalid file type. Please upload only PDF or DOCX files.");
      setSelectedFile(null);
      e.target.value = null; // Reset the input 
      return;
    }

    // Optional: Validate file size (e.g., max 10MB)
    const maxSize = 10 * 1024 * 1024; // 10MB
    if (file.size > maxSize) {
      setError("File size exceeds 10MB limit.");
      setSelectedFile(null);
      e.target.value = null;
      return;
    }

    setSelectedFile(file);
  };

  const handleUpload = async () => {
    if (!selectedFile) return; // If this state is false then we haven't selected a file

    // construct HTTPS request using formData() class
    const formData = new FormData(); 
    formData.append("file", selectedFile);

    try {
      // make the HTTPS request
      const response = await fetch("http://localhost:8000/upload/", {
        method: "POST",
        body: formData,
      });
      
      // wait for HTTPS responses from backend
      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Upload failed");
      }

      alert(`Success: ${data.message}`);
      setSelectedFile(null);
    } catch (err) {
      console.error(err);
      alert(`Error: ${err.message}`);
    }
  };

  // The File Upload Element (UI)
  return (
    <div className="max-w-md mx-auto p-6 bg-white rounded-xl shadow-md border border-gray-100">
      <h2 className="text-lg font-semibold text-gray-800 mb-4">
        Upload Document
      </h2>

      <label className="flex flex-col items-center justify-center border-2 border-dashed border-gray-300 rounded-lg p-6 cursor-pointer hover:border-indigo-500 transition-colors bg-gray-50">
        <div className="flex flex-col items-center justify-center pt-5 pb-6">
          <svg
            className="w-10 h-10 mb-3 text-gray-400"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
            xmlns="http://www.w3.org/2000/svg"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth="2"
              d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"
            />
          </svg>
          <p className="mb-2 text-sm text-gray-500">
            <span className="font-semibold">Click to upload</span> or drag and
            drop
          </p>
          <p className="text-xs text-gray-400">PDF or DOCX (MAX. 10MB)</p>
        </div>
        {/* The accept attribute restricts the file picker dialog */}
        <input
          type="file"
          className="hidden"
          accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document"
          onChange={handleFileChange}
        />
      </label>

      {error && (
        <p className="mt-3 text-sm text-red-600 font-medium">{error}</p>
      )}

      {selectedFile && (
        <div className="mt-4 p-3 bg-indigo-50 rounded-lg flex items-center justify-between">
          <span className="text-sm text-indigo-700 font-medium truncate max-w-[260px]">
            {selectedFile.name}
          </span>
          <button
            onClick={handleUpload}
            className="px-4 py-1.5 bg-indigo-600 text-white text-sm font-medium rounded-md hover:bg-indigo-700 transition"
          >
            Upload
          </button>
        </div>
      )}
    </div>
  );
}
