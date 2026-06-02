# FPL Retrospective — a data story for manager 816200 (2025/26)

An evidence-based, point-in-time retrospective answering: **how did the 1,000 managers
who finished above me make better decisions, and what process should I change?**

The headline finding: ~105 of the 111-point gap to the cohort median came from
**process** (chip timing/prep, undisciplined hits, weak bench, being off the in-form
template core) — **not** from player-picking or captaincy, which were already at/above
the field. The deliverable ends with a per-gameweek decision checklist.

## Output
- **`fpl_retrospective_story.ipynb`** — the explanatory data story (run top to bottom).

## How it stays honest
- No end-of-season snapshot is used for time-varying fields. Point-in-time **form** is
  rebuilt from per-gameweek results; point-in-time **ownership** from the cohort's own
  weekly squads.
- Every rule is **decidable before the deadline**.
- The counterfactual is an **additive, conservative** estimate — it credits only
  defensibly recoverable points and never claims a rule closes the whole gap.

## Reproduce
```bash
python3 src/load.py            # raw JSON -> tidy cached parquet tables (cache/)
python3 src/story.py           # render all figures to figures/
python3 src/build_notebook.py  # assemble the notebook
# execute it:
python3 -c "import nbformat;from nbclient import NotebookClient;\
nb=nbformat.read('fpl_retrospective_story.ipynb',4);\
NotebookClient(nb,kernel_name='python3').execute();\
nbformat.write(nb,'fpl_retrospective_story.ipynb')"
```

## Layout
```
src/load.py            JSON -> parquet loader (no hard-coded column assumptions)
src/explore.py         exploratory scan (messy thinking; not the final story)
src/verify.py          checks the 3 load-bearing claims
src/counterfactual.py  the honest additive recovery calc
src/story.py           compute layer (metrics()) + decluttered explanatory charts
src/build_notebook.py  assembles the narrative notebook
cache/                 cached tidy tables (gitignorable; rebuilt by load.py)
figures/               rendered PNGs
```

## Data source
`/Users/djay/Documents/fpl-retrospective-codex-starter/data/raw/` — 1,001 managers ×
38 GWs of history/picks/transfers/chips, per-gameweek player results (`gw_live`),
`fixtures.json` (FDR), and `bootstrap_static` (player id map only).
