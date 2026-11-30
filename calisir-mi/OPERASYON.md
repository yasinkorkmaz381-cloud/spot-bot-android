# Çalışır mı? — Operasyon Kılavuzu

Bu dosya kanalın kalıcı iş akışıdır. Claude Code her üretim gününe bunu okuyarak başlar
(`/calisir-mi` komutu). Sonuç beğenilmezse kod değil önce bu dosya düzeltilir.

## 0. Başlamadan önce
1. `kanal.json`, `durum.json`, `konular.json`, `uretim/jobs.json`, `uretim/yuklemeler.json` okunur.
2. Bugünün yayın sayısı `yuklemeler.json`'dan hesaplanır (Türkiye saati). Hedef: 2 Shorts + 2 uzun. Hedef doluysa yeni üretim yapılmaz.
3. `jobs.json`'da `gonderildi` durumunda iş varsa **yeniden gönderilmez**; aynı `flow_id`/`session_id` ile sonucu sorgulanır.
4. `yuklemeler.json`'da `baslatildi`/`yarim_kaldi` kayıt varsa önce `youtube.py yukle` ile aynı kayıt sürdürülür (betik kanalda `cm-<özet>` etiketini arar, varsa yeniden yüklemez).

## 1. Konu seçimi
- Ekranda gösterilebilen ve sonucu doğrulanabilen konular. Öncelik: (1) bu bilgisayarda ölçülebilen karşılaştırma, (2) güvenilir kaynaklara dayalı inceleme, (3) varsayımları açık simülasyon.
- Fiziksel test gerektiren konu seçilmez. Simülasyonsa ekranda **SİMÜLASYON** rozeti (`badge`) zorunlu; kaynak incelemesiyse **KAYNAK İNCELEMESİ**.
- Tekrar kontrolü: `konular.json` + kanal arşivi (yüklenen başlıklar). Aynı soru tekrar seçilmez.
- Performans: `youtube.py metrik` sonuçları (24 s / 72 s / 7 gün) konu türlerine göre karşılaştırılır; formatlar (Shorts/uzun) ayrı değerlendirilir; 3 videodan az örnekle sonuç çıkarılmaz.
- Her konu `konular.json`'a **soru, yöntem, sonuç, sınırlar** ile yazılır. Ölçüm betiği ve ham çıktı `olcumler/` altına konur.

## 2. Senaryo
- Shorts (≤ 60 sn): ilk cümle sorunun kendisi; video kendi sorusunu cevaplar.
- Uzun (1920×1080): yöntem, ölçüm ve **sonucun hangi koşullarda geçerli olduğu** anlatılır.
- Sayılar yazıyla, duygu etiketleri `[curious]`, `[serious]`, `[warm]`. Ölçülmeyen hiçbir sayı söylenmez.

## 3. Seslendirme (mevcut sistem — değiştirilmez)
- ElevenLabs `creative_generate_speech`, `model_id` ve `voice_id` `kanal.json`'dan, `generations_count: 1`.
- Gönderir göndermez `uretim/jobs.json`'a flow_id, node_id, session_id, kredi yazılır. Yeniden deneme = yeni ücret; yapılmaz, sorgulanır.
- İndirilen ses `video/public/<no>/voice.mp3`; ardından `python3 araclar/ses_normalize.py` → `voice-norm.m4a`.
- Ses sistemi bulunamazsa yalnız ses aşaması beklemeye alınır ve eksik yapılandırma bildirilir.

## 4. Zamanlama ve sahneler
1. `python3 araclar/zamanlama.py <ses> <senaryo.txt> <kelimeler.json>` — Whisper (small, tr) kelime zamanları; yazım senaryoya göre düzeltilir, zaman damgaları korunur. Eşleşme oranı < 0.8 ise ses senaryoyu okumamış olabilir: dur, dinle.
2. `plan-<format>.json`: sahneler çapa ifadelerle (senaryodaki kelimeler) tanımlanır. Sahne türleri: `hook`, `method`, `comparison`, `chart`, `closeup`, `result`.
3. `python3 araclar/sahne_plani.py plan.json kelimeler.json ses props.json`.

## 5. Render öncesi kalite döngüsü
1. `araclar/onizleme.sh <Short|Long> props.json <klasör>` ile her sahnenin önizleme karesi.
2. Her sahne 10 üzerinden: **kanca, okunabilirlik, sesle uyum, tempo, ekran kullanımı**. Puan tablosu `icerik/<no>/kalite.md`'ye yazılır.
3. Herhangi bir ölçüt 7'nin altındaysa yalnız o sahne düzeltilip yeniden incelenir. En fazla **3 tur**; 3. turdan sonra 7 altı kalan sahne varsa video yayınlanmaz.
4. Codex bağımsız incelemesi: senaryo + sahne planı (render öncesi) ve son video (render sonrası). Bağlantı yoksa `kalite.md`'ye "Codex: yapılamadı (bağlantı yok)" yazılır ve kullanıcıya bildirilir.

## 6. Render ve son kontrol
- `cd video && npx remotion render src/index.ts Short|Long out/<ad>.mp4 --props=... --codec=h264 --crf=18 --audio-codec=aac`
- `python3 araclar/kalite_kontrol.py <mp4> <props> <rapor.json>`: ölçü, 30 fps, süre, -16…-12 LUFS, peak ≤ -1 dBTP, sessizlik, altyazı senkronu (render edilmiş sesten Whisper ile; medyan ≤ 150 ms). **FAIL varsa yüklenmez.**
- Son videodan kareler çıkarılıp başlığın vaat ettiği sonucun ekranda gösterildiği kontrol edilir.

## 7. Yükleme ve takip
- İlk video **liste dışı pilot**: kanal kimliği, video kimliği, yükleme durumu doğrulanır (`kanal.json.yetki.pilot_tamam = true`).
- Sonra kontrolden geçen videolar video başına onay beklemeden Türkiye saatine göre planlı herkese açık yayınlanır (`yayin_zamani_tr`).
- Her yükleme `uretim/yuklemeler.json`'a kimlik ve durumla yazılır. "Yükleme denendi" tamam sayılmaz; `youtube.py durum` ile doğrulanan video tamamdır.
- Bağlantı kesilirse: tekrar yüklemeden önce kayıt ve kanal kontrol edilir (betik bunu kendisi yapar).
- Gizli bilgiler (`~/.config/calisir-mi/youtube.json`) depoya **asla** girmez; depo herkese açıktır.
- Ek ödeme, kredi satın alma, abonelik değişikliği yapılmaz.
