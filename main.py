"""YaisotCloud • Berber randevu sistemi"""

import json
from pathlib import Path

from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib import font_manager
from PIL import Image, ImageDraw, ImageFont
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
            uyarilar.append(
                {
                    "kod": kod,
                    "ulke": bilgi["ulke"],
                    "uyari": "Yurt dışına aktarım koşullarını incele.",
                }
            )
    return uyarilar


def aciklamalar(graf, bilesenler, kritik, uyarilar):
    # Yedek yalnızca veritabanına bağlıysa kopma nedenini açıkla.
    if kritik == ["db"] and "yedek" in graf and set(graf["yedek"]) == {"db"}:
        analiz = "Veritabanı kaldırılırsa yedekleme ağdan kopar."
    elif kritik:
        analiz = "Kritik düğümler: " + ", ".join(kritik)
    else:
        analiz = "Tek bir düğümün kaybı parça sayısını artırmıyor."
    if not uyarilar:
        mesaj = "Yurt dışında kişisel veri saklayan bileşen yok."
    elif len(uyarilar) == 1:
        kod = uyarilar[0]["kod"]
        mesaj = (
            bilesenler[kod]["ad"]
            + " ("
            + uyarilar[0]["ulke"]
            + ") kişisel veri içeriyor."
        )
    else:
        mesaj = f"{len(uyarilar)} bileşenin yurt dışı aktarım koşullarını incele."
    return analiz, mesaj


def baglanti_zemini(graf, pos, crit, bg, wire, red):
    # Matplotlib, her kenarı 1920 x 1080 tasarım alanında bir kez çizer.
    fig = Figure(figsize=(16, 9), dpi=360, facecolor=bg)
    canvas = FigureCanvasAgg(fig)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set(xlim=(0, 1920), ylim=(1080, 0))
    ax.axis("off")
    for a, b in graf.edges:
        if b.startswith("web"):
            a, b = b, a
        u, z = pos[a]
        x, y = pos[b]
        yol = [(u, z), (x, y)]
        renk = wire
        if a.startswith("web") and not b.startswith("web"):
            yon = 1 if z < y else -1
            if b in ("depo", "yz"):
                q = u + (-117 if b == "depo" else 117)
                ara = z + yon * 102
                yol = [(q, z), (q, ara), (x, ara), (x, y)]
            else:
                yol = [(u, z), (x, z), (x, y)]
        elif {a, b} == {"db", "yedek"}:
            if "db" in crit:
                renk = red
        elif z == y and abs(u - x) > 372:
            # Örneğin depo ile yedek arasındaki yeni hattı kutuların dışından geçir.
            ara = 885 if z == 565 else 460
            sol = u - 80 if a == "depo" else u + 80
            sag = x - 80 if b == "depo" else x + 80
            yol = [(sol, z), (sol, ara), (sag, ara), (sag, y)]
        elif a.startswith("web") and b.startswith("web"):
            yol = [(u, z), (x, y)]
        xs, ys = zip(*yol)
        ax.plot(xs, ys, color=renk, linewidth=2.4)
    canvas.draw()
    return Image.frombuffer(
        "RGBA", canvas.get_width_height(), canvas.buffer_rgba()
    ).convert("RGB")


def mimari_ciz(graf, bilesenler, crit, warn, dark):
    S = 3
    bg, ink, sub, card, edge, wire, blue, red, gold, green, purple = (
        (
            "#0A1324",
            "#F1F6FF",
            "#A5B8D3",
            "#14243A",
            "#2A405C",
            "#7195BB",
            "#76ADFF",
            "#FF8389",
            "#FFBF58",
            "#4CDDC6",
            "#B9A0FF",
        )
        if dark
        else (
            "#F3F7FC",
            "#112641",
            "#4B637E",
            "#FFFFFF",
            "#D6E1ED",
            "#7693B2",
            "#1A60C9",
            "#C12E46",
            "#995005",
            "#007D78",
            "#7244BD",
        )
    )

    pos = {
        "giris": (222, 565),
        "depo": (594, 565),
        "yz": (966, 565),
        "db": (1338, 565),
        "yedek": (1710, 565),
        "web1": (780, 348),
        "web2": (780, 782),
    }
    im = baglanti_zemini(graf, pos, crit, bg, wire, red)
    d = ImageDraw.Draw(im)

    # Windows'ta Segoe UI, diğer sistemlerde Matplotlib'in yazı tipi.
    def text(x, y, t, n, c, b=False, a="lm", limit=None):
        font = Path("C:/Windows/Fonts") / ("segoeuib.ttf" if b else "segoeui.ttf")
        if not font.exists():
            font = font_manager.findfont(
                font_manager.FontProperties(weight="bold" if b else "normal")
            )
        f = ImageFont.truetype(str(font), n * S)
        if limit and f.getlength(t) > limit * S:
            f = ImageFont.truetype(str(font), int(n * S * limit * S / f.getlength(t)))
        d.text((x * S, y * S), t, font=f, fill=c, anchor=a)

    def box(x, y, w, h, r, c, o=None, k=2):
        d.rounded_rectangle(
            tuple(round(q * S) for q in (x, y, x + w, y + h)), r * S, c, o, width=k * S
        )

    def line(pts, c, w=3):
        d.line([(x * S, y * S) for x, y in pts], c, w * S, joint="curve")

    def dot(x, y, r, c):
        d.ellipse(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), c)

    def tint(c, amt=0.12):
        return "#" + "".join(
            "%02x"
            % round(int(card[i : i + 2], 16) * (1 - amt) + int(c[i : i + 2], 16) * amt)
            for i in (1, 3, 5)
        )

    def icon(x, y, t, c):
        def L(*pts):
            line([(x + i, y + j) for i, j in pts], c, 3)

        def B(i, j, w, h, r=3):
            box(x + i, y + j, w, h, r, None, c, 3)

        if t.startswith("web"):
            for j in (-20, 3):
                B(-22, j, 44, 17)
                dot(x - 14, y + j + 9, 2, c)
                L((4, j + 9), (15, j + 9))
        if t == "giris":
            B(-8, -22, 16, 13)
            L((0, -9), (0, 0))
            L((-17, 9), (-17, 0), (17, 0), (17, 9))
            for i in (-17, 17):
                B(i - 7, 9, 14, 13)
        if t == "db":
            for j in (-16, 0, 16):
                d.arc(
                    ((x - 19) * S, (y + j - 7) * S, (x + 19) * S, (y + j + 7) * S),
                    0,
                    360 if j == -16 else 180,
                    c,
                    3 * S,
                )
            for i in (-19, 19):
                L((i, -16), (i, 16))
        if t == "depo":
            B(-22, -18, 44, 36, 5)
            dot(x + 10, y - 7, 4, c)
            L((-21, 10), (-8, -4), (4, 9), (10, 3), (21, 14))
        if t == "yz":
            B(-16, -16, 32, 32, 5)
            B(-7, -7, 14, 14)
            for i in (-9, 0, 9):
                for j in (-1, 1):
                    L((i, 16 * j), (i, 23 * j))
                    L((16 * j, i), (23 * j, i))
        if t == "yedek":
            d.arc(
                ((x - 20) * S, (y - 20) * S, (x + 20) * S, (y + 20) * S),
                -158,
                154,
                c,
                3 * S,
            )
            L((-22, -20), (-19, -6), (-6, -10))
            L((0, -12), (0, 1), (9, 6))

    box(64, 46, 68, 68, 19, blue)
    for ax, ay in [(83, 65), (113, 65), (98, 95)]:
        line([(ax, ay), (98, 80)], bg, 5)
        dot(ax, ay, 5, bg)
    text(152, 78, "YaisotCloud", 40, ink, True)
    text(1856, 79, "BERBER RANDEVU SİSTEMİ    /    BULUT MİMARİSİ", 22, sub, True, "rm")
    line([(64, 143), (1856, 143)], edge, 2)
    for i, (val, label, col) in enumerate(
        [
            (len(graf), "Bileşen", blue),
            (graf.number_of_edges(), "Bağlantı", green),
            (len(crit), "Kritik düğüm", red if crit else green),
            (len(warn), "KVKK ön uyarısı", gold if warn else green),
        ]
    ):
        x = 72 + 455 * i
        if i:
            line([(x - 40, 181), (x - 40, 240)], edge, 2)
        text(x, 204, str(val), 56, col, True)
        text(x + (92 if val >= 10 else 62), 209, label, 29, ink, True)

    ulkeler = {"TR": "Türkiye", "NL": "Hollanda", "DE": "Almanya"}
    uyarilan = {u["kod"] for u in warn}
    for key in graf:
        x, y = pos[key]
        bilgi = bilesenler[key]
        ulke = ulkeler.get(bilgi["ulke"], bilgi["ulke"])
        aciklama = {
            "giris": "Trafik dağıtımı",
            "web1": "Randevu işlemleri",
            "web2": "Randevu işlemleri",
            "yz": "Talep tahmini",
        }.get(key, ulke)
        c = {"depo": green, "yz": purple}.get(key, blue)
        if key in uyarilan:
            c = gold
            aciklama = ulke
        if key in crit:
            c = red
            aciklama = "Kritik düğüm" if key not in uyarilan else "Kritik • KVKK"
        vurgu = key in crit or key in uyarilan
        w = 374 if key.startswith("web") else 328
        l = x - w // 2
        box(
            l,
            y - 63,
            w,
            126,
            20,
            tint(c, 0.065) if vurgu else card,
            c if vurgu else edge,
            3 if vurgu else 2,
        )
        box(l + 17, y - 35, 68, 70, 15, tint(c), None)
        icon(l + 51, y, key, c)
        title = bilgi["ad"]
        text(
            l + 99,
            y - 18,
            title,
            26 if len(title) < 16 else 24,
            ink,
            True,
            limit=w - 110,
        )
        text(l + 99, y + 21, aciklama, 22, c if vurgu else sub, vurgu, limit=w - 110)
        if y == 565 and key != "yedek":
            for web, sy in [("web1", -63), ("web2", 63)]:
                if graf.has_edge(key, web):
                    dot(x, y + sy, 6, wire)
    analiz, mesaj = aciklamalar(graf, bilesenler, crit, warn)
    for x, c, h, t in [
        (64, red if crit else green, "Bağlantı analizi", analiz),
        (980, gold if warn else green, "KVKK ön kontrolü", mesaj),
    ]:
        box(x, 912, 876, 119, 19, tint(c, 0.075))
        box(x + 24, 937, 6, 69, 3, c)
        text(x + 53, 949, h, 24, c, True)
        text(x + 53, 991, t, 27, ink, limit=800)
    dosya = "mimari_diyagrami_koyu.png" if dark else "mimari_diyagrami.png"
    im.resize((3840, 2160), Image.Resampling.LANCZOS).save(CIKTI / dosya)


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
    # Aynı analizi iki farklı renk paletiyle çiz.
    for koyu in (False, True):
        mimari_ciz(graf, bilesenler, kritik, uyarilar, koyu)
    kaydet("tek_hata_noktalari.json", {kod: adlar[kod] for kod in kritik})
    kaydet("kvkk_raporu.json", uyarilar)
    print("YaisotCloud | Bileşen:", len(graf), "| Bağlantı:", graf.number_of_edges())
    print("Kritik noktalar:", [adlar[kod] for kod in kritik])
    print("KVKK ön uyarıları:", uyarilar)


if __name__ == "__main__":
    main()
