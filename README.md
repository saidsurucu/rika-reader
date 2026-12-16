# Rik'a Reader — Osmanlı Rik'a Paleografyası ve Bâbıâli Arşiv Belgeleri Agent Skill'i

Osmanlı arşiv belgelerindeki **rik'a (rık'a) el yazısını**, **Bâbıâli (Mümtaz Efendi)** ve **Mehmed İzzet Efendi** ekollerini, dişsiz/noktası birleşik harf istiflerini ve XIX–XX. yüzyıl Osmanlı arşiv evrakını okumak, çeviriyazıya aktarmak ve **Hicrî–Rûmî çift takvim** ile **Salnâme elkâb/rütbe uyumunu** denetlemek için hazırlanmış kapsamlı AI Agent Skill paketi.

*Arzuhal, evrâk-ı sahîha (damgalı dilekçe ve senetler), Bâbıâli tezkiresi (tezkire-i sâmiye, husûsiye, nezâret tezkiresi), irâde-i seniyye, meclis mazbatası, tahrîrât, şukka, telgrafnâme, döndürülmüş kenar havâle/derkenâr/buyuruldu zincirleri, mektup ve temessük* belgelerini kapsar. Arap harfli Osmanlıca için [osmanlica-transkripsiyon](https://github.com/saidsurucu/osmanlica-transkripsiyon) projesindeki belirli Unicode tercihlerini denetler.

[SKILL.md](SKILL.md) görsel okuma ve çeviriyazı iş akışını açıklar. Betikler sayfaları okumaya hazırlar, sözlükte aday arar ve girilen metni denetler. El yazısını okumak için görüntüleri incelemek gerekir.

---

## İçerik ve Dizin Yapısı

```text
rika-reader/
├── SKILL.md                                                   # Ajan iş akışı ve katmanlı çözümleme kuralları
├── references/
│   ├── 01_letter_anatomy_and_babiali_vs_izzet.md              # Rik'a harf anatomisi, diş/nokta yasaları, 4 hattat mukayesesi, noktasız rasm ligatürleri ve Türkçe ek istifleri
│   ├── 02_archival_genres_and_babiali_diplomatics.md          # Arzuhal, evrâk-ı sahîha, tezkire, irâde-i seniyye, mazbata, tahrîrât, telgraf ve BOA fon düzeni
│   ├── 03_elkab_titles_and_closing_formulas.md                # Salnâme resmî elkâb (hitap) hiyerarşisi, hâtime/dua kalıpları ve Hicrî/Rûmî ay rumuzları
│   └── 04_reading_traps_drafts_and_audit_examples.md          # Müsvedde karalamaları, döndürülmüş derkenârlar, okuma tuzakları ve JSON denetim örnekleri
├── resources/
│   └── plates/                                                # 14 yüksek çözünürlüklü paleografik karşılaştırma ve arşiv/tez levhası (plate_01..14.png)
├── scripts/
│   ├── rika_image_prep.py                                     # 16 bit TIFF okuma, çift varak ayırma, eğim düzeltme ve istenen açıyla derkenâr kesiti
│   ├── rika_lexicon.py                                        # Dişsiz/noktasız rasm çözücü, Salnâme elkâb-rütbe sözlüğü, ay rumuzları ve Unicode linter
│   └── rika_date_and_doc_audit.py                             # Hicrî–Rûmî/Malî çift tarih senkronizasyon denetçisi (1333 Takvîm-i Garbî dahil) ve elkâb–hâtime doğrulayıcı
└── tests/
    └── test_rika.py                                           # Birim, görsel levha, bağlantı ve Unicode lint test paketi (unittest)
```

---

## Komut Satırı Araçları (`scripts/`)

### 1. Görüntü Ön-İşleme ve Döndürülmüş Derkenâr Kesiti (`rika_image_prep.py`)
Komutları depo kökünden çalıştırın. Görüntü aracı Python 3 ve Pillow kullanır. PDF için ayrıca PyMuPDF gerekir. Bu paketler kurulu değilse `python3` yerine `uv run --isolated --no-project --with pillow --with pymupdf python` kullanabilirsiniz.

```bash
# Tam sayfa evraktan ızgaralı genel görünüm ve yatay okuma şeritleri üret:
python3 scripts/rika_image_prep.py belge.tif \
  --out-dir /tmp/rika_out --deskew --mode all --strips 5 --overlap 0.15

# Izgaradaki yüzde koordinatlarıyla kesit al, saat yönünde 45° döndür ve 2,5 kat büyüt
python3 scripts/rika_image_prep.py belge.tif \
  --out-dir /tmp/rika_out --deskew --mode crop --box "5,5,45,42" --rotate 45 --upscale 2.5
```

### 2. Dişsiz İskelet (*Rasm*) Çözücü, Elkâb Sözlüğü ve Unicode Linter (`rika_lexicon.py`)

```bash
python3 scripts/rika_lexicon.py --rasm "معروض حاکر"       # Noktasız/dişsiz iskeletle klişe arama (معروض چاکر کمینه‌لریدر که)
python3 scripts/rika_lexicon.py --elkab "عطوفتلو"         # Hitap kalıbının Salnâme mülkî/askerî/ilmiye rütbe karşılığı
python3 scripts/rika_lexicon.py --genre irade             # Belge türüne göre klişeler (arzuhal, tezkire, irade, mazbata, derkenar, ekler...)
python3 scripts/rika_lexicon.py --genre temessuk           # Senet ve şahit ibareleri
python3 scripts/rika_lexicon.py --sigil "ذا"              # Hicrî ay rumuzu (ذا = Zilkade)
python3 scripts/rika_lexicon.py --query "کانون اول"       # Rûmî ay adı ve numarası (month = 12)
python3 scripts/rika_lexicon.py --lint @transkript.md     # Arapça U+0643/064A/0649/0629 ve Farsça rakam (U+06F0-06F9) denetimi
```

### 3. Çift Takvim (Hicrî–Rûmî) ve Diplomatik Uyum Denetçisi (`rika_date_and_doc_audit.py`)

```bash
# Belgedeki Hicrî ve Rûmî/Malî çift tarihin aynı güne denk gelip gelmediğini denetle
# Gün farkına göre yeniden bakılacak rakamları ve ay rumuzlarını önerir
python3 scripts/rika_date_and_doc_audit.py dual-date --hijri 1320 10 5 --mali 1318 12 23 --weekday Pazartesi

# Belge türü, elkâb-rütbe uyumu, hâtime ve çift tarih tam JSON denetimi:
python3 scripts/rika_date_and_doc_audit.py audit '{
  "genre": "tezkire",
  "elkab": "عطوفتلو افندم حضرتلری",
  "recipient_rank": "bala",
  "hatime": "اول بابده اراده افندمکدر",
  "hijri": [1320, 10, 5],
  "mali": [1318, 12, 23]
}'
```

Yalnızca aynı işlemin tarihlerini eşleştirin. `audit` sonucundaki `all_passed` uygulanan kontrolleri kapsar. Hesabî Hicrî dönüşüm, denetlenmeyen alanlar ve örnekler için [denetim kılavuzuna](references/04_reading_traps_drafts_and_audit_examples.md) bakın.

---

## Testler

```bash
python3 -B -m unittest discover -s tests -v

# Görüntü ve PDF testleri dâhil, izole ortamda
uv run --isolated --no-project --with pillow --with pymupdf python -B -m unittest discover -s tests -v
```

---

## Kurulum

### Google Antigravity
```bash
git clone https://github.com/saidsurucu/rika-reader.git \
  ~/.gemini/config/skills/rika-paleography
```

### Claude Code
```bash
git clone https://github.com/saidsurucu/rika-reader.git \
  ~/.claude/skills/rika-paleography
```

### OpenAI Codex CLI
```bash
git clone https://github.com/saidsurucu/rika-reader.git \
  ~/.codex/skills/rika-paleography
```

### Claude.ai / Claude Desktop
Repo klasörünü `.zip` haline getirip **Settings → Capabilities → Skills** bölümünden yükleyin.

---

## Başlıca Paleografik ve Diplomatik Kaynakça

- Mahmud Bedreddin Yazır, *Eski Yazıları Okuma Anahtarı* (1983), Vakıflar Genel Müdürlüğü Yayınları.
- Muhittin Serin, TDV İslâm Ansiklopedisi [Rik'a](https://islamansiklopedisi.org.tr/rika--osmanli) maddesi. Mehmet İpşirli, [Arzuhal](https://islamansiklopedisi.org.tr/arzuhal). Mübahat S. Kütükoğlu, [Buyruldu](https://islamansiklopedisi.org.tr/buyruldu) ve [Elkāb](https://islamansiklopedisi.org.tr/elkab) maddeleri.
- Senem Demirci, [Başlangıcından günümüze Rık'a hattı](https://tez.yok.gov.tr/UlusalTezMerkezi/tezBilgiDetay.jsp?kayitNo=yjYAxujR8lOxcSBB9ghSCg&tezNo=cNbpqPpX4f_dOdhpd_iYkw) (2019). Fatih Sultan Mehmet Vakıf Üniversitesi, yüksek lisans tezi (YÖK `#605224`).
- Betül Sayın, [Osmanlı matbaacılığında müteharrik hurufat ve günümüzde rik'a font tasarımı](https://tez.yok.gov.tr/UlusalTezMerkezi/tezBilgiDetay.jsp?kayitNo=xVCXg85cGcZ3KMU3hDRi6A&tezNo=ZJDLJMFLAm4ITgecBRrxOQ) (2024). Fatih Sultan Mehmet Vakıf Üniversitesi, sanatta yeterlik çalışması (YÖK `#920723`).
- Abdulkadir Yılmaz, [Hat sanatında satır sistemi (sülüs, nesih, ta'lik, rik'a)](https://tez.yok.gov.tr/UlusalTezMerkezi/tezBilgiDetay.jsp?kayitNo=sxcBz6zDl1AlDXECXWomZg&tezNo=sxcBz6zDl1AlDXECXWomZg) (1996). Atatürk Üniversitesi, doktora tezi (YÖK `#51910`).
- Merve Karaman, [Osmanlı diplomatikasında modern bir belge türü: Evrak-ı sahiha](https://tez.yok.gov.tr/UlusalTezMerkezi/tezBilgiDetay.jsp?kayitNo=wIKszALDuqjHnpLNdBxJoQ&tezNo=RH1gK-3yf_VJfOoieCmq0w) (2018). İstanbul Üniversitesi, yüksek lisans tezi (YÖK `#529754`).
- Diyadin Akdemir, [Mesâil-i mühimme irâdelerinden 1259/1843 tarihli ekrâd ve aşâire dair iradeler (Transkripsiyon ve değerlendirme)](https://tez.yok.gov.tr/UlusalTezMerkezi/tezBilgiDetay.jsp?kayitNo=vAIsLoawJOIfXAttw1Iahw&tezNo=_6W4YpcoKpGyebV1Zh4vcA) (2019). Mardin Artuklu Üniversitesi, yüksek lisans tezi (YÖK `#632198`).
- Rüveyda Nur Demren, [19. yüzyılın ikinci yarısında Alaçatı'da Türklerin topraklarına yönelik müdahaleler ile ilgili Osmanlı arşivinde bulunan vesikaların transkripsiyon ve değerlendirilmesi](https://tez.yok.gov.tr/UlusalTezMerkezi/tezBilgiDetay.jsp?kayitNo=nSIwfy7l0UQALbFoUlrEGw&tezNo=IfY7HSvRUSwEd-Y6_Zc8sw) (2022). Balıkesir Üniversitesi, yüksek lisans tezi (YÖK `#740645`).
- Mehmet Kanar, [Paleografyada Rik’a Yazılı Metinlerin Öğretimi Üzerine Düşünceler](https://dergipark.org.tr/tr/download/article-file/2201170) (2022), s. 15–28.
- Zafer Şık, *Osmanlı Arşivlerinde Tezkire* (2020) ve *Hazîne-i Evrâk Rehberi* (2017).

## Lisans

Kod ve dokümantasyon [MIT](LICENSE) lisansı altındadır; `resources/plates/` altındaki paleografik referans levhaları ilgili akademik kaynak ve lisansüstü tezlerden araştırma ve eğitim amaçlı görsel karşılaştırma için derlenmiştir.
