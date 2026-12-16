---
name: rika-paleography
description: >-
  Osmanlı rik'a (rık'a) el yazılı arşiv belgesi, mektup, müsvedde veya meşki
  okumak, Arap ve Latin harfleriyle aktarmak ya da mevcut çeviriyazıyı
  denetlemek için kullan. Bâbıâli ve İzzet Efendi üslupları, derkenâr ve
  havâle kayıtları, Hicrî–Rûmî tarihler ve elkâb–rütbe uyumunu kapsar.
---

# Osmanlı rik'a belgelerini okuma

İstenen sayfa, satır, yazı sistemi ve çıktı biçimini esas alın. Yalnızca tarih veya kelime sorulmuşsa o kısmı çözün. Hazır bir çeviriyazıyı görüntü olmadan da denetleyebilirsiniz. Bu durumda hangi okumaların görüntüden doğrulanamadığını belirtin. Görsel okuma isteniyor ve kaynak yoksa belgeyi veya ilgili kesiti isteyin.

## Görüntüyü hazırlama

Komutları `SKILL.md` dizininden çalıştırın. Belge ve geçici çıktı dizini için mutlak yollar kullanın. Sözlük ve tarih araçlarına Python 3 yeter. Görseller için Pillow, PDF için ayrıca PyMuPDF gerekir. Eksikler varsa ve `uv` kullanılabiliyorsa görüntü komutlarında `python3` yerine `uv run --isolated --no-project --with pillow --with pymupdf python` kullanın.

Önce belgeyi görüntüleyin. Yoğun sayfalarda ızgarayı ve örtüşen şeritleri oluşturup JSON raporundaki PNG dosyalarını açın. Betik metni kendiliğinden okumaz.

```bash
python3 scripts/rika_image_prep.py "<belge>" --out-dir "<geçici_dizin>" \
  --page 0 --deskew --mode all --strips 5 --overlap 0.15
```

- PDF ve çok sayfalı TIFF'te `--page` sıfırdan başlar. İstenen sayfaları sırayla işleyin. Çift varakta `--split-spread both` kullanın ve kesimin yazıya denk gelmediğini kontrol edin. Sütunlu metinde `--mode columns --columns 2` sağdan başlar.
- Mürekkep arkadan görünüyorsa ayrı bir dizinde `--channel red --bg-normalize` deneyin. Silik noktaları, renkli mühürleri ve karalamaları `--raw` kesitiyle karşılaştırın.
- Derkenâr ve havâle için ızgaradaki sol üst ve sağ alt köşeleri **soldan ve yukarıdan yüzde** olarak girin. Aynı sayfa, varak, DPI ve eğim düzeltmesini koruyun. Aşağıdaki örnekte önce kesit alınır, sonra saat yönünde 45° döner. Ters yönde negatif açı kullanın. Izgarayı döndürmeden üretin.

```bash
python3 scripts/rika_image_prep.py "<belge>" --out-dir "<geçici_dizin>" \
  --page 0 --deskew --mode crop --box "5,5,45,42" --rotate 45 --upscale 2.5
```

## Okuma ve karşılaştırma

Önce ana metni, kenar kayıtlarını, anteti, damgayı, numarayı, mühürleri ve imzaları ayırın. Sayfa ve satır sırasını koruyun. Örtüşen şeritlerdeki ortak satırları tek kez aktarın. İşlem sırasını yalnızca tarih veya metin destekliyorsa verin.

İhtiyaca göre ilgili rehberi ve içindeki örnek levhayı açın.

- [Harfler, üsluplar ve Türkçe ekler](references/01_letter_anatomy_and_babiali_vs_izzet.md) — Dişsiz `س/ش`, kapalı gözler, kaymış noktalar ve kuyruk çengellerini aynı elin başka kelimeleriyle karşılaştırın. Levhalar 01–06 ve 11–12.
- [Belge türleri ve Bâbıâli diplomatikası](references/02_archival_genres_and_babiali_diplomatics.md) — Arzuhal, tezkire, irâde, mazbata, tahrîrât, telgraf, mektup ve temessük örnekleri için levhalar 07–10 ve 13–14.
- [Elkâb, hâtime ve ay rumuzları](references/03_elkab_titles_and_closing_formulas.md) — Muhatabın rütbesini değerlendirirken dönemi, göndereni ve yazışma yönünü de göz önünde bulundurun.
- [Müsveddeler, okuma tuzakları ve denetim girdileri](references/04_reading_traps_drafts_and_audit_examples.md) — Karalamalar, rakam karışmaları ve `audit` için JSON örnekleri.

```bash
python3 scripts/rika_lexicon.py --rasm "معروض حاکر"
python3 scripts/rika_lexicon.py --elkab "عطوفتلو"
python3 scripts/rika_lexicon.py --genre irade
python3 scripts/rika_lexicon.py --sigil "ذا"
python3 scripts/rika_lexicon.py --query "کانون اول"
```

Sözlük eşleşmelerini aday olarak değerlendirin. Özellikle `near_rika_skeleton` yaklaşık bir eşleşmedir. Kalıptan hareketle görünmeyen metin, isim, yer, tutar veya tarih eklemeyin. Okunamayan bölümü `[?]`, tereddütlü okumayı `[kelime?]`, iptali `~~ibare~~`, satır üstü eklemeyi `[üstte eklenen ibare]` biçiminde gösterin. Alternatifleri sayfa ve satırla ilişkilendirin.

## Tarih ve diplomatik denetim

Yalnızca okunabilen tam tarihleri dönüştürün. Hicrî ay rumuzlarını `--sigil` ile arayın. Rûmî ay adını `--query` ile arayıp `month` değerini kullanın (Ocak = 1, Mart = 3, Aralık = 12). Yazılış ve varış gibi farklı işlemlerin tarihlerini ayrı değerlendirin. Aynı işlem için verilen Hicrî ve Rûmî tarihleri birlikte sınayın.

```bash
python3 scripts/rika_date_and_doc_audit.py date 1318 12 23 --calendar mali
python3 scripts/rika_date_and_doc_audit.py dual-date --hijri 1320 10 5 --mali 1318 12 23
python3 scripts/rika_date_and_doc_audit.py audit @denetim.json
```

Hicrî dönüşüm hesabîdir. Fark varsayılan iki günlük toleransı aşarsa `٢/٣`, `٠/٥`, `٦/٧` ve ay rumuzlarını büyütün. Açıkça görülen tarihi koruyup uyuşmazlığı belirtin. `audit` raporunda yapılan kontrolleri `checks`, sınırlamaları `assumptions` altında okuyun. Çıkış kodu `1` uyumsuzluğu veya denetim yapılamadığını, `2` geçersiz girdiyi gösterir.

## Çıktı

Kullanıcı başka biçim istemediyse tam belge için kısa bir künye ve konu özeti verin. Ardından ana metni ve her kenar kaydını ayrı başlıklarla, satırları eşleşen Arap harfli aktarım ve Latin harfli çeviriyazı olarak sunun. Sonunda tarih, hitap, kapanış ve şüpheli okumalarla ilgili bulguları belirtin. Sadeleştirme istenmişse ayrı tutun.

Latin harfli çeviriyazıda kullanıcının belirttiği sistemi izleyin. Sistem belirtilmediyse sözlük örneklerindeki uzun ünlüleri ve izafetleri koruyun (*irâde-i seniyye*, *ma‘rûz-ı çâker*). Kısaltmaları asıl metinde koruyup açılımlarını ayrı gösterin. Belgeye ait olmayan açıklamaları köşeli ayraç içine alın.

Arap harfli Osmanlıca aktarımda `ک` (U+06A9), `ی` (U+06CC), `گ` (U+06AF), `ڭ` (U+06AD), `ه` (U+0647), izafette `هٔ` (U+0647 + U+0654), gerektiğinde ZWNJ (U+200C) ve `٠١٢٣٤٥٦٧٨٩` (U+0660–U+0669) kullanın. Bu metni UTF-8 olarak kaydedip denetleyin.

```bash
python3 scripts/rika_lexicon.py --lint @transkript.txt
```

Denetim yalnızca belirli kod noktalarını tarar. Aynen aktarılan Arapça ibareleri ve kullanıcının istediği imlâyı gözeterek uyarıları inceleyin.
