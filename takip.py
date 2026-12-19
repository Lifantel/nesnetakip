import cv2
import numpy as np
import ayarlar as A


class KalmanTakip:
    def __init__(self):
        kf = cv2.KalmanFilter(4, 2)
        kf.transitionMatrix = np.array([[1, 0, 1, 0],
                                        [0, 1, 0, 1],
                                        [0, 0, 1, 0],
                                        [0, 0, 0, 1]], np.float32)
        kf.measurementMatrix = np.array([[1, 0, 0, 0],
                                         [0, 1, 0, 0]], np.float32)
        kf.processNoiseCov = np.eye(4, dtype=np.float32) * 1e-2
        kf.measurementNoiseCov = np.eye(2, dtype=np.float32) * 1e-1
        kf.errorCovPost = np.eye(4, dtype=np.float32)
        self.kf = kf

        self.baslatildi = False
        self.kayip = 0
        self.yaricap = A.VARSAYILAN_YARICAP
        self.iz = []

    def guncelle(self, merkez, yaricap):
        donus_hatasi = None
        if self.baslatildi and self.kayip > 0 and self.iz:
            donus_hatasi = float(np.hypot(self.iz[-1][0] - merkez[0],
                                          self.iz[-1][1] - merkez[1]))

        if not self.baslatildi:
            self.kf.statePost = np.array([[merkez[0]], [merkez[1]], [0], [0]],
                                         np.float32)
            self.baslatildi = True
        self.kf.predict()
        self.kf.correct(np.array([[merkez[0]], [merkez[1]]], np.float32))
        self.kayip = 0
        self.yaricap = int(yaricap)
        self.iz.clear()
        return donus_hatasi

    def tahmin_et(self, genislik, yukseklik):
        if not self.baslatildi:
            return None
        if self.kayip >= A.MAX_KAYIP:
            self.sifirla()
            return None

        self.kayip += 1
        self.kf.statePost[2:4] *= A.SONUM
        tahmin = self.kf.predict()
        self.kf.statePost = self.kf.statePre.copy()
        self.kf.errorCovPost = self.kf.errorCovPre.copy()

        px = int(np.clip(tahmin[0, 0], 0, genislik - 1))
        py = int(np.clip(tahmin[1, 0], 0, yukseklik - 1))
        hiz = float(np.hypot(tahmin[2, 0], tahmin[3, 0]))
        self.iz.append((px, py))
        return px, py, hiz

    def sifirla(self):
        self.baslatildi = False
        self.kayip = 0
        self.iz.clear()
