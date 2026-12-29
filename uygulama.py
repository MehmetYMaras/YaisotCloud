"""YaisotCloud • Bellekte çalışan etkileşimli mimari analizi."""

import json
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED
import networkx as nx
from diyagram import serbest_yol
from main import (
    KOK,
    graf_olustur,
    kritik_noktalari_bul,
    kvkk_kontrol,
    analiz_kaydet,
    json_kaydet,
)

ULKELER = {
    "TR": "Türkiye",
    "NL": "Hollanda",
    "DE": "Almanya",
    "GB": "Birleşik Krallık",
    "US": "ABD",
    "FR": "Fransa",
    "IE": "İrlanda",
    "IT": "İtalya",
    "BE": "Belçika",
    "SE": "İsveç",
}
KONUM = {
    "giris": (0.105, 0.50),
    "web1": (0.4, 0.16),
    "web2": (0.4, 0.84),
    "depo": (0.30, 0.50),
    "yz": (0.5, 0.50),
    "db": (0.70, 0.50),
    "yedek": (0.895, 0.50),
}


class Senaryo:
    """Kapatılan düğümü silmeden yalnızca etkin alt grafı incele."""

    def __init__(self):
        self.ilk = json.loads((KOK / "mimari.json").read_text(encoding="utf-8-sig"))
        self.sifirla()

    def sifirla(self):
        self.bilgi = deepcopy(self.ilk["bilesenler"])
        self.ag = graf_olustur(self.ilk)
        self.kapali = set()
        self.konum = KONUM.copy()

    def etkinlik(self, kod):
        self.kapali.symmetric_difference_update({kod})

    def bagla(self, a, b):
        if a == b or a in self.kapali or b in self.kapali:
            return
        if self.ag.has_edge(a, b):
            self.ag.remove_edge(a, b)
        else:
            self.ag.add_edge(a, b)

    def analiz(self):
        etkin = {k: v for k, v in self.bilgi.items() if k not in self.kapali}
        graf = self.ag.subgraph(etkin).copy()
        return graf, kritik_noktalari_bul(graf), kvkk_kontrol(etkin)

    def aktar(self, hedef):
        graf, _, _ = self.analiz()
        veri = deepcopy(self.ilk)
        veri["bilesenler"] = {k: self.bilgi[k] for k in graf}
        veri["baglantilar"] = list(graf.edges)
        # Konumlar yalnızca görselleştirmeyi etkiler.
        if self.konum != KONUM:
            veri["konum"] = {k: self.konum[k] for k in graf}
        with TemporaryDirectory() as tmp:
            klasor = Path(tmp)
            analiz_kaydet(veri, klasor)
            json_kaydet("mimari.json", veri, klasor)
            with ZipFile(hedef, "w", ZIP_DEFLATED) as paket:
                for dosya in klasor.iterdir():
                    paket.write(dosya, dosya.name)


class Uygulama:
    def __init__(self, pencere):
        self.p = pencere
        self.s = Senaryo()
        self.secili = "db"
        self.koyu = True
        self.p.title("YaisotCloud | Etkileşimli mimari analizi")
        self.p.minsize(990, 660)
        self.p.state("zoomed")
        self.c = tk.Canvas(pencere, highlightthickness=0)
        self.c.pack(fill="both", expand=True)
        self.ulke = ttk.Combobox(pencere, state="readonly", font=("Segoe UI", -16))
        self.ulke.bind("<<ComboboxSelected>>", self.ulke_degistir)
        self.surukleme = None
        self.c.bind("<Configure>", self.ciz)
        self.c.bind("<B1-Motion>", self.tasi)
        self.c.bind("<ButtonRelease-1>", self.birak)
        for kod in KONUM:
            self.c.tag_bind(kod, "<Button-1>", lambda e, k=kod: self.tut(e, k))
            self.c.tag_bind(kod, "<Enter>", lambda e: self.c.config(cursor="fleur"))
            self.c.tag_bind(kod, "<Leave>", lambda e: self.c.config(cursor=""))
        self.p.bind(
            "<F11>",
            lambda e: self.p.attributes(
                "-fullscreen", not self.p.attributes("-fullscreen")
            ),
        )
        self.p.bind("<Escape>", lambda e: self.p.attributes("-fullscreen", False))

    def sec(self, kod):
        self.secili = kod
        self.ciz()

    def tut(self, olay, kod):
        self.surukleme = (olay.x, olay.y, self.s.konum[kod])
        self.sec(kod)
        self.c.tag_raise(kod)

    def tasi(self, olay):
        if not self.surukleme:
            return
        x, y, (ilk_x, ilk_y) = self.surukleme
        dx, dy = olay.x - x, olay.y - y
        if abs(dx) + abs(dy) < 4:
            dx = dy = 0
        # Oran kullanınca pencere boyutu değişse de yerleşim korunur.
        w, ust, h = self.alan
        yeni_x = max(0.105, min(0.895, ilk_x + dx / w))
        yeni_y = max(0.16, min(0.84, ilk_y + dy / h))
        eski_x, eski_y = self.s.konum[self.secili]
        self.s.konum[self.secili] = (yeni_x, yeni_y)
        self.c.move(self.secili, (yeni_x - eski_x) * w, (yeni_y - eski_y) * h)
        self.baglantilari_ciz()

    def birak(self, olay):
        if not self.surukleme:
            return
        _, _, ilk = self.surukleme
        self.surukleme = None
        x, y = self.s.konum[self.secili]
        if (x, y) == ilk:
            return
        # Bir kutunun üzerine bırakılırsa yer değiştir. İki kutunun arasına
        # sığmazsa eski konumuna dön.
        cakisan = [
            k
            for k, (a, b) in self.s.konum.items()
            if k != self.secili and abs(a - x) < 0.19 and abs(b - y) < 0.28
        ]
        if len(cakisan) == 1:
            diger = cakisan[0]
            self.s.konum[self.secili] = self.s.konum[diger]
            self.s.konum[diger] = ilk
        elif cakisan:
            self.s.konum[self.secili] = ilk
        self.ciz()

    def ulke_degistir(self, event):
        self.s.bilgi[self.secili]["ulke"] = self.ulke.get().split()[0]
        self.ciz()

    def veri_degistir(self):
        b = self.s.bilgi[self.secili]
        b["kisisel_veri"] = not b["kisisel_veri"]

    def tema(self):
        self.koyu = not self.koyu

    def kaydet(self):
        yol = filedialog.asksaveasfilename(
            title="Etkin mimariyi ve raporları kaydet",
            defaultextension=".zip",
            initialfile="YaisotCloud-senaryo.zip",
            filetypes=[("ZIP", "*.zip")],
        )
        if not yol:
            return
        hedef = Path(yol)
        if (
            hedef.suffix.lower() != ".zip"
            or hedef.name.lower() == "yaisotcloud-lms.zip"
            or (KOK / "outputs") in hedef.resolve().parents
        ):
            messagebox.showwarning(
                "Dosya seçimi", "Teslim klasörü dışında farklı bir ZIP adı seç."
            )
            return
        self.p.config(cursor="watch")
        self.p.update_idletasks()
        try:
            self.s.aktar(hedef)
            messagebox.showinfo(
                "Dışa aktarıldı", f"Etkin mimari ve beş çıktı kaydedildi.\n{hedef}"
            )
        except Exception as hata:
            messagebox.showerror("Kayıt başarısız", str(hata))
        finally:
            self.p.config(cursor="")

    def calistir(self, islem):
        islem()
        self.ciz()

    def metin(self, x, y, yazi, boy=16, renk=None, kalin=False, ortala=False, **kw):
        return self.c.create_text(
            x,
            y,
            text=yazi,
            fill=renk or self.ink,
            font=("Segoe UI", -int(boy), "bold" if kalin else "normal"),
            anchor="center" if ortala else "w",
            **kw,
        )

    def kutu(self, x, y, w, h, dolgu, kenar=None, r=12):
        return self.c.create_polygon(
            x + r,
            y,
            x + w - r,
            y,
            x + w,
            y,
            x + w,
            y + r,
            x + w,
            y + h - r,
            x + w,
            y + h,
            x + w - r,
            y + h,
            x + r,
            y + h,
            x,
            y + h,
            x,
            y + h - r,
            x,
            y + r,
            x,
            y,
            smooth=True,
            fill=dolgu,
            outline=kenar or dolgu,
            width=2,
        )

    def tikla(self, nesneler, komut):
        for nesne in nesneler:
            self.c.tag_bind(nesne, "<Button-1>", lambda e: self.calistir(komut))
            self.c.tag_bind(nesne, "<Enter>", lambda e: self.c.config(cursor="hand2"))
            self.c.tag_bind(nesne, "<Leave>", lambda e: self.c.config(cursor=""))

    def dugme(self, x, y, w, h, yazi, komut, vurgu=False):
        zemin = "#205EC3" if vurgu else self.kart
        kutu = self.kutu(x, y, w, h, zemin, None if vurgu else self.cizgi)
        ad = self.metin(
            x + w / 2, y + h / 2, yazi, 15, "white" if vurgu else self.ink, True, True
        )
        self.tikla([kutu, ad], komut)

    def ciz(self, event=None):
        self.c.delete("all")
        self.c.config(cursor="")
        w, h = self.c.winfo_width(), self.c.winfo_height()
        if w < 400:
            return
        if self.koyu:
            renkler = (
                "#091425",
                "#13243B",
                "#EDF5FF",
                "#A7BED8",
                "#2A4565",
                "#80B4FF",
                "#58DECB",
                "#FF8E93",
                "#FFC767",
            )
        else:
            renkler = (
                "#F1F6FB",
                "#FFFFFF",
                "#132C4B",
                "#435F7F",
                "#C6D6E8",
                "#1559BF",
                "#007970",
                "#BC273E",
                "#945506",
            )
        (
            self.bg,
            self.kart,
            self.ink,
            self.soluk,
            self.cizgi,
            self.mavi,
            self.yesil,
            self.kirmizi,
            self.sari,
        ) = renkler
        self.c.config(bg=self.bg)
        self.g, self.kritik, uyarilar = self.s.analiz()
        self.uyari = {u["kod"] for u in uyarilar}
        self.parca = nx.number_connected_components(self.g)
        self.metin(28, 37, "YaisotCloud", 29, self.mavi, True)
        self.metin(223, 39, "Berber randevu sistemi", 16, self.soluk)
        self.dugme(
            w - 460, 16, 127, 42, "Açık tema" if self.koyu else "Koyu tema", self.tema
        )
        self.dugme(w - 320, 16, 112, 42, "Sıfırla", self.s.sifirla)
        self.dugme(w - 195, 16, 170, 42, "Dışa aktar  ↓", self.kaydet, True)
        self.c.create_line(25, 75, w - 25, 75, fill=self.cizgi)
        kenar = min(390, max(310, int(w * 0.235)))
        alan = w - kenar - 20
        sayilar = [
            (len(self.g), "Etkin bileşen", self.mavi),
            (self.g.number_of_edges(), "Bağlantı", self.ink),
            (self.parca, "Ağ parçası", self.yesil if self.parca == 1 else self.sari),
            (
                len(self.kritik),
                "Kritik düğüm",
                self.kirmizi if self.kritik else self.yesil,
            ),
            (len(self.uyari), "KVKK uyarısı", self.sari if self.uyari else self.yesil),
        ]
        for i, (sayi, ad, renk) in enumerate(sayilar):
            x = 30 + i * (alan - 36) / 5
            self.metin(x, 112, sayi, 32, renk, True)
            self.metin(x, 143, ad, 15, self.soluk)
        self.harita(alan, 174, h - 334)
        self.ozet(alan, h)
        self.panel(alan, h, kenar)

    def baglantilari_ciz(self):
        w, ust, h = self.alan
        self.c.delete("hat")
        konum = {k: (w * x, ust + h * y) for k, (x, y) in self.s.konum.items()}
        for a, b in self.g.edges:
            x, y = konum[a]
            u, v = konum[b]
            renk = self.mavi if self.secili in (a, b) else self.soluk
            yol = [x, y, u, v]
            if self.s.konum[a] != KONUM[a] or self.s.konum[b] != KONUM[b]:
                yol = [(w * i, ust + h * j) for i, j in serbest_yol(self.s.konum, a, b)]
            elif y == v and abs(x - u) > w * 0.24:
                ara = ust + h * (0.68 if "yedek" in (a, b) else 0.32)
                yol = [x, y, x, ara, u, ara, u, v]
            elif y != v and x != u:
                ara = (y + v) / 2
                if abs(x - u) > w * 0.25:
                    yol = (
                        [x, y, x, v, u, v] if y == ust + h * 0.5 else [x, y, u, y, u, v]
                    )
                else:
                    if a.startswith("web"):
                        x += (1 if u > x else -1) * w * 0.045
                    else:
                        u += (1 if x > u else -1) * w * 0.045
                    yol = [x, y, x, ara, u, ara, u, v]
            self.c.create_line(
                *yol, tags="hat", fill=renk, width=3 if self.secili in (a, b) else 2
            )
        self.c.tag_lower("hat")
        return konum

    def harita(self, w, ust, h):
        self.alan = (w, ust, h)
        konum = self.baglantilari_ciz()
        for k, (x, y) in konum.items():
            b = self.s.bilgi[k]
            kapali = k in self.s.kapali
            renk = (
                self.soluk
                if kapali
                else (
                    self.kirmizi
                    if k in self.kritik
                    else self.sari if k in self.uyari else self.yesil
                )
            )
            durum = "Kapalı" if kapali else "Kritik" if k in self.kritik else "Etkin"
            if k in self.uyari:
                durum += " · KVKK"
            gen = min(244, w * 0.181)
            boy = min(94, h * 0.26)
            if k == self.secili:
                cerceve = self.kutu(
                    x - gen / 2 - 5,
                    y - boy / 2 - 5,
                    gen + 10,
                    boy + 10,
                    self.bg,
                    self.mavi,
                    16,
                )
                self.c.addtag_withtag(k, cerceve)
            kutu = self.kutu(
                x - gen / 2,
                y - boy / 2,
                gen,
                boy,
                self.bg if kapali else self.kart,
                renk if k in self.kritik or k in self.uyari else self.cizgi,
            )
            ad = self.metin(
                x,
                y - 12,
                b["ad"],
                min(21, gen / 9),
                self.soluk if kapali else self.ink,
                True,
                True,
            )
            alt = self.metin(
                x,
                y + 16,
                b["ulke"] + "  ·  " + durum,
                min(16, gen / 10),
                renk,
                True,
                True,
            )
            for parca in (kutu, ad, alt):
                self.c.addtag_withtag(k, parca)

    def ozet(self, w, h):
        for i, (etiket, kodlar, renk) in enumerate(
            [
                ("Kritik düğümler", self.kritik, self.kirmizi),
                ("KVKK ön kontrolü", self.uyari, self.sari),
            ]
        ):
            x = 22 + i * w / 2
            self.metin(x, h - 126, etiket, 17, renk if kodlar else self.yesil, True)
            adlar = [
                self.s.bilgi[k]["ad"]
                + (" (" + self.s.bilgi[k]["ulke"] + ")" if i else "")
                for k in sorted(kodlar)
            ]
            ozet = ", ".join(adlar) or "Yok"
            if (
                not i
                and self.kritik == ["db"]
                and "yedek" in self.g
                and set(self.g["yedek"]) == {"db"}
            ):
                ozet = "Veritabanı kaldırılırsa yedekleme ağdan kopar."
            elif not i and not kodlar:
                ozet = "Kritik düğüm yok."
            elif i and len(adlar) == 1:
                ozet += " kişisel veri tutuyor. Aktarım koşullarını incele."
            elif i and not kodlar:
                ozet = "Etkin bileşenlerde yurt dışı veri uyarısı yok."
            self.metin(
                x,
                h - 76,
                ozet,
                14 if len(adlar) > 3 else 16,
                width=w / 2 - 36,
            )
        self.metin(
            22,
            h - 21,
            "Tıkla ve seç   •   Sürükle ve taşı   •   Üst üste bırak ve yer değiştir   •   F11 tam ekran",
            14,
            self.soluk,
        )

    def panel(self, x, h, w):
        self.kutu(x, 94, w - 4, h - 112, self.kart, self.cizgi, 18)
        x += 20
        w -= 44
        k = self.secili
        b = self.s.bilgi[k]
        kapali = k in self.s.kapali
        self.metin(x, 124, "BİLEŞEN AYARLARI", 14, self.mavi, True)
        self.metin(x, 159, b["ad"], 23, self.ink, True)
        self.dugme(
            x,
            188,
            w,
            38,
            "Yeniden etkinleştir" if kapali else "Devre dışı bırak",
            lambda: self.s.etkinlik(k),
            kapali,
        )
        self.metin(x, 254, "Ülke", 15, self.soluk)
        self.ulke.configure(values=[kod + "  ·  " + ad for kod, ad in ULKELER.items()])
        self.ulke.set(b["ulke"] + "  ·  " + ULKELER.get(b["ulke"], b["ulke"]))
        self.ulke.place(x=x + 53, y=237, width=w - 53, height=35)
        self.dugme(
            x,
            285,
            w,
            38,
            "Kişisel veri   •   " + ("Evet" if b["kisisel_veri"] else "Hayır"),
            self.veri_degistir,
            b["kisisel_veri"],
        )
        self.metin(x, 354, "Bağlantılar", 18, self.ink, True)
        adim = min(58, (h - 420) / 6)
        for i, diger in enumerate(n for n in self.s.bilgi if n != k):
            y = 378 + i * adim
            var = self.s.ag.has_edge(k, diger)
            pasif = kapali or diger in self.s.kapali
            self.c.create_line(x, y, x + w, y, fill=self.cizgi)
            ad = self.metin(
                x,
                y + adim / 2,
                self.s.bilgi[diger]["ad"],
                15,
                self.soluk if pasif else self.ink,
            )
            islem = self.metin(
                x + w - 39,
                y + adim / 2,
                "Kapalı" if pasif else "− Kaldır" if var else "+ Ekle",
                15,
                self.soluk if pasif else self.kirmizi if var else self.yesil,
                True,
                True,
            )
            if not pasif:
                self.tikla([ad, islem], lambda n=diger: self.s.bagla(k, n))
        if h >= 910:
            if kapali:
                bilgi = "Kapalı bileşenin bağlantıları yeniden açıldığında geri gelir."
            else:
                kopya = self.g.copy()
                kopya.remove_node(k)
                sayi = nx.number_connected_components(kopya)
                bilgi = (
                    f"Bu bileşen kapanırsa ağdaki parça sayısı {self.parca} → {sayi}"
                )
            self.metin(x, 850, bilgi, 17, self.mavi, True, width=w)
        if h > 785:
            self.metin(
                x,
                410 + 6 * adim,
                "Yalnızca etkin bileşenler analiz edilir.",
                14,
                self.soluk,
                width=w,
            )


def pencere_ac():
    pencere = tk.Tk()
    pencere.uygulama = Uygulama(pencere)
    return pencere


if __name__ == "__main__":
    pencere_ac().mainloop()
