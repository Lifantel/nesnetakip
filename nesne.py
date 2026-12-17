import cv2
import numpy as np

cap = cv2.VideoCapture(0)
if not cap.isOpened():
    raise SystemExit("Kamera açılamadı")

cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
alt1, ust1 = np.array([0, 110, 30]),   np.array([8, 255, 255])
alt2, ust2 = np.array([170, 110, 30]), np.array([180, 255, 255])

kernel = np.ones((7, 7), np.uint8)
clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))

while True:
    ok, frame = cap.read()
    if not ok:
        break

    frame = cv2.flip(frame, 1)
    blur = cv2.GaussianBlur(frame, (11, 11), 0)
    hsv = cv2.cvtColor(blur, cv2.COLOR_BGR2HSV)
    hsv[:, :, 2] = clahe.apply(hsv[:, :, 2])

    maske = cv2.inRange(hsv, alt1, ust1) | cv2.inRange(hsv, alt2, ust2)

    maske = cv2.morphologyEx(maske, cv2.MORPH_CLOSE, kernel)
    maske = cv2.erode(maske, kernel, iterations=1)
    maske = cv2.dilate(maske, kernel, iterations=2)

    konturlar, _ = cv2.findContours(maske, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if konturlar:
        c = max(konturlar, key=cv2.contourArea)
        if cv2.contourArea(c) > 500:
            (x, y), yaricap = cv2.minEnclosingCircle(c)
            M = cv2.moments(c)
            merkez = (int(M["m10"] / M["m00"]), int(M["m01"] / M["m00"]))

            cv2.circle(frame, (int(x), int(y)), int(yaricap), (0, 255, 0), 2)
            cv2.circle(frame, merkez, 5, (255, 0, 0), -1)
            cv2.putText(frame, f"Konum: {merkez}", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

    cv2.imshow("Takip", frame)
    cv2.imshow("Maske", maske)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
