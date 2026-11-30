import React from "react";
import { Composition } from "remotion";
import { Video } from "./Video";
import { VideoProps } from "./types";

const FPS = 30;
const empty: VideoProps = { format: "short", audio: "sessiz.mp3", durationSec: 5, badge: "ÖLÇÜM", title: "", words: [], scenes: [] };
const meta = ({ props }: { props: VideoProps }) => ({ durationInFrames: Math.ceil(props.durationSec * FPS) });

export const Root: React.FC = () => (
  <>
    <Composition id="Short" component={Video} width={1080} height={1920} fps={FPS} durationInFrames={150}
      defaultProps={empty} calculateMetadata={meta} />
    <Composition id="Long" component={Video} width={1920} height={1080} fps={FPS} durationInFrames={150}
      defaultProps={{ ...empty, format: "long" }} calculateMetadata={meta} />
  </>
);
