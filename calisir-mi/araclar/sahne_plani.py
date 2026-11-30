"""Sahne planını (çapa ifadeleri) kelime zamanlarına oturtur ve Remotion props JSON'u üretir.
Kullanım: python3 sahne_plani.py <plan.json> <kelimeler.json> <ses.mp3> <cikti-props.json>
plan.json: {format, audio, badge, title, scenes:[{id,type,anchor,props, reveal_anchor?}]}
"""
import json, re, subprocess, sys
plan_p, words_p, audio_p, out_p = sys.argv[1:5]
plan = json.load(open(plan_p, encoding="utf-8"))
words = json.load(open(words_p, encoding="utf-8"))["kelimeler"]
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", audio_p]))
norm = lambda t: re.sub(r"[^\wçğıöşü]", "", t.lower())
toks = [norm(w["text"]) for w in words]

def find(phrase, after=0):
    q = [norm(t) for t in phrase.split()]
    for i in range(after, len(toks) - len(q) + 1):
        if toks[i:i + len(q)] == q: return i
    raise SystemExit(f"çapa bulunamadı: {phrase!r}")

starts, pos = [], 0
for sc in plan["scenes"]:
    i = 0 if sc["anchor"] == "^" else find(sc["anchor"], pos); pos = i
    starts.append(0.0 if i == 0 else max(0.0, words[i]["start"] - 0.15))
end_total = round(dur + 0.6, 2)
scenes = []
for k, sc in enumerate(plan["scenes"]):
    st = starts[k]; en = starts[k + 1] if k + 1 < len(starts) else end_total
    props = dict(sc.get("props", {}))
    if "reveal_anchor" in sc:
        props["revealRightAt"] = round(words[find(sc["reveal_anchor"])]["start"] - st, 2)
    scenes.append({"id": sc["id"], "type": sc["type"], "start": round(st, 3), "end": round(en, 3), "props": props})
props = {"format": plan["format"], "audio": plan["audio"], "badge": plan["badge"], "title": plan["title"],
         "durationSec": end_total, "words": [{"text": w["text"], "start": w["start"], "end": w["end"]} for w in words],
         "scenes": scenes}
json.dump(props, open(out_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for s in scenes: print(f"{s['id']:<10} {s['type']:<11} {s['start']:6.2f} → {s['end']:6.2f}")
