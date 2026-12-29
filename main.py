"""YaisotCloud • Berber randevu sistemi"""

import csv
import json
from pathlib import Path

import networkx as nx
from diyagram import mimari_ciz

KOK = Path(__file__).resolve().parent
CIKTI = KOK / "outputs"


def graf_olustur(veri):
    """Bileşenleri düğüm, tanımlı bağlantıları yönsüz kenar olarak ekle."""
    graf = nx.Graph()
    graf.add_nodes_from(veri["bilesenler"])
    for a, b in veri["baglantilar"]:
        if a not in graf or b not in graf:
            raise ValueError(f"Tanımsız bağlantı: {a} - {b}")
        graf.add_edge(a, b)
    return graf


def kvkk_kontrol(bilesenler):
    """Yalnızca kişisel veri saklayan yurt dışı bileşenleri işaretle."""
    uyarilar = []
    for kod, bilgi in bilesenler.items():
        if bilgi["kisisel_veri"] and bilgi["ulke"] != "TR":
            uyarilar.append(
                {
                    "kod": kod,
                    "ulke": bilgi["ulke"],
                    "uyari": "Yurt dışına aktarım koşullarını incele.",
                }
            )
    return uyarilar


def kritik_noktalari_bul(graf):
    """Kaldırılınca bağlı parça sayısını artıran düğümleri döndür."""
    return sorted(nx.articulation_points(graf))


def ariza_etkisi(graf):
    """Her denemeye sağlam grafla başla. Asıl grafı değiştirme."""
    sonuclar = []
    for kod in graf:
        kopya = graf.copy()
        kopya.remove_node(kod)
        parcalar = list(nx.connected_components(kopya))
        boyutlar = sorted([len(parca) for parca in parcalar], reverse=True)
        sonuclar.append((kod, len(parcalar), " + ".join(map(str, boyutlar))))
    return sonuclar


def csv_kaydet(sonuclar):
    with (CIKTI / "ariza_etkisi.csv").open(
        "w", encoding="utf-8-sig", newline=""
    ) as dosya:
        tablo = csv.writer(dosya, delimiter=";", lineterminator="\n")
        tablo.writerow(["Kaldırılan düğüm", "Kalan parça sayısı", "Parça boyutları"])
        tablo.writerows(sonuclar)


def json_kaydet(dosya, sonuc):
    metin = json.dumps(sonuc, ensure_ascii=False, indent=2)
    (CIKTI / dosya).write_text(metin, encoding="utf-8", newline="\n")


def main():
    # 1. JSON dosyasını oku ve bileşenlerin adlarını eşleştir.
    veri = json.loads((KOK / "mimari.json").read_text(encoding="utf-8-sig"))
    bilesenler = veri["bilesenler"]
    adlar = {kod: bilgi["ad"] for kod, bilgi in bilesenler.items()}

    # 2. Önce ağı incele, ardından kişisel veri konumlarını kontrol et.
    graf = graf_olustur(veri)
    kritik = kritik_noktalari_bul(graf)
    uyarilar = kvkk_kontrol(bilesenler)

    # 3. Her bileşenin kaybını ayrı bir kopyada sınayarak sonucu doğrula.
    etkiler = ariza_etkisi(graf)

    CIKTI.mkdir(exist_ok=True)
    # Aynı analizi iki farklı renk paletiyle çiz.
    for koyu in (False, True):
        mimari_ciz(graf, bilesenler, kritik, uyarilar, koyu, CIKTI)
    json_kaydet("tek_hata_noktalari.json", {kod: adlar[kod] for kod in kritik})
    json_kaydet("kvkk_raporu.json", uyarilar)
    csv_kaydet(etkiler)
    print("YaisotCloud | Bileşen:", len(graf), "| Bağlantı:", graf.number_of_edges())
    print("Kritik noktalar:", [adlar[kod] for kod in kritik])
    print(
        "KVKK ön uyarıları:",
        [adlar[u["kod"]] + " (" + u["ulke"] + ")" for u in uyarilar],
    )


if __name__ == "__main__":
    main()
