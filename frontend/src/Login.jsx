import React, { useState, useRef } from "react";
import App from "./App";
import Chakra from "./Chakra";
import Book from "lucide-react/dist/esm/icons/book-open-check.js";
import Play from "lucide-react/dist/esm/icons/play-circle.js";
import "./workspace.css";

export default function Login() {
  const [user, U] = useState(null),
    [show, V] = useState(false);
  const dialog = useRef(),
    meter = useRef();
  function openDemo() {
    U("Demo account");
  }
  if (user) return <App user={user} />;
  return (
    <main className="entry">
      <section className="cover">
        <img
          alt="A mother and daughter reading a lab report together"
          src="/family.png"
        />
        <Chakra mode="idle" meter={meter} />
        <div className="caption">
          <h1>Your report, in your words.</h1>
          <p>
            Read a prescription, hear your results and ask questions in your
            language.
          </p>
          <button
            onClick={() => {
              V(true);
              dialog.current.showModal();
            }}
          >
            <Play />
            Watch demo
          </button>
        </div>
      </section>
      <section className="credentials">
        <strong>
          <Book />
          SehatPatra
        </strong>
        <h2>Welcome to SehatPatra</h2>
        <p>Open the demonstration account to explore the report reader.</p>
        <button className="demo-account" onClick={openDemo}>
          <Play /> Open demo account
        </button>
      </section>

      <dialog ref={dialog} onClose={() => V(false)}>
        <div className="row">
          <b>SehatPatra · Blood sugar report and handwritten prescription</b>
          <button onClick={() => dialog.current.close()}>Close</button>
        </div>
        {show && <video controls autoPlay playsInline src="/demo.mp4" />}
      </dialog>
    </main>
  );
}
