"""Render sonrası makine kontrolü. Kullanım: python3 kalite_kontrol.py <video.mp4> <props.json> <rapor.json>
Kontroller: ölçü/fps, süre, ses seviyesi (EBU R128), sessizlik, altyazı senkronu (Whisper ile yeniden ölçüm)."""
import json, re, statistics, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
mp4, props_p, out = sys.argv[1:4]
P = json.load(open(props_p, encoding="utf-8"))
probe = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", mp4]))
v = next(s for s in probe["streams"] if s["codec_type"] == "video"); a = [s for s in probe["streams"] if s["codec_type"] == "audio"]
fps = eval(v["r_frame_rate"]); dur = float(probe["format"]["duration"])
want = (1080, 1920) if P["format"] == "short" else (1920, 1080)
r = {"dosya": mp4, "olcu": [v["width"], v["height"]], "fps": fps, "sure_s": round(dur, 2), "ses_izi": len(a)}
ebu = subprocess.run(["ffmpeg", "-nostats", "-i", mp4, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
summ = ebu[ebu.rfind("Summary:"):]
r["lufs"] = float(re.search(r"I:\s+(-?[\d.]+) LUFS", summ).group(1))
r["true_peak_dbtp"] = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", summ).group(1))
sil = subprocess.run(["ffmpeg", "-i", mp4, "-af", "silencedetect=n=-45dB:d=1.5", "-f", "null", "-"], capture_output=True, text=True).stderr
r["uzun_sessizlik"] = [float(x) for x in re.findall(r"silence_duration: ([\d.]+)", sil)]
# Altyazı senkronu: render edilmiş sesten bağımsız Whisper ölçümü
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True, check=True).stdout
segs, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe(np.frombuffer(pcm, np.float32), language="tr", word_timestamps=True)
heard = [(w.word.strip(), w.start) for s in segs for w in s.words]
norm = lambda t: re.sub(r"[^\wçğıöşü]", "", t.lower())
cap = [(norm(w["text"]), w["start"]) for w in P["words"]]
offs, j = [], 0
for t, st in heard:
    for k in range(j, min(j + 6, len(cap))):
        if cap[k][0] == norm(t) and cap[k][0]:
            offs.append(st - cap[k][1]); j = k + 1; break
r["altyazi_eslesen_kelime"] = f"{len(offs)}/{len(cap)}"
r["altyazi_kayma_medyan_ms"] = round(1000 * statistics.median(offs), 1) if offs else None
r["altyazi_kayma_max_ms"] = round(1000 * max(abs(o) for o in offs), 1) if offs else None
r["altyazi_son_kelime_s"] = P["words"][-1]["end"]
checks = {
  "olcu": tuple(r["olcu"]) == want, "fps_30": abs(fps - 30) < 0.01, "ses_var": len(a) == 1,
  "sure": abs(dur - P["durationSec"]) < 0.2 and (P["format"] != "short" or dur <= 60),
  "lufs_-16_-12": -16.5 <= r["lufs"] <= -11.5, "peak_<=-1": r["true_peak_dbtp"] <= -1.0,
  "sessizlik_yok": not r["uzun_sessizlik"],
  "altyazi_senkron_<=150ms": r["altyazi_kayma_medyan_ms"] is not None and abs(r["altyazi_kayma_medyan_ms"]) <= 150,
  "altyazi_kapsama_>=%80": len(offs) >= 0.8 * len(cap),
  "altyazi_videodan_once_biter": r["altyazi_son_kelime_s"] <= dur,
}
checks = {k: bool(v) for k, v in checks.items()}; r["kontroller"] = checks; r["SONUC"] = "PASS" if all(checks.values()) else "FAIL"
json.dump(r, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(r, ensure_ascii=False, indent=1))
