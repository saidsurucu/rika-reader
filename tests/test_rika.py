"""Run from the rika-paleography skill directory: python3 -B -m unittest discover -s tests -v"""

import importlib.util
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts import rika_date_and_doc_audit as audit
from scripts import rika_lexicon as lex

try:
    from PIL import Image
    from scripts import rika_image_prep as prep
except ModuleNotFoundError as exc:
    if exc.name != "PIL":
        raise
    Image = None

ROOT = Path(__file__).resolve().parents[1]


class RikaDatesAndDiplomatics(unittest.TestCase):
    def test_guide_json_examples(self):
        guide = next((ROOT / "references").glob("04_*.md")).read_text(encoding="utf-8")
        blocks = re.findall(r"```json\n(.*?)\n```", guide, re.S)
        self.assertGreaterEqual(len(blocks), 4)
        for block in blocks:
            payload = json.loads(block)
            res = audit.audit_document(payload)
            self.assertTrue(res["all_passed"], res)
            if "hatime" in payload:
                self.assertFalse(audit.audit_document({**payload, "hatime": "uyumsuz"})["all_passed"])

    def test_invalid_date_inputs_are_not_coerced_or_completed(self):
        for value in (None, "123", {}, [], [1320], [1320, 10], [1320, 10, 5, 0],
                      [1320, 10, None], [1320, 10, True], [1320, 10, 5.9], ["1320", 10, 5]):
            for extra in ({}, {"mali": [1318, 12, 23]}):
                with self.subTest(value=value, extra=extra), self.assertRaises(ValueError):
                    audit.audit_document({"hijri": value, **extra})
        for tol in (-1, False, 1.2, "2"):
            with self.subTest(tol=tol), self.assertRaises(ValueError):
                audit.check_dual_date([1320, 10, 5], [1318, 12, 23], tolerance_days=tol)
        mismatch = audit.check_dual_date([1320, 10, 4], [1318, 12, 23], tolerance_days=0)
        self.assertFalse(mismatch["passed"])
        self.assertTrue(mismatch["diagnostics"])

    def test_weekday_checks_whole_names_on_single_and_paired_dates(self):
        for dates in ({"hijri": [1320, 10, 5]}, {"mali": [1318, 12, 23]},
                      {"hijri": [1320, 10, 5], "mali": [1318, 12, 23]}):
            for day, ok in [("Pazar", False), ("Pazartesi", True), ("  PAZARTESİ ", True),
                            ("یوم الاثنین", True), ("الاثنین", True), ("یوم", False)]:
                with self.subTest(day=day, dates=dates):
                    result = audit.audit_document({**dates, "weekday": day})
                    self.assertEqual(result["all_passed"], ok)
                    self.assertEqual(result["checks"][0]["weekday_match"], ok)
        saturday = audit.audit_document({"mali": [1318, 12, 28], "weekday": "Cuma"})
        self.assertFalse(saturday["all_passed"])

    def test_rank_markers_and_closing_formulas(self):
        for item in lex.search_lexicon(genre_q="elkab"):
            for key in ("latin", "ottoman"):
                res = audit.audit_document({"recipient_rank": item["rank"], "elkab": item[key]})
                self.assertTrue(res["all_passed"], res)
        for rank, text in [("vezir_musir", "Fehâmetlü Devletlü Efendim Hazretleri"),
                           ("ula_sani", "سعادتلو افندم حضرتلری"),
                           ("seyhulislam", "Semâhatlü Efendim Hazretleri"),
                           ("kazasker", "دولتلو سماحتلو افندم حضرتلری"),
                           ("bala", "atûfetlünün")]:
            self.assertFalse(audit.audit_document({"recipient_rank": rank, "elkab": text})["all_passed"])
        for genre, text, ok in [
            ("tezkire", "ol bâbda irâde efendimindir", True),
            ("tezkire", "اول بابده امر و اراده افندم حضرتلرینکدر", True),
            ("irade", "اراده", False),
            ("irade", "Ol bâbda emr ü fermân hazret-i veliyyü’l-emrindir.", True),
            ("arzuhal", "ol bâbda emr ü fermân hazret-i men-lehü'l-emrindir", True),
        ]:
            with self.subTest(text=text):
                self.assertEqual(audit.audit_document({"genre": genre, "hatime": text})["all_passed"], ok)

    def test_audit_discloses_limits(self):
        report = audit.audit_document({"mali": [1342, 1, 1], "genre": "telgraf", "hatime": "..."})
        self.assertIn("hatime", " ".join(report["assumptions"]))
        self.assertIn(audit.convert_date(1342, 1, 1, "mali")["note"], report["assumptions"])

    def test_dual_date_sync_and_misread_diagnostics(self):
        ok = audit.check_dual_date([1320, 10, 5], [1318, 12, 23])
        self.assertTrue(ok["passed"])
        self.assertEqual(abs(ok["delta_days_hijri_minus_mali"]), 0)

        # Simulate misreading را (Rebiulevvel=3) as ذا (Zilkade=11) -> ~236 days delta
        month_swap = audit.check_dual_date([1305, 11, 14], [1303, 11, 18])
        self.assertFalse(month_swap["passed"])
        self.assertTrue(any("8 kamerî ay" in d for d in month_swap["diagnostics"]))

        # Simulate misreading ٠ (0) as ٥ (5) in day 10 vs 15 -> 5 days delta
        five_zero = audit.check_dual_date([1320, 10, 10], [1318, 12, 23])
        self.assertFalse(five_zero["passed"])
        self.assertTrue(any("٥" in d for d in five_zero["diagnostics"]))

    def test_takvimi_garbi_boundaries(self):
        self.assertEqual(audit.convert_date(1332, 2, 15, cal="mali")["gregorian_approx"], "1917-02-28")
        self.assertEqual(audit.convert_date(1333, 3, 1, cal="mali")["gregorian_approx"], "1917-03-01")
        self.assertEqual(audit.convert_date(1334, 1, 1, cal="mali")["gregorian_approx"], "1918-01-01")
        for bad in [(1332, 2, 16, "mali"), (1333, 1, 1, "mali"), (1445, 2, 30, "hijri")]:
            with self.assertRaises(ValueError):
                audit.convert_date(*bad)

    def test_elkab_rank_and_cli_exit_codes(self):
        bad_rank = audit.audit_document({
            "genre": "tezkire", "elkab": "فتوتلو بک", "recipient_rank": "sadrazam"
        })
        self.assertFalse(bad_rank["all_passed"])
        self.assertFalse(audit.audit_document({})["all_passed"])

        cmd = [sys.executable, "-B", str(ROOT / "scripts/rika_date_and_doc_audit.py"), "audit"]
        for payload, code in [
            ('{"genre":"tezkire","elkab":"عطوفتلو افندم حضرتلری","recipient_rank":"bala"}', 0),
            ('{"genre":"tezkire","elkab":"فتوتلو","recipient_rank":"sadrazam"}', 1),
            ('{"genre":"unknown_genre"}', 2),
            ('{"hijri":null}', 2),
            ('{"mali":[1318,12,23],"weekday":true}', 2),
            ('{"hijri":[9999999,1,1]}', 2),
            ('{"hijri":[1320,10,5],"mali":[1318,12,23],"tolerance_days":-1}', 2),
        ]:
            proc = subprocess.run(cmd, input=payload, text=True, capture_output=True)
            self.assertEqual(proc.returncode, code, proc.stderr)
            self.assertNotIn("Traceback", proc.stderr)

    def test_date_cli_marks_inferred_year_and_month_start(self):
        cmd = [sys.executable, "-B", str(ROOT / "scripts/rika_date_and_doc_audit.py"), "date", "--calendar", "mali"]
        for ymd, expected in [(["1332"], "1916-03-14"), (["1334", "2"], "1918-02-01"),
                              (["1334", "2", "1"], "1918-02-01")]:
            out = json.loads(subprocess.check_output(cmd + ymd, text=True))
            self.assertEqual(out["gregorian_approx"], expected)
            self.assertEqual("assumption" in out, len(ymd) < 3)


class RikaLexiconAndLint(unittest.TestCase):
    def test_rumi_months_match_the_calendar(self):
        for number, name in audit.RUMI_MONTHS.items():
            with self.subTest(month=name):
                entry = lex.search_lexicon(text_q=name, genre_q="tarih")[0]
                self.assertEqual(entry["month"], number)
                self.assertEqual(lex.search_lexicon(text_q=entry["ottoman"])[0]["month"], number)
        self.assertEqual(lex.search_lexicon(text_q="کانون اول")[0]["month"], 12)
        self.assertEqual(lex.search_lexicon(text_q="\u0643انون اول")[0]["month"], 12)

    def test_lookup_variants_and_genre_coverage(self):
        self.assertEqual(lex.search_lexicon(rasm_q="مــعروض چـاکر"), lex.search_lexicon(rasm_q="معروض چاکر"))
        self.assertTrue(lex.search_lexicon(text_q="صدارتپناهیلری"))
        self.assertEqual(lex.search_lexicon(elkab_q="سعادتلو افندم")[0]["rank"], "ula_sani")
        self.assertEqual(lex.search_lexicon(elkab_q="saâdetlü efendim")[0]["rank"], "ula_sani")
        for genre in audit.VALID_GENRES:
            self.assertIn(genre, lex.GENRES)
            self.assertTrue(lex.search_lexicon(genre_q=genre), genre)
        self.assertTrue(lex.search_lexicon(genre_q="temessuk", rasm_q="باعث تحریر تمسک"))
        self.assertTrue(lex.lint_ottoman_unicode(str(lex.LEXICON))["passed"])

    def test_rasm_elkab_and_lint(self):
        self.assertTrue(any("çâker" in m["latin"] for m in lex.search_lexicon(rasm_q="معروض حاکر")))
        self.assertTrue(any("varaka-i sahîha" in m["latin"] for m in lex.search_lexicon(rasm_q="ورقه صحیحه")))
        self.assertEqual(lex.search_lexicon(elkab_q="bala")[0]["rank"], "bala")
        self.assertEqual(lex.search_lexicon(sigil_q="ذا")[0]["ottoman"], "ذی القعده")
        self.assertEqual(lex.lint_ottoman_unicode("مكتوب في ۵")["violation_count"], 3)
        self.assertTrue(lex.lint_ottoman_unicode("مکتوب فی ٥")["passed"])

    def test_all_plates_links_and_markdown_unicode(self):
        plates = sorted((ROOT / "resources" / "plates").glob("plate_*.png"))
        self.assertEqual(len(plates), 14)
        if Image:
            for p in plates:
                with Image.open(p) as im:
                    im.verify()
        md_files = [p for p in [ROOT / "SKILL.md", ROOT / "README.md"] if p.exists()] + sorted((ROOT / "references").glob("*.md"))
        for md in md_files:
            txt = md.read_text(encoding="utf-8")
            res = lex.lint_ottoman_unicode(txt)
            self.assertEqual(res["violation_count"], 0, f"{md.name}: {res}")
            for _, target in re.findall(r"\[([^\]]+)\]\(([^)]+)\)", txt):
                if not target.startswith(("http://", "https://", "#")):
                    self.assertTrue((md.parent / target).exists(), f"Broken link in {md.name}: {target}")


@unittest.skipUnless(Image, "Pillow required for image tests")
class RikaScans(unittest.TestCase):
    def test_crop_before_clockwise_rotation(self):
        page = Image.new("RGB", (120, 80), "white")
        page.paste("black", (0, 0, 20, 20))
        for angle in (90, 45, -45):
            with self.subTest(angle=angle), TemporaryDirectory() as tmp:
                path = Path(tmp) / "crop.png"
                report = prep.make_crop(page, str(path), "0,0,50,50", upscale=1, rotate=angle)
                with Image.open(path) as result:
                    self.assertEqual(report["size"], list(result.size))
                    if angle == 90:
                        self.assertEqual(result.size, (40, 60))
                        self.assertEqual(result.getpixel((39, 0)), (0, 0, 0))
                    else:
                        self.assertGreater(result.width, 60)
                        self.assertEqual(result.getpixel((0, 0)), (255, 255, 255))
                        self.assertEqual(result.getextrema()[0], (0, 255))

    def _check_multipage(self, ext, expected_size):
        with TemporaryDirectory() as tmp:
            pages = [Image.new("RGB", (72, 36), color) for color in ("white", "black")]
            path = Path(tmp) / f"scan.{ext}"
            pages[0].save(path, save_all=True, append_images=pages[1:])
            second = prep.load_page_image(path, page=1, dpi=144)
            self.assertEqual(second.size, expected_size)
            self.assertEqual(second.getpixel((0, 0)), (0, 0, 0))
            with self.assertRaises(ValueError):
                prep.load_page_image(path, page=2)

    def test_multipage_tiff(self):
        self._check_multipage("tiff", (72, 36))

    @unittest.skipUnless(importlib.util.find_spec("pymupdf"), "PyMuPDF required for PDF tests")
    def test_multipage_pdf(self):
        self._check_multipage("pdf", (144, 72))

    def test_16bit_tiff(self):
        with TemporaryDirectory() as tmp:
            img16 = Image.new("I;16", (200, 100), 50000)
            img16.putpixel((10, 10), 1000)
            path = Path(tmp) / "scan.tif"
            img16.save(path)
            self.assertEqual(prep.load_page_image(path).getextrema()[0], (0, 255))

    def test_image_cli_rotates_only_the_selected_crop(self):
        with TemporaryDirectory() as tmp:
            page = Image.new("RGB", (200, 100), "white")
            page.paste("black", (110, 0, 200, 100))
            path = Path(tmp) / "page.png"
            page.save(path)
            cmd = [sys.executable, "-B", str(ROOT / "scripts/rika_image_prep.py"), str(path),
                   "--out-dir", tmp, "--mode", "crop", "--box", "0,0,50,100", "--upscale", "2", "--raw", "--rotate"]
            run = subprocess.run(cmd + ["-45"], text=True, capture_output=True, check=True)
            meta = json.loads(run.stdout)["folios"][0]["outputs"][0]
            self.assertEqual(meta["rotate_deg"], -45)
            self.assertGreater(meta["size"][0], 280)
            with Image.open(meta["output"]) as crop:
                self.assertEqual(crop.getextrema()[0], (255, 255))
            bad = subprocess.run(cmd + ["nan"], text=True, capture_output=True)
            self.assertEqual(bad.returncode, 2)
            self.assertNotIn("Traceback", bad.stderr)
