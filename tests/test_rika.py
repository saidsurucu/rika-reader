"""Run from the rika-paleography skill directory: python3 -B -m unittest discover -s tests -v"""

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
            res = audit.audit_document(json.loads(block))
            self.assertTrue(res["all_passed"], res)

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
        ]:
            proc = subprocess.run(cmd, input=payload, text=True, capture_output=True)
            self.assertEqual(proc.returncode, code, proc.stderr)


class RikaLexiconAndLint(unittest.TestCase):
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
    def test_rotated_derkenar_crop_and_16bit(self):
        with TemporaryDirectory() as tmp:
            img16 = Image.new("I;16", (200, 100), 50000)
            img16.putpixel((10, 10), 1000)
            self.assertEqual(prep._normalize_high_bitdepth(img16).getextrema(), (0, 255))

            page = Image.new("RGB", (200, 100), "white")
            out_crop = Path(tmp) / "derkenar_rot90.png"
            meta = prep.make_crop(page, str(out_crop), "0,0,50,100", upscale=2.0, rotate=90)
            # 100x100 square rotated 90 -> 200x200
            self.assertEqual(meta["rotate_deg"], 90)
            self.assertEqual(meta["size"], [200, 200])
