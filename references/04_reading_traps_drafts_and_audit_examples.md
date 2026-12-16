# Rik'a Okuma Tuzakları, Müsvedde (*Tesvîd*) İşaretleri ve Denetim JSON Örnekleri

---

## 1. En Sık Yapılan 7 Rik'a Okuma Hatası

1. **Rik'a Rakam Tuzakları (`٢ ↔ ٣`, `٠ ↔ ٥`, `٦ ↔ ٧`):**
   - El yazısı rik'ada **`٢` (`2`)** tek çentikli, **`٣` (`3`)** ise çoğu kez iki çentikli değil, hızlı kalemde tek dalgalı yazıldığı için `٢` ile `٣` çok sık karışır!
   - Osmanlı el yazısında **`٠` (sıfır)** küçük bir nokta (`.`), **`٥` (`5`)** ise içi boş yuvarlak (`o` veya ters kalp) şeklindedir. Modern matbu `0` alışkanlığıyla içi boş halkayı (`٥`) sıfır diye okumayın (`١٣٠٥` vs `١٣٥٠`!).
   - Çift tarihli her belgede mutlaka `rika_date_and_doc_audit.py dual-date` çalıştırarak okuduğunuz rakamları sınayın.
2. **Sondaki Nokta Kancalarını (`ن، ق، ش، ض`) Ek Harf Sanmak:**
   - Örneğin `بیان` kelimesinin sonundaki `ن` çengeli veya `صادق` sonundaki `ق` kancası yeni başlayanlarca `بیانه` veya `صادقر` diye yanlış okunur (`plate_01` kural 6, 8, 11).
3. **`را` (*Rebîülevvel*) ↔ `ذا` (*Zilkade*) ve `ر` (*Rebîülâhir*) ↔ `ذ` (*Zilhicce*) Karışması:**
   - Tarih satırında nokta unutulmuşsa `را` ile `ذا` arasında **8 kamerî ay (~236 gün)** fark vardır; belgedeki Rûmî tarih (`مارت..شباط`) veya mevsim bağlamı hangisinin doğru olduğunu kesinleştirir.
4. **Döndürülmüş *Derkenâr* ve *Havâle* Satırlarını Ters Yönde Zorlamak:**
   - Arzuhal ve tezkire kenarlarındaki her farklı el yazısı bloğu için önce satır taban çizgisinin açısını belirleyin; `rika_image_prep.py --mode crop --rotate 90|180|270` ile düzeltmeden harf tahmini yapmayın.
5. **Müsvedde (*Tesvîd*) Çizgilerini Keşîde (*Uzatma*) Sanmak:**
   - Bâbıâli Evrak Odası (`BEO`) ve Mektûbî (`MKT`) müsveddelerinde kâtibin yatay çizgiyle üstünü çizdiği iptal kelimeleri `س/ش` dişsiz çekmesiyle karıştırmayın. Üstü çizili metinleri silmeyin; diplomatik aktarımda `~~iptal edilen ibare~~` biçiminde koruyun.
6. **Batı Kökenli Özel İsim ve Teknik Terimler (Telgraf, Diplomasi, Tıp):**
   - XIX. yy. Hâriciye (`HR.`) ve telgraf evrakında Avrupa yer/şahıs adları ve Fransızca terimler fonetik Osmanlıca imlayla yazılır (`پروسیا` = *Prusya*, `قوماندان` = *kumandan*, `تلغراف` = *telgraf*, `قونسلوس` = *konsolos*, `پوسته` = *posta*, `شمن دوفر` = *şömendöfer*). Türkçe/Arapça kök aramadan önce fonetik okunuşu deneyin.
7. **Mühür, Pul ve Kuyruklu İmza Girişimi:**
   - Arzuhal sonunda pul (`تمغا پولی`) üzerine atılan ıslak imza veya mühür içi kazıma yazılar ters/istifli görünebilir; mühür içini normal satır akışına katmayın, `[Mühür: ...]` olarak ayrı gösterin.

---

## 2. `rika_date_and_doc_audit.py audit` Komutu ve Doğrulanmış JSON Örnekleri

`audit` alt komutu standart girdiden (`-`), doğrudan JSON dizgisinden veya `@dosya.json` yolundan okur. Tüm kontroller geçerse çıkış kodu `0`, tarih veya diplomatik uyumsuzluk varsa `1`, geçersiz girdi varsa `2` döner.

**Örnek 1 — Çift Tarihli Sadâret Tezkiresi (*Tezkire-i Sâmiye*, Mâbeyn Başkâtibine):**
```json
{"genre":"tezkire","hijri":[1320,10,5],"mali":[1318,12,23],"elkab":"عطوفتلو افندم حضرتلری","recipient_rank":"bala","hatime":"اول بابده اراده افندمکدر"}
```

**Örnek 2 — Arzuhâl / İstîdâ (Üst Makama Dilekçe):**
```json
{"genre":"arzuhal","hijri":[1305,3,14],"mali":[1303,11,18],"incipit":"معروض چاکر کمینه‌لریدر که","hatime":"اول بابده امر و فرمان حضرت من له الامرکدر","sender_sign":"بنده"}
```

**Örnek 3 — İrâde-i Seniyye Tebliği (*Serkâtib-i Hazret-i Şehriyârî*):**
```json
{"genre":"irade","hijri":[1315,2,29],"mali":[1313,7,18],"incipit":"رسیدهٔ دست تعظیم اولان اشبو تذکرهٔ سامیه","hatime":"اول بابده امر و فرمان حضرت ولی الامرکدر","sender_sign":"سرکاتب حضرت شهریاری"}
```

**Örnek 4 — Takvim-i Garbî Sonrası Geç Dönem Tahrîrât (1918 / 1334 Malî):**
```json
{"genre":"tahrirat","hijri":[1336,3,18],"mali":[1334,1,1],"elkab":"سعادتلو افندم حضرتلری","recipient_rank":"ula_evvel"}
```
