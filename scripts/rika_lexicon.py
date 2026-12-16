#!/usr/bin/env python3
"""
rika_lexicon.py — Ottoman Rik'a Chancery Formulas, Salname Elkab Lookup, Toothless Rasm Solver & Unicode Linter.
"""

import argparse
import json
import sys
import unicodedata

RASM_MAP = {
    "آ": "ا", "أ": "ا", "إ": "ا", "ٱ": "ا", "ا": "ا",
    "ب": "ٮ", "پ": "ٮ", "ت": "ٮ", "ث": "ٮ", "ٮ": "ٮ",
    "ن": "ں",
    "ی": "ی", "\u064a": "ی", "\u0649": "ی", "ئ": "ی",
    "ج": "ح", "چ": "ح", "ح": "ح", "خ": "ح",
    "د": "د", "ذ": "د",
    "ر": "ر", "ز": "ر", "ژ": "ر",
    "س": "س", "ش": "س",
    "ص": "ص", "ض": "ص",
    "ط": "ط", "ظ": "ط",
    "ع": "ع", "غ": "ع",
    "ف": "ڡ", "ق": "ڡ", "ڡ": "ڡ", "ڧ": "ڡ",
    "ک": "ک", "\u0643": "ک", "گ": "ک", "ڭ": "ک",
    "ل": "ل", "م": "م", "و": "و", "ؤ": "و",
    "ه": "ه", "\u0629": "ه", "\u06c1": "ه", "\u06c0": "ه",
}

# In rapid Rik'a, د/ر/ز may merge and ن/ی/ٮ share curves.
LOOSE_MAP = {
    "ا": "A", "ٮ": "B", "ں": "B", "ی": "B",
    "ح": "J", "د": "R", "ر": "R",
    "س": "S", "ص": "S", "ط": "T", "ع": "E",
    "ڡ": "F", "ک": "K", "ل": "L", "م": "M", "و": "W", "ه": "H",
}

GENRES = [
    "arzuhal", "tezkire", "irade", "mazbata", "tahrirat",
    "telgraf", "mektub", "temessuk", "derkenar", "elkab", "hatime", "tarih", "ekler",
]

LEXICON = [
    # --- ELKAB (SALNAME OFFICIAL SALUTATIONS) ---
    {"sigil": "", "rank": "sadrazam", "ottoman": "فخامتلو دولتلو افندم حضرتلری", "latin": "fehâmetlü devletlü efendim hazretleri", "genre": "elkab", "meaning": "Sadrazam (Sadr-ı A'zam) resmî hitabı."},
    {"sigil": "", "rank": "sadaret_mazulu", "ottoman": "ابهتلو دولتلو حضرتلری", "latin": "übbehetlü devletlü hazretleri", "genre": "elkab", "meaning": "Eski sadrazamlara (sadâret ma'zûllerine) mahsus hitap."},
    {"sigil": "", "rank": "seyhulislam", "ottoman": "دولتلو سماحتلو افندم حضرتلری", "latin": "devletlü semâhatlü efendim hazretleri", "genre": "elkab", "meaning": "Şeyhülislâm makamına mahsus resmî hitap."},
    {"sigil": "", "rank": "vezir_musir", "ottoman": "دولتلو افندم حضرتلری", "latin": "devletlü efendim hazretleri", "genre": "elkab", "meaning": "Vezîr ve Müşîr (paşa) rütbesine mahsus hitap."},
    {"sigil": "", "rank": "bala", "ottoman": "عطوفتلو افندم حضرتلری", "latin": "atûfetlü efendim hazretleri", "genre": "elkab", "meaning": "Rütbe-i Bâlâ (Mâbeyn Başkâtibi, müsteşar vb.) hitabı; Tezkire-i Sâmiye başlığı."},
    {"sigil": "", "rank": "ula_evvel", "ottoman": "سعادتلو افندم حضرتلری", "latin": "saâdetlü efendim hazretleri", "genre": "elkab", "meaning": "Rütbe-i Ûlâ sınıf-ı evveli ve Ferîk paşa hitabı."},
    {"sigil": "", "rank": "ula_sani", "ottoman": "سعادتلو افندم", "latin": "saâdetlü efendim", "genre": "elkab", "meaning": "Rütbe-i Ûlâ sınıf-ı sânîsi ve Mîrlivâ hitabı."},
    {"sigil": "", "rank": "saniye_mutemayiz", "ottoman": "عزتلو افندی / بک", "latin": "izzetlü efendi / bey", "genre": "elkab", "meaning": "Rütbe-i Sâniye sınıf-ı mütemâyizi ve Mîralay hitabı."},
    {"sigil": "", "rank": "saniye_sani", "ottoman": "رفعتلو بک / افندی", "latin": "rif'atlü bey / efendi", "genre": "elkab", "meaning": "Rütbe-i Sâniye sınıf-ı sânîsi, Kaymakam ve Binbaşı hitabı."},
    {"sigil": "", "rank": "salise", "ottoman": "فتوتلو بک / افندی", "latin": "fütüvvetlü bey / efendi", "genre": "elkab", "meaning": "Rütbe-i Sâlise, Kolağası ve Yüzbaşı hitabı."},
    {"sigil": "", "rank": "rabia", "ottoman": "حمیتلو افندی / اغا", "latin": "hamiyyetlü efendi / ağa", "genre": "elkab", "meaning": "Rütbe-i Râbia ve Mülâzım hitabı."},
    {"sigil": "", "rank": "kazasker", "ottoman": "سماحتلو افندم حضرتلری", "latin": "semâhatlü efendim hazretleri", "genre": "elkab", "meaning": "Sudûr (Rumeli ve Anadolu Kazaskerleri) hitabı."},
    {"sigil": "", "rank": "mevleviyet", "ottoman": "فضیلتلو افندم حضرتلری", "latin": "fazîletlü efendim hazretleri", "genre": "elkab", "meaning": "İstanbul payesi, Haremeyn ve yüksek mevleviyet ulemâsı hitabı."},
    {"sigil": "", "rank": "kadi_muderris", "ottoman": "مکرمتلو افندی / مودتلو افندی", "latin": "mekremetlü / meveddetlü efendi", "genre": "elkab", "meaning": "Kaza kadıları, nâibler ve müderrisler için hitap."},
    {"sigil": "", "rank": "patrik_hahambasi", "ottoman": "رتبتلو افندی حضرتلری", "latin": "rütbetlü efendi hazretleri", "genre": "elkab", "meaning": "Gayrimüslim cemaat patrikleri ve hahambaşı hitabı."},

    # --- ARZUHAL & INCIPIT FORMULAS ---
    {"sigil": "", "rank": "", "ottoman": "معروض چاکر کمینه‌لریدر که", "latin": "ma'rûz-ı çâker-i kemîneleridir ki", "genre": "arzuhal", "meaning": "Arzuhal ve asttan üste mülkî/askerî yazılarda standart giriş cümlesi."},
    {"sigil": "", "rank": "", "ottoman": "معروض داعی کمینه‌لریدر که", "latin": "ma'rûz-ı dâ'î-i kemîneleridir ki", "genre": "arzuhal", "meaning": "İlmiye (ulemâ) mensuplarının sunduğu arzuhal ve tahrîrât girişi."},
    {"sigil": "", "rank": "", "ottoman": "معروض بندهٔ دیرینه‌لریدر", "latin": "ma'rûz-ı bende-i dîrîneleridir", "genre": "tezkire", "meaning": "Üst düzey devlet adamlarından sadârete veya saraya sunulan tezkire girişi."},
    {"sigil": "بنده", "rank": "", "ottoman": "بنده / الداعی / چاکر", "latin": "bende / ed-dâ'î / çâker", "genre": "arzuhal", "meaning": "İmza ve mühür üstünde kullanılan tevazu unvanları."},

    # --- HATIME (CLOSING FORMULAS) ---
    {"sigil": "", "rank": "", "ottoman": "اول بابده امر و فرمان حضرت من له الامرکدر", "latin": "ol bâbda emr ü fermân hazret-i men-lehü'l-emrindir", "genre": "hatime", "meaning": "Arzuhal ve dilekçelerin standart kapanış duası."},
    {"sigil": "", "rank": "", "ottoman": "اول بابده امر و فرمان حضرت ولی الامرکدر", "latin": "ol bâbda emr ü fermân hazret-i veliyyü'l-emrindir", "genre": "hatime", "meaning": "Resmî tezkire, mazbata ve irâde tebliğlerinin standart kapanış cümlesi."},
    {"sigil": "", "rank": "", "ottoman": "اول بابده اراده افندمکدر", "latin": "ol bâbda irâde efendimindir", "genre": "hatime", "meaning": "Tezkire-i Sâmiye (Sadrazamdan Mâbeyn Başkâtibine) ve üstten asta tezkire kapanışı."},
    {"sigil": "", "rank": "", "ottoman": "اول بابده امر و اراده افندم حضرتلرینکدر", "latin": "ol bâbda emr ü irâde efendim hazretlerinindir", "genre": "hatime", "meaning": "Yüksek makamlar arası tezkirelerde görülen kapanış."},

    # --- IRADE-I SENIYYE & MABEYN ---
    {"sigil": "", "rank": "", "ottoman": "رسیدهٔ دست تعظیم اولان اشبو تذکرهٔ سامیهٔ صدارت‌پناهیلری", "latin": "resîde-i dest-i ta'zîm olan işbu tezkire-i sâmiye-i sadâret-penâhîleri", "genre": "irade", "meaning": "Mâbeyn Başkitâbetinin İrâde-i Seniyye tebliğ giriş klişesi."},
    {"sigil": "", "rank": "", "ottoman": "منظور عالی بیورلمش", "latin": "manzûr-ı âlî buyurulmuş", "genre": "irade", "meaning": "'Padişah tarafından görülmüş/incelenmiş' klişesi."},
    {"sigil": "", "rank": "", "ottoman": "متعلق و شرف‌صدور بیوریلان ارادهٔ سنیهٔ جناب خلافت‌پناهی", "latin": "müteallik ve şeref-sudûr buyurulan irâde-i seniyye-i cenâb-ı hilâfet-penâhî", "genre": "irade", "meaning": "Padişah irâdesinin çıktığını bildiren ana hüküm klişesi."},
    {"sigil": "", "rank": "", "ottoman": "سرکاتب حضرت شهریاری", "latin": "serkâtib-i hazret-i şehriyârî", "genre": "irade", "meaning": "Mâbeyn-i Hümâyûn Başkâtibi imza unvanı."},

    # --- TEZKIRE, TAHRIRAT, MAZBATA & TELGRAF ---
    {"sigil": "نومرو", "rank": "", "ottoman": "نومرو / عدد", "latin": "numro / aded", "genre": "tahrirat", "meaning": "Antet altında evrak kayıt numarası."},
    {"sigil": "لفاً", "rank": "", "ottoman": "لفاً / ملفوفاً", "latin": "leffen / melfûfen", "genre": "tezkire", "meaning": "'Ekli olarak / ilişikte' (evrak eklerini bildirir)."},
    {"sigil": "", "rank": "", "ottoman": "مشارالیه / مومی‌الیه / مرقوم", "latin": "müşârün-ileyh / mûmâ-ileyh / merkûm", "genre": "tahrirat", "meaning": "Yüksek / orta / sıradan rütbeli şahıslara metin içi geri atıf zamirleri."},
    {"sigil": "", "rank": "", "ottoman": "باب عالیجه اقتضاسنک اجراسی / ایفای مقتضاسی", "latin": "Bâb-ı Âlîce iktizâsının icrâsı / îfâ-yı muktezâsı", "genre": "tezkire", "meaning": "'Gereğinin yapılması' Bâbıâli işlem klişesi."},
    {"sigil": "", "rank": "", "ottoman": "مخالفم", "latin": "muhâlifim", "genre": "mazbata", "meaning": "Meclis mazbatalarında karara katılmayan üyenin mühür üstü şerhi."},
    {"sigil": "", "rank": "", "ottoman": "الحقیر", "latin": "el-hakîr", "genre": "mektub", "meaning": "Mektupta imzanın önündeki tevazu ibaresi (plate_10, üst örnek)."},
    {"sigil": "", "rank": "", "ottoman": "وصل", "latin": "vusile", "genre": "mektub", "meaning": "Varış kaydında 'ulaştı' anlamında okunabilir. Yazılış ve varış tarihlerini ayırın (plate_10)."},
    {"sigil": "", "rank": "", "ottoman": "باعث تحریر تمسک اولدر که", "latin": "bâis-i tahrîr-i temessük oldur ki", "genre": "temessuk", "meaning": "Borç, kira ve satış senetlerinin (temessük) klasik giriş ibaresi."},
    {"sigil": "", "rank": "", "ottoman": "شهود الحال", "latin": "şühûdü'l-hâl", "genre": "temessuk", "meaning": "Şahit listesini başlatan ibare."},
    {"sigil": "", "rank": "", "ottoman": "ورقهٔ صحیحه / تمغای دولت علیه", "latin": "varaka-i sahîha / tamga-i Devlet-i Aliyye", "genre": "arzuhal", "meaning": "1845 (H. 1261) sonrası damgalı resmî arzuhal ve senet kağıtlarındaki soğuk/matbu damga ibaresi (`plate_13`)."},
    {"sigil": "", "rank": "", "ottoman": "سند یازلمق ایچون ورقه در / قیمت غروش", "latin": "sened yazılmak içün varakadır / kıymet guruş", "genre": "temessuk", "meaning": "Evrâk-ı nisbiyye (meblağ aralıklı damgalı borç/ibrâ senetleri) üst damga ibaresi (`plate_13`)."},
    {"sigil": "", "rank": "", "ottoman": "تلغرافنامه", "latin": "telgrafnâme", "genre": "telgraf", "meaning": "Telgraf belgesi başlığı."},

    # --- DERKENAR & DRAFT ANNOTATIONS ---
    {"sigil": "صح", "rank": "", "ottoman": "صح", "latin": "sahh", "genre": "derkenar", "meaning": "Kontrol ve onay işareti."},
    {"sigil": "", "rank": "", "ottoman": "قیوداته لدی المراجعه", "latin": "kuyûdâta lede'l-mürâcaa", "genre": "derkenar", "meaning": "'Defter kayıtlarına başvurulduğunda...' (kalem derkenârı giriş klişesi)."},
    {"sigil": "", "rank": "", "ottoman": "مبیضه ویرلدی / تبییض اولندی", "latin": "mübeyyize verildi / tebyîz olundı", "genre": "derkenar", "meaning": "Müsveddenin temize çekildiğini gösteren kalem kaydı."},
    {"sigil": "", "rank": "", "ottoman": "حفظ / بطال", "latin": "hıfz / battâl", "genre": "derkenar", "meaning": "İşlemi bitip arşive kaldırılan veya iptal edilen evrak şerhi."},

    # --- TURKISH RIK'A SUFFIX LIGATURES ---
    {"sigil": "", "rank": "", "ottoman": "اولدیغی / اولدیغندن / اولمغله", "latin": "olduğu / olduğundan / olmağla", "genre": "ekler", "meaning": "Bâbıâli rik'asında dişsiz tek dalga halinde bağlanan yüksek frekanslı fiilimsi kalıpları."},
    {"sigil": "", "rank": "", "ottoman": "ایدیلن / ایدلدیکی / بولندقلری", "latin": "edilen / edildiği / bulundukları", "genre": "ekler", "meaning": "Yukarı tırmanan bitişik rik'a ortaç istifleri (`plate_06` s. 12)."},

    # --- HIJRI & RUMI DATE SIGILS ---
    {"sigil": "فی", "rank": "", "ottoman": "فی", "latin": "fî", "genre": "tarih", "meaning": "Tarih satırı başlangıç edatı (`فی ٥ شوال سنه ١٣٢٠`)."},
    {"sigil": "م", "rank": "", "ottoman": "محرم", "latin": "Muharrem (1. Hicrî ay)", "genre": "tarih", "meaning": "Tarih satırında 1. Hicrî ay rumuzu."},
    {"sigil": "ص", "rank": "", "ottoman": "صفر", "latin": "Safer (2. Hicrî ay)", "genre": "tarih", "meaning": "Tarih satırında 2. Hicrî ay rumuzu."},
    {"sigil": "را", "rank": "", "ottoman": "ربیع الاول", "latin": "Rebîülevvel (3. Hicrî ay)", "genre": "tarih", "meaning": "Tarih satırında 3. Hicrî ay rumuzu (`ذا` Zilkade ile karışırsa Rûmî tarihle sınayın)."},
    {"sigil": "ر", "rank": "", "ottoman": "ربیع الاخر", "latin": "Rebîülâhir (4. Hicrî ay)", "genre": "tarih", "meaning": "Tarih satırında 4. Hicrî ay rumuzu (`ذ` Zilhicce ile karışırsa Rûmî tarihle sınayın)."},
    {"sigil": "جا", "rank": "", "ottoman": "جمادی الاول", "latin": "Cemâziyelevvel (5. Hicrî ay)", "genre": "tarih", "meaning": "Tarih satırında 5. Hicrî ay rumuzu."},
    {"sigil": "ج", "rank": "", "ottoman": "جمادی الاخر", "latin": "Cemâziyelâhir (6. Hicrî ay)", "genre": "tarih", "meaning": "Tarih satırında 6. Hicrî ay rumuzu."},
    {"sigil": "ب", "rank": "", "ottoman": "رجب", "latin": "Receb (7. Hicrî ay)", "genre": "tarih", "meaning": "Tarih satırında 7. Hicrî ay rumuzu."},
    {"sigil": "ش", "rank": "", "ottoman": "شعبان", "latin": "Şa'bân (8. Hicrî ay)", "genre": "tarih", "meaning": "Tarih satırında 8. Hicrî ay rumuzu (sonda üç nokta çengeliyle yazılır)."},
    {"sigil": "ن", "rank": "", "ottoman": "رمضان", "latin": "Ramazân (9. Hicrî ay)", "genre": "tarih", "meaning": "Tarih satırında 9. Hicrî ay rumuzu."},
    {"sigil": "ل", "rank": "", "ottoman": "شوال", "latin": "Şevvâl (10. Hicrî ay)", "genre": "tarih", "meaning": "Tarih satırında 10. Hicrî ay rumuzu."},
    {"sigil": "ذا", "rank": "", "ottoman": "ذی القعده", "latin": "Zilkade (11. Hicrî ay)", "genre": "tarih", "meaning": "Tarih satırında 11. Hicrî ay rumuzu."},
    {"sigil": "ذ", "rank": "", "ottoman": "ذی الحجه", "latin": "Zilhicce (12. Hicrî ay)", "genre": "tarih", "meaning": "Tarih satırında 12. Hicrî ay rumuzu."},
]

# Use the same month numbers as the date CLI, even for years starting in March.
RUMI_MONTH_NAMES = (
    ("کانون ثانی", "Kânûn-ı Sânî"), ("شباط", "Şubât"), ("مارت", "Mart"),
    ("نیسان", "Nîsân"), ("مایس", "Mayıs"), ("حزیران", "Hazîrân"),
    ("تموز", "Temmûz"), ("اغستوس", "Ağustos"), ("ایلول", "Eylûl"),
    ("تشرین اول", "Teşrîn-i Evvel"), ("تشرین ثانی", "Teşrîn-i Sânî"), ("کانون اول", "Kânûn-ı Evvel"),
)
LEXICON.extend(
    {"sigil": "", "rank": "", "ottoman": ottoman, "latin": latin, "genre": "tarih",
     "month": month, "meaning": f"Rûmî / Malî takvim için ay numarası {month}."}
    for month, (ottoman, latin) in enumerate(RUMI_MONTH_NAMES, 1)
)


def to_rasm(s: str, loose: bool = False) -> str:
    out = []
    for ch in unicodedata.normalize("NFKC", s):
        cat = unicodedata.category(ch)
        if cat.startswith(("M", "C", "Z")) or ch in ("-", "/", ".", "،", "؛", "\u0640"):
            continue
        r = RASM_MAP.get(ch, ch)
        if loose:
            r = LOOSE_MAP.get(r, r)
        out.append(r)
    return "".join(out)


def _search_key(s: str) -> str:
    folded = s.lower().replace("ı", "i").translate(str.maketrans("\u064a\u0643", "یک"))
    decomposed = unicodedata.normalize("NFKD", folded)
    return "".join(c for c in decomposed if not unicodedata.combining(c)
                   and not c.isspace() and c not in "'’‘-\u200c\u0640")


def _levenshtein_le1(a: str, b: str) -> bool:
    if a == b:
        return True
    la, lb = len(a), len(b)
    if abs(la - lb) > 1:
        return False
    if la == lb:
        return sum(1 for x, y in zip(a, b) if x != y) <= 1
    if la > lb:
        a, b = b, a
    i = j = diffs = 0
    while i < len(a) and j < len(b):
        if a[i] == b[j]:
            i += 1
            j += 1
        else:
            diffs += 1
            if diffs > 1:
                return False
            j += 1
    return True


def _match_rasm_entry(query: str, entry_ottoman: str, strict: bool = False):
    q_strict = to_rasm(query, loose=False)
    q_loose = to_rasm(query, loose=True)
    if not q_strict:
        return None
    phrases = [p.strip() for p in entry_ottoman.split("/") if p.strip()]
    words = [w.strip() for p in phrases for w in p.split() if w.strip()]

    for p in phrases:
        if to_rasm(p, loose=False) == q_strict:
            return (1, "exact_strict_phrase")
        if not strict and to_rasm(p, loose=True) == q_loose:
            return (2, "exact_loose_phrase")
    for w in words:
        if to_rasm(w, loose=False) == q_strict:
            return (3, "exact_strict_word")
        if not strict and to_rasm(w, loose=True) == q_loose:
            return (4, "exact_loose_word")
    if not strict and len(q_loose) >= 3:
        for cand in phrases + words:
            cr = to_rasm(cand, loose=True)
            if _levenshtein_le1(q_loose, cr) or (len(q_loose) >= 4 and q_loose in cr):
                return (5, "near_rika_skeleton")
    return None


def search_lexicon(rasm_q: str = None, sigil_q: str = None, elkab_q: str = None,
                   text_q: str = None, genre_q: str = None, strict: bool = False) -> list:
    scored = []
    for item in LEXICON:
        if genre_q and item["genre"] != genre_q:
            continue
        rank_score = 10
        match_type = "filter"
        if sigil_q is not None:
            cands = [s.strip() for s in item["sigil"].split("/") if s.strip()]
            if strict:
                if sigil_q.strip() not in cands:
                    continue
            else:
                sq = to_rasm(sigil_q, loose=False)
                if not sq or not any(to_rasm(c, loose=False) == sq for c in cands):
                    continue
            rank_score, match_type = 1, "sigil"
        if elkab_q is not None:
            if item["genre"] != "elkab":
                continue
            ek = _search_key(elkab_q)
            er = to_rasm(elkab_q, loose=not strict)
            hay = _search_key(f"{item['rank']} {item['latin']} {item['meaning']}")
            skeleton = to_rasm(item["ottoman"], loose=not strict)
            if not ((ek and ek in hay) or (er and er in skeleton)):
                continue
            exact = ek in (item["rank"], _search_key(item["latin"])) or er == skeleton
            rank_score, match_type = (1 if exact else 2), "elkab"
        if rasm_q is not None:
            m = _match_rasm_entry(rasm_q, item["ottoman"], strict=strict)
            if not m:
                continue
            rank_score, match_type = m
        if text_q is not None:
            tk = _search_key(text_q)
            hay = _search_key(f"{item['sigil']} {item['rank']} {item['ottoman']} {item['latin']} {item['meaning']}")
            if not tk or tk not in hay:
                continue
            exact = tk in (_search_key(item["ottoman"]), _search_key(item["latin"]))
            rank_score, match_type = (1 if exact else 2), "query"
        out = dict(item)
        out["match_type"] = match_type
        scored.append((rank_score, out))
    scored.sort(key=lambda x: x[0])
    return [it for _, it in scored]


def lint_ottoman_unicode(text: str) -> dict:
    FORBIDDEN = {
        "\u0643": ("Arabic Kaf (U+0643)", "Use Ottoman Keheh ک (U+06A9)"),
        "\u064a": ("Arabic Yeh (U+064A)", "Use Farsi/Ottoman Yeh ی (U+06CC)"),
        "\u0649": ("Alef Maksura (U+0649)", "Use Ottoman Yeh ی (U+06CC) unless verbatim Arabic quote"),
        "\u0629": ("Teh Marbuta (U+0629)", "Use Heh ه (U+0647) unless verbatim Arabic phrase"),
        "\u06c0": ("Deprecated Heh with Yeh (U+06C0)", "Use هٔ (U+0647 + U+0654)"),
        "\u06c1": ("Urdu Heh Goal (U+06C1)", "Use standard Heh ه (U+0647)"),
    }
    for d in range(0x06F0, 0x06FA):
        FORBIDDEN[chr(d)] = (f"Persian digit {chr(d)} (U+{d:04X})",
                             f"Use Arabic-Indic digit {chr(d - 0x90)} (U+{d - 0x90:04X})")
    violations = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for col, ch in enumerate(line, 1):
            if ch in FORBIDDEN:
                bad_desc, fix_desc = FORBIDDEN[ch]
                violations.append({
                    "line": lineno,
                    "column": col,
                    "char": ch,
                    "issue": bad_desc,
                    "fix": fix_desc,
                    "context": line[max(0, col - 15):min(len(line), col + 15)],
                })
    return {"passed": len(violations) == 0, "violation_count": len(violations), "violations": violations[:50]}


def main():
    ap = argparse.ArgumentParser(description="Ottoman Rik'a Rasm Solver, Salname Elkab Lexicon & Unicode Linter")
    grp = ap.add_mutually_exclusive_group()
    grp.add_argument("--rasm", help="Unpointed/toothless Rik'a skeleton")
    grp.add_argument("--sigil", help="Date or chancery abbreviation (e.g. 'جا', 'ذا', 'لفاً')")
    grp.add_argument("--elkab", help="Query Salname official salutation or rank (e.g. 'عطوفتلو', 'bala', 'sadrazam')")
    grp.add_argument("--query", help="Keyword search across Latin, Turkish, and Ottoman fields")
    grp.add_argument("--lint", help="Check Ottoman text (or @path/to/file) for forbidden Unicode codepoints")
    ap.add_argument("--strict", action="store_true", help="Exact rasm/sigil matching")
    ap.add_argument("--genre", choices=GENRES, help="Filter by Rik'a document/formula genre")
    args = ap.parse_args()

    if args.lint is not None:
        if args.genre or args.strict:
            ap.error("--lint cannot be combined with --genre or --strict.")
        raw = args.lint
        if raw.startswith("@"):
            try:
                with open(raw[1:], "r", encoding="utf-8") as f:
                    raw = f.read()
            except (OSError, UnicodeError) as exc:
                ap.error(str(exc))
        res = lint_ottoman_unicode(raw)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        sys.exit(0 if res["passed"] else 1)

    for val, flag in [(args.rasm, "--rasm"), (args.sigil, "--sigil"), (args.elkab, "--elkab"), (args.query, "--query")]:
        if val is not None and not val.strip():
            ap.error(f"{flag} requires non-empty text.")

    matches = search_lexicon(rasm_q=args.rasm, sigil_q=args.sigil, elkab_q=args.elkab,
                             text_q=args.query, genre_q=args.genre, strict=args.strict)
    print(json.dumps({"count": len(matches), "matches": matches}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
