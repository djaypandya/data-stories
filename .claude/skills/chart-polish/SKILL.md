---
name: chart-polish
description: Use this skill after data-story charts have been generated, or before a data story is delivered, to review and refine charts so they look professional, polished, and publication-ready. It is especially useful for fixing visual clutter, gridlines, overlapping annotations, weak hierarchy, poor spacing, export quality, and chart-code defaults that make outputs look unfinished.
---

# Chart Polish Skill

## Purpose

Use this skill as a **post-processing editorial pass** for data-story charts.

The goal is not to discover a new story. The goal is to take charts that already communicate a message and make them look like they have been reviewed by a careful data visualisation editor before they are shown to a stakeholder.

This skill should be used after a storytelling-with-data process has produced draft charts, or whenever the user says the charts look rough, cluttered, unprofessional, hard to read, or visually inconsistent.

## First principles

A polished chart has four jobs:

1. **Preserve the truth**: do not distort the data, scales, uncertainty, or original claim.
2. **Clarify the message**: make the intended takeaway easy to notice quickly.
3. **Reduce friction**: remove visual noise, overlapping elements, unnecessary gridlines, duplicate labels, and awkward spacing.
4. **Create trust**: make the chart look deliberate, consistent, and professional.

Post-processing is therefore an editing process. Treat every element as guilty until it proves useful.

## Non-negotiable behaviour

- Do not jump straight into code changes.
- Do not manually edit exported PNG files as the primary fix.
- Do not change the story, metric definitions, filters, or data transformations unless the user explicitly asks.
- Do not add decorative styling that makes the chart prettier but less clear.
- Do not use more colours just to make the chart feel lively.
- Do not rely on global plotting defaults if they cause chart-specific problems.
- Do not claim a chart is polished unless you have inspected the rendered output or clearly state that visual inspection was not possible.

## Inputs to inspect

Before editing, inspect as many of these as are available:

- The story notebook, report, README, or slide outline.
- The chart source code.
- The rendered chart files, such as PNG, SVG, PDF, or HTML.
- The data source or cached tables only when needed to understand chart constraints.
- Any user feedback about what looks unprofessional.

For this repository pattern, start with:

- `README.md` for the story objective and reproduction commands.
- `src/story.py` for the chart source code.
- `figures/` for rendered outputs.
- `fpl_retrospective_story.ipynb` for narrative context if it contains content.

## Workflow

### Step 1: Preserve the communication intent

Read the narrative context before changing visuals.

Create a short chart-intent table:

| Figure | Intended takeaway | Audience decision | Chart type | Source code location |
|---|---|---|---|---|

If the intended takeaway is unclear, ask the user one focused question. Otherwise make a reasonable assumption and write it down.

### Step 2: Inventory every chart

List every chart file and identify its generating function or source block.

For each chart, record:

- File name.
- Chart type.
- Main message.
- Whether the visual supports that message.
- Obvious defects.
- Whether the fix is code-level, data-level, or export-level.

### Step 3: Inspect the rendered charts

Inspect the actual image output, not just the code.

Use this review checklist for each chart:

#### Message hierarchy

- The title states the takeaway, not just the topic.
- The subtitle provides scope, units, and comparison group where useful.
- The most important visual element is the most visually prominent element.
- Context is muted. The main evidence is highlighted.

#### Gridlines and reference lines

- Gridlines are present only when they help the reader estimate values.
- Gridlines sit behind marks, labels, and annotations.
- Gridlines do not cross through important text, markers, annotations, or dense areas.
- Vertical gridlines are removed unless they are genuinely useful.
- Bar charts usually use only faint value-axis gridlines, or no gridlines if direct labels are present.
- Text-heavy charts, checklist charts, and scorecards usually have no gridlines.
- Reference lines are labelled directly and have a clear reason to exist.

#### Labels and annotations

- Labels do not overlap marks, gridlines, axes, or other labels.
- Labels are close enough to the thing they explain.
- Annotation arrows are short, clean, and do not cross important data.
- Direct labels replace legends where possible.
- Units are clear.
- No label is repeated unnecessarily.

#### Axes and scales

- The axis range supports the claim without exaggerating it.
- Ticks are sparse, usually 4 to 6 major ticks.
- Tick labels are readable and not crowded.
- Decimals are removed unless they matter.
- Negative values, baselines, and thresholds are clear.
- Axis titles are removed when direct labels or subtitles already explain the unit.

#### Colour and contrast

- Colour carries meaning.
- One highlight colour is used for the main subject where possible.
- Supporting context uses muted greys.
- Red and green are not the only way meaning is communicated.
- Text contrast is strong enough for presentation or print.

#### Layout and whitespace

- Titles, subtitles, plot area, and annotations have enough breathing room.
- The chart is not cramped at the edges.
- Important labels are not clipped by `bbox_inches="tight"`.
- There is enough right-side space for direct labels if used.
- The aspect ratio matches the chart type.

#### Export quality

- The final output is exported at suitable resolution.
- Fonts are consistent.
- The saved file does not contain accidental extra whitespace or clipped content.
- PNG is acceptable for quick sharing, but SVG or PDF should be considered for slides or documents.

### Step 4: Classify feedback by severity

For each chart, classify findings:

- **Must fix**: causes misreading, overlap, clipping, illegibility, or visibly unprofessional output.
- **Should fix**: improves polish, hierarchy, consistency, or readability.
- **Leave**: intentional design choice or low-value change.

Show the user a concise review summary before making major visual changes if the scope is large.

### Step 5: Apply source-code fixes

Fix the chart generation code. Avoid touching exported images directly.

Common fixes:

- Replace global grid defaults with chart-specific grid choices.
- Put gridlines behind marks using `ax.set_axisbelow(True)` and explicit `zorder` values.
- Remove gridlines from charts with direct labels or text-heavy layouts.
- Use lighter gridlines with lower alpha.
- Increase margins before direct labels.
- Use `clip_on=False` for intentional labels outside the plot area.
- Reduce tick density.
- Align titles and subtitles consistently.
- Move legends away from plotted data or replace with direct labels.
- Add small padding around annotations.
- Save figures consistently.

### Step 6: Rerender only what is necessary

Use the repository's own reproduction commands where available.

For this repository pattern, prefer:

```bash
python3 src/story.py
```

If the notebook assembles the final story, rerun the build step only after chart rendering succeeds:

```bash
python3 src/build_notebook.py
```

Do not rerun expensive data loading unless the chart code depends on regenerated cached data.

### Step 7: Compare before and after

Before declaring the task complete, compare the old and new rendered outputs.

For each revised chart, answer:

- Did the chart become easier to read?
- Did the intended takeaway become more obvious?
- Did any label, annotation, or title become clipped?
- Did the visual hierarchy improve?
- Did the data meaning stay unchanged?

### Step 8: Deliver the review notes

End with a short professional handoff:

- Files changed.
- Charts improved.
- Main defects fixed.
- Any charts that still need human judgement.
- How to regenerate the outputs.

## Matplotlib polishing patterns

### Prefer local chart-level grid control

Avoid this as a global default:

```python
plt.rcParams.update({
    "axes.grid": True,
})
```

Instead, create a helper and apply it deliberately:

```python
def polish_axes(ax, grid=None):
    """Apply clean presentation defaults to one chart.

    grid options:
    - None: no gridlines
    - "x": x-axis gridlines only
    - "y": y-axis gridlines only
    - "both": both axes, only when genuinely useful
    """
    ax.set_axisbelow(True)
    ax.grid(False)

    if grid:
        ax.grid(
            axis=grid,
            color="#E6E8EA",
            linewidth=0.6,
            alpha=0.55,
            zorder=0,
        )

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(axis="both", length=0)
```

Then call it per figure:

```python
polish_axes(ax, grid="y")   # useful for value comparison
polish_axes(ax, grid=None)  # better for scorecards, direct-labelled bars, text layouts
```

### Use z-order deliberately

Use lower z-order for context and higher z-order for the message:

```python
ax.grid(axis="y", color="#E6E8EA", linewidth=0.6, alpha=0.55, zorder=0)
ax.bar(x, y, color=context_colour, zorder=2)
ax.plot(x, y, color=highlight_colour, linewidth=2.5, zorder=3)
ax.text(x, y, label, zorder=4, clip_on=False)
```

### Prevent label clipping

If direct labels sit outside the plot area:

```python
ax.set_xlim(left, right_with_padding)
ax.text(x, y, label, clip_on=False)
fig.subplots_adjust(right=0.88)
```

### Reduce tick clutter

```python
from matplotlib.ticker import MaxNLocator, FuncFormatter

ax.xaxis.set_major_locator(MaxNLocator(nbins=5))
ax.yaxis.set_major_locator(MaxNLocator(nbins=5))
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))
```

### Export consistently

```python
fig.savefig(
    output_path,
    dpi=180,
    bbox_inches="tight",
    facecolor="white",
)
```

Use `bbox_inches="tight"` carefully. It can help remove whitespace, but it can also clip labels if margins and `clip_on` are not handled.

## Plotly polishing patterns

Use faint grids only where useful:

```python
fig.update_xaxes(showgrid=False, zeroline=False)
fig.update_yaxes(showgrid=True, gridcolor="#E6E8EA", gridwidth=1, zeroline=False)
```

Use clean export settings:

```python
fig.write_image("figures/chart.png", width=1200, height=700, scale=2)
```

Keep annotations away from dense plotted areas:

```python
fig.add_annotation(
    x=x,
    y=y,
    text="Key message",
    showarrow=True,
    arrowhead=2,
    ax=30,
    ay=-40,
)
```

## Review rubric

Score every chart from 1 to 5 on these dimensions:

| Dimension | 1 | 3 | 5 |
|---|---|---|---|
| Message clarity | takeaway unclear | understandable after effort | takeaway obvious |
| Visual hierarchy | everything competes | some hierarchy | attention goes to the right place |
| Clutter control | noisy | acceptable | minimal and intentional |
| Label quality | overlaps or ambiguity | readable | direct, clean, precise |
| Professional polish | rough | serviceable | presentation-ready |

Any chart scoring below 4 on label quality or professional polish needs revision before delivery.

## Output format

When this skill is used, produce the following sections:

1. **Chart inventory**
2. **Review findings**
3. **Revision plan**
4. **Changes made**
5. **Before/after judgement**
6. **Regeneration command**
7. **Remaining human-review items**

Keep the review concise. The goal is a useful editorial pass, not a long design essay.

## Common anti-patterns to catch

- Global gridlines applied to every chart.
- Gridlines crossing through labels or annotations.
- Legends duplicating direct labels.
- Axis titles repeating subtitle information.
- Dense tick marks that add no judgement value.
- Red and green used without text backup.
- Titles that describe the chart type rather than the insight.
- Annotation arrows that cross the data.
- Bars, labels, and text pressed against chart boundaries.
- Inconsistent figure sizes across one data story.
- Different font sizes and title positions across related charts.
- Exported images that look blurry, clipped, or too small for slides.

## Completion standard

The task is complete only when:

- The source code has been updated, not just the exported images.
- The figures have been rerendered, or the agent has clearly stated why rerendering could not be done.
- The revised charts preserve the original data meaning.
- The final notes identify what was changed and why.
- Any remaining judgement calls are explicitly flagged for the user.
