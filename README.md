# Rik'a Reader — Osmanlı Rik'a Paleografyası ve Bâbıâli Arşiv Belgeleri Agent Skill'i

Osmanlı arşiv belgelerindeki **rik'a (rık'a) el yazısını**, **Bâbıâli (Mümtaz Efendi)** ve **Mehmed İzzet Efendi** ekollerini, dişsiz/noktası birleşik harf istiflerini ve XIX–XX. yüzyıl Osmanlı arşiv evrakını okumak, çeviriyazıya aktarmak ve **Hicrî–Rûmî çift takvim** ile **Salnâme elkâb/rütbe uyumunu** denetlemek için hazırlanmış kapsamlı AI Agent Skill paketi.

*Arzuhal, evrâk-ı sahîha (damgalı dilekçe ve senetler), Bâbıâli tezkiresi (tezkire-i sâmiye, husûsiye, nezâret tezkiresi), irâde-i seniyye, meclis mazbatası, tahrîrât, şukka, telgrafnâme, döndürülmüş kenar havâle/derkenâr/buyuruldu zincirleri, mektup ve temessük* belgelerini kapsar. Arap harfli Osmanlıca çıktılarda [osmanlica-transkripsiyon](https://github.com/saidsurucu/osmanlica-transkripsiyon) Unicode standardını uygular.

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
│   ├── rika_image_prep.py                                     # 16-bit TIFF güvenli okuma, çift varak ayırma, deskew, bleed-through bastırma ve döndürülmüş (--rotate 90/180/270) derkenâr kesiti
│   ├── rika_lexicon.py                                        # Dişsiz/noktasız rasm çözücü, Salnâme elkâb-rütbe sözlüğü, ay rumuzları ve Unicode linter
│   └── rika_date_and_doc_audit.py                             # Hicrî–Rûmî/Malî çift tarih senkronizasyon denetçisi (1333 Takvîm-i Garbî dahil) ve elkâb–hâtime doğrulayıcı
└── tests/
    └── test_rika.py                                           # Birim, görsel levha, bağlantı ve Unicode lint test paketi (unittest)
```

---

## Komut Satırı Araçları (`scripts/`)

### 1. Görüntü Ön-İşleme ve Döndürülmüş Derkenâr Kesiti (`rika_image_prep.py`)
`numpy` gerektirmez; yalnızca Python standart kütüphanesi + `Pillow` (PDF girdileri için isteğe bağlı `pymupdf`) kullanır:

```bash
# Tam sayfa evraktan ızgaralı genel görünüm ve yatay okuma şeritleri üret:
python3 scripts/rika_image_prep.py belge.tif \
  --out-dir /tmp/rika_out --deskew --mode all --strips 5 --overlap 0.15

# Kenara 90° yan veya 180° ters yazılmış havâle / kalem derkenârı için düzeltilmiş 2.5x kesit:
python3 scripts/rika_image_prep.py belge.tif \
  --out-dir /tmp/rika_out --mode crop --box "5,5,45,42" --rotate 90 --upscale 2.5
```

### 2. Dişsiz İskelet (*Rasm*) Çözücü, Elkâb Sözlüğü ve Unicode Linter (`rika_lexicon.py`)

```bash
python3 scripts/rika_lexicon.py --rasm "معروض حاکر"       # Noktasız/dişsiz iskeletle klişe arama (معروض چاکر کمینه‌لریدر که)
python3 scripts/rika_lexicon.py --elkab "عطوفتلو"         # Hitap kalıbının Salnâme mülkî/askerî/ilmiye rütbe karşılığı
python3 scripts/rika_lexicon.py --genre irade             # Belge türüne göre klişeler (arzuhal, tezkire, irade, mazbata, derkenar, ekler...)
python3 scripts/rika_lexicon.py --sigil "ذا"              # Hicrî ve Rûmî ay kısaltmaları (ذا = Zilkade, را = Rebiülevvel...)
python3 scripts/rika_lexicon.py --lint @transkript.md     # Arapça U+0643/064A/0649/0629 ve Farsça rakam (U+06F0-06F9) denetimi
```

### 3. Çift Takvim (Hicrî–Rûmî) ve Diplomatik Uyum Denetçisi (`rika_date_and_doc_audit.py`)

```bash
# Belgedeki Hicrî ve Rûmî/Malî çift tarihin aynı güne denk gelip gelmediğini denetle
# (٢↔٣, ٠↔٥, ٦↔٧ rakam hatalarını ve را [3] ↔ ذا [11] ay rumuzu karışmalarını teşhis eder):
python3 scripts/rika_date_and_doc_audit.py dual-date --hijri 1320 10 5 --mali 1318 12 23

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

---

## Testler

```bash
python3 -B -m unittest discover -s tests -v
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
- Muhittin Serin, TDV İslâm Ansiklopedisi *Rik'a* maddesi; Mübahat S. Kütükoğlu, TDV İA *Arzuhal* ve *Buyruldu* maddeleri.
- Senem Demirci, *Başlangıcından Günümüze Rik'a Hattı* (2019), FSMVÜ Yüksek Lisans Tezi (YÖK `#605224`).
- Betül Sayın, *Osmanlı Matbaacılığında Müteharrik Hurufat ve Günümüzde Rik'a Font Tasarımı* (2024), FSMVÜ Sanatta Yeterlik Tezi (YÖK `#920723`) ve *Hutût-ı Osmâniyye* meşk araştırmaları.
- Abdulkadir Yılmaz, *Hat Sanatında Satır Sistemi (Sülüs, Nesih, Ta'lîk, Rik'a)* (1996), Atatürk Üniversitesi Doktora Tezi (YÖK `#51910`).
- Merve Karaman, *Osmanlı Diplomatikasında Modern Bir Belge Türü: Evrak-ı Sahiha* (2018), İstanbul Üniversitesi Yüksek Lisans Tezi (YÖK `#529754`).
- Diyadin Akdemir, *Mesâil-i Mühimme İrâdelerinden 1259/1843 Tarihli İradeler* (2019), Mardin Artuklu Üniversitesi Yüksek Lisans Tezi (YÖK `#632198`).
- Rüveyda Nur Demren, *19. Yüzyılın İkinci Yarısında Osmanlı Arşivinde Bulunan Vesikaların Transkripsiyon ve Değerlendirilmesi* (2022), Balıkesir Üniversitesi Yüksek Lisans Tezi (YÖK `#740645`).
- Mehmet Kanar, *Paleografyada Rik'a Yazılı Metinlerin Öğretimi*; Zafer Şık, *Osmanlı Arşivlerinde Tezkire* (2020) ve *Hazîne-i Evrâk Rehberi* (2017).

## Lisans

Kod ve dokümantasyon [MIT](LICENSE) lisansı altındadır; `resources/plates/` altındaki paleografik referans levhaları ilgili akademik kaynak ve lisansüstü tezlerden araştırma ve eğitim amaçlı görsel karşılaştırma için derlenmiştir.
