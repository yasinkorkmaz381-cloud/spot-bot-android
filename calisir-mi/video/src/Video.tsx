import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile, useVideoConfig } from "remotion";
import { VideoProps } from "./types";
import { C, dims } from "./theme";
import { Badge } from "./scenes/common";
import { Captions } from "./Captions";
import { Chart, CloseUp, Comparison, Hook, Method, Result } from "./scenes/Scenes";

const MAP = { hook: Hook, method: Method, comparison: Comparison, chart: Chart, closeup: CloseUp, result: Result } as const;

export const Video: React.FC<VideoProps> = (p) => {
  const { fps } = useVideoConfig();
  const d = dims(p.format); const short = p.format === "short";
  return (
    <AbsoluteFill style={{ background: C.bg }}>
      <Audio src={staticFile(p.audio)} />
      {p.scenes.map((sc) => {
        const Comp = MAP[sc.type] as React.FC<any>;
        const from = Math.round(sc.start * fps);
        return (
          <Sequence key={sc.id} from={from} durationInFrames={Math.max(1, Math.round(sc.end * fps) - from)} name={sc.id}>
            <Comp s={d.s} pad={d.pad} short={short} {...sc.props} />
          </Sequence>
        );
      })}
      <Badge label={p.badge} s={d.s} />
      {p.showCaptions !== false && <Captions words={p.words} y={d.captionY} s={d.s} maxW={d.w - 2 * d.pad} />}
    </AbsoluteFill>
  );
};
