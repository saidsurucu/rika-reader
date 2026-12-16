#!/usr/bin/env python3
"""
rika_date_and_doc_audit.py — Dual Hicrî-Rûmî Date Cross-Validator & Bâbıâli Diplomatic Auditor.

Exit codes for `dual-date` and `audit`:
  0 : All checks passed
  1 : Date discrepancy (> tolerance) or diplomatic mismatch detected
  2 : Invalid CLI or JSON input
"""

import argparse
import datetime
import json
import sys
import unicodedata

WEEKDAYS_TR = ("Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar")
WEEKDAYS_OT = ("یوم الاثنین", "یوم الثلثا", "یوم الاربعا", "یوم الخمیس", "یوم الجمعه", "یوم السبت", "یوم الاحد")

HIJRI_MONTHS = (
    "Muharrem", "Safer", "Rebîülevvel", "Rebîülâhir",
    "Cemâziyelevvel", "Cemâziyelâhir", "Receb", "Şa'bân",
    "Ramazân", "Şevvâl", "Zilkade", "Zilhicce",
)

RUMI_MONTHS = {
    1: "Kânûn-ı Sânî", 2: "Şubât", 3: "Mart", 4: "Nîsân",
    5: "Mayıs", 6: "Hazîrân", 7: "Temmûz", 8: "Ağustos",
    9: "Eylûl", 10: "Teşrîn-i Evvel", 11: "Teşrîn-i Sânî", 12: "Kânûn-ı Evvel",
}

RANK_ELKAB_KEYWORDS = {
    "sadrazam": ("فخامتلو", "fehametlu"),
    "sadaret_mazulu": ("ابهتلو", "ubbehetlu"),
    "seyhulislam": ("دولتلو سماحتلو", "semahatlu"),
    "vezir_musir": ("دولتلو", "devletlu"),
    "bala": ("عطوفتلو", "atufetlu"),
    "ula_evvel": ("سعادتلو افندم حضرتلری", "saadetlu efendim hazretleri"),
    "ula_sani": ("سعادتلو", "saadetlu"),
    "saniye_mutemayiz": ("عزتلو", "izzetlu"),
    "saniye_sani": ("رفعتلو", "رفتلو", "rifatlu"),
    "salise": ("فتوتلو", "futuvvetlu"),
    "rabia": ("حمیتلو", "hamiyyetlu"),
    "kazasker": ("سماحتلو", "semahatlu"),
    "mevleviyet": ("فضیلتلو", "faziletlu"),
    "kadi_muderris": ("مکرمتلو", "مودتلو", "mekremetlu", "meveddetlu"),
    "patrik_hahambasi": ("رتبتلو", "rutbetlu"),
}

VALID_GENRES = {"arzuhal", "tezkire", "irade", "mazbata", "tahrirat", "telgraf", "mektub", "temessuk"}


def _fold(s: str) -> str:
    folded = s.replace("İ", "i").replace("I", "ı").lower().replace("ı", "i")
    d = unicodedata.normalize("NFD", folded)
    return "".join(c for c in d if not unicodedata.combining(c) and c not in ("'", "’", "‘", "-", "\u200c"))


def _hijri_start(year: int) -> datetime.date:
    return datetime.date(622, 7, 19) + datetime.timedelta(
        days=354 * (year - 1) + (11 * year + 3) // 30
    )


def _julian_to_gregorian(year: int, month: int, day: int) -> datetime.date:
    y = year - int(month <= 2)
    offset = y // 100 - y // 400 - 2
    days = (31, 29 if year % 4 == 0 else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
    if day > days[month - 1]:
        raise ValueError("Geçersiz Jülyen gün.")
    return datetime.date(year, month, 1) + datetime.timedelta(days=offset + day - 1)


def _march_entry(year: int):
    first, end = _hijri_start(year), _hijri_start(year + 1)
    return next((y for y in range(first.year, end.year + 1)
                 if first <= _julian_to_gregorian(y, 3, 1) < end), None)


def convert_date(year: int, month: int = None, day: int = 1, cal: str = "hijri") -> dict:
    if any(isinstance(x, bool) for x in (year, month, day)):
        raise ValueError("Tarih alanları tam sayı olmalı.")
    if month is None:
        month = 3 if cal == "mali" and year <= 1333 else 1
    if year < 1 or not 1 <= month <= 12 or not 1 <= day <= 31:
        raise ValueError("Geçersiz yıl, ay veya gün.")
    if cal == "hijri":
        leap = ((11 * year + 14) % 30) < 11
        if day > (30 if month % 2 or (month == 12 and leap) else 29):
            raise ValueError("Gün hesabî Hicrî takvimde yok (29/30 sınırını ve hilâl farkını kontrol edin).")
        days = 29 * (month - 1) + month // 2 + day - 1
        greg = _hijri_start(year) + datetime.timedelta(days=days)
        wd = greg.weekday()
        return {
            "calendar": "Hicrî (hesabî, hilâl gözlemine göre ±1 gün fark olabilir)",
            "year": year,
            "month": month,
            "month_name": HIJRI_MONTHS[month - 1],
            "day": day,
            "hijri_leap_year_kebise": leap,
            "gregorian_approx": greg.isoformat(),
            "weekday_tr": WEEKDAYS_TR[wd],
            "weekday_ottoman": WEEKDAYS_OT[wd],
        }
    if cal != "mali":
        raise ValueError(f"Bilinmeyen takvim: {cal}")

    note = None
    if year < 1256:
        start = _march_entry(year)
        if start is None:
            raise ValueError("Bu Hicrî yılda hesabî 1 Mart yok; sıvış cetvelini kontrol edin.")
        note = "1256 öncesi için yalnız hesabî Mart girişi tahmini."
    else:
        start = year + 584

    if year <= 1332:
        if year == 1332 and month == 2 and day > 15:
            raise ValueError("15 Şubat 1332 sonrasındaki gün Takvim-i Garbî reformuyla 1 Mart 1333'tür.")
        greg = _julian_to_gregorian(start + int(month < 3), month, day)
        label = "Rûmî / Malî (Jülyen, 1 Mart yılbaşı)"
    else:
        if year == 1333 and month < 3:
            raise ValueError("1333 Malî yılı 1 Mart ile başlar ve 31 Kânûn-ı Evvel (Aralık) ile biter (10 ay).")
        greg = datetime.date(start, month, day)
        label = "Rûmî (Gregoryen günler, 1334'ten itibaren 1 Ocak yılbaşı)"
        if year > 1341:
            note = "Tarih Rûmî takvimin resmî uygulama dönemi (1925 sonu) dışına taşar."

    wd = greg.weekday()
    return {
        "calendar": label,
        "year": year,
        "month": month,
        "month_name": RUMI_MONTHS[month],
        "day": day,
        "gregorian_approx": greg.isoformat(),
        "weekday_tr": WEEKDAYS_TR[wd],
        "weekday_ottoman": WEEKDAYS_OT[wd],
        "note": note,
    }


def _diagnose_dual_delta(delta_days: int) -> list:
    abs_d = abs(delta_days)
    hints = []
    if abs_d in (1, 2):
        hints.append("1–2 günlük fark Hicrî hilâl (rü'yet-i hilâl) gözlemi ile hesabî takvim farkından kaynaklanabilir.")
    if abs_d in (1, 10, 20):
        hints.append(f"Gün farkı ({delta_days}): Rik'a el yazısında ٢↔٣ (fark 1 veya 10), ١↔٢ veya ٠↔٥ rakam benzerliğini 2.5x kesitle kontrol edin.")
    if 4 <= abs_d <= 6:
        hints.append("4–6 günlük fark: Rik'a el yazısında ٠ (nokta sıfır) ile ٥ (halka 5) veya ١ ile ٦ karışmış olabilir.")
    if 28 <= abs_d <= 31:
        hints.append("Yaklaşık 1 aylık fark (~30 gün): Komşu ay rumuzu (جا ↔ ج veya را ↔ ر veya تشرین اول ↔ تشرین ثانی) karışmış olabilir.")
    if 230 <= abs_d <= 242:
        hints.append("Yaklaşık 8 kamerî ay fark (~236 gün): Noktasız را (Rebîülevvel, 3. ay) ile ذا (Zilkade, 11. ay) veya ر (4. ay) ile ذ (12. ay) karışmış olabilir!")
    if 350 <= abs_d <= 368:
        hints.append("Yaklaşık 1 yıllık fark (~354–365 gün): Yıl hanesindeki ٢↔٣ veya ١ Mart yılbaşı geçişinde (Ocak/Şubat = Kânûn-ı Sânî/Şubât) Malî yıl devri karışmış olabilir.")
    if not hints:
        hints.append(f"Hicrî ve Rûmî tarihler arasında {delta_days} gün fark var; rakamları, ay rumuzunu veya belgedeki işlem/varış tarihi ayrımını yeniden inceleyin.")
    return hints


def check_dual_date(hijri_ymd, mali_ymd, tolerance_days: int = 2, stated_weekday: str = None) -> dict:
    if len(hijri_ymd) != 3 or len(mali_ymd) != 3:
        raise ValueError("Hicrî ve Malî tarihler [yıl, ay, gün] şeklinde 3 tam sayı olmalı.")
    h_info = convert_date(int(hijri_ymd[0]), int(hijri_ymd[1]), int(hijri_ymd[2]), cal="hijri")
    m_info = convert_date(int(mali_ymd[0]), int(mali_ymd[1]), int(mali_ymd[2]), cal="mali")
    g_h = datetime.date.fromisoformat(h_info["gregorian_approx"])
    g_m = datetime.date.fromisoformat(m_info["gregorian_approx"])
    delta = (g_h - g_m).days
    passed = abs(delta) <= tolerance_days

    weekday_ok = None
    if stated_weekday:
        sw = _fold(stated_weekday)
        weekday_ok = (sw in _fold(m_info["weekday_tr"]) or sw in _fold(m_info["weekday_ottoman"]) or stated_weekday.strip() in m_info["weekday_ottoman"])
        if not weekday_ok:
            passed = False

    diags = [] if abs(delta) <= 1 else _diagnose_dual_delta(delta)
    if weekday_ok is False:
        diags.append(f"Yazılı haftanın günü ('{stated_weekday}') Rûmî tarihin günüyle ('{m_info['weekday_tr']}') uyuşmuyor.")

    return {
        "hijri": h_info,
        "mali": m_info,
        "delta_days_hijri_minus_mali": delta,
        "tolerance_days": tolerance_days,
        "weekday_match": weekday_ok,
        "passed": passed,
        "diagnostics": diags,
    }


def audit_document(payload: dict) -> dict:
    if not isinstance(payload, dict):
        raise ValueError("Denetim girdisi bir JSON nesnesi olmalı.")
    genre = str(payload.get("genre", "")).strip().lower()
    if genre and genre not in VALID_GENRES:
        raise ValueError(f"Bilinmeyen belge türü: {genre}. Geçerli türler: {sorted(VALID_GENRES)}")

    report = {"genre": genre or None, "checks": [], "assumptions": [], "all_passed": True}

    if "hijri" in payload and "mali" in payload:
        tol = int(payload.get("tolerance_days", 2))
        dd = check_dual_date(payload["hijri"], payload["mali"], tolerance_days=tol, stated_weekday=payload.get("weekday"))
        if not dd["passed"]:
            report["all_passed"] = False
        report["checks"].append({
            "check": "dual_calendar_sync",
            "hijri_gregorian": dd["hijri"]["gregorian_approx"],
            "mali_gregorian": dd["mali"]["gregorian_approx"],
            "weekday_tr": dd["mali"]["weekday_tr"],
            "delta_days": dd["delta_days_hijri_minus_mali"],
            "passed": dd["passed"],
            "diagnostics": dd["diagnostics"],
        })
    elif "hijri" in payload:
        h = convert_date(*payload["hijri"], cal="hijri")
        report["checks"].append({"check": "single_hijri_date_valid", "gregorian_approx": h["gregorian_approx"], "weekday_tr": h["weekday_tr"], "passed": True, "diagnostics": []})
    elif "mali" in payload:
        m = convert_date(*payload["mali"], cal="mali")
        report["checks"].append({"check": "single_mali_date_valid", "gregorian_approx": m["gregorian_approx"], "weekday_tr": m["weekday_tr"], "passed": True, "diagnostics": []})

    if "recipient_rank" in payload and "elkab" in payload:
        rk = str(payload["recipient_rank"]).strip().lower()
        if rk not in RANK_ELKAB_KEYWORDS:
            raise ValueError(f"Bilinmeyen recipient_rank: {rk}. Geçerli anahtarlar: {sorted(RANK_ELKAB_KEYWORDS)}")
        elkab_raw = str(payload["elkab"])
        ef = _fold(elkab_raw)
        expected_tokens = RANK_ELKAB_KEYWORDS[rk]
        ok_e = any((tok in elkab_raw) or (_fold(tok) in ef) for tok in expected_tokens)
        if not ok_e:
            report["all_passed"] = False
        report["checks"].append({
            "check": "salname_elkab_rank_match",
            "recipient_rank": rk,
            "stated_elkab": elkab_raw,
            "expected_markers": list(expected_tokens),
            "passed": ok_e,
            "diagnostics": [] if ok_e else [f"'{rk}' rütbesi için beklenen Salnâme elkâbı ({expected_tokens[0]}) okunan hitapla uyuşmuyor (erken dönem/özel mektup istisnası değilse harf iskeletini kontrol edin)."],
        })

    if genre == "irade" and "hatime" in payload:
        ht = str(payload["hatime"])
        ok_h = ("ولی الامر" in ht) or ("veliyyu" in _fold(ht)) or ("اراده" in ht)
        if not ok_h:
            report["all_passed"] = False
        report["checks"].append({
            "check": "irade_hatime_formula",
            "stated_hatime": ht,
            "passed": ok_h,
            "diagnostics": [] if ok_h else ["İrâde tebliğlerinde hâtime genellikle 'ol bâbda emr ü fermân hazret-i veliyyü'l-emrindir' kalıbındadır."],
        })
    elif genre == "arzuhal" and "hatime" in payload:
        ht = str(payload["hatime"])
        ok_h = ("من له الامر" in ht) or ("ولی الامر" in ht) or ("menlehu" in _fold(ht)) or ("veliyyu" in _fold(ht))
        if not ok_h:
            report["all_passed"] = False
        report["checks"].append({
            "check": "arzuhal_hatime_formula",
            "stated_hatime": ht,
            "passed": ok_h,
            "diagnostics": [] if ok_h else ["Arzuhallerde hâtime genellikle 'ol bâbda emr ü fermân hazret-i men-lehü'l-emrindir' kalıbındadır."],
        })

    if not report["checks"]:
        report["all_passed"] = False
        report["assumptions"].append("Denetlenecek tarih veya elkâb/hâtime alanı verilmedi.")
    return report


def main():
    ap = argparse.ArgumentParser(description="Ottoman Rik'a Dual-Calendar & Diplomatic Auditor")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_dt = sub.add_parser("date", help="Convert Hijri or Rûmî/Malî date to Gregorian + weekday")
    p_dt.add_argument("year", type=int)
    p_dt.add_argument("month", type=int, nargs="?")
    p_dt.add_argument("day", type=int, nargs="?", default=1)
    p_dt.add_argument("--calendar", choices=["hijri", "mali"], default="hijri")

    p_dd = sub.add_parser("dual-date", help="Cross-check paired Hijri and Rûmî/Malî dates on an Ottoman Rik'a document")
    p_dd.add_argument("--hijri", nargs=3, type=int, required=True, metavar=("Y", "M", "D"))
    p_dd.add_argument("--mali", nargs=3, type=int, required=True, metavar=("Y", "M", "D"))
    p_dd.add_argument("--tolerance", type=int, default=2, help="Allowed lunar-sighting day difference (default: 2)")
    p_dd.add_argument("--weekday", help="Optional weekday written on document")

    p_au = sub.add_parser("audit", help="Audit Rik'a document diplomatic & date JSON")
    p_au.add_argument("json_payload", nargs="?", default="-", help="JSON string, '-' for stdin, or @path/to/file.json")

    args = ap.parse_args()
    try:
        if args.cmd == "date":
            out = convert_date(args.year, args.month, args.day, cal=args.calendar)
            print(json.dumps(out, ensure_ascii=False, indent=2))
            return
        if args.cmd == "dual-date":
            out = check_dual_date(args.hijri, args.mali, tolerance_days=args.tolerance, stated_weekday=args.weekday)
            print(json.dumps(out, ensure_ascii=False, indent=2))
            sys.exit(0 if out["passed"] else 1)
        if args.cmd == "audit":
            raw = args.json_payload
            if raw == "-":
                raw = sys.stdin.read()
            elif raw.startswith("@"):
                with open(raw[1:], "r", encoding="utf-8") as f:
                    raw = f.read()
            out = audit_document(json.loads(raw))
            print(json.dumps(out, ensure_ascii=False, indent=2))
            sys.exit(0 if out["all_passed"] else 1)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        ap.error(str(exc))


if __name__ == "__main__":
    main()
