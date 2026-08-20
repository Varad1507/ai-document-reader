import { useState } from "react";
import "./App.css";

const API_BASE_URL = "http://127.0.0.1:8000";

function App() {
  const [file, setFile] = useState(null);
  const [documentId, setDocumentId] = useState(null);
  const [documentName, setDocumentName] = useState("");

  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");

  const [uploading, setUploading] = useState(false);
  const [asking, setAsking] = useState(false);

  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const handleFileChange = (event) => {
    const selectedFile = event.target.files[0];

    setError("");
    setSuccess("");
    setAnswer("");

    if (!selectedFile) {
      setFile(null);
      return;
    }

    if (selectedFile.type !== "application/pdf") {
      setError("Please select a PDF file.");
      setFile(null);
      return;
    }

    setFile(selectedFile);
    setDocumentName(selectedFile.name);
  };

  const handleUpload = async () => {
    if (!file) {
      setError("Please select a PDF file first.");
      return;
    }

    setUploading(true);
    setError("");
    setSuccess("");
    setAnswer("");

    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await fetch(
        `${API_BASE_URL}/api/documents/upload`,
        {
          method: "POST",
          body: formData,
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Failed to upload document.");
      }

      setDocumentId(data.document_id);
      setDocumentName(data.filename);

      setSuccess(
        `Document uploaded successfully. Extracted ${data.text_length} characters.`
      );
    } catch (err) {
      setError(err.message || "Something went wrong during upload.");
    } finally {
      setUploading(false);
    }
  };

  const handleAskQuestion = async () => {
    if (!documentId) {
      setError("Please upload a document first.");
      return;
    }

    if (!question.trim()) {
      setError("Please enter a question.");
      return;
    }

    setAsking(true);
    setError("");
    setAnswer("");

    try {
      const response = await fetch(
        `${API_BASE_URL}/api/documents/${documentId}/ask`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            question: question.trim(),
          }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Failed to process question.");
      }

      setAnswer(data.answer);
    } catch (err) {
      setError(err.message || "Something went wrong while asking the AI.");
    } finally {
      setAsking(false);
    }
  };

  const handleReset = () => {
    setFile(null);
    setDocumentId(null);
    setDocumentName("");
    setQuestion("");
    setAnswer("");
    setError("");
    setSuccess("");
  };

  return (
    <div className="app">
      <header className="navbar">
        <div className="brand">
          <div className="brand-icon">✦</div>
          <span>DocuMind</span>
        </div>

        <div className="status">
          <span className="status-dot"></span>
          AI Document Reader
        </div>
      </header>

      <main className="container">
        <section className="hero">
          <p className="eyebrow">AI-POWERED DOCUMENT READER</p>

          <h1>
            Read your documents.
            <br />
            <span>Ask anything.</span>
          </h1>

          <p className="hero-text">
            Upload a PDF and use AI to understand, analyze and ask questions
            about its content.
          </p>
        </section>

        <section className="card">
          <div className="card-header">
            <div>
              <h2>Upload Document</h2>
              <p>Upload a PDF to start asking questions.</p>
            </div>
          </div>

          <label className="upload-area">
            <input
              type="file"
              accept=".pdf,application/pdf"
              onChange={handleFileChange}
            />

            <div className="upload-icon">↑</div>

            {file ? (
              <>
                <h3>{file.name}</h3>
                <p>{(file.size / 1024 / 1024).toFixed(2)} MB</p>
              </>
            ) : (
              <>
                <h3>Choose a PDF file</h3>
                <p>Click here to browse your computer</p>
              </>
            )}
          </label>

          <div className="button-row">
            <button
              className="primary-button"
              onClick={handleUpload}
              disabled={!file || uploading}
            >
              {uploading ? "Uploading..." : "Upload Document"}
            </button>

            {(file || documentId) && (
              <button className="secondary-button" onClick={handleReset}>
                Reset
              </button>
            )}
          </div>

          {success && <div className="success-message">✓ {success}</div>}

          {error && <div className="error-message">⚠ {error}</div>}
        </section>

        {documentId && (
          <section className="card document-card">
            <div className="document-info">
              <div className="document-icon">PDF</div>

              <div>
                <p className="label">CURRENT DOCUMENT</p>
                <h3>{documentName}</h3>
                <p className="document-status">
                  ✓ Processed successfully · Document ID: {documentId}
                </p>
              </div>
            </div>
          </section>
        )}

        {documentId && (
          <section className="card">
            <div className="card-header">
              <div>
                <h2>Ask your document</h2>
                <p>
                  Ask a question and the AI will answer using the document
                  content.
                </p>
              </div>
            </div>

            <div className="question-box">
              <textarea
                value={question}
                onChange={(event) => setQuestion(event.target.value)}
                placeholder="Example: What is this document about?"
                rows="4"
              />

              <button
                className="primary-button ask-button"
                onClick={handleAskQuestion}
                disabled={asking || !question.trim()}
              >
                {asking ? "Thinking..." : "Ask AI →"}
              </button>
            </div>
          </section>
        )}

        {answer && (
          <section className="card answer-card">
            <div className="answer-header">
              <div className="ai-icon">✦</div>

              <div>
                <p className="label">AI ANSWER</p>
                <h2>Here's what I found</h2>
              </div>
            </div>

            <div className="answer-content">
              {answer.split("\n").map((line, index) => (
                <p key={index}>
                  {line || "\u00A0"}
                </p>
              ))}
            </div>
          </section>
        )}

        <footer>
          <p>
            AI Document Reader · React + FastAPI + Supabase + Mistral
          </p>
        </footer>
      </main>
    </div>
  );
}

export default App;