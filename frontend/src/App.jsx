import { useState } from "react";

const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8001";

export default function App() {
  const [url, setUrl] = useState("");
  const [question, setQuestion] = useState("");
  const [result, setResult] = useState(null);
  const [status, setStatus] = useState("");
  const [loading, setLoading] = useState(false);

  const handleIngest = async (e) => {
    e.preventDefault();
    if (!url.trim()) return;
    setLoading(true);
    setStatus("Crawling & indexing...");
    try {
      const res = await fetch(`${API}/ingest`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ urls: [url], max_pages: 20 }),
      });
      const data = await res.json();
      setStatus(data.message || "Indexed!");
      setUrl("");
    } catch {
      setStatus("Error indexing URL.");
    }
    setLoading(false);
  };

  const handleAsk = async (e) => {
    e.preventDefault();
    if (!question.trim()) return;
    setLoading(true);
    setResult(null);
    try {
      const res = await fetch(`${API}/ask`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question }),
      });
      const data = await res.json();
      setResult(data);
    } catch {
      setResult({ answer: "Error connecting to backend." });
    }
    setLoading(false);
  };

  return (
    <div style={{ maxWidth: 650, margin: "40px auto", fontFamily: "sans-serif", padding: 20 }}>
      <h2>Web-RAG Search Engine</h2>

      {/* Step 1: Index a Website */}
      <form onSubmit={handleIngest} style={{ display: "flex", gap: 8, marginBottom: 10 }}>
        <input
          type="url"
          placeholder="https://example.com"
          value={url}
          onChange={(e) => setUrl(e.target.value)}
          style={{ flex: 1, padding: 10 }}
        />
        <button type="submit" disabled={loading} style={{ padding: "10px 16px" }}>
          Index URL
        </button>
      </form>
      {status && <p style={{ color: "green", fontSize: 14 }}>{status}</p>}

      <hr style={{ margin: "24px 0" }} />

      {/* Step 2: Ask a Question */}
      <form onSubmit={handleAsk} style={{ display: "flex", gap: 8 }}>
        <input
          type="text"
          placeholder="Ask a question about indexed sites..."
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          style={{ flex: 1, padding: 10 }}
        />
        <button type="submit" disabled={loading} style={{ padding: "10px 16px" }}>
          {loading ? "Thinking..." : "Ask"}
        </button>
      </form>

      {/* Answer & Sources */}
      {result && (
        <div style={{ marginTop: 24, padding: 16, background: "#f4f4f5", borderRadius: 8 }}>
          <p style={{ lineHeight: 1.6 }}>{result.answer}</p>

          {result.sources?.length > 0 && (
            <div style={{ marginTop: 12, fontSize: 14 }}>
              <strong>Sources:</strong>
              <ul>
                {result.sources.map((s) => (
                  <li key={s.id}>
                    <a href={s.url} target="_blank" rel="noreferrer">{s.url}</a>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {result.metrics && (
            <small style={{ color: "#666" }}>
              Total: {result.metrics.total_ms} ms | Cost: ${result.metrics.estimated_cost_usd}
            </small>
          )}
        </div>
      )}
    </div>
  );
}
