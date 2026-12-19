import numpy as np

KAMERA_GENISLIK = 640
KAMERA_YUKSEKLIK = 480

HSV_ALT1 = np.array([0, 150, 50])
HSV_UST1 = np.array([7, 255, 255])
HSV_ALT2 = np.array([173, 150, 30])
HSV_UST2 = np.array([180, 255, 255])

KERNEL = np.ones((7, 7), np.uint8)
MIN_ALAN = 500

MAX_KAYIP = 90
SONUM = 0.97
VARSAYILAN_YARICAP = 20

FPS_YUMUSATMA = 0.9

YESIL = (0, 255, 0)
MAVI = (255, 0, 0)
KIRMIZI = (0, 0, 255)
