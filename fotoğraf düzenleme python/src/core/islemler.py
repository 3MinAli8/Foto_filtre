import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


def yukle(yol: str) -> np.ndarray:
    """Fotoğrafı açar, RGB biçimine çevirir ve NumPy dizisi döndürür."""
    with Image.open(yol) as im:
        return np.array(im.convert("RGB"))


def kaydet(d: np.ndarray, yol: str) -> None:
    """RGB NumPy dizisini belirtilen dosya yoluna kaydeder."""
    Image.fromarray(np.asarray(d, dtype=np.uint8)).save(yol)


def gri(d: np.ndarray) -> np.ndarray:
    """Fotoğrafı ağırlıklı parlaklık ortalamasıyla gri tonlamaya çevirir."""
    d = np.asarray(d, dtype=np.uint8)
    g = 0.299 * d[:, :, 0] + 0.587 * d[:, :, 1] + 0.114 * d[:, :, 2]
    g = g.astype(np.uint8)
    return np.stack((g, g, g), axis=2)


def parlaklik(d: np.ndarray, miktar: int) -> np.ndarray:
    """Parlaklığı artırır veya azaltır. Sonuç 0-255 aralığında tutulur."""
    sonuc = d.astype(np.int16) + int(miktar)
    return np.clip(sonuc, 0, 255).astype(np.uint8)


def negatif(d: np.ndarray) -> np.ndarray:
    """Renkleri negatiflerine dönüştürür."""
    return (255 - np.asarray(d, dtype=np.uint8)).astype(np.uint8)


def esik(d: np.ndarray, t: int = 128) -> np.ndarray:
    """Görüntüyü verilen eşik değerine göre siyah-beyaz yapar."""
    t = max(0, min(255, int(t)))
    g = gri(d)[:, :, 0]
    bw = np.where(g >= t, 255, 0).astype(np.uint8)
    return np.stack((bw, bw, bw), axis=2)


def sepya(d: np.ndarray) -> np.ndarray:
    """Fotoğrafa eski fotoğraf görünümü veren sepya tonunu uygular."""
    d = np.asarray(d, dtype=np.uint8)
    r, g, b = d[:, :, 0], d[:, :, 1], d[:, :, 2]
    yr = 0.393 * r + 0.769 * g + 0.189 * b
    yg = 0.349 * r + 0.686 * g + 0.168 * b
    yb = 0.272 * r + 0.534 * g + 0.131 * b
    sonuc = np.stack((yr, yg, yb), axis=2)
    return np.clip(sonuc, 0, 255).astype(np.uint8)


def dondur(d: np.ndarray) -> np.ndarray:
    """Fotoğrafı saat yönünde 90 derece döndürür."""
    return np.rot90(d, k=-1).copy()


def aynala(d: np.ndarray) -> np.ndarray:
    """Fotoğrafı yatay olarak aynalar."""
    return np.fliplr(d).copy()


def bulanik(d: np.ndarray, yaricap: float = 3) -> np.ndarray:
    """Gauss filtresiyle fotoğrafı bulanıklaştırır."""
    im = Image.fromarray(np.asarray(d, dtype=np.uint8))
    return np.array(im.filter(ImageFilter.GaussianBlur(float(yaricap))))


def kenar(d: np.ndarray) -> np.ndarray:
    """Fotoğraftaki kenarları belirginleştirir."""
    im = Image.fromarray(np.asarray(d, dtype=np.uint8))
    im = im.convert("L").filter(ImageFilter.FIND_EDGES)
    k = np.array(im, dtype=np.uint8)
    return np.stack((k, k, k), axis=2)


def keskinlestir(d: np.ndarray) -> np.ndarray:
    """Fotoğrafın ayrıntılarını ve kenarlarını keskinleştirir."""
    im = Image.fromarray(np.asarray(d, dtype=np.uint8))
    return np.array(im.filter(ImageFilter.SHARPEN))


def damga(d: np.ndarray, metin: str = "© Foto Filtre") -> np.ndarray:
    """Fotoğrafın sağ alt köşesine yarı saydam metin damgası ekler."""
    d = np.asarray(d, dtype=np.uint8)
    im = Image.fromarray(d).convert("RGBA")
    h, w = d.shape[:2]


    punto = max(14, w // 16)
    try:
        font = ImageFont.truetype("arialbd.ttf", punto)
    except OSError:
        font = ImageFont.load_default()

    katman = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ciz = ImageDraw.Draw(katman)

    # Metin fotoğrafa sığana kadar yazı boyutunu küçült.
    kutu = ciz.textbbox((0, 0), metin, font=font)
    while (kutu[2] - kutu[0] > max(1, w - 20) or
           kutu[3] - kutu[1] > max(1, h - 20)) and punto > 8:
        punto -= 1
        try:
            font = ImageFont.truetype("arialbd.ttf", punto)
        except OSError:
            font = ImageFont.load_default()
            break
        kutu = ciz.textbbox((0, 0), metin, font=font)

    sol, ust, sag, alt = ciz.textbbox((0, 0), metin, font=font)
    tw, th = sag - sol, alt - ust
    pay = max(4, punto // 3)
    x = max(pay + 2, w - tw - 2 * pay - 6)
    y = max(pay + 2, h - th - 2 * pay - 6)

    ciz.rectangle(
        [x - pay, y - pay, min(w, x + tw + pay), min(h, y + th + pay)],
        fill=(0, 0, 0, 110),
    )
    ciz.text((x - sol, y - ust), metin, fill=(255, 255, 255, 235), font=font)

    return np.array(Image.alpha_composite(im, katman).convert("RGB"))

def histogram_hesapla(d: np.ndarray) -> np.ndarray:
    """Fotoğrafın parlaklık histogramını hesaplar."""

    g = gri(d)[:, :, 0]

    sayim = np.bincount(
        g.flatten(),
        minlength=256
    )

    return sayim