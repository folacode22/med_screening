import React, { useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import "./styles.css";

// Backend URL: set VITE_API_URL on Vercel. Empty in local dev (Vite proxy is used).
const API = (import.meta.env.VITE_API_URL || "").replace(/\/$/, "");

const api = async (path, options) => {
  const res = await fetch(API + path, { headers: { "Content-Type": "application/json" }, ...options });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || "Request failed");
  return data;
};

function App() {
  const [online, setOnline] = useState(null);
  const [questions, setQuestions] = useState([]);
  const [stage, setStage] = useState("disclaimer");
  const [accepted, setAccepted] = useState(false);
  const [sessionId, setSessionId] = useState(null);
  const [idx, setIdx] = useState(0);
  const [chat, setChat] = useState([]);
  const [text, setText] = useState("");
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const endRef = useRef(null);

  useEffect(() => {
    // Render free servers sleep when idle, so retry for about a minute while it wakes up.
    let cancelled = false;
    const connect = async (tries) => {
      try {
        await api("/health");
        const qs = await api("/api/v1/questions");
        if (!cancelled) { setOnline(true); setQuestions(qs); setError(""); }
      } catch {
        if (cancelled) return;
        if (tries > 0) setTimeout(() => connect(tries - 1), 4000);
        else { setOnline(false); setError("Cannot reach the server. Please refresh and try again."); }
      }
    };
    connect(15);
    return () => { cancelled = true; };
  }, []);
  useEffect(() => endRef.current?.scrollIntoView({ behavior: "smooth" }), [chat]);

  const start = async () => {
    setError(""); setBusy(true);
    try {
      const s = await api("/api/v1/sessions", { method: "POST", body: JSON.stringify({ disclaimer_accepted: true }) });
      setSessionId(s.id); setIdx(0); setResult(null);
      setChat([{ from: "bot", text: "Hello! I will ask a few questions about how you feel. " + questions[0].text }]);
      setStage("chat");
    } catch (e) { setError(e.message); }
    setBusy(false);
  };

  const answer = async (value) => {
    const q = questions[idx];
    if (!value.trim()) return;
    setError(""); setBusy(true);
    try {
      await api(`/api/v1/sessions/${sessionId}/responses`, { method: "POST", body: JSON.stringify({ question_key: q.key, answer: value }) });
      const next = idx + 1;
      const msgs = [{ from: "user", text: value }];
      if (next < questions.length) {
        msgs.push({ from: "bot", text: questions[next].text });
        setChat((c) => [...c, ...msgs]); setIdx(next); setText("");
      } else {
        setChat((c) => [...c, ...msgs, { from: "bot", text: "Thank you. Preparing your guidance..." }]);
        const r = await api(`/api/v1/sessions/${sessionId}/screen`, { method: "POST" });
        setResult(r); setStage("result");
      }
    } catch (e) { setError(e.message); }
    setBusy(false);
  };

  const restart = () => { setStage("disclaimer"); setAccepted(false); setChat([]); setResult(null); setIdx(0); setText(""); };
  const q = questions[idx];
  const pct = questions.length ? Math.round((idx / questions.length) * 100) : 0;

  return (
    <div className="app">
      <header>
        <h1>LASU Malaria &amp; Febrile Disease Screening</h1>
        <span className={"dot " + (online ? "ok" : online === false ? "bad" : "wait")}>{online ? "Server connected" : online === false ? "Server offline" : "Connecting (server may take up to a minute to wake)..."}</span>
      </header>

      {stage === "disclaimer" && (
        <section className="card">
          <h2>Before you start</h2>
          <p>This chatbot collects your symptoms and gives <b>preliminary guidance only</b>. It is <b>not a diagnosis</b>, does not prescribe drugs and does not replace a malaria test (RDT or microscopy) or a doctor.</p>
          <p>If you feel very sick, confused, have fits or trouble breathing, go to a hospital now.</p>
          <label className="check">
            <input type="checkbox" checked={accepted} onChange={(e) => setAccepted(e.target.checked)} />
            I understand this is not a diagnostic tool.
          </label>
          <button disabled={!accepted || busy || !questions.length} onClick={start}>Start screening</button>
        </section>
      )}

      {stage === "chat" && q && (
        <section className="card">
          <div className="bar"><div style={{ width: pct + "%" }} /></div>
          <p className="small">Question {idx + 1} of {questions.length}</p>
          <div className="chat">
            {chat.map((m, i) => <div key={i} className={"bubble " + m.from}>{m.text}</div>)}
            <div ref={endRef} />
          </div>
          {q.type === "yesno" ? (
            <div className="row">
              <button disabled={busy} onClick={() => answer("yes")}>Yes</button>
              <button disabled={busy} className="alt" onClick={() => answer("no")}>No</button>
            </div>
          ) : (
            <div className="row">
              <input value={text} maxLength={100} placeholder="Type your answer" onChange={(e) => setText(e.target.value)} onKeyDown={(e) => e.key === "Enter" && answer(text)} />
              <button disabled={busy || !text.trim()} onClick={() => answer(text)}>Send</button>
            </div>
          )}
        </section>
      )}

      {stage === "result" && result && (
        <section className={"card result " + result.level}>
          <h2>{{ urgent: "Seek urgent care", high: "Get tested", moderate: "Monitor and consult", low: "No symptoms reported" }[result.level]}</h2>
          <p>{result.message}</p>
          {result.reported_symptoms.length > 0 && <p className="small"><b>Symptoms reported:</b> {result.reported_symptoms.join(", ").replaceAll("_", " ")}</p>}
          {result.warning_signs.length > 0 && <p className="small"><b>Warning signs:</b> {result.warning_signs.join(", ").replaceAll("_", " ")}</p>}
          <p className="small">{result.disclaimer}</p>
          <p className="small">Rules are not clinically validated. Session ID: {result.session_id}</p>
          <button onClick={restart}>Start new screening</button>
        </section>
      )}

      {error && <div className="error">{error}</div>}
    </div>
  );
}

createRoot(document.getElementById("root")).render(<App />);
