import React, { useRef } from 'react';
import './FileUpload.css';

function FileUpload({ label, accept, onFileSelect, disabled = false }) {
  const idRef = useRef(`file-${Math.random().toString(36).slice(2, 9)}`);
  const inputId = idRef.current;

  const handleChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      onFileSelect(file);
    }
  };

  return (
    <div className="file-upload-container">
      <div className="file-upload-label">{label}</div>

      {/* Wrap the upload box with a label so clicking anywhere opens the file picker */}
      <label htmlFor={inputId} className="file-upload-box" aria-disabled={disabled}>
        <input
          id={inputId}
          type="file"
          accept={accept}
          onChange={handleChange}
          disabled={disabled}
          className="file-upload-input"
        />
        <div className="file-upload-text">
          <p>📁 Click to upload or drag and drop</p>
          <p className="file-upload-hint">(PDF, DOCX, or TXT)</p>
        </div>
      </label>
    </div>
  );
}

export default FileUpload;
