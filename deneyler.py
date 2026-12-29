import json
from copy import deepcopy
import networkx as nx
from main import KOK, graf_olustur, kvkk_kontrol, kritik_noktalari_bul, ariza_etkisi

veri = json.loads((KOK / "mimari.json").read_text(encoding="utf-8-sig"))


def kontrol(senaryo, model, beklenen):
    graf = graf_olustur(model)
    kritik = kritik_noktalari_bul(graf)
    once = nx.number_connected_components(graf)
    koparanlar = [kod for kod, sayi, _ in ariza_etkisi(graf) if sayi > once]
    assert sorted(koparanlar) == kritik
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
