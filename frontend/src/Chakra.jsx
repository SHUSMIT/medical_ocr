import React, { useRef, useEffect } from "react";
const repeat = (n, fn) =>
  Array.from({ length: n }, (_, i) => (
    <g key={i} transform={"rotate(" + (360 * i) / n + ")"}>
      {fn(i)}
    </g>
  ));
export default function Chakra({ mode, title, detail, meter, children }) {
  const root = useRef(null);
  useEffect(() => {
    const el = root.current;
    let frame,
      level = 0;
    const node = meter.current;
    if (
      !node ||
      !["speaking", "listening"].includes(mode) ||
      matchMedia("(prefers-reduced-motion: reduce)").matches
    ) {
      el.style.setProperty("--pulse", 1);
      return;
    }
    const bins = new Uint8Array(node.frequencyBinCount);
    const bars = el.querySelectorAll(".wave rect");
    function tick() {
      node.getByteFrequencyData(bins);
      level = 0.75 * level + (0.25 * Math.max(...bins)) / 255;
      el.style.setProperty("--pulse", 1 + level * 0.18);
      bars.forEach(
        (bar, i) =>
          (bar.style.transform =
            "scaleY(" + (0.15 + bins[1 + Math.abs(i - 5) * 2] / 145) + ")"),
      );
      frame = requestAnimationFrame(tick);
    }
    tick();
    return () => {
      cancelAnimationFrame(frame);
      bars.forEach((bar) => (bar.style.transform = ""));
    };
  }, [mode, meter]);
  return (
    <aside ref={root} className={"guide " + mode}>
      
      <svg className="chakra" aria-hidden="true" viewBox="-160 -160 320 320">
        <defs>
          <linearGradient id="petal" x2="0" y2="1">
            <stop stopColor="var(--shine)" stopOpacity=".6" />
            <stop offset=".55" stopColor="#6956fa" stopOpacity=".14" />
            <stop offset="1" stopColor="#51dccc" stopOpacity=".35" />
          </linearGradient>
          <radialGradient id="heart">
            <stop stopColor="#485597" />
            <stop offset="1" stopColor="#141942" />
          </radialGradient>
        </defs>
        <g stroke="var(--shine)" fill="none">
          <circle r="142" strokeDasharray="1 5.2" strokeWidth="2" />
          <circle r="132" opacity=".3" />
          <g className="orbit">
            {repeat(12, (i) => (
              <circle
                cy="-132"
                r={i % 3 ? 2 : 4}
                fill={i % 3 ? "#f6c787" : "#fff"}
              />
            ))}
          </g>
          <g className="lotus">
            {repeat(24, (i) => (
              <path
                d="M0 -34 Q-37 -72 0 -122 Q37 -72 0 -34"
                fill="url(#petal)"
                strokeWidth=".85"
              />
            ))}
          </g>
          <g className="inner">
            {repeat(16, (i) => (
              <path
                d="M0 -32 Q-32 -56 0 -92 Q32 -56 0 -32"
                fill="url(#petal)"
                stroke="#f6e3bb"
                strokeWidth=".8"
              />
            ))}
          </g>
          <g className="core">
            <circle r="49" fill="url(#heart)" strokeWidth="2" />
            <circle r="43" opacity=".4" />
          </g>
        </g>
        <g className="wave" fill="white">
          {repeatBars()}
        </g>
      </svg>
      <div className="activity" aria-live="polite">
        <h2>{title}</h2>
        <p>{detail}</p>
      </div>
      {children}
    </aside>
  );
}
function repeatBars() {
  return [7, 15, 24, 13, 31, 42, 25, 34, 18, 12, 7].map((h, i) => (
    <rect
      key={i}
      x={5 * i - 26.5}
      y={-h / 2}
      width="3"
      height={h}
      rx="1.5"
      style={{ animationDelay: -i * 0.13 + "s" }}
    />
  ));
}

