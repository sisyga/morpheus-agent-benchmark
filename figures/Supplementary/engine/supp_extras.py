"""Supplementary Table 1 (the scorer's criteria and weights for every study, a data file: .xlsx and .csv; its legend
goes into the PDF) and Supplementary Note 1 (the agent prompt) for the supplementary PDF, generated from the
repository and the benchmark run:

- the criteria come from biological_scoring_criteria.json (version 7, exported from Biological_scoring_criteria_v7.xlsx);
  given the benchmark directory, its SHA-256 must match the criteria hash in the scorer's folder name
  (biological_scores/scorer-...__criteria-v7-<first 12 hex digits>), i.e. the file that scored the shown runs;
- the prompt is the saved subject_prompt.txt of the shown run of NOTE_KEY, verbatim, plus the <available_resources>
  block of every setup (the shown run's own, and one run of the same study in each other setup). build() copies these files into <out>/NOTE_DIR.
"""
import csv
import glob
import hashlib
import json
import os
import re
import shutil

import config
import legend

CRITERIA = "biological_scoring_criteria.json"
TABLE_NAME = "Supplementary_Table_1"  # the data files of the table
NOTE_KEY = "13_Mole2026"  # the main text's example study
NOTE_DIR = "Supplementary_Note_1"
MODES = ["python_web", "morpheus_cli", "morpheus_cli_docs", "morpheus_skill", "morpheus_mcp"]
TEX_SPECIAL = {"\\": r"\textbackslash{}", "{": r"\{", "}": r"\}", "$": r"\$", "&": r"\&", "#": r"\#",
               "^": r"\^{}", "_": r"\_", "%": r"\%", "~": r"\textasciitilde{}"}


def tex(s):
    """Plain text (criteria are quoted verbatim) escaped for LaTeX; Unicode symbols as in the legends."""
    return "".join(TEX_SPECIAL.get(c) or (legend.TEX_CHARS.get(c, c) if ord(c) > 127 else c) for c in s)


def load_criteria(repo, runs=None):
    """{study key: criterion} in config.RUNS order; with runs, checks that this file scored the benchmark."""
    path = os.path.join(repo, CRITERIA)
    raw = open(path, "rb").read()
    d = json.loads(raw)
    if runs:
        digest = hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest()  # as committed (LF), on any checkout
        tags = [m.group(2) for p in glob.glob(os.path.join(runs, "biological_scores", "*"))
                if (m := re.search(r"criteria-v(\d+)-([0-9a-f]{12})$", os.path.basename(p)))]
        if not any(digest.startswith(t) for t in tags):
            raise RuntimeError(f"{CRITERIA} (sha256 {digest[:12]}) did not score {runs} (criteria hashes: {tags})")
    by_stem = {c["paper_stems"][0]: c for c in d["criteria"]}
    missing = [k for k in config.RUNS if k not in by_stem]
    if missing:
        raise RuntimeError(f"{CRITERIA} has no criteria for {missing}")
    return d["version"], {k: by_stem[k] for k in config.RUNS}


def table_caption(crit):
    """Legend of Supplementary Table 1 in LaTeX, as in the supplement before the table became a data file."""
    balanced = all(sum(c["weight"] for c in v["clauses"] if c["kind"] == "qualitative")
                   == sum(c["weight"] for c in v["clauses"] if c["kind"] == "numeric")
                   for v in crit.values() if {c["kind"] for c in v["clauses"]} == {"qualitative", "numeric"})
    qual_only = [n for n, v in enumerate(crit.values(), start=1) if {c["kind"] for c in v["clauses"]} == {"qualitative"}]
    # the target is criteria.target, which only the scorer gets (src/benchmark/biological-scoring.ts); the agent's
    # prompt had its own, longer target text (benchmark_focus/<key>.txt, in Supplementary Note 1)
    caption = (r"\textbf{Scoring criteria and weights.} For each study, the target and the criteria given to the "
               "LLM scorer. The agents saw neither; their prompt described the target in more detail "
               r"(Supplementary Note~1). A run scores the summed weight of the criteria it meets, divided by the "
               "study's total weight.")
    if balanced:
        caption += " Where a study has qualitative and numeric criteria, both types carry the same total weight."
    if qual_only:  # the criteria file files them all as "qualitative", though many set numeric thresholds
        studies = (f"{qual_only[0]}--{qual_only[-1]}" if qual_only == list(range(qual_only[0], qual_only[-1] + 1))
                   else ", ".join(map(str, qual_only)))
        caption += (f" For studies {studies}, which report no model output to compare against, all criteria carry "
                    "equal weight and form a single type (Type, \\textit{combined}); they combine spatial target "
                    "patterns with numeric thresholds.")
    return caption


def plain_caption(crit):
    """table_caption as plain text (for the .xlsx)."""
    c = re.sub(r"\\text(?:bf|it)\{([^}]*)\}", r"\1", table_caption(crit))
    return c.replace("~", " ").replace("--", "–")


def criteria_rows(crit):
    """One row per criterion: study number (= Supplementary Fig.), study, scorer target, criterion, type, weight."""
    rows = []
    for n, (key, v) in enumerate(crit.items(), start=1):
        authors, year = study_name(key, latex=False)
        single = len({c["kind"] for c in v["clauses"]}) == 1  # one equal-weight type (table_caption)
        for c in v["clauses"]:
            rows.append({"Study": n, "Reference": f"{authors} ({year})", "Target": v["target"],
                         "Criterion": c["description"], "Type": "combined" if single else c["kind"],
                         "Weight": c["weight"]})
    return rows


def write_table(out, version, crit):
    """Supplementary Table 1 as data files: <out>/TABLE_NAME.csv (one header row, UTF-8) and .xlsx (title and legend
    above the header). Returns the paths."""
    rows = criteria_rows(crit)
    csv_path, xlsx_path = (os.path.join(out, TABLE_NAME + ext) for ext in (".csv", ".xlsx"))
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font
    caption = plain_caption(crit)
    wb = Workbook()
    ws = wb.active
    ws.title = "Supplementary Table 1"
    ws.append([f"Supplementary Table 1. {caption}"])
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(rows[0]))
    ws["A1"].alignment = Alignment(wrap_text=True, vertical="top")
    ws.row_dimensions[1].height = 75
    ws.append([])
    ws.append(list(rows[0]))
    for cell in ws[3]:
        cell.font = Font(bold=True)
    for r in rows:
        ws.append(list(r.values()))
    for col, width in zip("ABCDEF", (7, 24, 60, 70, 12, 8)):
        ws.column_dimensions[col].width = width
    for row in ws.iter_rows(min_row=4):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "A4"
    wb.properties.title = "Supplementary Table 1"
    wb.save(xlsx_path)
    return csv_path, xlsx_path


def table_legend(crit):
    """Legend of Supplementary Table 1 for the PDF (the table itself is a data file: more than 50 rows)."""
    return "\n".join([r"\clearpage", r"\refstepcounter{table}\label{tab:criteria}",
                      # as a paragraph in the figure-legend style (revtex: small type, "Supplementary Fig. 1." label)
                      r"{\small\noindent Supplementary Table~\thetable. %s\par}" % table_caption(crit), ""])


def study_name(key, latex=True):
    """(authors, year) from the panel module's legend title ('... (Atwell *et al.*, 2015).'), authors in LaTeX
    (or as plain text)."""
    import build_all
    title = build_all.panel_module(key).LEGEND["title"]
    m = re.search(r"\(([^()]*?), (\d{4})\)\.?$", title)
    return (legend._tex(m.group(1)) if latex else m.group(1).replace("*", "")), m.group(2)


def legend_cite(key):
    import build_all
    k = build_all.panel_module(key).LEGEND.get("cite")
    return r"\cite{%s}" % k if k else ""


def collect_prompts(runs, out):
    """Copy the shown NOTE_KEY run's subject_prompt.txt and the <available_resources> block of every setup (the
    shown run's own, one run of the same study for the others) into <out>/NOTE_DIR; returns the folder."""
    dst = os.path.join(out, NOTE_DIR)
    os.makedirs(dst, exist_ok=True)
    run, mode = config.RUNS[NOTE_KEY][:2]
    shutil.copyfile(os.path.join(runs, run, "subject_prompt.txt"), os.path.join(dst, f"prompt_{mode}.txt"))
    sources = [f"prompt_{mode}.txt: {run}/subject_prompt.txt"]
    for m in MODES:
        cands = [os.path.join(runs, run)] if m == mode else sorted(
            p for p in glob.glob(os.path.join(runs, f"*_{NOTE_KEY}__{m}__rep*"))
            if os.path.isfile(os.path.join(p, "subject_prompt.txt")))
        if not cands:
            raise RuntimeError(f"no {NOTE_KEY} run in setup {m} with subject_prompt.txt in {runs}")
        text = open(os.path.join(cands[0], "subject_prompt.txt"), encoding="utf-8").read()
        block = re.search(r"<available_resources>.*?</available_resources>", text, re.S)
        with open(os.path.join(dst, f"resources_{m}.txt"), "w", encoding="utf-8") as f:
            f.write(block.group(0) + "\n")
        sources.append(f"resources_{m}.txt: {os.path.basename(cands[0])}/subject_prompt.txt")
    with open(os.path.join(dst, "sources.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(sources) + "\n")
    return dst


def prompt_note(out):
    """Supplementary Note 1 from <out>/NOTE_DIR (made by collect_prompts)."""
    run, mode, rep = config.RUNS[NOTE_KEY][:3]
    num, name = config.SETUP[mode]
    n_fig = list(config.RUNS).index(NOTE_KEY) + 1
    listing = r"\lstinputlisting[style=prompt]{%s/%s}"
    parts = [
        r"\clearpage",
        r"\section*{Supplementary Note 1: Agent prompt}",
        # the main-text panel is fixed (Fig. 2e ii-iv of the paper shows the Mole run); the supplementary number is computed
        ("Each agent received one prompt, which depended on the study and the setup. Below are the complete prompt "
         f"of the run on {study_name(NOTE_KEY)[0]}{legend_cite(NOTE_KEY)} shown in Fig.~2e\\,ii--iv of the main "
         f"text and in Supplementary Fig.~{n_fig} (setup {num}, {name}), followed by the resources block of each "
         "setup, all copied from the prompts the runs saved. When the agent started, the benchmark replaced the "
         "placeholders in double braces with the run's start and cutoff times."),
        "",
        r"\medskip\noindent\textbf{Complete prompt, setup %d (%s)}" % (num, name),
        listing % (NOTE_DIR, f"prompt_{mode}.txt"),
    ]
    for m in MODES:
        k, nm = config.SETUP[m]
        parts += [r"\medskip\noindent\textbf{Resources block, setup %d (%s)}" % (k, nm),
                  listing % (NOTE_DIR, f"resources_{m}.txt")]
    return "\n".join(parts + [""])


PREAMBLE = r"""\usepackage{array}
\usepackage{booktabs}
\usepackage{listings}
\lstdefinestyle{prompt}{basicstyle=\ttfamily\scriptsize, breaklines=true, columns=fullflexible, keepspaces=true,
  frame=single, framesep=4pt, xleftmargin=4pt, xrightmargin=4pt, aboveskip=4pt, belowskip=8pt}
\newlength{\critW}\newlength{\typeW}\newlength{\wtW}
\renewcommand{\tablename}{Supplementary Table}
\renewcommand{\thetable}{\arabic{table}}
"""


def build(out, repo, runs=None, note_runs=None):
    """Supplementary Table 1 as data files (write_table) and the LaTeX of its legend and of Note 1; Note 1 is left
    out if no prompts are available (no runs and no NOTE_DIR in out). runs: folder with biological_scores/ (criteria
    check); note_runs: folder with the runs whose subject_prompt.txt the note quotes (default runs). Returns
    ({"table": legend, "note": note or None}, notes for the log)."""
    version, crit = load_criteria(repo, runs)
    blocks, log = {"table": table_legend(crit), "note": None}, []
    log += [f"Supplementary Table 1: {p}" for p in write_table(out, version, crit)]
    if note_runs or runs:
        try:
            collect_prompts(note_runs or runs, out)
        except (OSError, RuntimeError) as e:
            log.append(f"Supplementary Note 1: prompts not collected ({e})")
    if os.path.isdir(os.path.join(out, NOTE_DIR)):
        blocks["note"] = prompt_note(out)
    else:
        log.append("Supplementary Note 1 skipped: no prompts (pass the benchmark directory)")
    return blocks, log
