# Blender ile 3D görseller

Uygulamadaki ve belgelerdeki 3D görseller Blender'ın Python modülüyle (`bpy`) **koddan** üretilir. Elle düzenlenmiş
`.blend` dosyası yoktur; sahne, malzeme, ışık ve kamera betiklerde tanımlıdır. Renkler `ui/theme/Theme.kt` paletiyle
aynıdır (`common.py`).

| Betik | Çıktı | Nerede kullanılır |
|---|---|---|
| `icon.py` | `app/src/main/res/mipmap-*/ic_launcher_foreground.png`, `app/src/main/ic_launcher-playstore.png` | Uygulama ikonu (uyarlanabilir ikonun ön yüzü) ve Play Store ikonu |
| `hero.py` | `app/src/main/res/drawable-nodpi/hero_3d.png` | Ana ekranın üstündeki görsel (şeffaf; açık/koyu tema) |
| `backtest3d.py` | `docs/research/kr/kr-3d-kumulatif.png` | KR raporu: üç dönemin günlük kümülatif net K/Z'si |

Tek renkli (Android 13+ "themed") ikon için vektör `drawable/ic_launcher_foreground.xml` korunur.

## Çalıştırma

```bash
pip install bpy==5.3.0            # Python 3.13 gerekir
python3 tools/blender/render_all.py            # hepsi
python3 tools/blender/render_all.py icon hero  # seçili olanlar
```

Blender kuruluysa aynı betikler doğrudan çalışır: `blender -b -P tools/blender/render_all.py -- backtest`.

Render Cycles + CPU ile yapılır (GPU gerekmez). 4 çekirdekte toplam ~2 dakika sürer. Ara dosyalar `build/blender/`
altına yazılır ve depoya girmez. GitHub Actions'ta "Blender render" iş akışı (elle başlatılır) aynı çıktıları üretip
yükler.

`backtest3d.py` yalnız var olan günlük CSV'leri görselleştirir; yeni bir sonuç üretmez.
