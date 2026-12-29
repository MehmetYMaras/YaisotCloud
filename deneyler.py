import json
from copy import deepcopy
from main import KOK, graf_olustur, kvkk_kontrol, nx

veri = json.loads((KOK / "mimari.json").read_text(encoding="utf-8-sig"))


def kontrol(senaryo, model, beklenen):
    graf = graf_olustur(model)
    kritik = sorted(nx.articulation_points(graf))
    uyari = [u["kod"] for u in kvkk_kontrol(model["bilesenler"])]
    sonuc = (graf.number_of_edges(), kritik, uyari)
    print(senaryo, sonuc)
    assert sonuc == beklenen


kontrol("Başlangıç", veri, (9, ["db"], ["yedek"]))
alternatif = deepcopy(veri)
alternatif["baglantilar"].append(["depo", "yedek"])
kontrol("Ek bağlantı", alternatif, (10, [], ["yedek"]))
yerel = deepcopy(veri)
yerel["bilesenler"]["yedek"]["ulke"] = "TR"
kontrol("Türkiye", yerel, (9, ["db"], []))
