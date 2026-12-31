import Chakra from "./Chakra";
import Pill from "lucide-react/dist/esm/icons/pill.js";
import Flask from "lucide-react/dist/esm/icons/flask-conical.js";
import Camera from "lucide-react/dist/esm/icons/camera.js";
import React, { useState, useRef, useEffect } from "react";
import BookOpenCheck from "lucide-react/dist/esm/icons/book-open-check.js";
import ArrowRight from "lucide-react/dist/esm/icons/arrow-right.js";
import FileText from "lucide-react/dist/esm/icons/file-text.js";
import Mic from "lucide-react/dist/esm/icons/mic.js";
import Square from "lucide-react/dist/esm/icons/square.js";
import Languages from "lucide-react/dist/esm/icons/languages.js";
import Chat from "lucide-react/dist/esm/icons/message-circle.js";
import CloudUpload from "lucide-react/dist/esm/icons/cloud-upload.js";
import Send from "lucide-react/dist/esm/icons/send.js";
import { useVoiceRecorder } from "./utils/useVoiceRecorder";

const languages = {
  en: "English",
  hi: "हिन्दी",
  bn: "বাংলা",
  ta: "தமிழ்",
  te: "తెలుగు",
  mr: "मराठी",
  gu: "ગુજરાતી",
  kn: "ಕನ್ನಡ",
  ml: "മലയാളം",
  pa: "ਪੰਜਾਬੀ",
  od: "ଓଡ଼ିଆ",
  as: "অসমীয়া",
  brx: "बड़ो",
  doi: "डोगरी",
  kok: "कोंकणी",
  ks: "کٲشُر",
  mai: "मैथिली",
  mni: "মণিপুরী",
  ne: "नेपाली",
  sa: "संस्कृतम्",
  sat: "ᱥᱟᱱᱛᱟᱲᱤ",
  sd: "سنڌي",
  ur: "اردو",
};
async function post(path, value) {
  const r = await fetch("/api/" + path, {
    method: "POST",
    ...(value instanceof FormData
      ? { body: value }
      : {
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(value),
        }),
  });
  if (r.status === 409)
    throw Error("Multiple cases found. Upload one patient at a time.");
  if (r.status === 401) {
    location.reload();
    throw Error("Session expired");
  }
  if (!r.ok)
    throw Error(
      r.status === 413
        ? "Choose a document under 4.5 MB."
        : "Could not complete this step. Please try again.",
    );
  return path === "speak" ? r.blob() : r.json();
}
export default function App({ user }) {
  const selection = useRef("auto");
  const [documentData, setDocument] = useState(null);
  function pick(kind) {
    selection.current = kind;
    unlock();
    input.current.value = "";
    input.current.click();
  }
  const [panel, tab] = useState("Upload");
  const panels = {
    Upload: CloudUpload,

    Report: FileText,
    "AI chat": Chat,
  };
  function openPanel(next) {
    tab(next);
    window.scrollTo(0, 0);
  }
  async function signOut() {
    stop();
    const resp = await fetch("/api/logout", { method: "POST" });
    if (resp.ok) location.reload();
    else E("Could not sign out. Please retry.");
  }

  const [lang, L] = useState("en"),
    [file, F] = useState(),
    [busy, B] = useState(""),
    [error, E] = useState(""),
    [result, R] = useState(),
    [chat, H] = useState([]),
    [question, Q] = useState(""),
    [playing, P] = useState(false);
  const input = useRef(),
    audio = useRef(),
    end = useRef();
  const meter = useRef(),
    camera = useRef(),
    context = useRef();
  const voice = useVoiceRecorder({ meter, onTranscript: Q, onError: E });
  const language = lang + "-IN";
  const blocked = !!busy || voice.isRecording || voice.isTranscribing;
  useEffect(
    () => () => {
      window.speechSynthesis?.cancel();
      audio.current?.pause();
      audio.current = null;
      context.current?.close();
    },
    [],
  );
  function unlock() {
    try {
      const ctx = (context.current ??= new AudioContext());
      ctx.resume().catch(() => {});
    } catch {}
  }
  useEffect(() => {
    if (chat.length) end.current?.scrollIntoView({ behavior: "smooth" });
  }, [chat]);
  function stop() {
    window.speechSynthesis?.cancel();
    audio.current?.pause();
    audio.current = null;
    P(false);
  }
  function edit() {
    stop();
    R(null);
    H([]);
    Q("");
    E("");
  }
  async function run(label, fn) {
    E("");
    B(label);
    try {
      await fn();
    } catch (e) {
      E(
        e.message.includes("Try a smaller") ||
          e.message.startsWith("Multiple cases")
          ? e.message
          : "Could not complete this step. Please try again.",
      );
    } finally {
      B("");
    }
  }
  function upload(f, kind = "auto") {
    if (!f || blocked) return;
    if (
      !["image/png", "image/jpeg", "application/pdf"].includes(f.type) ||
      f.size > 4500000
    )
      return E("Choose a JPG, PNG or PDF under 4.5 MB.");
    unlock();
    edit();
    tab("Report");
    F(f);
    setDocument(null);
    run("Reading your document…", async () => {
      const data = new FormData();
      data.append("file", f);
      data.append("kind", kind);
      const scan = await post("read", data);
      const age = scan.text.match(
        /\bage(?:\s*\/\s*sex)?\s*[:| ]+\s*(\d{1,3})(?![\d.]|\s*(?:months?|days?|weeks?|mo)\b)/i,
      )?.[1];
      const sex = scan.text.match(
        /(?:\bsex\s*[:|]\s*|\bAge\s*\/\s*Sex\s*[:| ]+\d+\s*(?:years?|yrs?|Y)?\s*\/\s*)(male|female|m|f)\b/i,
      )?.[1];
      const doc = {
        text: scan.text,
        patient: scan.patient || "",
        age: age && Number(age) <= 120 ? Number(age) : null,
        sex: sex ? (/^f/i.test(sex) ? "Female" : "Male") : "Unknown",
        uncertain_dose: scan.uncertain,
      };
      setDocument(doc);
      B("Preparing your report…");
      await explain(doc, language);
    });
  }
  async function explain(doc, code, q = "") {
    const data = await post("help", {
      ...doc,
      language: code,
      question: q,
      history: q ? chat.slice(-8) : [],
    });
    if (q) {
      H([...chat, q, data.answer]);
      Q("");
    } else {
      R(data);
      tab("Report");
      window.scrollTo(0, 0);
    }
    const detail =
      q || data.uncertain
        ? ""
        : data.items
            .map((row) =>
              [
                row.label,
                formattedValue(row).value,
                row.interval,
                row.directions,
                row.meaning,
              ]
                .filter(Boolean)
                .join(". "),
            )
            .filter(Boolean)
            .join(". ");
    speak([data.answer, detail].filter(Boolean).join(" "), code);
  }
  function help(q) {
    unlock();
    stop();
    run("Preparing an answer…", () => explain(documentData, language, q));
  }
  async function speak(value, code) {
    stop();
    const player = (audio.current = new Audio());
    P(true);
    if (!Object.keys(languages).slice(0, 11).includes(code.split("-")[0])) {
      if (!window.speechSynthesis) {
        stop();
        return;
      }
      const msg = new SpeechSynthesisUtterance(value);
      msg.lang = code;
      msg.onend = msg.onerror = () => {
        if (audio.current === player) stop();
      };
      window.speechSynthesis.speak(msg);
      return;
    }
    try {
      const ctx = context.current;
      if (ctx?.state === "running") {
        meter.current = ctx.createAnalyser();
        meter.current.fftSize = 256;
        ctx
          .createMediaElementSource(player)
          .connect(meter.current)
          .connect(ctx.destination);
      }
    } catch {
      meter.current = null;
    }
    const chunks = [];
    for (const phrase of value.split(/(?<=[.!?।])\s+/u)) {
      const last = chunks.length - 1;
      if (last >= 0 && chunks[last].length + phrase.length < 420)
        chunks[last] += " " + phrase;
      else
        chunks.push(
          ...(phrase.match(/[\s\S]{1,420}(?:\s|$)|[\s\S]{1,420}/g) || []),
        );
    }

    E("");
    try {
      for (const chunk of chunks) {
        const blob = await post("speak", { language: code, text: chunk });
        if (audio.current !== player) return;
        const url = URL.createObjectURL(blob);
        try {
          player.src = url;
          await player.play();
          if (audio.current !== player) {
            player.pause();
            return;
          }

          const finished = await new Promise((resolve, reject) => {
            player.onended = () => resolve(true);
            player.onpause = () => resolve(player.ended);
            player.onerror = reject;
          });
          if (!finished || audio.current !== player) return;
        } finally {
          URL.revokeObjectURL(url);
        }
      }
    } catch {
      if (audio.current === player) E("Audio unavailable. Please try again.");
    } finally {
      if (audio.current === player) {
        audio.current = null;
        P(false);
      }
    }
  }
  const [mode, title, detail] = voice.isRecording
    ? ["listening", "Listening", "Speak now. Tap stop when finished."]
    : voice.isTranscribing
      ? ["thinking", "Transcribing", "Turning your question into text."]
      : playing
        ? ["speaking", "Speaking", languages[lang] + " · Reading aloud"]
        : busy
          ? busy.startsWith("Reading")
            ? ["scanning", "Scanning", busy]
            : [
                "thinking",
                busy.includes("audio") ? "Preparing voice" : "Thinking",
                busy,
              ]
          : ["idle", "", ""];
  return (
    <>
      <header>
        <strong>
          <BookOpenCheck />
          SehatPatra
        </strong>
        <div className="tools">
          <label className="language">
            <Languages />
            <select
              aria-label="Explanation language"
              disabled={blocked}
              value={lang}
              onChange={(e) => {
                const next = e.target.value;
                unlock();
                L(next);
                edit();
                if (documentData) {
                  tab("Report");
                  run("Preparing your report…", () =>
                    explain(documentData, next + "-IN"),
                  );
                }
              }}
            >
              {Object.entries(languages).map(([k, v]) => (
                <option value={k} key={k}>
                  {v}
                </option>
              ))}
            </select>
          </label>
          <button
            className="light"
            disabled={blocked}
            title={user}
            onClick={signOut}
          >
            Sign out
          </button>
        </div>
      </header>
      <main>
        <div className="workspace">
          <div className="rail">
            <div className="menu" aria-label="Workspace">
              {Object.entries(panels).map(([name, Icon]) => (
                <button
                  key={name}
                  aria-current={panel === name ? "page" : undefined}
                  disabled={blocked}
                  onClick={() => openPanel(name)}
                >
                  <Icon />
                  {name}
                </button>
              ))}
            </div>
            {(busy || playing || voice.isRecording || voice.isTranscribing) && (
              <Chakra {...{ mode, title, detail, meter }}>
                {playing ? (
                  <button onClick={stop}>
                    <Square />
                    Stop audio
                  </button>
                ) : voice.isRecording ? (
                  <button onClick={voice.toggleRecording}>
                    <Square />
                    Stop recording
                  </button>
                ) : null}
              </Chakra>
            )}
          </div>
          <div className="work">
            {file && panel !== "Upload" && (
              <div className="row">
                <b>
                  <FileText />
                  {file.name}
                </b>
                <button
                  className="light"
                  disabled={blocked}
                  onClick={() => location.reload()}
                >
                  Start over
                </button>
              </div>
            )}
            {panel !== "Upload" && !result ? (
              <article className="empty">
                <h2>
                  {busy ||
                    (file
                      ? "Report unavailable"
                      : "Your report will appear here")}
                </h2>
                {!busy && (
                  <button
                    onClick={() => (file ? upload(file) : openPanel("Upload"))}
                  >
                    {file ? "Try again" : "Upload document"}
                  </button>
                )}
              </article>
            ) : panel === "Upload" ? (
              <section className="home">
                <h1>Upload a document</h1>
                <p>Choose a prescription or lab report to get started.</p>
                <div className="features">
                  <button onClick={() => pick("prescription")}>
                    <Pill />
                    <span>
                      Prescription<small>Handwriting & printed text</small>
                    </span>
                    <ArrowRight />
                  </button>
                  <button onClick={() => pick("lab")}>
                    <Flask />
                    <span>
                      Lab report<small>Results & reference ranges</small>
                    </span>
                    <ArrowRight />
                  </button>
                </div>
                <article
                  onDragOver={(e) => e.preventDefault()}
                  onDrop={(e) => {
                    e.preventDefault();
                    upload(e.dataTransfer.files[0]);
                  }}
                >
                  <div className="drop">
                    <CloudUpload size={44} />
                    <h2>Drop a photo or PDF here</h2>
                    <p>JPG, PNG or PDF · Up to 4.5 MB</p>
                    <input
                      hidden
                      ref={input}
                      type="file"
                      accept=".jpg,.jpeg,.png,.pdf"
                      onChange={(e) =>
                        upload(e.target.files[0], selection.current)
                      }
                    />
                    <input
                      hidden
                      ref={camera}
                      type="file"
                      accept="image/jpeg,image/png"
                      capture="environment"
                      onChange={(e) => upload(e.target.files[0])}
                    />
                    <div className="actions">
                      <button onClick={() => pick("auto")}>
                        Choose file <ArrowRight />
                      </button>
                      <button
                        className="light"
                        onClick={() => {
                          unlock();
                          camera.current.click();
                        }}
                      >
                        <Camera />
                        Take photo
                      </button>
                    </div>
                  </div>
                  {file && (
                    <p>
                      Uploading a new file replaces the current report and chat.
                    </p>
                  )}
                </article>
              </section>
            ) : panel === "Report" ? (
              <section className="results" lang={lang}>
                <div className="row">
                  <h1>{documentData.patient || "Your report"}</h1>
                  <button onClick={() => openPanel("AI chat")}>
                    <Chat />
                    Ask a question
                  </button>
                </div>
                <p className="identity">
                  {[
                    documentData.age !== null && documentData.age + " years",
                    documentData.sex !== "Unknown" && documentData.sex,
                  ]
                    .filter(Boolean)
                    .join(" · ")}
                </p>
                <article className="overview">
                  <h2>At a glance</h2>
                  <div dir="auto">
                    <Paragraphs value={result.answer} />
                  </div>
                </article>
                {["lab", "medicine", "plan", "other"].map((k) => {
                  const rows = result.items.filter(
                    (row) => (row.kind || "other") === k,
                  );
                  if (!rows.length) return null;
                  return (
                    <section key={k}>
                      <h2>
                        {
                          {
                            lab: "Lab results",
                            medicine: "Medicines listed",
                            plan: "Next steps",
                            other: "Report details",
                          }[k]
                        }
                      </h2>
                      <div className="itemGrid">
                        {rows.map((row, i) => (
                          <ResultCard
                            key={i}
                            row={row}
                            uncertain={result.uncertain}
                          />
                        ))}
                      </div>
                    </section>
                  );
                })}
                {result.omitted && <p>Partial report</p>}
              </section>
            ) : (
              <article className="chat">
                <h2>Ask about this document</h2>
                <p>Try asking what to discuss at your next visit.</p>
                <div className="messages">
                  {chat.map((m, i) => (
                    <div key={i} dir="auto" className={i % 2 ? "reply" : "ask"}>
                      <small className="speakerName">
                        {i % 2 ? "SehatPatra" : "You"}
                      </small>
                      <Paragraphs value={m} />
                    </div>
                  ))}
                  <div ref={end} />
                </div>
                <form
                  onSubmit={(e) => {
                    e.preventDefault();
                    if (question.trim() && !blocked) help(question.trim());
                  }}
                >
                  <input
                    value={question}
                    disabled={blocked}
                    maxLength={1200}
                    placeholder="Ask in your language"
                    onChange={(e) => Q(e.target.value)}
                  />
                  <button
                    type="button"
                    aria-label={
                      voice.isRecording ? "Stop recording" : "Record question"
                    }
                    disabled={!!busy || voice.isTranscribing}
                    onClick={() => {
                      stop();
                      voice.toggleRecording();
                    }}
                  >
                    {voice.isRecording ? <Square /> : <Mic />}
                  </button>
                  <button
                    aria-label="Send"
                    disabled={blocked || !question.trim()}
                  >
                    <Send />
                  </button>
                </form>
                {voice.isRecording
                  ? "Tap stop to finish"
                  : voice.isTranscribing
                    ? "Listening…"
                    : ""}
              </article>
            )}
          </div>
        </div>
        {error && (
          <div role="status">
            {error}
            {!busy && <button onClick={() => E("")}>Close</button>}
          </div>
        )}
      </main>
    </>
  );
}

function Paragraphs({ value }) {
  return value
    .split(/\n+/)
    .filter(Boolean)
    .map((part, i) => <p key={i}>{part.replaceAll("**", "")}</p>);
}
function formattedValue(row) {
  const raw = row.value || "";
  const flag =
    row.kind === "lab" && raw.match(/^(.*?\d)\s+(H|L|High|Low)(?=\s|$)/i);
  return flag
    ? {
        value: raw.replace(flag[0], flag[1]),
        status: /^h/i.test(flag[2]) ? "High" : "Low",
      }
    : { value: raw };
}
function ResultCard({ row, uncertain }) {
  const parts = row.source
    .split("|")
    .map((x) => x.trim())
    .filter(Boolean);
  const lab = row.kind === "lab",
    med = row.kind === "medicine";
  const name = row.label || (lab || med ? parts[0] : null);
  const display = formattedValue(row);
  const value = display.value || (lab ? parts.slice(1, 3).join(" ") : "");
  const interval = row.interval || (lab ? parts.slice(3).join(" ") : "");
  return (
    <article className="resultCard" dir="auto">
      {name && (
        <h3>
          {med ? <Pill /> : lab ? <Flask /> : null}
          {name}
        </h3>
      )}
      {value && (
        <div className="metric">
          {value}
          {display.status && (
            <span className="flagLabel">{display.status}</span>
          )}
        </div>
      )}
      {interval && (
        <div className="range">
          Reference range{" "}
          <strong>{interval.replace(/^normal\s*:\s*/i, "")}</strong>
        </div>
      )}
      {row.directions && <div className="schedule">{row.directions}</div>}
      {med && uncertain && <p>Exact dose unclear</p>}
      {row.meaning && <Paragraphs value={row.meaning} />}
    </article>
  );
}
