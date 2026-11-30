"""Konu 001: 1 milyon elemanda 'in' araması — liste mi, set mi?
Yöntem: aranan eleman listede YOK (en kötü durum: listenin tamamı taranır).
Her ölçüm timeit ile tekrarlanır; en iyi (min) ve medyan değer raporlanır.
"""
import json, platform, statistics, sys, timeit, os

N = 1_000_000
data_list = list(range(N))
data_set = set(data_list)
missing = -1          # hiçbir zaman bulunmaz -> liste için en kötü durum
middle = N // 2       # listenin ortası -> ortalama durum

def bench(stmt, number, repeat=7):
    t = timeit.repeat(stmt, globals={"L": data_list, "S": data_set, "x": None, "m": missing, "h": middle},
                      number=number, repeat=repeat)
    per = [v / number for v in t]
    return {"min_s": min(per), "median_s": statistics.median(per), "number": number, "repeat": repeat}

res = {
    "soru": "1 milyon elemanlı bir koleksiyonda bir sayıyı aramak liste ile mi set ile mi daha hızlı?",
    "N": N,
    "ortam": {"python": sys.version.split()[0], "platform": platform.platform(),
              "cpu": platform.processor() or open("/proc/cpuinfo").read().split("model name")[1].split("\n")[0].strip(": "),
              "cekirdek": os.cpu_count()},
    "liste_yok": bench("m in L", number=20),
    "liste_orta": bench("h in L", number=40),
    "set_yok": bench("m in S", number=1_000_000),
    "set_orta": bench("h in S", number=1_000_000),
    "set_kurma_s": bench("set(L)", number=3, repeat=5),
}
res["oran_yok"] = res["liste_yok"]["median_s"] / res["set_yok"]["median_s"]
# 1000 arama senaryosu (set kurma maliyeti dahil)
res["bin_arama_liste_s"] = 1000 * res["liste_yok"]["median_s"]
res["bin_arama_set_s"] = res["set_kurma_s"]["median_s"] + 1000 * res["set_yok"]["median_s"]
print(json.dumps(res, indent=2, ensure_ascii=False))
