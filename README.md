# Trump Speech Analysis

> **[Live Dashboard](https://politicswithclaude.streamlit.app/)** | [GitHub Repo](https://github.com/zehrakorkusuz/trump-speech-analysis)

LLM-powered analysis of Trump's 20 most historically significant speeches (2015–2025), with an interactive Streamlit dashboard.

Built entirely in a single [Claude Code](https://claude.ai/claude-code) session — from scope design to deployment — at $0 API cost.

---

## Speeches Analyzed

| # | Speech | Date |
|---|--------|------|
| 1 | Presidential Campaign Announcement | 2015-06-16 |
| 2 | RNC Acceptance Speech | 2016-07-21 |
| 3 | Election Victory Speech | 2016-11-09 |
| 4 | First Inaugural Address | 2017-01-20 |
| 5 | Address to Joint Session of Congress | 2017-02-28 |
| 6 | UN General Assembly Address | 2017-09-19 |
| 7 | State of the Union 2018 | 2018-01-30 |
| 8 | Helsinki Summit Press Conference | 2018-07-16 |
| 9 | State of the Union 2019 | 2019-02-05 |
| 10 | Salute to America (Fourth of July) | 2019-07-04 |
| 11 | State of the Union 2020 | 2020-02-04 |
| 12 | Tulsa Rally | 2020-06-20 |
| 13 | RNC Acceptance Speech 2020 | 2020-08-27 |
| 14 | Election Night 2020 | 2020-11-04 |
| 15 | Save America Rally (January 6) | 2021-01-06 |
| 16 | Farewell Address | 2021-01-19 |
| 17 | CPAC 2021 | 2021-02-28 |
| 18 | 2024 Campaign Announcement | 2022-11-15 |
| 19 | RNC Acceptance Speech 2024 | 2024-07-18 |
| 20 | Second Inaugural Address | 2025-01-20 |

**Total corpus:** 122,614 words across a decade of public remarks.

---

## Analysis Dimensions

Each speech was analyzed across four modules:

### 1. Rhetoric & Persuasion
- Us-vs-them framing intensity (0–1 scale)
- Fear-to-hope appeal ratio
- Repeated phrases and rhetorical devices
- In-group / out-group labels
- Named enemy targets with mention counts
- Calls to action

### 2. Sentiment & Emotion
- Overall sentiment score (-1 to +1)
- Seven emotion intensities (anger, fear, pride, hope, contempt, joy, sadness)
- Three-segment trajectory (opening / middle / closing)
- Most positive and most negative verbatim quotes
- Emotional arc summary

### 3. Topic Modeling
- Primary topics with relevance scores and key phrases
- Unique/unusual topics per speech
- Topic transition patterns
- Cross-speech topic prevalence

### 4. Linguistic Style
- Flesch-Kincaid reading level
- Average sentence length
- Vocabulary diversity (type-token ratio)
- Superlative/intensifier count with examples
- Pronoun distribution (I/Me/My vs We/Us/Our vs They/Them/Their)
- Signature words and filler phrases

---

## Key Insights

### The January 6 Rally is a statistical outlier on nearly every metric
| Metric | Jan 6 Rally | 20-Speech Average |
|--------|------------|-------------------|
| Us-vs-them score | 0.98 | 0.68 |
| Fear/hope ratio | 5.2x | 1.6x |
| Overall sentiment | -0.55 | +0.15 |
| Reading level | Grade 4.8 | Grade 6.2 |

### The Farewell Address (13 days later) is the mirror opposite
- Lowest us-vs-them framing (0.25) and fear/hope ratio (0.15)
- Highest reading level (Grade 8.5) — nearly double the Jan 6 speech
- Second most positive sentiment overall

### Consistent patterns across all speeches
- **1,057 total superlatives** ("greatest," "biggest," "most incredible") across 20 speeches
- **"We/Us/Our" dominates** at 29% of pronouns — nearly 3x the "I/Me/My" rate (11%)
- **Average reading level: Grade 6.2** — accessible to a broad audience
- **Top named target:** Joe Biden (170 mentions across all speeches)
- **Most positive speech:** 2019 Fourth of July Celebration (+0.85 sentiment)
- **Vocabulary diversity range:** 0.35–0.68 (lower in rally-style, higher in formal addresses)

### Rhetorical evolution over time
- Formal addresses (inaugurals, SOTUs, farewell) show higher reading levels, more hope, lower us-vs-them
- Rally speeches and election-night remarks show lower reading levels, more fear, higher us-vs-them
- The 2024 RNC speech (post-assassination attempt) is uniquely unity-focused for a rally-style speech

---

## Dashboard Pages

The interactive dashboard includes six pages:

1. **Overview** — Key metrics, sentiment bar chart over time, full summary table
2. **Sentiment & Emotion** — Emotion intensity heatmap, sentiment arc trajectories, notable quotes
3. **Rhetoric & Persuasion** — Us-vs-them scores, fear/hope ratio, top enemy targets, rhetorical devices
4. **Topics** — Topic relevance heatmap, aggregated topic prevalence, unique topics per speech
5. **Linguistics** — Reading level trends, vocabulary diversity, superlatives, pronoun usage stacked bars
6. **Speech Detail** — Deep dive into any individual speech with emotion radar chart and full transcript

---

## How It Was Built

This entire project — from scoping to deployment — was built in a single Claude Code session:

```
1. Scope Design
   Claude asked clarifying questions to define:
   - Which 20 speeches to include
   - Which analysis dimensions to cover
   - Output format (interactive dashboard)

2. Data Collection
   4 parallel agents scraped transcripts from public archives
   (presidency.ucsb.edu, trumpwhitehouse.archives.gov, Miller Center, etc.)

3. LLM Analysis
   5 parallel agents ran structured analysis across all 4 dimensions
   Each agent analyzed 4 speeches, producing validated JSON output

4. Dashboard
   Full Streamlit app with Plotly charts, built from the analysis schema

5. Deployment
   Git repo created, pushed to GitHub, deployed to Streamlit Community Cloud
```

**Cost:** $0 in API calls — all analysis ran inside Claude Code agents.

---

## Project Structure

```
trump-speech-analysis/
├── dashboard/
│   └── app.py              # Streamlit dashboard (6 pages)
├── analysis/
│   ├── models.py            # Pydantic models for structured output
│   ├── prompts.py           # LLM prompt templates
│   └── analyze.py           # Async API-based pipeline (alternative)
├── data/
│   └── speeches/            # 20 speech transcripts (JSON)
├── results/                 # 20 analysis result files (JSON)
├── requirements.txt
└── pyproject.toml
```

---

## Run Locally

```bash
pip install -r requirements.txt
streamlit run dashboard/app.py
```

---

## Tech Stack

- **Analysis:** Claude (Anthropic) via Claude Code agents
- **Dashboard:** Streamlit + Plotly + Pandas
- **Data Models:** Pydantic v2
- **Hosting:** Streamlit Community Cloud

---

## License

This project uses publicly available speech transcripts for research and analysis purposes.
