"""The supplement names every study by first author and year as its legend does, cites the year the legend gives,
and describes the single-type criteria of studies without a published model as the paper's Methods do."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "figures" / "Supplementary" / "engine"))

import config  # noqa: E402
import consistency  # noqa: E402
import supp_extras  # noqa: E402
import sync_bib  # noqa: E402


class SupplementConsistencyTest(unittest.TestCase):
    def test_names_years_and_videos_agree(self):
        self.assertEqual(consistency.problems(), [])

    def test_published_names_are_the_figure_folders(self):
        self.assertEqual(config.name("04_Atwell2025"), "04_Atwell2015")
        for key in config.FOLDERS:
            self.assertTrue((ROOT / "figures" / "Supplementary" / ("Supp_Fig_" + config.name(key))).is_dir(), key)

    def test_bibliography_is_generated_from_the_paper(self):
        text = Path(sync_bib.BIB).read_text(encoding="utf-8")
        self.assertTrue(text.startswith(sync_bib.HEADER), "morpheusai_supp.bib was edited by hand; run sync_bib.py")
        self.assertEqual(sorted(sync_bib.entries(text)), sorted(set(sync_bib.cited())))

    def test_table_caption_matches_the_criteria(self):
        crit = {c["paper_stems"][0]: c
                for c in json.loads((ROOT / supp_extras.CRITERIA).read_text(encoding="utf-8"))["criteria"]}
        crit = {k: crit[k] for k in config.RUNS}
        caption = supp_extras.plain_caption(crit)
        self.assertNotIn("qualitative criteria only", caption)
        self.assertIn("all criteria carry equal weight", caption)


if __name__ == "__main__":
    unittest.main()
