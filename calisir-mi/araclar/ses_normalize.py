"""İki geçişli EBU R128 normalizasyonu: -14 LUFS, true peak -1.5 dBTP (lineer mod, zaman kayması yok).
Kullanım: python3 ses_normalize.py <giris.mp3> <cikis.m4a>"""
import json, re, subprocess, sys
src, dst = sys.argv[1:3]
err = subprocess.run(["ffmpeg", "-hide_banner", "-i", src, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                     capture_output=True, text=True).stderr
m = json.loads(err[err.rfind("{"):err.rfind("}") + 1])
af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
      f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", af, "-c:a", "aac", "-b:a", "192k", dst], check=True)
print(f"giriş {m['input_i']} LUFS -> hedef -14 LUFS: {dst}")
