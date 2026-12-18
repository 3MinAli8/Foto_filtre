
"""Mini Foto Filtre - Tkinter arayüzü."""

import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path

import numpy as np
from PIL import Image, ImageTk

from src.core import islemler as F


class FotoFiltreUygulamasi:

    def __init__(self, kok):
        self.kok = kok
        self.kok.title("Mini Foto Filtre")
        self.kok.geometry("1100x760")
        self.kok.minsize(760, 560)

        self.dizi = None
        self.orijinal = None
        self.taban = None
        self.tk_resim = None

        self._arayuzu_olustur()

        proje_dizini = Path(__file__).resolve().parents[2]
        ornek_fotograf = proje_dizini / "örnek" / "manzara.jpg"

        if ornek_fotograf.exists():
            self.fotograf_yukle(str(ornek_fotograf))
        else:
            self.durum.config(
                text="Fotoğraf Aç düğmesiyle bir fotoğraf seçin."
            )

    def _arayuzu_olustur(self):

        ust = tk.Frame(self.kok, padx=10, pady=8)
        ust.pack(fill="x")

        tk.Button(
            ust, text="Fotoğraf Aç",
            command=self.dosya_ac
        ).pack(side="left", padx=4)

        tk.Button(
            ust, text="Kaydet",
            command=self.dosya_kaydet
        ).pack(side="left", padx=4)

        tk.Button(
            ust, text="Orijinale Dön",
            command=self.sifirla
        ).pack(side="left", padx=4)

        filtreler = tk.LabelFrame(
            self.kok, text="Filtreler", padx=8, pady=8
        )
        filtreler.pack(fill="x", padx=10, pady=4)

        dugmeler = [
            ("Gri", F.gri),
            ("Negatif", F.negatif),
            ("Sepya", F.sepya),
            ("Eşikleme", F.esik),
            ("Bulanıklaştır", F.bulanik),
            ("Kenar Bul", F.kenar),
            ("Keskinleştir", F.keskinlestir),
            ("Sağa Döndür", F.dondur),
            ("Yatay Aynala", F.aynala),
        ]

        for sutun, (baslik, fonksiyon) in enumerate(dugmeler):
            tk.Button(
                filtreler,
                text=baslik,
                width=14,
                command=lambda fn=fonksiyon: self.filtre_uygula(fn)
            ).grid(
                row=sutun // 5,
                column=sutun % 5,
                padx=4,
                pady=4,
                sticky="ew"
            )

        for sutun in range(5):
            filtreler.grid_columnconfigure(sutun, weight=1)

        ayarlar = tk.Frame(self.kok, padx=10, pady=5)
        ayarlar.pack(fill="x")

        tk.Label(ayarlar, text="Parlaklık:").pack(side="left")

        self.parlaklik_degeri = tk.IntVar(value=0)

        self.kaydirici = tk.Scale(
            ayarlar,
            from_=-100,
            to=100,
            orient="horizontal",
            variable=self.parlaklik_degeri,
            command=self.parlaklik_guncelle,
            length=260
        )
        self.kaydirici.pack(side="left", padx=8)

        tk.Label(
            ayarlar, text="Damga yazısı:"
        ).pack(side="left", padx=(18, 4))

        self.damga_metni = tk.Entry(ayarlar, width=24)
        self.damga_metni.insert(0, "© Foto Filtre")
        self.damga_metni.pack(side="left", padx=4)

        tk.Button(
            ayarlar,
            text="Damga Ekle",
            command=self.damga_ekle
        ).pack(side="left", padx=4)

        # Fotoğraf görüntüleme alanı
        self.resim_alani = tk.Label(
            self.kok,
            text="Fotoğraf yükleniyor...",
            bg="#242424",
            fg="white"
        )
        self.resim_alani.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=5
        )

        # HISTOGRAM PANELİ
        histogram_panel = tk.LabelFrame(
            self.kok,
            text="Parlaklık Histogramı (0-255)",
            padx=8,
            pady=5
        )
        histogram_panel.pack(
            fill="x",
            padx=10,
            pady=5
        )

        self.histogram_canvas = tk.Canvas(
            histogram_panel,
            height=125,
            bg="#202020",
            highlightthickness=0
        )
        self.histogram_canvas.pack(fill="x")

        self.histogram_bilgi = tk.Label(
            histogram_panel,
            text="Piksel dağılımı bekleniyor...",
            anchor="w"
        )
        self.histogram_bilgi.pack(fill="x")

        self.durum = tk.Label(
            self.kok,
            text="Hazır",
            anchor="w",
            padx=10,
            pady=5
        )
        self.durum.pack(fill="x", side="bottom")

        self.histogram_canvas.bind(
            "<Configure>",
            lambda olay: self.histogram_guncelle()
        )

    def fotograf_yukle(self, yol):

        try:
            self.dizi = F.yukle(yol)
            self.orijinal = self.dizi.copy()
            self.taban = self.dizi.copy()

            self.kaydirici.set(0)

            self.goster()
            self.histogram_guncelle()

            self.durum.config(
                text=f"Yüklendi: {Path(yol).name}"
            )

        except Exception as hata:
            messagebox.showerror(
                "Fotoğraf açılamadı", str(hata)
            )

    def dosya_ac(self):

        yol = filedialog.askopenfilename(
            title="Fotoğraf seç",
            filetypes=[
                ("Resim dosyaları",
                 "*.jpg *.jpeg *.png *.bmp *.webp"),
                ("Tüm dosyalar", "*.*")
            ]
        )

        if yol:
            self.fotograf_yukle(yol)

    def dosya_kaydet(self):

        if self.dizi is None:
            return

        yol = filedialog.asksaveasfilename(
            title="Fotoğrafı kaydet",
            defaultextension=".jpg",
            filetypes=[
                ("JPEG", "*.jpg"),
                ("PNG", "*.png"),
                ("Tüm dosyalar", "*.*")
            ]
        )

        if yol:
            try:
                F.kaydet(self.dizi, yol)

                self.durum.config(
                    text=f"Kaydedildi: {Path(yol).name}"
                )

            except Exception as hata:
                messagebox.showerror(
                    "Kaydetme hatası", str(hata)
                )

    def goster(self):

        if self.dizi is None:
            return

        resim = Image.fromarray(
            self.dizi.astype(np.uint8)
        )

        alan_genislik = max(
            300, self.resim_alani.winfo_width() - 20
        )

        alan_yukseklik = max(
            200, self.resim_alani.winfo_height() - 20
        )

        resim.thumbnail(
            (alan_genislik, alan_yukseklik),
            Image.Resampling.LANCZOS
        )

        self.tk_resim = ImageTk.PhotoImage(resim)

        self.resim_alani.config(
            image=self.tk_resim,
            text=""
        )

        self.histogram_guncelle()

    def histogram_guncelle(self):

        if self.dizi is None:
            return

        canvas = self.histogram_canvas

        genislik = canvas.winfo_width()
        yukseklik = canvas.winfo_height()

        if genislik <= 1:
            return

        # Piksel parlaklıklarını hesapla
        sayim = F.histogram_hesapla(self.dizi)

        canvas.delete("all")

        maksimum = max(1, int(sayim.max()))

        alt = yukseklik - 20
        ust = 10

        # 256 değeri küçük grafik genişliğine sığdırılır
        sutun_genislik = genislik / 256

        for i in range(256):

            x1 = i * sutun_genislik
            x2 = x1 + max(1, sutun_genislik)

            yukseklik_cubuk = (
                sayim[i] / maksimum
            ) * (alt - ust)

            y1 = alt - yukseklik_cubuk

            canvas.create_rectangle(
                x1,
                y1,
                x2,
                alt,
                fill="#36A2EB",
                outline=""
            )

        # Eksen çizgileri
        canvas.create_line(
            0, alt, genislik, alt,
            fill="white"
        )

        canvas.create_text(
            5, 5,
            text="Piksel sayısı",
            fill="white",
            anchor="nw",
            font=("Arial", 8)
        )

        # Parlaklık değerleri
        canvas.create_text(
            5, yukseklik - 5,
            text="0",
            fill="white",
            anchor="sw"
        )

        canvas.create_text(
            genislik // 2,
            yukseklik - 5,
            text="128",
            fill="white"
        )

        canvas.create_text(
            genislik - 5,
            yukseklik - 5,
            text="255",
            fill="white",
            anchor="se"
        )

        toplam = int(sayim.sum())

        self.histogram_bilgi.config(
            text=(
                f"Toplam piksel: {toplam:,}    "
                f"En yoğun parlaklık: {int(np.argmax(sayim))}    "
                f"En yüksek piksel sayısı: {maksimum:,}"
            )
        )

    def filtre_uygula(self, fonksiyon):

        if self.dizi is None:
            return

        try:
            self.dizi = fonksiyon(self.dizi)
            self.taban = self.dizi.copy()

            self.kaydirici.set(0)

            self.goster()

            self.durum.config(
                text="Filtre uygulandı."
            )

        except Exception as hata:
            messagebox.showerror(
                "Filtre hatası", str(hata)
            )

    def parlaklik_guncelle(self, deger):

        if self.taban is None:
            return

        self.dizi = F.parlaklik(
            self.taban,
            int(float(deger))
        )

        self.goster()

    def damga_ekle(self):

        if self.dizi is None:
            return

        metin = (
            self.damga_metni.get().strip()
            or "© Foto Filtre"
        )

        self.dizi = F.damga(self.dizi, metin)
        self.taban = self.dizi.copy()

        self.kaydirici.set(0)

        self.goster()

        self.durum.config(
            text=f"Damga eklendi: {metin}"
        )

    def sifirla(self):

        if self.orijinal is None:
            return

        self.dizi = self.orijinal.copy()
        self.taban = self.dizi.copy()

        self.kaydirici.set(0)

        self.goster()

        self.durum.config(
            text="Orijinal fotoğrafa dönüldü."
        )


def calistir():

    kok = tk.Tk()
    FotoFiltreUygulamasi(kok)
    kok.mainloop()


if __name__ == "__main__":
    calistir()