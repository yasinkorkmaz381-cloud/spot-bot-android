"""Whisper ile ses dosyasından Türkçe kelime zamanlaması çıkarır, ardından
senaryo metnine göre yazımı düzeltir (zaman damgaları korunur).
Kullanım: python3 zamanlama.py <ses.mp3> <senaryo.txt> <cikti.json>
"""
import difflib, json, re, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel

audio, script_path, out = sys.argv[1:4]
model = WhisperModel("small", device="cpu", compute_type="int8")
pcm = subprocess.run(["ffmpeg","-v","error","-i",audio,"-f","f32le","-ac","1","-ar","16000","-"],capture_output=True,check=True).stdout
segs, info = model.transcribe(np.frombuffer(pcm, np.float32), language="tr", word_timestamps=True, vad_filter=False, beam_size=5)
raw = [{"text": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3), "p": round(w.probability, 3)}
       for s in segs for w in s.words if w.word.strip()]

# Senaryodaki doğru yazım: duygu etiketleri [..] çıkarılır
script = re.sub(r"\[[^\]]+\]", " ", open(script_path, encoding="utf-8").read())
ref = script.split()
norm = lambda t: re.sub(r"[^\wçğıöşü]", "", t.lower().replace("İ", "i").replace("I", "ı"))
sm = difflib.SequenceMatcher(a=[norm(w["text"]) for w in raw], b=[norm(t) for t in ref], autojunk=False)
fixed, changes = [], []
for op, i1, i2, j1, j2 in sm.get_opcodes():
    if op == "equal":
        for k in range(i2 - i1):
            w = dict(raw[i1 + k]); w["text"] = ref[j1 + k]; fixed.append(w)
    elif i2 > i1 and j2 > j1:
        # Whisper'ın i1:i2 kelimelerini senaryonun j1:j2 kelimeleriyle değiştir; zaman aralığını orantılı böl
        t0, t1 = raw[i1]["start"], raw[i2 - 1]["end"]; n = j2 - j1
        lens = [len(ref[j]) for j in range(j1, j2)]; tot = sum(lens); acc = t0
        for j, L in zip(range(j1, j2), lens):
            d = (t1 - t0) * L / tot
            fixed.append({"text": ref[j], "start": round(acc, 3), "end": round(acc + d, 3), "p": None}); acc += d
        changes.append({"whisper": " ".join(w["text"] for w in raw[i1:i2]), "senaryo": " ".join(ref[j1:j2]), "t": t0})
    elif j2 > j1:   # Whisper hiç duymamış: komşu boşluğa yerleştir (işaretle)
        t = fixed[-1]["end"] if fixed else 0.0
        for j in range(j1, j2):
            fixed.append({"text": ref[j], "start": t, "end": t + 0.05, "p": None, "eksik": True})
        changes.append({"whisper": "", "senaryo": " ".join(ref[j1:j2]), "t": t})
    else:
        changes.append({"whisper": " ".join(w["text"] for w in raw[i1:i2]), "senaryo": "", "t": raw[i1]["start"]})
json.dump({"dil": info.language, "dil_olasiligi": info.language_probability, "whisper": raw, "kelimeler": fixed,
           "duzeltmeler": changes, "eslesme_orani": sm.ratio()}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"kelime: whisper={len(raw)} senaryo={len(ref)} eşleşme={sm.ratio():.3f} düzeltme={len(changes)}")
for c in changes: print(f"  {c['t']:6.2f}s  '{c['whisper']}' -> '{c['senaryo']}'")
