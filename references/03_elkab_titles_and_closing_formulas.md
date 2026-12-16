# XIX. Yüzyıl *Salnâme* Elkâb (Hitap) Hiyerarşisi, Hâtime Kalıpları ve Tarih Rumuzları

*(Kaynaklar: Âkifiyye yâhut Risâle-i Kavâlib [Zafer Şık 2021]; Salnâme-i Devlet-i Aliyye-i Osmâniyye Resmî Elkâb Cedveli; Zafer Şık, Osmanlı Arşivlerinde Tezkire 2020)*

Hitap veya rütbe uyumunu komut satırından sorgulamak için:
```bash
python3 scripts/rika_lexicon.py --elkab "عطوفتلو"
python3 scripts/rika_lexicon.py --genre hatime
```

---

## 1. Resmî *Elkâb* (Hitap) Tablosu: Makam ve Rütbe Doğrulaması

Tabloyu olası muhatapları daraltmak için kullanın. [Elkâb](https://islamansiklopedisi.org.tr/elkab) ve [arz tezkiresi](https://islamansiklopedisi.org.tr/arz--osmanli) örneklerinde hitaplar dönem, yazışma yönü ve kişisel ilişkiye göre değişir. Aynı sıfat birden çok makam için kullanılabilir. Rütbeyi antet, imza veya bağımsız bir kayıtla sınayın. Girişteki *ma‘rûz-ı çâker* veya *ma‘rûz-ı dâ‘î* ifadeleri tek başına muhatabı belirlemez.

### A. Sadâret, Meşîhat ve Mülkiye Rütbeleri
| Rütbe / Makam | Resmî Elkâb (Osmanlıca) | Latin Çeviriyazısı |
|---|---|---|
| **Sadrazam (Sadr-ı A'zam)** | `فخامتلو دولتلو افندم حضرتلری` | *Fehâmetlü Devletlü Efendim Hazretleri* |
| **Sadâret Ma'zûlleri (Eski Sadrazam)** | `ابهتلو دولتلو حضرتلری` | *Übbehetlü Devletlü Hazretleri* |
| **Şeyhülislâm** | `دولتلو سماحتلو افندم حضرتلری` | *Devletlü Semâhatlü Efendim Hazretleri* |
| **Emîr-i Mekke / Dârüssaâde Ağası** | `دولتلو سیادتلو` / `دولتلو عنایتلو` | *Devletlü Siyâdetlü* / *Devletlü İnâyetlü* |
| **Vezîr ve Müşîr (Paşa)** | `دولتلو افندم حضرتلری` | *Devletlü Efendim Hazretleri* |
| **Rütbe-i Bâlâ (Mâbeyn Başkâtibi, Müsteşar)** | `عطوفتلو افندم حضرتلری` | *Atûfetlü Efendim Hazretleri* |
| **Rütbe-i Ûlâ Sınıf-ı Evveli ve Ferîk** | `سعادتلو افندم حضرتلری` | *Saâdetlü Efendim Hazretleri* |
| **Rütbe-i Ûlâ Sınıf-ı Sânîsi ve Mîrlivâ** | `سعادتلو افندم` | *Saâdetlü Efendim* |
| **Rütbe-i Sâniye Sınıf-ı Mütemâyizi ve Mîralay** | `عزتلو افندی / بک / پاشا` | *İzzetlü Efendi / Bey* |
| **Rütbe-i Sâniye Sınıf-ı Sânîsi, Kaymakam, Binbaşı** | `رفتلو بک / افندی` (`رفعتلو`) | *Rif'atlü Bey / Efendi* |
| **Rütbe-i Sâlise, Kolağası, Yüzbaşı** | `فتوتلو بک / افندی` | *Fütüvvetlü Bey / Efendi* |
| **Rütbe-i Râbia ve Mülâzım** | `حمیتلو افندی / اغا` | *Hamiyyetlü Efendi / Ağa* |

### B. İlmiye (Ulemâ) ve Gayrimüslim Rûhânî Rütbeleri
| Rütbe / Makam | Resmî Elkâb (Osmanlıca) | Latin Çeviriyazısı |
|---|---|---|
| **Sudûr (Kazaskerler)** | `سماحتلو افندم حضرتلری` | *Semâhatlü Efendim Hazretleri* |
| **İstanbul Payesi ve Haremeyn Mevleviyeti** | `فضیلتلو افندم حضرتلری` | *Fazîletlü Efendim Hazretleri* |
| **Bilâd-ı Hamse ve Mahrec Mevleviyetleri** | `فضیلتلو افندم` | *Fazîletlü Efendim* |
| **Müderris ve Kaza Kadıları / Nâibler** | `مکرمتلو افندی` / `مودتلو افندی` | *Mekremetlü* / *Meveddetlü Efendi* |
| **Patrikler ve Hahambaşı** | `رتبتلو افندی حضرتلری` | *Rütbetlü Efendi Hazretleri* |
| **Metropolit ve Murahhasalar** | `حرمتلو افندی` | *Hürmetlü Efendi* |

*(Tarihsel ihtiyat notu: XVIII. yüzyıl sonu ile erken Tanzimat belgelerinde veya özel mektuplarda rütbe-elkâb eşleşmesi geç dönem Salnâme cetveline göre esneklik gösterebilir; belgenin tarihini dikkate alın.)*

---

## 2. Giriş, Atıf ve Hâtime (Kapanış) Klişeleri

- **Giriş Klişeleri:**
  - `معروض چاکر کمینه‌لریدر که` (*Ma'rûz-ı çâker-i kemîneleridir ki*): Mülkî/askerî asttan üste veya arzuhalde.
  - `معروض داعی کمینه‌لریدر که` (*Ma'rûz-ı dâ'î-i kemîneleridir ki*): İlmiye mensubundan üste.
  - `معروض بندهٔ دیرینه‌لریدر` (*Ma'rûz-ı bende-i dîrîneleridir*): Sadrazam veya üst düzey memurdan daha üst makama.
- **Metin İçi Rütbeli Atıf Zamirleri (İsim Tekrarı Yerine):**
  - `مشارالیه` (*müşârün-ileyh*): Vezir, müşir, bâlâ, nazır, vali gibi yüksek rütbeliler için ("adı geçen paşa/efendi").
  - `مومی‌الیه` (*mûmâ-ileyh*): Orta rütbeli memur ve zabitler için.
  - `مرقوم / مزبور` (*merkûm / mezbûr*): Sıradan şahıslar; kadınlar için `مرقومه / مزبوره`.
- **Hâtime (Kapanış) Klişeleri:**
  - `اول بابده امر و فرمان حضرت من له الامرکدر`: Arzuhal ve genel üst makam yazıları (*men-lehü'l-emrindir*).
  - `اول بابده امر و فرمان حضرت ولی الامرکدر`: Resmî daire tezkireleri ve irâde tebliğleri (*veliyyü'l-emrindir*).
  - `اول بابده اراده افندمکدر`: Sadrazamdan Mâbeyn Başkitâbetine veya üstten asta/eşite tezkireler (*irâde efendimindir*).
  - `اول بابده امر و اراده افندم حضرتلرینکدر`: Denk veya yakın yüksek makamlar arası tezkireler.

---

## 3. Rik'a Belgelerde Tarih Satırı, Ay Rumuzları ve Rûmî Aylar

Rik'a evrakın sol altındaki tarih satırı genellikle şu iki kalıptan biriyle kurulur:
- **Tek (Hicrî) Tarih:** `فی ٢٥ جا سنه ١٢٧٧` (*Fî 25 Cemâziyelevvel sene 1277*).
- **Çift (Hicrî + Rûmî/Malî) Tarih:** `فی ٥ شوال سنه ١٣٢٠ و فی ٢٣ کانون اول سنه ١٣١٨` (*5 Şevvâl 1320 ve 23 Kânûn-ı Evvel 1318*).

### A. Hicrî Ay Kısaltmaları (*Rumûzât*)
| No | Hicrî Ay | Rumuz | Rik'a El Yazısında Kritik Ayrım |
|---|---|---|---|
| 1 | `محرم` (Muharrem) | **`م`** | Gözü kapalı küçük `م` ve aşağı kuyruk |
| 2 | `صفر` (Safer) | **`ص`** | Gözü açık `ص` ve çanak |
| 3 | `ربیع الاول` (Rebîülevvel) | **`را`** | `ر` + ayrı veya alttan bağlı `ا` |
| 4 | `ربیع الاخر` (Rebîülâhir) | **`ر`** | Kısa yatık `ر` (`ذ` ile karıştırmayın!) |
| 5 | `جمادی الاول` (Cemâziyelevvel) | **`جا`** | Yukarı dönük `ج` başı + dikey `ا` |
| 6 | `جمادی الاخر` (Cemâziyelâhir) | **`ج`** | Tek `ج` (bazen noktasız `ح` gibi kalır) |
| 7 | `رجب` (Receb) | **`ب`** | Tek çanak + altta tek nokta |
| 8 | `شعبان` (Şa'bân) | **`ش`** | Dişsiz `ش` çanağı ve sonda üç nokta çengeli! |
| 9 | `رمضان` (Ramazân) | **`ن`** | Noktası kuyruğuna bitişik kıvrık `ن` |
| 10 | `شوال` (Şevvâl) | **`ل`** | Uzun boyunlu `ل` |
| 11 | `ذی القعده` (Zilkade) | **`ذا`** | Dirsekli `ذ` + `ا` (`را` ile karışırsa çift tarihle sınayın!) |
| 12 | `ذی الحجه` (Zilhicce) | **`ذ`** | Dirsekli ve üst noktalı `ذ` |

### B. Rûmî / Malî Aylar (1 Mart Yılbaşı; 1334/1918'den İtibaren 1 Ocak)
Betik ay numaralarını yılbaşından bağımsız kullanır. Takvim değişiminde 15 Şubat 1332'yi 1 Mart 1333 izler. 1333 yılı on aydır. [Meclis-i Mebusan, 1 Mart 1333 oturumu](https://www5.tbmm.gov.tr/tutanaklar/TUTANAK/MECMEB/mmbd03ic03c002/mmbd03ic03c002ink046.pdf#page=3) ve [İTÜ Astronomi Kulübü, takvimler](https://astronomi.itu.edu.tr/genel/takvimler-ii/) geçişe ilişkin başvuru kaynaklarıdır.

`مارت` (*Mart* = 3), `نیسان` (*Nîsân* = 4), `مایس` (*Mayıs* = 5), `حزیران` (*Hazîrân* = 6), `تموز` (*Temmûz* = 7), `اغستوس` (*Ağustos* = 8), `ایلول` (*Eylûl* = 9), `تشرین اول` (*Teşrîn-i Evvel* = 10, Ekim), `تشرین ثانی` (*Teşrîn-i Sânî* = 11, Kasım), `کانون اول` (*Kânûn-ı Evvel* = 12, Aralık), `کانون ثانی` (*Kânûn-ı Sânî* = 1, Ocak), `شباط` (*Şubât* = 2).
