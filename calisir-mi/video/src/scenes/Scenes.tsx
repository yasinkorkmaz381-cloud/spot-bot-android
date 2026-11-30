import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { C, FONT, MONO } from "../theme";
import { FadeUp, useEnter } from "./common";

type D = { s: number; pad: number; short: boolean };
// Shorts: içerik altyazının üstündeki bölgede (y 170–1200) ortalanır; alt %35 altyazı + YouTube arayüzü
const area = (short: boolean, pad: number): React.CSSProperties =>
  short ? { padding: pad, top: 170, height: 1200 - 170, justifyContent: "center" } : { padding: pad, justifyContent: "center" };

// 1) Kanca: büyük soru
export const Hook: React.FC<D & { question: string; sub?: string }> = ({ s, pad, short, question, sub }) => (
  <AbsoluteFill style={area(short, pad)}>
    <FadeUp><div style={{ fontFamily: FONT, fontWeight: 900, fontSize: (short ? 104 : 96) * s, lineHeight: 1.08, color: C.ink }}>{question}</div></FadeUp>
    {sub && <FadeUp delay={10}><div style={{ marginTop: 40 * s, fontFamily: FONT, fontWeight: 600, fontSize: 48 * s, color: C.accent }}>{sub}</div></FadeUp>}
  </AbsoluteFill>
);

// 2) Yöntem: test koşulları
export const Method: React.FC<D & { title: string; items: string[] }> = ({ s, pad, short, title, items }) => (
  <AbsoluteFill style={area(short, pad)}>
    <FadeUp><div style={{ fontFamily: FONT, fontWeight: 800, fontSize: 72 * s, color: C.ink, marginBottom: 36 * s }}>{title}</div></FadeUp>
    {items.map((t, i) => (
      <FadeUp key={i} delay={8 + i * 8}>
        <div style={{ display: "flex", alignItems: "center", gap: 24 * s, background: C.panel, borderRadius: 24 * s,
          padding: `${26 * s}px ${32 * s}px`, marginBottom: 20 * s, fontFamily: FONT, fontSize: 50 * s, color: C.ink, fontWeight: 600 }}>
          <span style={{ color: C.accent, fontFamily: MONO, fontWeight: 700 }}>{String(i + 1).padStart(2, "0")}</span>{t}
        </div>
      </FadeUp>
    ))}
  </AbsoluteFill>
);

// 3) Karşılaştırma: iki kart
type Side = { label: string; value: string; note?: string; color: string };
export const Comparison: React.FC<D & { left: Side; right: Side; revealRightAt?: number }> = ({ s, pad, short, left, right, revealRightAt = 0 }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const Card: React.FC<{ d: Side; delay: number }> = ({ d, delay }) => {
    const p = useEnter(delay);
    return (
      <div style={{ flex: 1, opacity: p, transform: `scale(${interpolate(p, [0, 1], [0.92, 1])})`, background: C.panel,
        borderRadius: 32 * s, borderTop: `10px solid ${d.color}`, padding: 44 * s, display: "flex", flexDirection: "column", gap: 18 * s }}>
        <div style={{ fontFamily: FONT, fontSize: 52 * s, fontWeight: 700, color: d.color }}>{d.label}</div>
        <div style={{ fontFamily: FONT, fontSize: (short ? 130 : 120) * s, fontWeight: 900, color: C.ink, lineHeight: 1 }}>{d.value}</div>
        {d.note && <div style={{ fontFamily: FONT, fontSize: 40 * s, color: C.dim, fontWeight: 500 }}>{d.note}</div>}
      </div>
    );
  };
  return (
    <AbsoluteFill style={area(short, pad)}>
      <div style={{ display: "flex", flexDirection: short ? "column" : "row", gap: 36 * s }}>
        <Card d={left} delay={0} />
        {f >= revealRightAt * fps && <Card d={right} delay={Math.round(revealRightAt * fps)} />}
      </div>
    </AbsoluteFill>
  );
};

// 4) Ölçüm grafiği: yatay çubuklar (log ölçek seçeneği)
type Bar = { label: string; value: number; display: string; color: string };
export const Chart: React.FC<D & { title: string; bars: Bar[]; log?: boolean; footnote?: string }> = ({ s, pad, short, title, bars, log, footnote }) => {
  const f = useCurrentFrame();
  const vals = bars.map((b) => (log ? Math.log10(b.value) : b.value));
  const min = log ? Math.min(...vals) - 1 : 0, max = Math.max(...vals);
  return (
    <AbsoluteFill style={area(short, pad)}>
      <FadeUp><div style={{ fontFamily: FONT, fontWeight: 800, fontSize: 64 * s, color: C.ink, marginBottom: 48 * s }}>{title}</div></FadeUp>
      {bars.map((b, i) => {
        const grow = interpolate(f, [10 + i * 12, 40 + i * 12], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
        const w = Math.max(0.02, (vals[i] - min) / (max - min));
        return (
          <div key={i} style={{ marginBottom: 40 * s }}>
            <div style={{ display: "flex", justifyContent: "space-between", fontFamily: FONT, fontSize: 46 * s, color: C.ink, fontWeight: 700, marginBottom: 12 * s }}>
              <span>{b.label}</span><span style={{ opacity: grow }}>{b.display}</span>
            </div>
            <div style={{ height: 64 * s, background: C.grid, borderRadius: 16 * s, overflow: "hidden" }}>
              <div style={{ width: `${w * grow * 100}%`, height: "100%", background: b.color, borderRadius: 16 * s }} />
            </div>
          </div>
        );
      })}
      {footnote && <div style={{ fontFamily: FONT, fontSize: 34 * s, color: C.dim, marginTop: 8 * s }}>{footnote}</div>}
    </AbsoluteFill>
  );
};

// 5) Yakın plan: kod / ekran parçası, satır vurgusu
export const CloseUp: React.FC<D & { lines: string[]; highlight?: number[]; caption?: string }> = ({ s, pad, short, lines, highlight = [], caption }) => {
  const f = useCurrentFrame();
  const zoom = interpolate(f, [0, 90], [1, 1.025], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={area(short, pad)}>
      <FadeUp>
        <div style={{ transform: `scale(${zoom})`, transformOrigin: "left top", background: "#0A0D12", border: `2px solid ${C.grid}`,
          borderRadius: 28 * s, padding: 40 * s }}>
          {lines.map((l, i) => (
            <div key={i} style={{ fontFamily: MONO, fontSize: (short ? 46 : 48) * s, lineHeight: 1.6, whiteSpace: "pre",
              color: highlight.includes(i) ? C.ink : C.dim, background: highlight.includes(i) ? "rgba(255,209,102,0.14)" : "transparent",
              borderLeft: `6px solid ${highlight.includes(i) ? C.accent : "transparent"}`, paddingLeft: 18 * s }}>{l}</div>
          ))}
        </div>
      </FadeUp>
      {caption && <FadeUp delay={12}><div style={{ marginTop: 36 * s, fontFamily: FONT, fontSize: 46 * s, color: C.accent, fontWeight: 700 }}>{caption}</div></FadeUp>}
    </AbsoluteFill>
  );
};

// 6) Sonuç kartı: hüküm + geçerlilik koşulları + sınırlar
export const Result: React.FC<D & { verdict: string; conditions: string[]; limits?: string[] }> = ({ s, pad, short, verdict, conditions, limits = [] }) => (
  <AbsoluteFill style={area(short, pad)}>
    <FadeUp><div style={{ fontFamily: FONT, fontSize: 40 * s, fontWeight: 800, color: C.accent, letterSpacing: 3 }}>SONUÇ</div></FadeUp>
    <FadeUp delay={6}><div style={{ fontFamily: FONT, fontSize: (short ? 88 : 80) * s, fontWeight: 900, color: C.ink, lineHeight: 1.1, margin: `${16 * s}px 0 ${36 * s}px` }}>{verdict}</div></FadeUp>
    {conditions.map((c, i) => (
      <FadeUp key={i} delay={14 + i * 8}><div style={{ fontFamily: FONT, fontSize: 46 * s, color: C.ink, fontWeight: 600, marginBottom: 18 * s }}>✓ {c}</div></FadeUp>
    ))}
    {limits.length > 0 && <FadeUp delay={14 + conditions.length * 8}>
      <div style={{ marginTop: 24 * s, fontFamily: FONT, fontSize: 42 * s, color: C.dim, lineHeight: 1.35 }}>Sınırlar: {limits.join(" · ")}</div></FadeUp>}
  </AbsoluteFill>
);
