# 001 Liste vs Set — Shorts kalite kaydı

## Render öncesi sahne puanları (kanca / okunabilirlik / sesle uyum / tempo / ekran kullanımı)
| Sahne | Tur 1 | Tur 2 | Tur 3 |
|---|---|---|---|
| kanca | 8/8/8/8/7 | — | — |
| yontem | 7/8/8/7/7 | — | — |
| kod-liste | 7/7/8/8/**5** | 7/8/8/8/7 | — |
| olcum-1 | 8/9/9/8/7 | — | — |
| kod-kume | 7/7/8/8/**5** | 7/8/8/8/7 (sağ kenara değiyor) | 7/8/8/8/7 (kenar 46 px) |
| olcum-2 | 9/9/9/8/7 | — | — |
| bedel | 7/8/8/8/7 | — | — |
| basabas | 8/8/8/7/7 | — | — |
| sonuc | 8/**6**/8/8/**6** | 8/8/8/8/7 | — |

Tur 1 düzeltmesi (içerik alanı) yanlış uygulandı (AbsoluteFill height %100) ve altyazıyla çakıştı; tur 2'de düzeltildi, tüm sahneler yeniden kontrol edildi çünkü değişiklik ortak yerleşimdi.

## Render sonrası (kk-short-1.json → kk-short-2.json)
- 1. render: FAIL — ses -24,2 LUFS. Ses -14 LUFS hedefiyle normalize edildi.
- 2. render: PASS — 1080×1920, 30 fps, 47,7 s, -15,0 LUFS, TP -4,4 dBTP, altyazı kayması medyan 0 ms / max 280 ms (98/114 kelime eşleşti).
- Başlık vaadi: "liste mi set mi" sorusu ve sayısal cevap (9,2 ms vs 19 ns, başa baş ~4 arama) ekranda gösteriliyor. ✔

## Bağımsız inceleme
- Codex (senaryo + sahne planı, son video): **yapılamadı — bu ortamda Codex bağlantısı yok.**
