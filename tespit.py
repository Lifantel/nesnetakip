import cv2
import ayarlar as A


class KirmiziTespit:
    def bul(self, frame):
        hsv = cv2.cvtColor(cv2.GaussianBlur(frame, (11, 11), 0), cv2.COLOR_BGR2HSV)
        maske = cv2.inRange(hsv, A.HSV_ALT1, A.HSV_UST1) | cv2.inRange(hsv, A.HSV_ALT2, A.HSV_UST2)
        maske = cv2.erode(maske, A.KERNEL, iterations=1)
        maske = cv2.dilate(maske, A.KERNEL, iterations=2)

        konturlar, _ = cv2.findContours(maske, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not konturlar:
            return maske, None

        en_buyuk = max(konturlar, key=cv2.contourArea)
        if cv2.contourArea(en_buyuk) < A.MIN_ALAN:
            return maske, None

        (x, y), yaricap = cv2.minEnclosingCircle(en_buyuk)
        m = cv2.moments(en_buyuk)
        if m["m00"] == 0:
            return maske, None
        merkez = (int(m["m10"] / m["m00"]), int(m["m01"] / m["m00"]))
        return maske, (x, y, yaricap, merkez)
