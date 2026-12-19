import time
import ayarlar as A


class Metrikler:
    def __init__(self):
        self._son_zaman = time.perf_counter()
        self.fps = 0.0

        self.tahmin_sayisi = 0
        self.isabet_sayisi = 0
        self.toplam_hata = 0.0

        self.kare_sayisi = 0
        self.bulunan_kare = 0

    def kare_basi(self):
        simdi = time.perf_counter()
        dt = simdi - self._son_zaman
        self._son_zaman = simdi
        if dt > 0:
            anlik = 1.0 / dt
            self.fps = anlik if self.fps == 0 else (
                A.FPS_YUMUSATMA * self.fps + (1 - A.FPS_YUMUSATMA) * anlik)

    def tespit_kaydet(self, bulundu):
        self.kare_sayisi += 1
        if bulundu:
            self.bulunan_kare += 1

    def tahmin_sonucu(self, hata_px, yaricap):
        self.tahmin_sayisi += 1
        self.toplam_hata += hata_px
        if hata_px <= yaricap:
            self.isabet_sayisi += 1

    @property
    def tahmin_dogrulugu(self):
        if self.tahmin_sayisi == 0:
            return None
        return 100.0 * self.isabet_sayisi / self.tahmin_sayisi

    @property
    def ortalama_hata(self):
        if self.tahmin_sayisi == 0:
            return None
        return self.toplam_hata / self.tahmin_sayisi

    @property
    def tespit_orani(self):
        if self.kare_sayisi == 0:
            return None
        return 100.0 * self.bulunan_kare / self.kare_sayisi

    def ozet(self):
        def f(deger, birim):
            return "-" if deger is None else f"{deger:.1f}{birim}"
        return [
            f"FPS: {self.fps:.1f}",
            f"Tahmin dogrulugu: {f(self.tahmin_dogrulugu, '%')} "
            f"({self.isabet_sayisi}/{self.tahmin_sayisi})",
            f"Ort. tahmin hatasi: {f(self.ortalama_hata, ' px')}",
            f"Tespit orani: {f(self.tespit_orani, '%')}",
        ]
