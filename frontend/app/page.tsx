"use client";
import { useState, useRef, type FormEvent } from "react";

const modes = {
  chat: {
    label: "Chat",
    title: "Conversación",
    help: "Pregunta al modelo local sin consultar documentos.",
    hint: "¿Qué quieres explorar?",
  },
  knowledge: {
    label: "Documentos",
    title: "Consulta documental",
    help: "Contrasta la respuesta con los fragmentos recuperados.",
    hint: "Pregunta sobre un documento indexado…",
  },
  agent: {
    label: "Especialistas",
    title: "Especialistas",
    help: "Elige el enfoque para el análisis de tu consulta.",
    hint: "Describe el problema que quieres revisar…",
  },
};
type Mode = keyof typeof modes;
type Session = {
  role: "admin" | "analyst";
  access_token: string;
  model: string;
  simulation: boolean;
};
type Source = { id: string; score: number; excerpt: string };
type Answer = { answer: string; sources?: Source[]; question: string };
const paths = {
  chat: "M21 14a4 4 0 0 1-4 4H9l-6 4V6a3 3 0 0 1 3-3h12a3 3 0 0 1 3 3z M8 9h8M8 13h5",
  knowledge: "M5 3h9l5 5v13H5z M14 3v6h5M9 13h6M9 17h4",
  agent:
    "M8 20h8V13H8z M9 6a3 3 0 1 0 6 0a3 3 0 1 0-6 0 M4 19H2v-6h3 M20 19h2v-6h-3 M3 6v4M1 8h4M21 6v4M19 8h4",
  send: "M12 20V4m-7 7 7-7 7 7",
  upload: "M12 16V3m-5 5 5-5 5 5M3 14v6h18v-6",
  exit: "M10 4H4v16h6M9 12h12m-5-5 5 5-5 5",
  sparkle: "M10 3q0 9-8 9 8 0 8 9 0-9 8-9-8 0-8-9z M19 2v6m-3-3h6",
  chip: "M5 5h14v14H5z M9 9h6v6H9zM9 2v3m6-3v3M9 19v3m6-3v3M2 9h3m-3 6h3M19 9h3m-3 6h3",
};
function Icon({ name }: { name: keyof typeof paths }) {
  return (
    <svg
      aria-hidden="true"
      viewBox="0 0 24 24"
      width="20"
      height="20"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.7"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <path d={paths[name]} />
    </svg>
  );
}
function Brand() {
  return (
    <div className="brand">
      <svg width="36" height="36" viewBox="0 0 36 36" aria-hidden="true">
        <rect width="36" height="36" rx="11" fill="#6759ef" />
        <path
          d="M7 24 15 9l5 9m9-6-8 15-5-9"
          stroke="white"
          fill="none"
          strokeLinecap="round"
          strokeLinejoin="round"
          strokeWidth="3.5"
        />
      </svg>
      AIFlow <span>Architect</span>
    </div>
  );
}

function message(code: number) {
  return (
    (
      {
        401: "La sesión venció. Vuelve a ingresar.",
        403: "Esta acción requiere permisos de administrador.",
        413: "El archivo supera los 5 MiB.",
        422: "Revisa los datos. Usa un PDF con texto o un TXT en UTF-8.",
        502: "El modelo no respondió. Revisa Ollama y el modelo de chat.",
        503: "Servicio no disponible. Revisa la configuración, PostgreSQL y los modelos de Ollama.",
      } as Record<number, string>
    )[code] ?? "No se pudo completar la solicitud."
  );
}
export default function Home() {
  const [session, setSession] = useState<Session | null>(null);
  const [user, setUser] = useState("admin"),
    [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false),
    [error, setError] = useState("");
  function signOut(reason = "") {
    setSession(null);
    setPassword("");
    setError(reason);
    setBusy(false);
  }
  async function login(e: FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      const res = await fetch("/api/v1/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username: user.trim(), password }),
      });
      if (!res.ok) {
        setError(
          res.status === 401
            ? "Usuario o contraseña incorrectos."
            : message(res.status),
        );
        return;
      }
      setSession(await res.json());
      setPassword("");
    } catch {
      setError("No se pudo conectar con la API.");
    } finally {
      setBusy(false);
    }
  }
  if (session) return <Workspace session={session} signOut={signOut} />;
  return (
    <main className="login">
      <form onSubmit={login}>
        <Brand />
        <h1>Inicia sesión</h1>
        <p>Accede a tu espacio de trabajo local.</p>
        <label>
          Usuario
          <input
            autoComplete="username"
            required
            maxLength={100}
            value={user}
            onChange={(e) => setUser(e.target.value)}
          />
        </label>
        <label>
          Contraseña
          <input
            type="password"
            autoComplete="current-password"
            maxLength={256}
            required
            value={password}
            onChange={(e) => setPassword(e.target.value)}
          />
        </label>
        {error && <p role="alert">{error}</p>}
        <button className="primary" disabled={busy}>
          {busy ? "Ingresando…" : "Ingresar"}
        </button>
      </form>
    </main>
  );
}

function Workspace({
  session,
  signOut,
}: {
  session: Session;
  signOut: (reason?: string) => void;
}) {
  const [mode, setMode] = useState<Mode>("chat"),
    [role, setRole] = useState("architecture");
  const [text, setText] = useState(""),
    [result, setResult] = useState<Answer | null>(null);
  const [error, setError] = useState(""),
    [notice, setNotice] = useState(""),
    [busy, setBusy] = useState("");
  const upload = useRef<HTMLInputElement>(null);
  const modeInfo = modes[mode],
    admin = session.role === "admin";
  function switchMode(m: Mode) {
    setMode(m);
    setError("");
    setText("");
    setResult(null);
    setNotice("");
  }
  async function request(path: string, body: FormData | string) {
    const headers = new Headers({
      Authorization: "Bearer " + session.access_token,
    });
    if (typeof body === "string")
      headers.set("Content-Type", "application/json");
    const response = await fetch("/api/v1/" + path, {
      method: "POST",
      headers,
      body,
    });
    if (response.status === 401) {
      signOut(message(401));
      return;
    }
    if (!response.ok) {
      setError(message(response.status));
      return;
    }
    return await response.json();
  }
  async function run(e: FormEvent) {
    e.preventDefault();
    if (!text.trim() || busy) return;
    setError("");
    setBusy("Consultando…");
    setResult(null);
    try {
      const path =
        mode === "chat"
          ? "chat"
          : mode === "agent"
            ? "agents/run"
            : "knowledge/query";
      const prompt = text.trim();
      const data = await request(
        path,
        JSON.stringify(mode === "agent" ? { prompt, role } : { prompt }),
      );
      if (data) {
        setResult({ ...data, question: prompt });
        setText("");
      }
    } catch {
      setError("No se pudo conectar con la API.");
    } finally {
      setBusy("");
    }
  }
  async function indexFile(file: File) {
    setError("");
    setNotice("");
    if (file.size > 5242880) {
      setError(message(413));
      return;
    }
    setBusy("Indexando…");
    setResult(null);
    const form = new FormData();
    form.append("file", file);
    try {
      const data = await request("documents/upload", form);
      if (data)
        setNotice(
          file.name +
            " · " +
            data.chunks +
            (data.chunks === 1
              ? " fragmento indexado"
              : " fragmentos indexados"),
        );
    } catch {
      setError("No se pudo completar la carga.");
    } finally {
      setBusy("");
    }
  }
  return (
    <div className="shell">
      <aside>
        <Brand />
        <span className="kicker">Espacio de trabajo</span>
        <nav aria-label="Modos">
          {(Object.keys(modes) as Mode[]).map((m) => (
            <button
              key={m}
              aria-pressed={mode === m}
              disabled={!!busy}
              onClick={() => switchMode(m)}
            >
              <Icon name={m} />
              {modes[m].label}
            </button>
          ))}
        </nav>
        <div className="account">
          <span className="avatar">{admin ? "AD" : "AN"}</span>
          <div>
            <strong>{admin ? "Administrador" : "Analista"}</strong>
            <small>{session.role}</small>
          </div>
          <button
            aria-label="Cerrar sesión"
            title="Cerrar sesión"
            onClick={() => signOut()}
          >
            <Icon name="exit" />
          </button>
        </div>
      </aside>
      <main className="workspace">
        <header>
          <span className="crumb">
            <Icon name={mode} />
            {modeInfo.label}
          </span>
          <span className="model">
            <Icon name="chip" />
            {session.simulation ? "Simulador de pruebas" : session.model}
          </span>
        </header>
        <div className="content">
          <div className="heading">
            <div>
              <h1>{modeInfo.title}</h1>
              <p>{modeInfo.help}</p>
            </div>
            {mode === "knowledge" && admin && (
              <>
                <input
                  hidden
                  type="file"
                  accept=".pdf,.txt"
                  ref={upload}
                  onChange={(e) => {
                    const file = e.target.files?.[0];
                    if (file) void indexFile(file);
                    e.target.value = "";
                  }}
                />
                <button
                  className="secondary"
                  disabled={!!busy}
                  onClick={() => upload.current?.click()}
                >
                  <Icon name="upload" />
                  Subir documento
                </button>
              </>
            )}
          </div>
          {mode === "knowledge" && (
            <div className="note" role="status">
              <Icon name="knowledge" />
              {notice ||
                (admin
                  ? "PDF o TXT · Hasta 5 MiB · 100 páginas por PDF"
                  : "Acceso de consulta · Biblioteca compartida")}
            </div>
          )}
          {mode === "agent" && (
            <label>
              Especialidad
              <select
                disabled={!!busy}
                value={role}
                onChange={(e) => {
                  setRole(e.target.value);
                  setResult(null);
                }}
              >
                <option value="architecture">Arquitectura de software</option>
                <option value="security">Seguridad</option>
                <option value="research">Investigación</option>
              </select>
            </label>
          )}
          {error && <p role="alert">{error}</p>}
          <div className="exchange" aria-live="polite">
            {result ? (
              <>
                <div className="question">{result.question}</div>
                <article>
                  <h2>
                    <span>
                      <Icon name="sparkle" />
                    </span>
                    AIFlow
                  </h2>
                  <p className="answer">{result.answer}</p>
                  {!!result.sources?.length && (
                    <div className="sources">
                      <h3>Fuentes recuperadas</h3>
                      {result.sources.map((src, i) => (
                        <div className="source" key={src.id}>
                          <strong>
                            [{i + 1}] Fragmento{" "}
                            {Number(src.id.split(":").at(-1)) >= 0 &&
                            src.id.includes(":")
                              ? Number(src.id.split(":").at(-1)) + 1
                              : i + 1}
                          </strong>
                          <p>{src.excerpt}</p>
                          <small>{src.id}</small>
                        </div>
                      ))}
                    </div>
                  )}
                </article>
              </>
            ) : (
              <div className="empty">
                <span>
                  <Icon name={busy ? "sparkle" : mode} />
                </span>
                <h2>{busy || modeInfo.hint}</h2>
                <p>
                  {!busy &&
                    (mode === "knowledge"
                      ? "Las fuentes relevantes aparecerán junto a la respuesta."
                      : "Cada consulta se procesa de manera independiente.")}
                </p>
              </div>
            )}
          </div>
          <form className="composer" onSubmit={run}>
            <textarea
              aria-label="Consulta"
              maxLength={12000}
              disabled={!!busy}
              placeholder={modeInfo.hint}
              value={text}
              onChange={(e) => setText(e.target.value)}
              onKeyDown={(e) => {
                if (
                  e.key === "Enter" &&
                  !e.shiftKey &&
                  !e.nativeEvent.isComposing
                ) {
                  e.preventDefault();
                  e.currentTarget.form?.requestSubmit();
                }
              }}
            />
            <div>
              <small>Enter para enviar · Mayús + Enter para otra línea</small>
              <button
                disabled={!!busy || !text.trim()}
                className="primary"
                aria-label="Enviar"
              >
                <Icon name="send" />
              </button>
            </div>
          </form>
          <small className="foot">
            Verifica las respuestas antes de utilizarlas.
          </small>
        </div>
      </main>
    </div>
  );
}
