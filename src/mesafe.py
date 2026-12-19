import math
import ayarlar as A


class MesafeTahmin:
    """Iğne deliği kamera modeli ile mesafe tahmini.

    mesafe = (gercek_cap * odak_uzakligi_px) / goruntu_capi_px

    Odak uzaklığı iki yoldan bulunur:
      1) kalibre_et(): nesne bilinen bir mesafedeyken çağrılır (en doğru yöntem)
      2) Kalibrasyon yoksa kameranın yatay görüş açısından (FOV) kestirilir
    """

    def __init__(self, goruntu_genisligi):
        self.gercek_cap = A.NESNE_CAPI_CM
        self.kalibreli = False
        fov = math.radians(A.YATAY_FOV_DERECE)
        self.odak = (goruntu_genisligi / 2) / math.tan(fov / 2)

        self._yaricap = None   
        self.mesafe = None     

    def kalibre_et(self, yaricap_px, bilinen_mesafe_cm):
        if yaricap_px <= 0:
            return False
        self.odak = (2 * yaricap_px * bilinen_mesafe_cm) / self.gercek_cap
        self.kalibreli = True
        return True

    def guncelle(self, yaricap_px):
        if yaricap_px <= 0:
            return self.kayip()
        if self._yaricap is None:
            self._yaricap = float(yaricap_px)
        else:
            self._yaricap = (A.MESAFE_YUMUSATMA * self._yaricap
                             + (1 - A.MESAFE_YUMUSATMA) * yaricap_px)
        self.mesafe = (self.gercek_cap * self.odak) / (2 * self._yaricap)
        return self.mesafe

    def kayip(self):
        self._yaricap = None
        self.mesafe = None
        return None
