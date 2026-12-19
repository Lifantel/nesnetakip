# Kırmızı Nesne Takibi

OpenCV kullanarak web kamerasından alınan görüntüde **kırmızı renkli nesneyi** gerçek zamanlı olarak tespit eden ve takip eden basit bir Python uygulaması.

## Özellikler

- Kamera görüntüsünü aynalayarak (flip) gösterir
- HSV renk uzayında iki aralık kullanarak kırmızı rengi yakalar (kırmızı, HSV'de hem 0 hem 180 civarındadır)
- CLAHE ile parlaklık dengelemesi yapar, ışık değişimlerine karşı daha dayanıklıdır
- Morfolojik işlemlerle (closing, erosion, dilation) maskedeki gürültüyü temizler
- En büyük kırmızı nesnenin etrafına çember çizer ve merkez koordinatını ekranda gösterir
- İki pencere açar: **Takip** (canlı görüntü) ve **Maske** (algılanan alan)

## Gereksinimler

- Python 3.8+
- Web kamerası

```bash
pip install opencv-python numpy
```

## Kullanım

```bash
python nesne.py
```

Çıkmak için **q** tuşuna basın.

## Nasıl Çalışır?

1. Kameradan kare alınır ve Gauss bulanıklığı uygulanır.
2. Görüntü HSV'ye çevrilir, V kanalına CLAHE uygulanır.
3. Kırmızı için iki HSV aralığı birleştirilerek maske oluşturulur.
4. Maske temizlenir ve konturlar bulunur.
5. Alanı 500 pikselden büyük en büyük kontur seçilir; çevreleyen çember ve ağırlık merkezi çizilir.

## Ayarlama

| Ayar | Konum | Açıklama |
|------|-------|----------|
| `alt1/ust1`, `alt2/ust2` | HSV aralıkları | Rengi değiştirmek veya hassasiyeti ayarlamak için |
| `500` | Minimum kontur alanı | Küçük gürültüleri elemek için artırın/azaltın |
| `kernel` boyutu | `(7, 7)` | Maske temizleme şiddeti |
| `VideoCapture(0)` | Kamera indeksi | Birden fazla kamera varsa değiştirin |

## Notlar

- Kamera açılamazsa program "Kamera açılamadı" mesajıyla sonlanır.
- Arka planda kırmızıya yakın nesneler varsa HSV değerlerini daraltmak gerekebilir.
