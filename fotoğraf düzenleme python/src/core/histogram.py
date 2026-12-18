import numpy as np
from src.core.islemler import gri


def histogram_hesapla(d: np.ndarray) -> np.ndarray:
    """Fotoğrafın parlaklık histogramını hesaplar."""
    g = gri(d)[:, :, 0]
    sayim = np.bincount(g.flatten(), minlength=256)
    return sayim