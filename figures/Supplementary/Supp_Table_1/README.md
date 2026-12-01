# Supplementary Table 1: scoring criteria and weights

For each study, the target given to the LLM scorer and its weighted criteria, quoted from
`biological_scoring_criteria.json` (version 7) at the repository root, the file the benchmark's scorer used.

## Build

```bash
python figures/Supplementary/Supp_Table_1/build.py
```

writes the table as data files, `build/Supplementary_Table_1.xlsx` (title and legend above the header) and `.csv`
(one row per criterion: study number as the Supplementary Figures, reference, scorer target, criterion, type,
weight), and the legend alone as `build/Supplementary_Information_Table_1.tex` and `.pdf`
(`../engine/supp_extras.py`, `write_table`, `table_legend`). The table has more than 50 rows, so the journal takes
it as a data file; the supplementary PDF holds its legend.

## Contents

- `data/biological_scores/<scorer folder>/README.md`: stands in for the scorer folder of the benchmark run. Its
  name (`scorer-v8__gpt-6-luna__high__criteria-v7-d1ebdab0ba34`) holds the first 12 hex digits of the SHA-256 of
  the criteria file that scored the runs; the build stops if `biological_scoring_criteria.json` does not match.
