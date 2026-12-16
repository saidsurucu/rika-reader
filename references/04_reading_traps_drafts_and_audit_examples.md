# Rik'a Okuma Tuzakları, Müsvedde (*Tesvîd*) İşaretleri ve Denetim JSON Örnekleri

---

## 1. En Sık Yapılan 7 Rik'a Okuma Hatası

1. **Rik'a Rakam Tuzakları (`٢ ↔ ٣`, `٠ ↔ ٥`, `٦ ↔ ٧`):**
   - El yazısı rik'ada **`٢` (`2`)** tek çentikli, **`٣` (`3`)** ise çoğu kez iki çentikli değil, hızlı kalemde tek dalgalı yazıldığı için `٢` ile `٣` çok sık karışır!
   - Osmanlı el yazısında **`٠` (sıfır)** küçük bir nokta (`.`), **`٥` (`5`)** ise içi boş yuvarlak (`o` veya ters kalp) şeklindedir. Modern matbu `0` alışkanlığıyla içi boş halkayı (`٥`) sıfır diye okumayın (`١٣٠٥` vs `١٣٥٠`!).
   - Aynı işlemin iki takvimdeki tam tarihlerini `rika_date_and_doc_audit.py dual-date` ile sınayın. Kenardaki ayrı işlem tarihini ana metnin ikinci takvim karşılığı saymayın.
2. **Sondaki Nokta Kancalarını (`ن، ق، ش، ض`) Ek Harf Sanmak:**
   - Örneğin `بیان` kelimesinin sonundaki `ن` çengeli veya `صادق` sonundaki `ق` kancası yeni başlayanlarca `بیانه` veya `صادقر` diye yanlış okunur (`plate_01` kural 6, 8, 11).
3. **`را` (*Rebîülevvel*) ↔ `ذا` (*Zilkade*) ve `ر` (*Rebîülâhir*) ↔ `ذ` (*Zilhicce*) Karışması:**
   - `را` ile `ذا` arasında **8 kamerî ay (yaklaşık 236 gün)** vardır. Aynı işlemin Rûmî tarihi veya mevsim bağlamı iki okuma arasında ayrım yapmaya yardımcı olabilir.
4. **Döndürülmüş *Derkenâr* ve *Havâle* Satırlarını Ters Yönde Zorlamak:**
   - Her yazı bloğunun satır eğimini ayrı belirleyin. Örneğin `--mode crop --box "5,5,45,42" --rotate -45` kesiti saat yönünün tersine 45° çevirir.
5. **Müsvedde (*Tesvîd*) Çizgilerini Keşîde (*Uzatma*) Sanmak:**
   - Bâbıâli Evrak Odası (`BEO`) ve Mektûbî (`MKT`) müsveddelerinde kâtibin yatay çizgiyle üstünü çizdiği iptal kelimeleri `س/ش` dişsiz çekmesiyle karıştırmayın. Üstü çizili metinleri silmeyin; diplomatik aktarımda `~~iptal edilen ibare~~` biçiminde koruyun.
6. **Batı Kökenli Özel İsim ve Teknik Terimler (Telgraf, Diplomasi, Tıp):**
   - XIX. yy. Hâriciye (`HR.`) ve telgraf evrakında Avrupa yer/şahıs adları ve Fransızca terimler fonetik Osmanlıca imlayla yazılır (`پروسیا` = *Prusya*, `قوماندان` = *kumandan*, `تلغراف` = *telgraf*, `قونسلوس` = *konsolos*, `پوسته` = *posta*, `شمن دوفر` = *şömendöfer*). Türkçe/Arapça kök aramadan önce fonetik okunuşu deneyin.
7. **Mühür, Pul ve Kuyruklu İmza Girişimi:**
   - Arzuhal sonunda pul (`تمغا پولی`) üzerine atılan ıslak imza veya mühür içi kazıma yazılar ters/istifli görünebilir; mühür içini normal satır akışına katmayın, `[Mühür: ...]` olarak ayrı gösterin.

---

## 2. `rika_date_and_doc_audit.py audit` girdileri

`audit` bir JSON nesnesini standart girdiden (`-`), doğrudan komut satırından veya `@dosya.json` yolundan okur. Yalnızca eldeki verileri girin.

| Alan | Nasıl kullanılır? |
|---|---|
| `hijri`, `mali` | Her tarih üç tam sayıdan oluşur. Sıra `[yıl, ay, gün]` şeklindedir. Bir tarih tek başına yeterlidir. Belirsiz günü 1 ile tamamlamayın. |
| `weekday` | İsteğe bağlı tam gün adı, örneğin `Pazartesi` veya `یوم الاثنین`. Çift tarihte Rûmî gün, tek tarihte girilen takvimin günü esas alınır. |
| `tolerance_days` | Yalnızca çift tarihte geçerli, sıfır veya daha büyük bir tam sayı. Varsayılan 2 gündür. `delta_days` Hicrî karşılıktan Rûmî karşılığın çıkarılmasıyla hesaplanır. |
| `genre` | `arzuhal`, `tezkire`, `irade`, `mazbata`, `tahrirat` (şukka dâhil), `telgraf`, `mektub`, `temessuk` veya `derkenar`. |
| `elkab`, `recipient_rank` | Okunan hitabı ve bağımsız dayanağı olan rütbeyi birlikte verin. Desteklenen anahtarlar `python3 scripts/rika_lexicon.py --genre elkab` çıktısının `rank` alanındadır. |
| `hatime` | Yalnızca kapanış ibaresini girin. `arzuhal`, `tezkire`, `irade` ve `mazbata` için sık rastlanan son kalıplar Arap veya Latin harfleriyle sınanır. |

`checks` uygulanan kontrolleri, `assumptions` sınırlamaları ve denetlenmeyen alanları gösterir. Örneğin `incipit` ve `sender_sign` bağlam sağlar, bu alanları görüntüden ayrıca doğrulayın. Çıkış kodu `0` uygulanan kontrollerin geçtiğini, `1` bir uyumsuzluk olduğunu veya hiçbir kontrol yapılamadığını, `2` geçersiz girdiyi bildirir.

Hicrî hesap hilâl gözleminden sapabilir. Hesabî ayda reddedilen 30. günü belgede açıkça görüyorsanız aynen aktarın ve farkı belirtin. Malî 1256 öncesindeki Mart başlangıcı tahminini [sıvış yılı uygulaması](https://islamansiklopedisi.org.tr/takvim) nedeniyle ayrıca doğrulayın. 1341 sonrasındaki Rûmî dönüşümlerde dönem uyarısını koruyun.

## 3. Örnek denetimler

**Örnek 1 — Çift Tarihli Sadâret Tezkiresi (*Tezkire-i Sâmiye*, Mâbeyn Başkâtibine):**
```json
{"genre":"tezkire","hijri":[1320,10,5],"mali":[1318,12,23],"weekday":"Pazartesi","elkab":"عطوفتلو افندم حضرتلری","recipient_rank":"bala","hatime":"اول بابده اراده افندمکدر"}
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
