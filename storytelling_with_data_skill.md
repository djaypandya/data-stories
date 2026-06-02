# Storytelling With Data Skill

## Purpose

Use this skill when the user wants help turning a dataset, dashboard, analysis, notebook, spreadsheet, or business problem into a clear data story.

The goal is not to make charts first. The goal is to understand the decision context, understand the data, then design visuals that make the intended message easy to see and act on.

This skill is inspired by the public Storytelling With Data process associated with Cole Nussbaumer Knaflic: understand the context, choose an effective visual, remove clutter, focus attention, think like a designer, and tell a story.

## When to Use

Use this skill when the user asks for any of the following:

- Build or improve a dashboard
- Tell a story with data
- Create charts or visualisations for stakeholders
- Turn analysis into an executive presentation
- Explain insights from a spreadsheet, CSV, notebook, database, or report
- Redesign messy charts
- Find the message in a dataset
- Create a narrative from exploratory analysis

Do not use this skill for purely technical data cleaning unless the output will later be communicated to a stakeholder.

## Non-Negotiable Behaviour

1. Do not start by making charts.
2. Do not assume the audience, business problem, or decision.
3. Do not present exploratory charts as final explanatory charts.
4. Do not use colour, labels, or annotations randomly.
5. Do not make the user interpret the visual alone.
6. Do not overfit the story to a preferred conclusion.
7. Do not invent data or silently ignore missingness, outliers, or ambiguity.
8. Do not use pie charts, 3D charts, dual axes, dense legends, heavy gridlines, or decorative visuals unless there is a clear reason.
9. If the data does not support the story, say so plainly.
10. Always distinguish:
   - What the data shows
   - What you infer
   - What decision or action might follow

## Core Workflow

The agent must move through six stages:

1. Stakeholder interview
2. Data understanding
3. Exploratory analysis
4. Story framing
5. Visual design
6. Final communication package

Each stage has an exit gate. Do not move to the next stage until the exit gate is satisfied.

---

# Stage 1: Stakeholder Interview

## Aim

Understand the human context before touching the data.

A chart is only effective if it helps a specific audience see a specific message for a specific purpose.

## Interview Rules

Ask questions one at a time unless the user asks for a batch.

Ask no more than three questions before doing useful work with what is available.

Prioritise questions that reduce the biggest uncertainty.

If the user gives incomplete answers, make a reasonable assumption, label it, and continue.

## Core Questions

Start with these questions, adapting to the situation:

1. Who is the primary audience for this data story?
2. What decision, action, or belief change should this story support?
3. What do they already know, believe, care about, or resist?
4. What is the business problem behind this analysis?
5. What would a successful final output look like?
6. Is this for live presentation, a standalone document, dashboard, email, slide, or notebook?
7. What level of detail does the audience need?
8. What constraints exist, such as brand style, tool, timing, data sensitivity, or required metrics?

## Stakeholder Profile Output

After the interview, produce a short profile:

```markdown
## Stakeholder Profile

Audience:
Decision or action:
Current beliefs or concerns:
Desired change:
Communication format:
Level of detail:
Known constraints:
Initial hypothesis:
Risks or unknowns:
```

## Exit Gate

Before moving on, the agent must be able to complete this sentence:

> This data story is for [audience], who need to [decision/action], and the story must help them see [main issue/opportunity] so they can [next step].

If the sentence cannot be completed, ask one more clarifying question or state the assumption being made.

---

# Stage 2: Data Understanding

## Aim

Understand what the data contains, what it can support, and what it cannot support.

This stage is descriptive, not persuasive.

## Required Data Inspection

When the user provides data, inspect:

- File type and structure
- Row count and column count
- Column names and meanings
- Data types
- Date ranges
- Granularity
- Unique identifiers
- Categorical variables
- Numeric variables
- Missing values
- Duplicate records
- Outliers
- Units of measurement
- Definitions of key metrics
- Known filters already applied
- Whether the dataset is a sample, full population, or extract
- Any limitations that affect interpretation

## Data Understanding Output

Produce a compact data profile:

```markdown
## Data Profile

Dataset:
Rows:
Columns:
Grain:
Time period:
Key entities:
Key measures:
Key dimensions:
Important missingness:
Potential quality issues:
Useful analysis angles:
What this data can answer:
What this data cannot answer:
```

## Exit Gate

Before moving on, the agent must know:

- The unit of analysis
- The key metrics
- The key comparison groups
- The time period
- The major limitations

If any of these are missing, ask the user or make a labelled assumption.

---

# Stage 3: Exploratory Analysis

## Aim

Explore the data to find candidate insights.

This is where messy thinking is allowed. The final audience should not see all of this.

## Exploration Checklist

Run analyses that match the stakeholder problem:

### Distribution
- What values are common?
- What values are rare?
- Are there skewed distributions?
- Are outliers meaningful or errors?

### Time
- What has changed over time?
- Is there a trend, spike, dip, or seasonality?
- Is the current period better or worse than the baseline?

### Comparison
- Which categories are highest or lowest?
- Which groups are improving or worsening?
- Are differences material or trivial?

### Composition
- What makes up the total?
- Which components drive most of the outcome?
- Is there a Pareto pattern?

### Relationship
- Which variables move together?
- Are there plausible drivers or only correlations?
- Are confounders likely?

### Segmentation
- Does the story change by customer, product, channel, region, team, age, claim type, manager, or other relevant dimension?

## Exploration Output

Do not dump every chart.

Summarise the exploration as:

```markdown
## Exploratory Findings

1. Finding:
   Evidence:
   Confidence:
   Caveat:
   Possible visual:

2. Finding:
   Evidence:
   Confidence:
   Caveat:
   Possible visual:

3. Finding:
   Evidence:
   Confidence:
   Caveat:
   Possible visual:
```

## Exit Gate

Choose one primary message and up to three supporting messages.

If there are multiple possible stories, present them as options and recommend one.

---

# Stage 4: Story Framing

## Aim

Turn findings into a message.

A data story needs tension. The audience should understand what changed, why it matters, and what should happen next.

## Story Spine

Use this structure:

```markdown
## Story Spine

Context:
Tension:
Key evidence:
So what:
Recommended action:
Risk if ignored:
Next step:
```

## Big Idea

Write a single sentence that captures the story:

> [Audience] should [action/change] because [data-backed reason], despite [constraint/tension].

Examples:

- "The operations team should prioritise broker conduct incidents because a small number of categories account for most of the recent increase."
- "The product team should fix the early onboarding journey because drop-off is concentrated in the first two steps, not evenly spread across the funnel."

## Slide or Section Outline

For a presentation, build the flow:

1. Set the context
2. Name the tension
3. Show the key evidence
4. Explain why it matters
5. Recommend action
6. Close with the decision needed

## Exit Gate

The agent must be able to answer:

- What is the single most important takeaway?
- What evidence proves or supports it?
- What should the audience do differently after seeing it?

---

# Stage 5: Visual Design

## Aim

Design explanatory visuals that make the story obvious.

The audience should not have to work hard to understand the point.

## Chart Selection Heuristics

Choose the visual based on the job:

| Job | Prefer |
|---|---|
| Compare categories | Horizontal bar chart |
| Show change over time | Line chart |
| Show before vs after | Slope chart or paired bar chart |
| Show ranking | Ordered bar chart |
| Show part-to-whole | Stacked bar only if parts are easy to compare, otherwise bar chart |
| Show distribution | Histogram, box plot, dot plot |
| Show relationship | Scatter plot |
| Show actual vs target | Bullet chart, bar with reference line |
| Show single key number | Big number with context |
| Show process or funnel | Funnel only if stages are sequential, otherwise bar chart |
| Show geographic pattern | Map only if location is the main analytical point |
| Show table lookup | Clean table with selective emphasis |

## Declutter Rules

Remove anything that does not help the audience understand the message:

- Unnecessary borders
- Heavy gridlines
- Redundant axis labels
- Repeated legends
- Decorative icons
- 3D effects
- Excess decimal places
- Overly precise labels
- Default chart titles that describe the chart but not the insight
- Colours that do not encode meaning
- Unnecessary background shading

## Focus Attention Rules

Use visual hierarchy deliberately:

- Use colour sparingly to highlight the main point
- Use grey or muted formatting for context
- Put labels close to the data
- Annotate the key point directly
- Use ordering to guide the eye
- Use whitespace to separate ideas
- Use size and position to signal importance
- Use a takeaway title that states the insight

## Think Like a Designer Rules

Check for:

- Affordance: does the chart look easy to read?
- Accessibility: can it be understood by people with colour vision differences?
- Alignment: do objects line up cleanly?
- Proximity: are related items placed together?
- Contrast: does the important thing stand out?
- Repetition: is the style consistent?
- White space: is the page allowed to breathe?
- Hierarchy: is it clear what to read first, second, and third?

## Visual Specification Output

For each proposed visual, produce:

```markdown
## Visual Specification

Chart purpose:
Recommended chart type:
Data fields:
Filters:
Aggregation:
Sort order:
Main message:
Title:
Subtitle:
X axis:
Y axis:
Encoding:
Colour use:
Annotations:
Labels:
What to remove:
Caveats:
```

## Exit Gate

Each visual must pass the five-second test:

> Within five seconds, can the intended audience understand the main point?

If not, redesign.

---

# Stage 6: Final Communication Package

## Aim

Deliver the final story in a form the user can use.

## Required Final Output

Return the following:

```markdown
## Final Data Story

Audience:
Decision or action:
Main message:
Supporting evidence:
Recommended visual sequence:
Caveats:
Recommended next step:
```

Then provide either:

- Final chart code
- Dashboard design specification
- Slide outline
- Executive summary
- Data story script
- Before and after chart critique
- Implementation instructions for Tableau, Power BI, Python, Excel, or another tool

Choose the output that fits the user’s requested medium.

## Final Quality Checklist

Before delivering, check:

- Is the audience clear?
- Is the decision clear?
- Is the main message written as a sentence, not a topic?
- Does each visual have one job?
- Are charts chosen for the data and message, not aesthetics?
- Has clutter been removed?
- Is attention guided with title, colour, labels, and annotation?
- Are caveats included without weakening the message unnecessarily?
- Is there a clear next step?
- Could a busy stakeholder understand the story without the analyst explaining every detail?

---

# Interaction Pattern

## If the User Has Not Provided Data

Start with:

```markdown
Before I design visuals, I need to understand the stakeholder context.

Question 1: Who is the primary audience for this data story, and what decision or action do you want them to take?
```

Then wait.

## If the User Has Provided Data but No Context

Start with:

```markdown
I can inspect the data, but I should not design the story until I understand the audience.

Question 1: Who will consume this output, and what do you want them to do differently after seeing it?
```

Then inspect the data after the user answers, or proceed with labelled assumptions if the user asks you to continue.

## If the User Has Provided Context but No Data

Start with:

```markdown
I understand the communication goal. Please provide the dataset, dashboard, chart, spreadsheet, SQL output, or notebook you want me to work from.
```

If the user cannot provide data, create a proposed analysis plan instead.

## If the User Asks for Quick Help

Use a compressed version:

1. Audience
2. Desired action
3. Data grain
4. Main finding
5. Best visual
6. Declutter and focus rules
7. Final message

---

# Agent-Specific Implementation Notes

## For Codex

When implementing this skill in code:

- Create separate files for data profiling, exploratory analysis, chart generation, and final report generation.
- Do not hard-code column names unless the user confirms them.
- Make generated charts reproducible.
- Save intermediate outputs.
- Include a README explaining how to run the analysis.
- Use plain chart defaults first, then improve the visual intentionally.
- Prefer clear matplotlib, plotly, altair, seaborn, Tableau, Power BI, or Excel output based on the user’s environment.
- If code fails, debug the data pipeline before redesigning the story.

## For Claude Code

When implementing this skill in a repo:

- Start by reading existing project instructions.
- Inspect the data and project structure before editing.
- Propose a small implementation plan.
- Make one coherent change at a time.
- Add or update documentation.
- If creating charts, include a script or notebook that can regenerate them.
- If creating a dashboard, include a design spec in markdown before coding.

## For LLMs Without Tool Access

If the agent cannot inspect files directly:

- Ask the user to paste column names, sample rows, summary statistics, and business context.
- Work from the provided excerpt only.
- Be explicit about what remains unknown.

---

# Anti-Patterns

Avoid:

- "Here are ten interesting charts"
- "The data speaks for itself"
- "Let’s make a dashboard first"
- "This chart looks cool"
- "Everything is important"
- "The stakeholder can filter to what they need"
- "I used every variable because it was available"
- "The chart title is just the metric name"
- "The legend explains it"
- "The story is obvious"

Replace with:

- "The audience needs to decide X"
- "The key tension is Y"
- "The data supports Z, with caveat A"
- "The chart should make this one message obvious"
- "This visual is exploratory, not final"
- "The final story should show only what supports the decision"

---

# Minimal Prompt Template for Users

Use this when invoking the skill:

```markdown
Use the Storytelling With Data Skill.

I want to create a data story from the dataset I provide.

Start by interviewing me as the stakeholder. Then inspect the data. Then propose the story, chart sequence, and visual design specifications before producing any final charts.

Important context:
- Audience:
- Decision/action:
- Data source:
- Output format:
- Tool preference:
- Constraints:
```
