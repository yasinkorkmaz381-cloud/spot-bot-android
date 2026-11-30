export const C = {
  bg: "#0E1116", panel: "#171B22", ink: "#F2F4F7", dim: "#9AA4B2",
  a: "#FF6B4A",   // liste / birinci seçenek
  b: "#3DDC97",   // küme / ikinci seçenek
  accent: "#FFD166", grid: "#2A303A",
};
export const FONT = "Inter, 'Inter Display', 'DejaVu Sans', sans-serif";
export const MONO = "'DejaVu Sans Mono', monospace";
// Formatlara göre ölçek: Shorts 1080x1920, uzun 1920x1080
export const dims = (format: "short" | "long") =>
  format === "short"
    ? { w: 1080, h: 1920, s: 1.12, pad: 64, captionY: 1270 }   // alt %30 YouTube arayüzü için boş
    : { w: 1920, h: 1080, s: 0.9, pad: 96, captionY: 900 };
