"""Çalışır mı? — YouTube yükleme, durum doğrulama ve performans kaydı (YouTube Data API v3).

Gizli bilgiler depoya GİRMEZ. Varsayılan yer: ~/.config/calisir-mi/youtube.json
  {"client_id": "...", "client_secret": "...", "refresh_token": "..."}

Komutlar:
  yetki                      Cihaz kodu ile tek seferlik yetki (kod ekrana yazılır, kullanıcı google.com/device'ta onaylar)
  kanal                      Yetkili kanalın kimliğini ve adını yazar
  yukle <kayit.json>         Videoyu yükler (yeniden denemeden önce önceki denemeyi kontrol eder)
  durum <video_id>           Yükleme/işleme/gizlilik durumunu yazar
  metrik                     yuklemeler.json'daki videoların istatistiklerini metrikler.json'a ekler
  --kuru                     Ağ çağrısı yapmadan ne yapılacağını yazar
"""
import hashlib, json, os, sys, time, datetime as dt
from pathlib import Path
import requests

KOK = Path(__file__).resolve().parents[1]
KAYIT = KOK / "uretim" / "yuklemeler.json"
METRIK = KOK / "uretim" / "metrikler.json"
SIR = Path(os.environ.get("CALISIR_MI_YT", Path.home() / ".config/calisir-mi/youtube.json"))
API = "https://www.googleapis.com/youtube/v3"
SCOPE = "https://www.googleapis.com/auth/youtube"   # yükleme + okuma; cihaz akışında izinli kapsam
KURU = "--kuru" in sys.argv

def oku(p, varsayilan): return json.loads(p.read_text(encoding="utf-8")) if p.exists() else varsayilan
def yaz(p, d): p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
def simdi(): return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")

def token():
    s = oku(SIR, None)
    if not s: sys.exit(f"Yetki yok: {SIR} bulunamadı. Önce: python3 youtube.py yetki")
    r = requests.post("https://oauth2.googleapis.com/token", data={"client_id": s["client_id"], "client_secret": s["client_secret"],
                      "refresh_token": s["refresh_token"], "grant_type": "refresh_token"}, timeout=30)
    r.raise_for_status(); return r.json()["access_token"]

def api(method, path, tok, **kw):
    r = requests.request(method, f"{API}/{path}", headers={"Authorization": f"Bearer {tok}"}, timeout=60, **kw)
    if r.status_code >= 400: sys.exit(f"API hatası {r.status_code}: {r.text[:500]}")
    return r.json()

def yetki():
    s = oku(SIR, {})
    for k in ("client_id", "client_secret"):
        if not s.get(k): s[k] = input(f"{k}: ").strip()
    d = requests.post("https://oauth2.googleapis.com/device/code", data={"client_id": s["client_id"], "scope": SCOPE}, timeout=30).json()
    if "device_code" not in d: sys.exit(f"Cihaz kodu alınamadı: {d}")
    print(f"\n{d['verification_url']} adresine gidin ve şu kodu girin: {d['user_code']}\n(Doğru kanalı seçin: Çalışır mı?)")
    while True:
        time.sleep(d.get("interval", 5))
        t = requests.post("https://oauth2.googleapis.com/token", data={"client_id": s["client_id"], "client_secret": s["client_secret"],
                          "device_code": d["device_code"], "grant_type": "urn:ietf:params:oauth:grant-type:device_code"}, timeout=30).json()
        if "refresh_token" in t:
            s["refresh_token"] = t["refresh_token"]; SIR.parent.mkdir(parents=True, exist_ok=True)
            SIR.write_text(json.dumps(s)); os.chmod(SIR, 0o600); print("Yetki kaydedildi:", SIR); return
        if t.get("error") not in ("authorization_pending", "slow_down"): sys.exit(f"Yetki başarısız: {t}")

def kanal(tok=None):
    tok = tok or token()
    c = api("GET", "channels", tok, params={"part": "id,snippet,contentDetails", "mine": "true"})["items"][0]
    return {"channel_id": c["id"], "ad": c["snippet"]["title"], "uploads": c["contentDetails"]["relatedPlaylists"]["uploads"]}

def ozet(dosya):
    h = hashlib.sha256()
    with open(dosya, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def onceki_denemeyi_bul(tok, k, iz):
    """Bağlantı kesilmiş bir denemenin videosu kanalda var mı? (etiket 'cm-<özet8>' ile)"""
    pl = api("GET", "playlistItems", tok, params={"part": "contentDetails", "playlistId": k["uploads"], "maxResults": 50})
    ids = [i["contentDetails"]["videoId"] for i in pl.get("items", [])]
    if not ids: return None
    for v in api("GET", "videos", tok, params={"part": "snippet,status", "id": ",".join(ids)})["items"]:
        if iz in v["snippet"].get("tags", []): return v["id"]
    return None

def yukle(kayit_yolu):
    """kayit.json: {dosya, baslik, aciklama, etiketler[], gizlilik: private|unlisted|public, yayin_zamani_tr?, kategori?, shorts?}"""
    y = json.loads(Path(kayit_yolu).read_text(encoding="utf-8"))
    dosya = (Path(kayit_yolu).parent / y["dosya"]).resolve()
    oz = ozet(dosya); iz = f"cm-{oz[:8]}"
    kayitlar = oku(KAYIT, [])
    eski = next((r for r in kayitlar if r["sha256"] == oz), None)
    if eski and eski.get("video_id"):
        print(f"Bu dosya zaten yüklenmiş: {eski['video_id']} ({eski['durum']}). Yeniden yüklenmiyor."); return eski
    if KURU: print(f"[kuru] {dosya.name} yüklenecek, gizlilik={y['gizlilik']}, iz={iz}"); return
    tok = token(); k = kanal(tok)
    if eski:   # önceki deneme video_id almadan kesilmiş: önce kanalda ara
        vid = onceki_denemeyi_bul(tok, k, iz)
        if vid:
            eski.update(video_id=vid, durum="kanalda_bulundu", guncelleme=simdi()); yaz(KAYIT, kayitlar)
            print("Önceki deneme kanalda bulundu:", vid); return dogrula(vid, tok, k)
    status = {"privacyStatus": y["gizlilik"], "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True}
    if y.get("yayin_zamani_tr"):   # Türkiye saati (UTC+3) -> planlı herkese açık yayın
        t = dt.datetime.fromisoformat(y["yayin_zamani_tr"]).replace(tzinfo=dt.timezone(dt.timedelta(hours=3)))
        status.update(privacyStatus="private", publishAt=t.astimezone(dt.timezone.utc).isoformat().replace("+00:00", "Z"))
    body = {"snippet": {"title": y["baslik"], "description": y["aciklama"], "tags": y.get("etiketler", []) + [iz],
                        "categoryId": y.get("kategori", "28"), "defaultLanguage": "tr", "defaultAudioLanguage": "tr"}, "status": status}
    rec = eski or {"sha256": oz, "dosya": str(dosya.relative_to(KOK)), "baslik": y["baslik"], "kanal_id": k["channel_id"]}
    rec.update(durum="baslatildi", baslangic=simdi(), istenen_gizlilik=y["gizlilik"])
    if not eski: kayitlar.append(rec)
    yaz(KAYIT, kayitlar)
    boyut = dosya.stat().st_size
    ini = requests.post("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
                        headers={"Authorization": f"Bearer {tok}", "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(boyut),
                                 "Content-Type": "application/json; charset=UTF-8"}, data=json.dumps(body), timeout=60)
    if ini.status_code >= 400: rec.update(durum="hata", hata=ini.text[:500]); yaz(KAYIT, kayitlar); sys.exit(ini.text)
    url = ini.headers["Location"]; rec["oturum_url"] = url; yaz(KAYIT, kayitlar)
    gonderilen = 0
    for deneme in range(6):
        try:
            with open(dosya, "rb") as f:
                f.seek(gonderilen)
                h = {"Authorization": f"Bearer {tok}", "Content-Length": str(boyut - gonderilen)}
                if gonderilen: h["Content-Range"] = f"bytes {gonderilen}-{boyut - 1}/{boyut}"
                r = requests.put(url, headers=h, data=f, timeout=600)
            if r.status_code in (200, 201):
                vid = r.json()["id"]; rec.update(video_id=vid, durum="yuklendi", bitis=simdi()); rec.pop("oturum_url", None)
                yaz(KAYIT, kayitlar); return dogrula(vid, tok, k)
            if r.status_code not in (308, 500, 502, 503, 504): raise RuntimeError(r.text[:300])
        except (requests.ConnectionError, requests.Timeout) as e:
            print("Bağlantı kesildi:", e)
        # kaç bayt alınmış? (yeniden göndermeden önce sunucuya sor)
        q = requests.put(url, headers={"Authorization": f"Bearer {tok}", "Content-Range": f"bytes */{boyut}", "Content-Length": "0"}, timeout=60)
        if q.status_code in (200, 201):
            vid = q.json()["id"]; rec.update(video_id=vid, durum="yuklendi", bitis=simdi()); yaz(KAYIT, kayitlar); return dogrula(vid, tok, k)
        rng = q.headers.get("Range"); gonderilen = int(rng.split("-")[1]) + 1 if rng else 0
        time.sleep(2 ** deneme)
    rec.update(durum="yarim_kaldi"); yaz(KAYIT, kayitlar); sys.exit("Yükleme tamamlanamadı; kayıt 'yarim_kaldi'.")

def dogrula(vid, tok=None, k=None):
    tok = tok or token(); k = k or kanal(tok)
    v = api("GET", "videos", tok, params={"part": "snippet,status,processingDetails,contentDetails", "id": vid})["items"]
    kayitlar = oku(KAYIT, []); rec = next((r for r in kayitlar if r.get("video_id") == vid), None)
    if not v: sys.exit(f"{vid} kanalda bulunamadı")
    v = v[0]; d = {"video_id": vid, "kanal_id": v["snippet"]["channelId"], "kanal_dogru": v["snippet"]["channelId"] == k["channel_id"],
                   "yukleme_durumu": v["status"]["uploadStatus"], "gizlilik": v["status"]["privacyStatus"],
                   "planli_yayin": v["status"].get("publishAt"), "isleme": v.get("processingDetails", {}).get("processingStatus"),
                   "sure": v["contentDetails"].get("duration"), "kontrol": simdi()}
    if rec:
        rec["dogrulama"] = d
        rec["durum"] = "dogrulandi" if d["kanal_dogru"] and d["yukleme_durumu"] in ("uploaded", "processed") else rec["durum"]
        if rec.get("istenen_gizlilik") and d["gizlilik"] != rec["istenen_gizlilik"] and not d["planli_yayin"]:
            rec["uyari"] = f"İstenen gizlilik {rec['istenen_gizlilik']}, YouTube {d['gizlilik']} uyguladı (API denetimi gerekebilir)."
        yaz(KAYIT, kayitlar)
    print(json.dumps(d, ensure_ascii=False, indent=1)); return d

def metrik():
    tok = token(); kayitlar = [r for r in oku(KAYIT, []) if r.get("video_id")]
    if not kayitlar: print("Kayıtlı video yok."); return
    m = oku(METRIK, [])
    for i in range(0, len(kayitlar), 50):
        grp = kayitlar[i:i + 50]
        for v in api("GET", "videos", tok, params={"part": "statistics,status", "id": ",".join(r["video_id"] for r in grp)})["items"]:
            m.append({"video_id": v["id"], "olcum": simdi(), "gizlilik": v["status"]["privacyStatus"], **{k: int(x) for k, x in v["statistics"].items()}})
    yaz(METRIK, m); print(f"{len(kayitlar)} video ölçüldü -> {METRIK}")

if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--kuru"]
    if not a: sys.exit(__doc__)
    {"yetki": lambda: yetki(), "kanal": lambda: print(json.dumps(kanal(), ensure_ascii=False)), "yukle": lambda: yukle(a[1]),
     "durum": lambda: dogrula(a[1]), "metrik": lambda: metrik()}[a[0]]()
