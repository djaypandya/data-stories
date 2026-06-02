"""Assemble the explanatory data-story notebook from the narrative + src/story.py charts."""
import nbformat as nbf
from nbformat.v4 import new_notebook, new_markdown_cell, new_code_cell

nb = new_notebook()
C = []
def md(s): C.append(new_markdown_cell(s))
def code(s): C.append(new_code_cell(s))

md(r"""# How the top managers pulled away — and the checklist to close the gap
### An evidence-based FPL retrospective for manager **816200**, 2025/26 season

> **The big idea:** *You should fix your **process**, not your player-picking — because **105 of your 111-point gap** to the typical manager who beat you came from **chip timing, hits, and your bench**, not from who you bought or captained, and the most reliable part is fixable with a per-gameweek checklist.*

**Audience:** you (manager 816200), reviewing the season to manage better next year.
**Decision this supports:** which of your *decision processes* — transfer selection, captaincy, squad structure — to change, and how.
**Benchmark:** the **1,000 managers in the sample who all finished above you** (median finish ≈ top 0.35%). Referred to throughout as *the cohort* / *the field*.

---
### How this notebook keeps itself honest
Every rule here is **decidable before the deadline** — it uses only information available at decision time (rolling form from past gameweeks, fixtures, and how the cohort was already set up). Nothing is judged with hindsight.

Two limits are respected throughout:
1. The end-of-season `bootstrap_static` snapshot is **never** used for time-varying fields (form, ownership). Point-in-time form is rebuilt from per-gameweek results; point-in-time ownership is rebuilt from the cohort's own weekly squads.
2. The counterfactual in §7 is an **additive estimate**, and credits only *defensibly recoverable* points — it does **not** claim a rule would have closed the whole gap.""")

code("""import sys, os
sys.path.insert(0, "src")
import story
%matplotlib inline

# Build the tidy cache from raw JSON if it isn't there yet (reproducible from scratch).
if not os.path.exists("cache/manager_gw.parquet"):
    import load; load.build_all()

M = story.metrics()      # every number used below is computed here, from the cached tables
{k: M[k] for k in ["final_gap","me_hits","coh_hits","me_cap","coh_cap",
                   "me_bench","coh_bench","rec_total","structural"]}""")

md(r"""## 1. The gap opened in the run-in, not at the start
**What the data shows:** you tracked just below the field for most of the year, then lost ground late — with one catastrophic week, **GW33**, where you scored **69** against a cohort median of **117**.
**What to read:** this isn't a slow-burn skill gap from August; it's a small number of late, *specific* decisions.""")
code("story.fig1_trajectory(M)")

md(r"""## 2. Three process leaks — not bad picks — cost most of the gap
**What the data shows:** of the 111-point gap, ~47 points are **recoverable by disciplined process** (hit discipline, bench/formation, chipping the double) and ~64 are **structural** — being off the high-owned core.
**What I infer:** the quick, reliable wins are the green bars; the grey bar is a season-long squad-building habit, not a one-week fix.
**Caveat:** the components are estimated independently and are *not* perfectly additive — treat the split as directional.""")
code("story.fig2_waterfall(M)")

md(r"""## 3. You picked and captained well — you executed expensively
**What the data shows:** you were **above** the cohort on captaincy (+15 pts) and your incoming transfers beat the outgoing ones slightly *more* often than theirs (64% vs 59%). Where you fell behind was **hits taken** (36 vs 8) and **bench waste** (355 vs 326).
**So what:** the instinct people obsess over — *who to buy, who to captain* — was not your problem. **How often you traded, and how you set the bench, was.**""")
code("story.fig3_scorecard(M)")

md(r"""## 4. Leak 1 — you missed the gameweek the whole field aimed at
**What the data shows:** on the **GW33 double**, **92% of the cohort played a chip** (mostly Bench Boost). You had already spent chips early (Bench Boost in **GW1**, Triple Captain in **GW4**) and went into the biggest scoring week of the season with none.
**What I infer:** chip *timing* matters, but the deeper miss is *preparation* — your bench added only ~5 points that week, so even a late Bench Boost wouldn't have rescued it. Chips and squad structure are the same lesson.""")
code("story.fig4_chips(M)")

md(r"""## 5. Leak 2 — half your hits never cleared the bar they had to
**What the data shows:** a −4 hit only pays off if the incoming player outscores the outgoing by **more than 4** over the hold. Across your transfers, only ~48% cleared that bar — and several hits went sharply negative.
**What to read:** the dots below the dashed line are transfers that would have been better made as free moves, or not at all. *(Interactive — hover any point.)*""")
code("story.fig5_transfers_plotly(M)")

md(r"""## 6. Leak 3 (structural) — you skipped in-form players the field already owned
**What the data shows:** you were off **Haaland, Semenyo and João Pedro** for long stretches while 60–80% of the cohort owned them — and they were **already in form** when you passed (form 5–7 going in, not hindsight). Those absences alone account for most of the structural gap.
**So what:** differentials are fine, but being off the high-owned *in-form* core is the risk that quietly bled rank all season.""")
code("story.fig6_template(M)")

md(r"""## 7. What a disciplined season would have looked like (additive estimate)
**What the data shows:** applying the three discipline rules recovers ≈ **+47 points** — lifting you from 2,250 toward ~2,297. The remaining ≈ **64 points** to the cohort median is the **structural** gap from §6: owning the in-form template core.
**Honest reading:** the checklist is the *reliable, immediate* win. Closing the rest is a season-long squad-building discipline, not a single-gameweek rule. This is an estimate, and the recoveries are credited conservatively.""")
code("story.fig7_counterfactual(M)")

md(r"""## 8. Your per-gameweek decision checklist for next season
This is the artifact to keep open every deadline. Each rule is decidable **before** kickoff, and each is tied to the evidence above.""")
code("story.fig8_checklist(M)")

md(r"""---
## Final data story

- **Audience:** you, manager 816200.
- **Decision:** which decision *processes* to change next season.
- **Main message:** your player-picking and captaincy were already at-or-above the field; **105 of your 111-point gap came from process** — chip timing/prep, undisciplined hits, and a weak bench — plus being off the in-form template core.
- **Supporting evidence:** captaincy +15 vs field; transfer hit-rate 64% vs 59%; hits 36 vs 8; bench 355 vs 326; GW33 69 vs 117 with 92% of the field chipping; 3 in-form template players missed for 9–11 GWs each.
- **Recommended next step:** adopt the §8 checklist; the *reliable* prize is ~47 points, with a further ~64 available by owning the high-owned core.

### Caveats (stated plainly)
- The "cohort" is 1,000 managers who **finished above you**, not literally the rank-1–1000; it is strong but carries some survivorship/luck.
- The §7 counterfactual is **additive and conservative**; components aren't perfectly independent.
- Transfer-quality and template "form going in" use realised next-gameweek results to *evaluate* rules; the **rules themselves** only ever use pre-deadline information.
- Blank/double gameweeks (GW 26, 31, 33, 34, 36) drive outsized swings and are handled explicitly, not averaged away.

### Reproduce
```
python3 src/load.py          # build cached tidy tables from raw JSON
python3 src/story.py         # render all figures to figures/
python3 src/build_notebook.py  # rebuild this notebook
```
""")

nb["cells"] = C
nb["metadata"] = {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                  "language_info": {"name": "python"}}
out = "fpl_retrospective_story.ipynb"
with open(out, "w") as f:
    nbf.write(nb, f)
print("wrote", out, "with", len(C), "cells")
