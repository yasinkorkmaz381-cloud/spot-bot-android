---
description: "Çalışır mı?" kanalı için günlük üretim (konu → ses → Remotion → kalite → yükleme)
argument-hint: '[konu-id | "yeni"] [short|long]'
---
`calisir-mi/OPERASYON.md` dosyasını baştan sona oku ve "0. Başlamadan önce" adımıyla başla.
Argüman: `$ARGUMENTS` (boşsa: bugünün hedefine göre `konular.json`'dan sıradaki konu, yoksa yeni konu seç).

Kurallar:
- Her aşamanın sonunda `calisir-mi/durum.json`'u güncelle.
- Çalışmayan veya erişim isteyen adımı atlamış gibi raporlama; "çalıştı / yapılamadı (neden) / bekliyor (ne gerekli)" diye yaz.
- Sonunda: üretilen dosyalar, kalite puanları, kontrol sonucu, yükleme kimlikleri ve harcanan ElevenLabs kredisi.
