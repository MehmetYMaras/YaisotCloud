"""YaisotCloud sonuçlarını etkileşimli olarak göster."""

import tkinter as tk
from PIL import Image, ImageTk
from main import main, CIKTI


def pencere_ac():
    main()
    pencere = tk.Tk()
    pencere.title("YaisotCloud | Berber randevu sistemi")
    pencere.state("zoomed")
    pencere.configure(bg="#0A1324")
    resim = tk.Label(pencere, bd=0, bg="#0A1324")
    alt = tk.Frame(pencere, bg="#14243A")
    alt.pack(side="bottom", fill="x")
    resim.pack(expand=True, fill="both")
    secim = tk.StringVar(value="Koyu tema")
    dosyalar = {
        "Koyu tema": "mimari_diyagrami_koyu.png",
        "Açık tema": "mimari_diyagrami.png",
    }
    gorseller = {ad: Image.open(CIKTI / dosya) for ad, dosya in dosyalar.items()}

    def goster():
        boyut = (max(1, resim.winfo_width()), max(1, resim.winfo_height()))
        gorsel = gorseller[secim.get()].copy()
        gorsel.thumbnail(boyut, Image.Resampling.LANCZOS)
        resim.image = ImageTk.PhotoImage(gorsel)
        resim.configure(image=resim.image)

    def yeniden_ciz(olay):
        if resim.bekleyen:
            pencere.after_cancel(resim.bekleyen)
        resim.bekleyen = pencere.after(120, goster)

    resim.bekleyen = None
    resim.bind("<Configure>", yeniden_ciz)
    for ad in dosyalar:
        tk.Radiobutton(
            alt,
            text=ad,
            value=ad,
            variable=secim,
            command=goster,
            indicatoron=False,
            bg="#14243A",
            fg="white",
            selectcolor="#135BB4",
            font=("Segoe UI", 13),
            padx=20,
            pady=10,
            bd=0,
        ).pack(side="left")
    tk.Label(
        alt,
        text="F11  Tam ekran     •     Esc  Pencereye dön",
        bg="#14243A",
        fg="#D5E6FF",
        font=("Segoe UI", 13),
    ).pack(side="right", padx=20)
    pencere.bind(
        "<F11>",
        lambda e: pencere.attributes(
            "-fullscreen", not pencere.attributes("-fullscreen")
        ),
    )
    pencere.bind("<Escape>", lambda e: pencere.attributes("-fullscreen", False))
    return pencere


if __name__ == "__main__":
    pencere_ac().mainloop()
