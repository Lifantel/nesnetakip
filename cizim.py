import cv2
import ayarlar as A


def takip_ciz(frame, x, y, yaricap, merkez):
    cv2.circle(frame, (int(x), int(y)), int(yaricap), A.YESIL, 2)
    cv2.circle(frame, merkez, 5, A.MAVI, -1)
    cv2.putText(frame, f"Konum: {merkez}", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, A.YESIL, 2)


def tahmin_ciz(frame, px, py, yaricap, hiz, iz):
    for i in range(1, len(iz)):
        cv2.line(frame, iz[i - 1], iz[i], A.KIRMIZI, 1)
    cv2.circle(frame, (px, py), yaricap, A.KIRMIZI, 2)
    cv2.circle(frame, (px, py), 5, A.KIRMIZI, -1)
    cv2.putText(frame, f"TAHMIN: ({px}, {py})  hiz: {hiz:.1f} px/kare",
                (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, A.KIRMIZI, 2)


def bilgi_ciz(frame, satirlar):
    h = frame.shape[0]
    y = h - 10 - 22 * (len(satirlar) - 1)
    for satir in satirlar:
        cv2.putText(frame, satir, (10, y), cv2.FONT_HERSHEY_SIMPLEX,
                    0.55, (0, 0, 0), 3)
        cv2.putText(frame, satir, (10, y), cv2.FONT_HERSHEY_SIMPLEX,
                    0.55, (255, 255, 255), 1)
        y += 22
