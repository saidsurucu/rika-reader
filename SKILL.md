---
name: rika-paleography
description: >-
  Osmanlı rik'a (rık'a) el yazısını, Bâbıâli (Mümtaz Efendi) ve Mehmed İzzet Efendi
  üsluplarını, dişsiz/noktası birleşik harf istiflerini ve XIX–XX. yüzyıl Osmanlı arşiv
  belgelerini (arzuhal, tezkire, irâde-i seniyye, mazbata, tahrîrât, şukka, telgrafnâme,
  derkenâr/havâle zinciri, mektup, temessük) oku, çeviriyazıya aktar ve çift takvim
  (Hicrî–Rûmî) ile elkâb/rütbe uyumunu denetle. Rik'a hatlı arşiv evrakı, müsvedde,
  dilekçe, meşk veya mektup çözümlerken kullan.
---

# Osmanlı Rik'a Paleografyası ve Bâbıâli Arşiv Belgeleri Çözümleme Rehberi

Arşiv rik'ası (özellikle *Bâbıâli rik'ası* ve *rik'a kırması*) matbu nesih gibi harf harf seçilerek okunmaz: `س/ش` dişleri düzleşir, `ف/ق/م/و/ع` gözleri kapanır, iki nokta düz çizgiye (`-`) ve üç nokta çengele (`^`) dönüşür, sonda `ن/ق/ش/ض` noktaları harf kuyruğuna kayar ve ekler (`-نده، -ده، -نک، -سی، -لری، اولدیغی`) tek kalem hareketiyle istiflenir. Doğru okuma; **görsel bölgeleme ve yön düzeltme**, **belge türü/rükün şablonu**, **klişe ve dişsiz iskelet (*rasm*) araması**, **görsel levha mukayesesi** ve **Hicrî–Rûmî çift tarih / elkâb denetimi** birlikte yürütülerek sağlanır.

Arap harfli Osmanlıca çıktılarda `ottoman-ocr-unicode` kurallarını uygulayın (`ک` `U+06A9`, `ی` `U+06CC`, `گ` `U+06AF`, `ڭ` `U+06AD`, `ه` `U+0647`, izafet `هٔ` `U+0647+U+0654`, `ZWNJ` `U+200C`, Doğu Arap-Hint rakamları `٠١٢٣٤٥٦٧٨٩`).

## Kaynak Seçimi

Betikleri bu klasörün kökünden `python3` ile çalıştırın; ortamda `Pillow` veya PDF okuma için `pymupdf` yoksa `uv run --isolated --no-project --with pillow --with pymupdf python` kullanın:

- Harf anatomisi, diş/nokta dönüşümleri, dört hattat mukayesesi, noktasız *rasm* ligatürleri ve Türkçe ek istifleri: [01_letter_anatomy_and_babiali_vs_izzet.md](references/01_letter_anatomy_and_babiali_vs_izzet.md) (`plate_01`–`plate_06`, `plate_11`–`plate_12`)
- Arşiv belge türleri (*arzuhal, evrâk-ı sahîha, tezkire, irâde, mazbata, tahrîrât, telgraf, temessük*) ve BOA kalem düzeni: [02_archival_genres_and_babiali_diplomatics.md](references/02_archival_genres_and_babiali_diplomatics.md) (`plate_07`–`plate_10`, `plate_13`–`plate_14`)
- *Salnâme* elkâb (hitap) hiyerarşisi, hâtime/dua kalıpları ve ay rumuzları: [03_elkab_titles_and_closing_formulas.md](references/03_elkab_titles_and_closing_formulas.md)
- Müsvedde karalamaları, döndürülmüş derkenârlar, okuma tuzakları ve JSON denetim örnekleri: [04_reading_traps_drafts_and_audit_examples.md](references/04_reading_traps_drafts_and_audit_examples.md)

## İş Akışı

### 1. Belgeyi ve Döndürülmüş Derkenârları Konumlandır (`rika_image_prep.py`)
Tam sayfa evrakı tek bakışta çözmeye çalışmayın. Önce ızgaralı genel görünüm ve yatay şeritler üretin (`--page` 0-tabanlıdır; arka sayfa mürekkep kusması varsa `--channel red --bg-normalize`, çift varaklı kayıt defteriyse `--split-spread both` ekleyin):

```bash
python3 scripts/rika_image_prep.py "<belge_yolu>" --out-dir "<gecici_klasor>" \
  --deskew --mode all --strips 5 --overlap 0.15
```

- **Döndürülmüş Derkenâr / Havâle / Buyuruldu Kuralı:** Arzuhal ve tezkirelerin üst veya yan kenarlarındaki havâle, kalem derkenârı ve buyuruldu kayıtları çoğu kez **45°–90° yan** veya **180° baş aşağı** yazılır. Bu bölgeleri ters okumaya çalışmayın; önce `--mode crop --box "x0,y0,x1,y1" --rotate 90` (veya `180` / `270`) ve `--upscale 2.5` ile düzeltilmiş yakın kesit alın.
- Antet, soğuk/matbu damga (*evrâk-ı sahîha*), kalem numarası (`نومرو`), mühür ve imza kümesini metinden ayrı katmanlar olarak tespit edin.

### 2. Belge Türünü, Elkâbı ve Çapa Klişeleri Kilitle (`rika_lexicon.py`)
İlk satırdaki hitap (*elkâb*) ve son satırdaki dua/hâtime kalıbı belgenin türünü ve makamlar arası hiyerarşiyi belirler:

```bash
python3 scripts/rika_lexicon.py --rasm "معروض چاکر"
python3 scripts/rika_lexicon.py --elkab "عطوفتلو"
python3 scripts/rika_lexicon.py --genre irade
python3 scripts/rika_lexicon.py --sigil "ذا"
```

- Zor harf birleşmelerini ve noktasız ligatür iskeletlerini `read_file` ile `resources/plates/plate_01..14.png` levhalarındaki el yazısı ve tez mukayese kesitleriyle yan yana karşılaştırın.
- Müsvedde (*tesvîd*) belgelerde üstü çizilmiş ibareleri silmeyin, `~~...~~` ile gösterin; satır üstü eklemeleri bağlandığı yere köşeli notla işleyin.
- Noktası/dişi belirsiz özel isim ve yer adlarını tahminle tamamlamayın; şüpheli yerleri `[?]` olarak işaretleyin ve alternatif okumaları dipnotta belirtin.

### 3. Çift Takvim (Hicrî–Rûmî) ve Diplomatik Uyum Denetimi (`rika_date_and_doc_audit.py`)
XIX–XX. yüzyıl Bâbıâli evrakının büyük kısmında Hicrî ve Rûmî/Malî tarih birlikte yazılır (`فی ٥ شوال سنه ١٣٢٠ و فی ٢٣ کانون اول سنه ١٣١٨`). Rakam okuma hatalarını (`٢↔٣`, `٠↔٥`, `٦↔٧`) yakalamak için her çift tarihi ve belge rükünlerini denetleyin:

```bash
python3 scripts/rika_date_and_doc_audit.py dual-date --hijri 1320 10 5 --mali 1318 12 23
python3 scripts/rika_date_and_doc_audit.py audit @denetim.json
```

- İki tarih arasında `> 2` gün fark çıkarsa rakam ve ay rumuzu kesitini `--upscale 2.5` ile yeniden inceleyin; görüntüdeki rakam açıkça farklıysa sessizce düzeltmeyin, kâtip tarih sehvi veya işlem/varış tarihi farkı olarak raporlayın.

### 4. Sonucu Katmanlı Sun ve Unicode Denetimini Çalıştır
Yanıtı vermeden önce Arap harfli metni seçili yasak kod noktalarına (`U+0643`, `U+064A`, `U+0649`, `U+0629`, `U+06C0`, `U+06C1`, `U+06F0–U+06F9`) karşı tarayın:

```bash
python3 scripts/rika_lexicon.py --lint @transkript.txt
```

*(Not: `--lint` yalnızca bu yasak karakterleri denetler; Arapça ibare/ayet alıntılarındaki istisnaları ve kelime imlasını ayrıca gözden geçirin.)*

Çıktıyı şu sırayla sunun:
1. **Belge Künyesi ve Diplomatik Özet:** Belge türü, antet/kalem, gönderen → muhatap (*elkâb* rütbe karşılığıyla), Hicrî/Rûmî/Milâdî tarih ve konu özeti.
2. **Katmanlı Diplomatik Transkripsiyon:** Ana metin + varsa kenar *havâle / derkenâr / buyuruldu* kayıtları (kronolojik işlem sırasıyla, Osmanlıca Arap harfli + Latin harfli çeviriyazı).
3. **Tarih ve Diplomatik Denetim Notu:** Hicrî–Rûmî gün farkı kontrolü, elkâb–hâtime uyumu ve düşük güvenli (`[?]`) kelimelerin alternatif okumaları.
