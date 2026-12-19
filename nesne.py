import cv2
import ayarlar as A
from tespit import KirmiziTespit
from takip import KalmanTakip
from metrik import Metrikler
from cizim import takip_ciz, tahmin_ciz, bilgi_ciz


def main():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        raise SystemExit("Kamera açılamadı")
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, A.KAMERA_GENISLIK)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, A.KAMERA_YUKSEKLIK)

    tespit = KirmiziTespit()
    takip = KalmanTakip()
    metrik = Metrikler()

    while True:
        ok, frame = cap.read()
        if not ok:
            break

        metrik.kare_basi()
        frame = cv2.flip(frame, 1)
        h, w = frame.shape[:2]

        maske, sonuc = tespit.bul(frame)

        if sonuc:
            x, y, yaricap, merkez = sonuc
            hata = takip.guncelle(merkez, yaricap)
            if hata is not None:
                metrik.tahmin_sonucu(hata, yaricap)
            takip_ciz(frame, x, y, yaricap, merkez)
        else:
            tahmin = takip.tahmin_et(w, h)
            if tahmin:
                px, py, hiz = tahmin
                tahmin_ciz(frame, px, py, takip.yaricap, hiz, takip.iz)

        if sonuc or takip.baslatildi:
            metrik.tespit_kaydet(sonuc is not None)

        bilgi_ciz(frame, metrik.ozet())

        cv2.imshow("Takip", frame)
        cv2.imshow("Maske", maske)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

    print("\n--- Oturum ozeti ---")
    for satir in metrik.ozet():
        print(satir)


if __name__ == "__main__":
    main()
