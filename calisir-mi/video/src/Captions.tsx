import React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import { Word } from "./types";
import { C, FONT } from "./theme";

// Kelimeleri en fazla 4 kelimelik / 0.3 sn'den uzun boşlukta bölünen sayfalara ayır
const pages = (words: Word[]) => {
  const out: Word[][] = []; let cur: Word[] = [];
  words.forEach((w, i) => {
    const gap = i > 0 ? w.start - words[i - 1].end : 0;
    const endsSentence = cur.length > 0 && /[.?!:]$/.test(cur[cur.length - 1].text);
    if (cur.length >= 4 || gap > 0.3 || endsSentence) { if (cur.length) out.push(cur); cur = []; }
    cur.push(w);
  });
  if (cur.length) out.push(cur);
  return out;
};

export const Captions: React.FC<{ words: Word[]; y: number; s: number; maxW: number }> = ({ words, y, s, maxW }) => {
  const t = useCurrentFrame() / useVideoConfig().fps;
  const ps = React.useMemo(() => pages(words), [words]);
  const page = ps.find((p, i) => t >= p[0].start - 0.05 && t < (ps[i + 1]?.[0].start ?? p[p.length - 1].end + 0.6));
  if (!page) return null;
  return (
    <div style={{ position: "absolute", top: y, left: 0, right: 0, display: "flex", justifyContent: "center" }}>
      <div style={{ maxWidth: maxW, textAlign: "center", fontFamily: FONT, fontWeight: 900, fontSize: 68 * s, lineHeight: 1.2,
        padding: `${14 * s}px ${28 * s}px`, borderRadius: 20 * s, background: "rgba(0,0,0,0.55)" }}>
        {page.map((w, i) => (
          <span key={i} style={{ color: t >= w.start && t < w.end + 0.08 ? C.accent : C.ink }}>{w.text}{i < page.length - 1 ? " " : ""}</span>
        ))}
      </div>
    </div>
  );
};
