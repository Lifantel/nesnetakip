# Kırmızı Nesne Takibi ve Konum Tahmini

OpenCV kullanarak web kamerasından alınan görüntüde **kırmızı renkli nesneyi** gerçek zamanlı olarak tespit eden, takip eden ve nesne bir engelin (ör. kitap) arkasına geçtiğinde **konumunu Kalman filtresiyle tahmin eden** Python uygulaması. FPS, tahmin doğruluğu ve tespit oranı ekranda canlı olarak gösterilir.

## Özellikler

- Kamera görüntüsünü aynalayarak (flip) gösterir
- HSV renk uzayında iki aralık kullanarak kırmızı rengi yakalar (kırmızı, HSV'de hem 0 hem 180 civarındadır)
- CLAHE ile parlaklık dengelemesi yapar, ışık değişimlerine karşı daha dayanıklıdır
- Morfolojik işlemlerle (closing, erosion, dilation) maskedeki gürültüyü temizler
- Nesne görünürken **yeşil çember**, merkez noktası ve koordinat bilgisi çizer
- Nesne görünmez olduğunda (ör. kitabın arkasına geçtiğinde) **Kalman filtresi** ile konumunu tahmin eder; **kırmızı çember**, tahmin edilen iz ve hız bilgisini gösterir
- Tahmin sırasında hız her karede yavaşça azaltılır, belirlenen süre sonunda tahmin durdurulur
- Sol alt köşede canlı **FPS**, **tahmin doğruluğu**, **ortalama tahmin hatası** ve **tespit oranı** gösterilir
- Program kapanırken terminale oturum özeti yazdırılır
- İki pencere açar: **Takip** (canlı görüntü) ve **Maske** (algılanan alan)

## Gereksinimler

- Python 3.8+
- Web kamerası

```bash
pip install opencv-python numpy
```

## Dosya Yapısı

| Dosya | Görevi |
|-------|--------|
| `nesne.py` | Ana program: kamera döngüsü, modülleri birleştirir |
| `tespit.py` | `KirmiziTespit` sınıfı: maske oluşturma ve en büyük kırmızı nesneyi bulma |
| `takip.py` | `KalmanTakip` sınıfı: konum/hız takibi ve görünmezken konum tahmini |
| `metrik.py` | `Metrikler` sınıfı: FPS, tahmin doğruluğu ve tespit oranı hesabı |
| `cizim.py` | Ekrana çember, iz ve bilgi yazısı çizen fonksiyonlar |
| `ayarlar.py` | Tüm sabitler ve ayarlar (kamera, renk aralığı, tahmin, renkler) |

## Kullanım

```bash
python nesne.py
```

Çıkmak için **q** tuşuna basın. Çıkışta oturum özeti terminale yazdırılır:

```
--- Oturum ozeti ---
FPS: ...
Tahmin dogrulugu: ...
Ort. tahmin hatasi: ...
Tespit orani: ...
```

## Nasıl Çalışır?

1. Kameradan kare alınır, aynalanır ve Gauss bulanıklığı uygulanır.
2. Görüntü HSV'ye çevrilir, V kanalına CLAHE uygulanır.
3. Kırmızı için iki HSV aralığı birleştirilerek maske oluşturulur.
4. Maske temizlenir ve konturlar bulunur.
5. Alanı `MIN_ALAN` değerinden büyük en büyük kontur seçilir; çevreleyen çember ve ağırlık merkezi bulunur.
6. **Nesne görünüyorsa:** Kalman filtresi ölçümle güncellenir, yeşil çember çizilir.
7. **Nesne görünmüyorsa:** Kalman filtresi son konum ve hızdan ileriye doğru tahmin yürütür, kırmızı çember ve iz çizilir. `MAX_KAYIP` kare boyunca nesne bulunamazsa takip sıfırlanır.
8. Nesne tekrar göründüğünde son tahmin ile gerçek konum karşılaştırılarak doğruluk güncellenir.

## Metrikler

| Metrik | Anlamı |
|--------|--------|
| **FPS** | Saniyedeki kare sayısı; `FPS_YUMUSATMA` ile yumuşatılır |
| **Tahmin doğruluğu** | Nesne tekrar göründüğünde, son tahmin ile gerçek konum arasındaki mesafe nesnenin yarıçapından küçükse tahmin isabetli sayılır. Doğruluk = isabetli tahmin / toplam tahmin |
| **Ort. tahmin hatası** | Tahmin edilen ve gerçek konum arasındaki ortalama mesafe (piksel) |
| **Tespit oranı** | Takip başladıktan sonraki karelerin kaçında nesnenin gerçekten görüldüğü. Nesne gizlendiği karelerde düşer |

## Performans

640x480 çözünürlükte, kamera okuma ve pencere gösterimi hariç, kare başına işleme süresi ölçülmüştür (tespit, Kalman takibi, çizim ve metrik hesabı dahil):

| Ölçüm | Süre |
|-------|------|
| Ortalama | ~2,5 ms |
| En yavaş %1'lik dilim | ~3,7 ms |
| En yavaş kare | ~4,2 ms |

Bir kare için 30 FPS'te ayrılan süre yaklaşık 33,3 ms'dir (1/30 saniye). Yazılımın işleme süresi bunun çok altında kaldığı için ekranda görülen FPS, işlemeden değil büyük ölçüde kameranın kare hızından ve pencere gösterme süresinden belirlenir. Ölçüm tek çekirdekli bir ortamda yapılmıştır; kendi bilgisayarında gerçek FPS değeri sol alttaki göstergeden izlenebilir.

## Ayarlama

Tüm ayarlar `ayarlar.py` içindedir:

| Ayar | Varsayılan | Açıklama |
|------|-----------|----------|
| `KAMERA_GENISLIK`, `KAMERA_YUKSEKLIK` | `640`, `480` | Kamera çözünürlüğü |
| `HSV_ALT1/UST1`, `HSV_ALT2/UST2` | kırmızı aralıkları | Rengi değiştirmek veya hassasiyeti ayarlamak için |
| `KERNEL` | `(7, 7)` | Maske temizleme şiddeti |
| `MIN_ALAN` | `500` | Bundan küçük konturlar nesne sayılmaz; gürültüyü elemek için artırın/azaltın |
| `MAX_KAYIP` | `90` | Nesne görünmezken en fazla kaç kare tahmin yürütüleceği (~3 sn) |
| `SONUM` | `0.97` | Kayıpken hızın her karede azalma çarpanı (%3 azalır) |
| `VARSAYILAN_YARICAP` | `20` | Henüz nesne görülmediyse kullanılan çember yarıçapı |
| `FPS_YUMUSATMA` | `0.9` | 1'e yaklaştıkça FPS göstergesi daha yumuşak, daha yavaş değişir |
| `YESIL`, `MAVI`, `KIRMIZI` | BGR değerleri | Çizim renkleri |

Kamera indeksi `nesne.py` içindeki `VideoCapture(0)` satırından değiştirilebilir (birden fazla kamera varsa).

## Notlar

- Kamera açılamazsa program "Kamera açılamadı" mesajıyla sonlanır.
- Arka planda kırmızıya yakın nesneler varsa HSV değerlerini daraltmak gerekebilir.
- Tahmin, nesnenin düz bir çizgide hareket ettiği varsayımına dayanır; engelin arkasında yön değiştiren nesnelerde hata artar.
