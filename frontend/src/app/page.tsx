"use client";

import { FormEvent, useMemo, useState } from "react";
import { Activity, Bot, ChevronDown, Network, Send, ShieldCheck, Sparkles } from "lucide-react";

type Citation = {
  article_id: string;
  title: string;
  snippet: string;
  score: number;
};

type ReasoningStep = {
  agent: string;
  status: string;
  latency_ms: number;
  summary: string;
  details: Record<string, unknown>;
};

type ChatResponse = {
  conversation_id: string;
  route: "RAG" | "ACTION";
  answer: string;
  confidence: number;
  citations: Citation[];
  reasoning: ReasoningStep[];
  critic_score: number;
  retry_recommended: boolean;
};

type Message = {
  role: "user" | "assistant";
  text: string;
  response?: ChatResponse;
};

const quickPrompts = [
  "What is the parental leave policy?",
  "Please reset my password and open a ticket",
  "How do I submit an expense reimbursement?",
  "Check VPN status for my laptop"
];

export default function Home() {
  const [messages, setMessages] = useState<Message[]>([
    {
      role: "assistant",
      text: "EMARS is online. Ask an IT or HR question and I will route it through Router, Specialist, and Critic agents."
    }
  ]);
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  const stats = useMemo(() => {
    const responses = messages.flatMap((message) => (message.response ? [message.response] : []));
    const latency = responses.flatMap((response) => response.reasoning.map((step) => step.latency_ms));
    const avgLatency = latency.length ? Math.round(latency.reduce((sum, item) => sum + item, 0) / latency.length) : 0;
    return { queries: responses.length, avgLatency };
  }, [messages]);

  async function sendPrompt(prompt: string) {
    const trimmed = prompt.trim();
    if (!trimmed || isLoading) return;

    setInput("");
    setIsLoading(true);
    setMessages((current) => [...current, { role: "user", text: trimmed }]);

    try {
      const response = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: trimmed, employee_id: "DEMO-1024" })
      });

      if (!response.ok) throw new Error(`Request failed with ${response.status}`);
      const body = (await response.json()) as ChatResponse;
      setMessages((current) => [...current, { role: "assistant", text: body.answer, response: body }]);
    } catch (error) {
      setMessages((current) => [
        ...current,
        {
          role: "assistant",
          text: error instanceof Error ? error.message : "The backend did not return a valid response."
        }
      ]);
    } finally {
      setIsLoading(false);
    }
  }

  function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    void sendPrompt(input);
  }

  return (
    <main className="shell">
      <section className="chatPane">
        <header className="topbar">
          <div>
            <p className="eyebrow">Enterprise Multi-Agent Resolution System</p>
            <h1>EMARS</h1>
          </div>
          <div className="statusBadge">
            <ShieldCheck size={16} />
            Demo Mode
          </div>
        </header>

        <div className="messages" aria-live="polite">
          {messages.map((message, index) => (
            <article className={`message ${message.role}`} key={`${message.role}-${index}`}>
              <div className="avatar">{message.role === "assistant" ? <Bot size={18} /> : "U"}</div>
              <div className="bubble">
                <p>{message.text}</p>
                {message.response ? <ReasoningPanel response={message.response} /> : null}
              </div>
            </article>
          ))}
          {isLoading ? (
            <article className="message assistant">
              <div className="avatar">
                <Bot size={18} />
              </div>
              <div className="bubble muted">Routing through agent graph...</div>
            </article>
          ) : null}
        </div>

        <form className="composer" onSubmit={onSubmit}>
          <input
            aria-label="Ask EMARS"
            placeholder="Ask an IT or HR support question..."
            value={input}
            onChange={(event) => setInput(event.target.value)}
          />
          <button type="submit" aria-label="Send" disabled={isLoading}>
            <Send size={18} />
          </button>
        </form>
      </section>

      <aside className="sidebar">
        <section className="panel">
          <div className="panelTitle">
            <Network size={18} />
            Agent Graph
          </div>
          <div className="graph">
            <span>Router</span>
            <span>RAG / Action</span>
            <span>Critic</span>
            <span>Response</span>
          </div>
        </section>

        <section className="panel stats">
          <div className="panelTitle">
            <Activity size={18} />
            Session Stats
          </div>
          <dl>
            <div>
              <dt>Queries</dt>
              <dd>{stats.queries}</dd>
            </div>
            <div>
              <dt>Avg latency</dt>
              <dd>{stats.avgLatency} ms</dd>
            </div>
          </dl>
        </section>

        <section className="panel">
          <div className="panelTitle">
            <Sparkles size={18} />
            Quick Actions
          </div>
          <div className="quickActions">
            {quickPrompts.map((prompt) => (
              <button key={prompt} type="button" onClick={() => void sendPrompt(prompt)}>
                {prompt}
              </button>
            ))}
          </div>
        </section>
      </aside>
    </main>
  );
}

function ReasoningPanel({ response }: { response: ChatResponse }) {
  return (
    <details className="reasoning">
      <summary>
        <span>{response.route}</span>
        <span>Critic {response.critic_score}/10</span>
        <ChevronDown size={16} />
      </summary>
      <div className="steps">
        {response.reasoning.map((step) => (
          <section className="step" key={step.agent}>
            <div>
              <strong>{step.agent}</strong>
              <span>{step.latency_ms} ms</span>
            </div>
            <p>{step.summary}</p>
          </section>
        ))}
      </div>
      {response.citations.length ? (
        <div className="citations">
          {response.citations.map((citation) => (
            <div key={citation.article_id}>
              <strong>{citation.article_id}</strong>
              <span>{citation.title}</span>
            </div>
          ))}
        </div>
      ) : null}
    </details>
  );
}
