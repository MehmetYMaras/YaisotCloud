"""YaisotCloud • Berber randevu sistemi"""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import networkx as nx

KOK = Path(__file__).resolve().parent
CIKTI = KOK / "outputs"


def graf_olustur(veri):
    graf = nx.Graph()
    graf.add_nodes_from(veri["bilesenler"])
    for a, b in veri["baglantilar"]:
        if a not in graf or b not in graf:
            raise ValueError(f"Tanımsız bağlantı: {a} - {b}")
        graf.add_edge(a, b)
    return graf


def kvkk_kontrol(bilesenler):
    uyarilar = []
    for kod, bilgi in bilesenler.items():
        if bilgi["kisisel_veri"] and bilgi["ulke"] != "TR":
            uyarilar.append({"kod": kod, "ulke": bilgi["ulke"],
                             "uyari": "Yurt dışına aktarım koşullarını incele."})
    return uyarilar


def mimari_ciz(graf, adlar, kritik):
    konum = {"giris": (0, 3), "web1": (-1, 2), "web2": (1, 2),
             "depo": (-2, 1), "db": (0, 1), "yz": (2, 1), "yedek": (0, 0)}
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_title("YaisotCloud   /   Berber randevu sistemi", fontsize=18, pad=15)
    nx.draw_networkx_edges(graf, konum, ax=ax, width=2, edge_color="#839bad")
    for kod in graf:
        renk = "#b63831" if kod in kritik else "#105569"
        ax.text(*konum[kod], adlar[kod], ha="center", va="center",
                color="white", weight="bold", fontsize=12,
                bbox=dict(boxstyle="round,pad=0.8", fc=renk, ec="none"))
    ax.set(xlim=(-2.9, 2.9), ylim=(-0.45, 3.4))
    ax.axis("off")
    fig.text(0.5, 0.05, "Kırmızı kutu, kaldırıldığında ağı parçalayan bileşeni gösterir.", ha="center")
    fig.savefig(CIKTI / "mimari_diyagrami.png", dpi=160)
    plt.close(fig)


def kaydet(dosya, sonuc):
    metin = json.dumps(sonuc, ensure_ascii=False, indent=2)
    (CIKTI / dosya).write_text(metin, encoding="utf-8")


def main():
    veri = json.loads((KOK / "mimari.json").read_text(encoding="utf-8-sig"))
    bilesenler = veri["bilesenler"]
    adlar = {kod: bilgi["ad"] for kod, bilgi in bilesenler.items()}
    graf = graf_olustur(veri)
    kritik = sorted(nx.articulation_points(graf))
    uyarilar = kvkk_kontrol(bilesenler)

    CIKTI.mkdir(exist_ok=True)
    mimari_ciz(graf, adlar, kritik)
    kaydet("tek_hata_noktalari.json", {kod: adlar[kod] for kod in kritik})
    kaydet("kvkk_raporu.json", uyarilar)
    print("YaisotCloud | Bileşen:", len(graf), "| Bağlantı:", graf.number_of_edges())
    print("Kritik noktalar:", [adlar[kod] for kod in kritik])
    print("KVKK ön uyarıları:", uyarilar)


if __name__ == "__main__":
    main()
