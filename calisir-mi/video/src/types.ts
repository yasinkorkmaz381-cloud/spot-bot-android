export type Word = { text: string; start: number; end: number };
export type SceneType = "hook" | "comparison" | "chart" | "closeup" | "result" | "method";
export type Scene = { id: string; type: SceneType; start: number; end: number; props: Record<string, any> };
export type VideoProps = {
  format: "short" | "long";
  audio: string;            // public/ altındaki yol
  durationSec: number;
  badge: "ÖLÇÜM" | "SİMÜLASYON" | "KAYNAK İNCELEMESİ";
  title: string;
  words: Word[];
  scenes: Scene[];
  showCaptions?: boolean;
};
