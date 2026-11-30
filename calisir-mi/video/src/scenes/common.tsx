import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { C, FONT } from "../theme";

export const useEnter = (delay = 0) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  return spring({ frame: f - delay, fps, config: { damping: 200 } });
};
export const FadeUp: React.FC<{ delay?: number; children: React.ReactNode; style?: React.CSSProperties }> = ({ delay = 0, children, style }) => {
  const p = useEnter(delay);
  return <div style={{ opacity: p, transform: `translateY(${interpolate(p, [0, 1], [40, 0])}px)`, ...style }}>{children}</div>;
};
export const Badge: React.FC<{ label: string; s: number }> = ({ label, s }) => (
  <div style={{ position: "absolute", top: 60 * s, left: 60 * s, padding: `${10 * s}px ${22 * s}px`, borderRadius: 999,
    background: label === "SİMÜLASYON" ? C.accent : C.panel, color: label === "SİMÜLASYON" ? "#111" : C.ink,
    border: `2px solid ${C.grid}`, fontFamily: FONT, fontWeight: 800, fontSize: 30 * s, letterSpacing: 2 }}>
    ● {label}
  </div>
);
export const fmtTime = (sec: number) => {
  if (sec >= 1) return `${sec.toLocaleString("tr-TR", { maximumFractionDigits: 2 })} s`;
  if (sec >= 1e-3) return `${(sec * 1e3).toLocaleString("tr-TR", { maximumFractionDigits: 1 })} ms`;
  if (sec >= 1e-6) return `${(sec * 1e6).toLocaleString("tr-TR", { maximumFractionDigits: 1 })} µs`;
  return `${(sec * 1e9).toLocaleString("tr-TR", { maximumFractionDigits: 0 })} ns`;
};
