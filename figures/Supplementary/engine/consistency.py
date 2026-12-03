"""Checks that keep the names and years of the supplement in line, run before every build (build_all.py,
update_text.py) and by tests/test_supplement_consistency.py:

- the published name of each study (config.name, its figure folder: the names of the study folders, figure files,
  videos and the Supplementary Data folders) has the first author and year of the legend title, e.g.
  "(Atwell *et al.*, 2015)" -> 04_Atwell2015;
- the bibliography entry the legend cites (morpheusai_supp.bib) has that year;
- every video in Supp_Videos/data is named after its study.

Reads the panel.py files without importing them, so it needs no plotting packages.
"""
import ast
import glob
import os
import re
import unicodedata

import config
import sync_bib

TITLE_YEAR = re.compile(r"\(([^()]*?), (\d{4})\)\.?$")


def legends():
    """{key: LEGEND dict literal of its panel.py (title, cite)}."""
    out = {}
    for key in config.FOLDERS:
        tree = ast.parse(open(os.path.join(config.fig_dir(key), "panel.py"), encoding="utf-8").read())
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == "LEGEND" for t in node.targets):
                out[key] = {k.value: v.value for k, v in zip(node.value.keys, node.value.values)
                            if isinstance(k, ast.Constant) and isinstance(v, ast.Constant)}
    return out


def ascii_letters(s):
    return re.sub(r"[^A-Za-z]", "", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode())


def problems():
    """Everything that is out of line, as sentences; empty if all is well."""
    bib = sync_bib.entries(open(sync_bib.BIB, encoding="utf-8").read())
    out = []
    for key, leg in legends().items():
        m = TITLE_YEAR.search(leg.get("title", ""))
        if not m:
            out.append(f"{key}: legend title has no '(Author *et al.*, year)'")
            continue
        authors, year = m.group(1), m.group(2)
        first = ascii_letters(re.split(r"\*et al|&| and ", authors)[0])
        name = config.name(key)
        if name[3:] != first + year:
            out.append(f"{key}: published name {name} does not match the legend '{authors}, {year}' "
                       f"(expected {name[:3]}{first}{year}; rename its figure folder in config.FOLDERS)")
        cite = leg.get("cite")
        if cite not in bib:
            out.append(f"{key}: cite key {cite!r} is not in morpheusai_supp.bib (run sync_bib.py)")
        else:
            y = re.search(r"year\s*=\s*\{?(\d{4})", bib[cite][1])
            if not y or y.group(1) != year:
                out.append(f"{key}: morpheusai_supp.bib has {cite} in {y and y.group(1)}, the legend says {year}")
    data = os.path.join(config.SUPP, "Supp_Videos", "data")
    names = {config.name(k) for k in config.FOLDERS}
    for f in sorted(glob.glob(os.path.join(data, "Supplementary_Video_*"))):
        study = re.match(r"Supplementary_Video_(\d\d_[A-Za-z]+\d{4})", os.path.basename(f))
        if not study or study.group(1) not in names:
            out.append(f"Supp_Videos/data/{os.path.basename(f)} is not named after a study ({sorted(names)})")
    return out


def check():
    """Raise SystemExit with the list of problems, if any."""
    p = problems()
    if p:
        raise SystemExit("Supplement names and years are out of line:\n  " + "\n  ".join(p))
