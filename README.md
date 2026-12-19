# Kırmızı Nesne Takibi, Konum ve Mesafe Tahmini

OpenCV kullanarak web kamerasından alınan görüntüde **kırmızı renkli nesneyi** gerçek zamanlı olarak tespit eden, takip eden, nesne bir engelin (ör. kitap) arkasına geçtiğinde **konumunu Kalman filtresiyle tahmin eden** ve nesnenin **kameraya olan uzaklığını iğne deliği (pinhole) kamera modeliyle kestiren** Python uygulaması. FPS, tahmin doğruluğu ve tespit oranı ekranda canlı olarak gösterilir.

## Özellikler

- Kamera görüntüsünü aynalayarak (flip) gösterir
- HSV renk uzayında iki aralık kullanarak kırmızı rengi yakalar (kırmızı, HSV'de hem 0 hem 180 civarındadır)
- CLAHE ile parlaklık dengelemesi yapar, ışık değişimlerine karşı daha dayanıklıdır
- Morfolojik işlemlerle (closing, erosion, dilation) maskedeki gürültüyü temizler
- Nesne görünürken **yeşil çember**, merkez noktası ve koordinat bilgisi çizer
- Nesnenin **kameraya uzaklığını santimetre cinsinden** tahmin eder (iğne deliği modeli) ve ekranda gösterir
- `k` tuşuyla tek bir ölçümle **kalibrasyon** yapılabilir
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
| `mesafe.py` | `MesafeTahmin` sınıfı: iğne deliği modeliyle mesafe tahmini ve kalibrasyon |
| `metrik.py` | `Metrikler` sınıfı: FPS, tahmin doğruluğu ve tespit oranı hesabı |
| `cizim.py` | Ekrana çember, iz, mesafe ve bilgi yazısı çizen fonksiyonlar |
| `ayarlar.py` | Tüm sabitler ve ayarlar (kamera, renk aralığı, tahmin, mesafe, renkler) |

## Kullanım

```bash
python nesne.py
```

| Tuş | İşlevi |
|-----|--------|
| **q** | Programdan çıkar, oturum özetini yazdırır |
| **k** | Mesafe kalibrasyonu: nesne kameradan tam `KALIBRASYON_MESAFE_CM` uzaktayken basın |

Çıkışta oturum özeti terminale yazdırılır:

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
6. **Nesne görünüyorsa:** Kalman filtresi ölçümle güncellenir, yeşil çember çizilir, çemberin yarıçapından mesafe hesaplanır.
7. **Nesne görünmüyorsa:** Kalman filtresi son konum ve hızdan ileriye doğru tahmin yürütür, kırmızı çember ve iz çizilir. `MAX_KAYIP` kare boyunca nesne bulunamazsa takip sıfırlanır. Mesafe bu sırada bilinmez, çünkü yarıçap ölçülemez.
8. Nesne tekrar göründüğünde son tahmin ile gerçek konum karşılaştırılarak doğruluk güncellenir.

## Mesafe Tahmini: İğne Deliği (Pinhole) Modeli

Kamera tek bir lens/göz olduğu için derinlik bilgisi doğrudan ölçülemez. Bunun yerine şu gözleme dayanılır: **aynı nesne uzaklaştıkça görüntüde küçülür, yaklaştıkça büyür.** Nesnenin gerçek boyutunu biliyorsak, görüntüdeki boyutundan uzaklığını hesaplayabiliriz.

### Model nedir?

İğne deliği modeli, kamerayı ideal bir "karanlık kutu" olarak düşünür: ışık tek bir noktadan (iğne deliği) geçer ve arkadaki görüntü düzlemine düşer. Gerçek kameralarda lens bu işi görür. Model basit olsa da, bozulması az olan normal web kameraları için iyi bir yaklaşımdır.

```
   Nesne                  Iğne deliği            Görüntü düzlemi (sensör)
     |                        |                        |
   ┌─┤                        |                        |
   │ │                        |                      ┌─┤
   │ │  gerçek çap D          |                      │ │  görüntü çapı d (piksel)
   │ │ ──────────────────────►•◄──────────────────────│ │
   │ │                        |                      └─┤
   └─┤                        |                        |
     |<------- Z ------------>|<-------- f ----------->|
          (mesafe)                  (odak uzaklığı)
```

- **D**: nesnenin gerçek çapı (cm), `NESNE_CAPI_CM`
- **Z**: nesnenin kameraya uzaklığı (cm), bulmak istediğimiz değer
- **f**: odak uzaklığı, **piksel cinsinden** ifade edilir
- **d**: nesnenin görüntüdeki çapı (piksel), çevreleyen çemberin yarıçapının iki katı

### Formülün türetilmesi

Iğne deliğinden geçen ışınlar iki benzer üçgen oluşturur: biri nesne tarafında (yükseklik D, taban Z), biri görüntü tarafında (yükseklik d, taban f). Benzer üçgenlerde oranlar eşittir:

```
d / f = D / Z
```

Buradan mesafe çözülür:

```
Z = (D × f) / d          →   Z = (D × f) / (2 × yarıçap)
```

Bu formülden iki önemli sonuç çıkar:

- Mesafe, görüntüdeki çapla **ters orantılıdır**. Nesne görüntüde yarıya inerse, mesafe iki katına çıkar.
- Z'yi hesaplamak için **D** (gerçek çap) ve **f** (odak uzaklığı) bilinmelidir.

### Odak uzaklığı nasıl bulunur?

Odak uzaklığı normalde milimetre olarak kamera üreticisi tarafından verilir, ama formülde piksel cinsinden gerekir. Bunu iki yolla elde ediyoruz.

**1) Kalibrasyon (önerilen, `k` tuşu)**

Nesneyi kameradan bilinen bir uzaklığa (ör. cetvelle 30 cm) koyup `k`'ya basarsınız. Formül tersine çevrilir:

```
f = (d × Z) / D
```

Örnek: Nesne 6 cm çapında, 30 cm uzakta ve görüntüde yarıçapı 40 piksel (çap 80 piksel) ölçüldü:

```
f = (80 × 30) / 6 = 400 piksel
```

Artık bu kamera için f biliniyor. Sonra nesne yarıçapı 20 piksele (çap 40) düşerse:

```
Z = (6 × 400) / 40 = 60 cm
```

Yarıçap yarıya indiği için mesafe 30 cm'den 60 cm'ye çıktı.

**2) Görüş açısından kaba tahmin (kalibrasyon yapılmadıysa)**

Kameranın yatay görüş açısı (FOV) yaklaşık biliniyorsa odak uzaklığı geometriden bulunur:

```
f = (görüntü_genişliği / 2) / tan(FOV / 2)
```

Örnek: 640 piksel genişlik ve 60° FOV için:

```
f = 320 / tan(30°) = 320 / 0.5774 ≈ 554 piksel
```

Çoğu web kamerasının FOV'u 60-80° arasındadır, yani bu yöntem yalnızca **kaba bir başlangıç** verir. Gerçek FOV bilinmediği için sapma %20-30'a ulaşabilir. Bu yüzden ekranda "kaba tahmin" uyarısı gösterilir ve kalibrasyon önerilir.

### Yumuşatma

Her karede çember yarıçapı birkaç piksel oynayabilir (gürültü, maske kenarları). Mesafe yarıçapla ters orantılı olduğundan bu titreşim mesafeye de yansır. Bu yüzden yarıçap üstel hareketli ortalamayla yumuşatılır:

```
yaricap_yumusak = α × yaricap_yumusak + (1 − α) × yaricap_yeni      (α = MESAFE_YUMUSATMA)
```

α büyüdükçe değer daha kararlı ama gerçek değişikliklere daha geç tepki veren hale gelir.

### Doğruluk ve sınırlamalar

- **Ters orantı hatayı büyütür:** Yarıçapta 1 piksellik hata, nesne uzaktayken (küçük yarıçap) mesafede daha büyük yüzde sapma yaratır. Örneğin yarıçap 20 piksel iken 1 piksel hata ≈ %5 mesafe hatasıdır; yarıçap 80 piksel iken ≈ %1,3'tür. Yani **nesne yaklaştıkça tahmin daha doğru** olur.
- **Nesne daire gibi görünmeli:** Model, çevreleyen çemberin çapını nesnenin gerçek çapı kabul eder. Top gibi küresel nesneler için uygundur; uzun veya düzensiz şekillerde sapma olur.
- **Kısmi örtülme:** Nesnenin bir kısmı kapanırsa yarıçap küçülür ve nesne olduğundan uzakta görünür.
- **Maske kalınlığı:** Erozyon/genişletme işlemleri ve HSV eşikleri görünen çapı birkaç piksel değiştirebilir. Kalibrasyonu gerçek kullanım koşullarında yapmak bu sapmayı büyük ölçüde telafi eder.
- **Lens bozulması:** Geniş açılı kameralarda görüntü kenarlarında bozulma olur; model bunu hesaba katmaz. Nesne görüntü merkezine yakınken sonuç daha güvenilirdir.
- **Zoom/odak değişimi:** Kamera ayarı değişirse f değişir, kalibrasyon yenilenmelidir.
- Mesafe, nesnenin **kameraya olan uzaklığını** (optik eksen boyunca) verir; yan yöne kaymayı değil.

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

Bir kare için 30 FPS'te ayrılan süre yaklaşık 33,3 ms'dir (1/30 saniye). Yazılımın işleme süresi bunun çok altında kaldığı için ekranda görülen FPS, işlemeden değil büyük ölçüde kameranın kare hızından ve pencere gösterme süresinden belirlenir. Ölçüm tek çekirdekli bir ortamda yapılmıştır; kendi bilgisayarında gerçek FPS değeri sol alttaki göstergeden izlenebilir. Mesafe hesabı birkaç aritmetik işlemden ibaret olduğu için bu süreye ihmal edilebilir bir ekleme yapar.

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
| `NESNE_CAPI_CM` | `6.0` | Nesnenin gerçek çapı (cm); **kendi nesnenize göre mutlaka girin** |
| `YATAY_FOV_DERECE` | `60.0` | Kalibrasyon yapılmadıysa kullanılan kaba yatay görüş açısı |
| `KALIBRASYON_MESAFE_CM` | `30.0` | `k` tuşuna basarken nesnenin kameraya gerçek uzaklığı (cm) |
| `MESAFE_YUMUSATMA` | `0.8` | Mesafe yumuşatma katsayısı (0-1), büyüdükçe daha kararlı |
| `YESIL`, `MAVI`, `KIRMIZI`, `SARI` | BGR değerleri | Çizim renkleri |

Kamera indeksi `nesne.py` içindeki `VideoCapture(0)` satırından değiştirilebilir (birden fazla kamera varsa).

## Notlar

- Kamera açılamazsa program "Kamera açılamadı" mesajıyla sonlanır.
- Arka planda kırmızıya yakın nesneler varsa HSV değerlerini daraltmak gerekebilir.
- Tahmin, nesnenin düz bir çizgide hareket ettiği varsayımına dayanır; engelin arkasında yön değiştiren nesnelerde hata artar.
- Mesafe tahmini, nesnenin gerçek çapını bildiğinizi varsayar. Çapı yanlış girerseniz tüm mesafeler aynı oranda sapar (kalibrasyon bunu kısmen dengeler, ama `NESNE_CAPI_CM` ile kalibrasyon mesafesi tutarlı olmalıdır).
