<div align="center">

# OA Market Intelligence

### Forecasting a drug's share of doctor visits, and saying plainly how far to trust each forecast

An end-to-end machine learning system built on real IQVIA patient-visit data: a tested monthly data pipeline,
forecasting models judged against simple baselines, a prediction API on AWS Lambda, a 12-page analytics website
and a Claude-powered question box.

[![CI](https://github.com/Saakshaat007/oa-market-intelligence/actions/workflows/ci.yml/badge.svg)](https://github.com/Saakshaat007/oa-market-intelligence/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?logo=scikitlearn&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![AWS Lambda](https://img.shields.io/badge/AWS%20Lambda-FF9900?logo=awslambda&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![Tests](https://img.shields.io/badge/tests-1%2C700%2B%20passing-2ea44f)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

[**Live website**](https://oa-market-intelligence-system-gc4jn4n6qqdf8mnaliabff.streamlit.app) ·
[Architecture](docs/architecture.md) ·
[All findings](docs/findings.md) ·
[API guide](docs/api.md) ·
[Decision log](docs/decision_log.md)

</div>

<br>

![The system on one page: data in, a monthly Docker pipeline with a promotion gate, one warehouse, a live FastAPI API on AWS Lambda, a website and a Claude question box](docs/images/system_overview.png)

## Contents

- [The problem](#the-problem)
- [What it found](#what-it-found)
- [The website](#the-website)
- [How it works](#how-it-works)
- [How the models were judged](#how-the-models-were-judged)
- [Engineering highlights](#engineering-highlights)
- [Tech stack](#tech-stack)
- [Run it yourself](#run-it-yourself)
- [Repository map](#repository-map)
- [Honest limits](#honest-limits)
- [Data](#data)

## The problem

**Zilretta** is a long-acting steroid injection for knee osteoarthritis. It competes with decades-old generic
steroid injections and with anti-inflammatory pills in a very large market. A doctor visit can end with any of
the three, and the system tracks how often Zilretta is the one chosen:

> **Share of visits** = Zilretta visits ÷ (Zilretta + generic corticosteroid + NSAID/OTC visits), per month

The user is the product's **brand manager**, who needs three answers:

1. **Where is our share heading?** A plan for the next 1, 3 and 6 months.
2. **Which doctor and patient groups should we look at first?**
3. **How far can we trust each forecast?**

Most forecasting work answers the first two. This system treats the third as equally important, so every number
it shows carries its known bias and caveats.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/share_forecast_dark.png">
  <img alt="Zilretta's share of visits from Oct 2020 to Sep 2026, peaking at 3.36% in Dec 2021 and at 1.89% in Sep 2026, with a flat forecast of 1.89% and widening 80% and 90% ranges" src="docs/images/share_forecast_light.png">
</picture>

## What it found

![Six numbers a brand manager can act on, each with its caveat](docs/images/business_impact.png)

| What a brand manager can now do | What the data showed |
|---|---|
| **Stop planning on a noisy forecast** | No model reliably beat "same as last month" for the national share. Its error is 0.124, 0.145 and 0.205 percentage points at 1, 3 and 6 months, so the plan stays simple. |
| **Know where to look first** | Orthopedic surgery and physician assistants supply two thirds of Zilretta visits and 65% of the net fall of 11,109 visits (2021 to 2024). |
| **Avoid quoting a number that may be wrong** | Company net sales rose 5% (2023) and 6% (2024) while IQVIA's Zilretta visits fell 12% and 36%. The size of the decline can't be quoted as a market fact until the data provider confirms its panel coverage. |
| **Rank groups, with the bias stated** | The segment model beat "last month" in all 46 test months at 1 month (+0.53% log-loss), but runs 1.6% and 3.5% high at 1 and 3 months, so the bias is shown beside every forecast. |
| **Prioritise territories** | A stable state ranking (0.92 rank correlation, 2022 vs 2024) puts Michigan, Arizona, Florida, Minnesota and Indiana first for room to grow. |
| **Get an early warning, not a trigger** | The 1-month decline alert catches about two in three real declines (recall 0.67), but only about half its alerts are real (precision 0.47). It's a flag to look, never a reason to act alone. |

<table>
<tr>
<td width="50%">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/sales_vs_visits_dark.png">
  <img alt="Company net sales indexed to 2021 rose to 114 by 2025 while IQVIA Zilretta visits fell to 60" src="docs/images/sales_vs_visits_light.png">
</picture>
</td>
<td width="50%">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/specialty_mix_dark.png">
  <img alt="Orthopedic surgery supplies 34% and physician assistants 32% of Zilretta visits" src="docs/images/specialty_mix_light.png">
</picture>
</td>
</tr>
</table>

All 17 findings, each with its evidence and business impact, are in [`docs/findings.md`](docs/findings.md).

## The website

Twelve pages, each answering one question and opening with an "In plain words" summary. Filters for specialty,
age band, gender and period apply across the pages, and every table can be downloaded.
**[Open the live website →](https://oa-market-intelligence-system-gc4jn4n6qqdf8mnaliabff.streamlit.app)**

<table>
<tr>
<td width="50%"><b>Overview</b>: where the share stands, the forecast, and what to trust<br><br><img src="docs/images/site_overview.png" alt="Overview page with share, peak, change since peak and forecast cards"></td>
<td width="50%"><b>Forecasts</b>: 1, 3 and 6 months ahead, with ranges and known bias<br><br><img src="docs/images/site_forecasts.png" alt="Forecasts page with national forecast cards and a chart with 80% and 90% ranges"></td>
</tr>
<tr>
<td width="50%"><b>Segments</b>: which doctor and patient groups matter most<br><br><img src="docs/images/site_segments.png" alt="Segments page ranking specialties by Zilretta share and concentration of visits"></td>
<td width="50%"><b>Model results</b>: the scorecard against simple rules, in plain words<br><br><img src="docs/images/site_model_results.png" alt="Model results page with a scorecard of each task and horizon"></td>
</tr>
</table>

| Group | Pages |
|---|---|
| Start here | Overview |
| Explore the market | Market trend · Segments · Segment detail |
| Look ahead | Forecasts · Live model (recomputes a forecast on AWS and checks it matches) · Model results |
| The evidence | Data status · Findings · Context (company sales, Medicare billing, events) |
| Explore and ask | Market map (a 323-node knowledge graph) · AI Question Box (Claude with 11 read-only tools) |

## How it works

A single command, `oa-publish`, runs nine recorded stages. Stages 2 to 8 build into a staging file, and the
live database is replaced only at the end, with one atomic rename. If any stage fails, or the promotion gate
refuses the refitted models, the last good data stays live and the run log says where it stopped.

```mermaid
flowchart LR
  A["1 · Public data<br/>check hashes"] --> B["2 · Warehouse<br/>ingest, validate,<br/>Bronze → Silver → Gold"]
  B --> C["3 · Coverage<br/>no months lost"]
  C --> D["4 · Features<br/>leakage-tested"]
  D --> E["5 · Model results<br/>stored scores"]
  E --> F["6 · Scoring<br/>refit, forecast<br/>1, 3, 6 months"]
  F --> G{"7 · Promotion gate<br/>11 checks"}
  G -- pass --> H["8 · Monitoring<br/>freshness, drift"]
  G -- refuse --> X["Stop: last good<br/>data stays live"]
  H --> I["9 · Atomic swap"]
```

| Layer | What it does |
|---|---|
| **Ingest** | A custom parser reads IQVIA's nested Excel pivots, where the row hierarchy is encoded only in cell indentation and each column header packs specialty, age band and gender together. It checks the pivot's own subtotals and stops loudly on anything it can't place. |
| **Validate** | A Pandera schema gate and 11 dataset-level quality checks (month continuity, unseen categories, volume ranges, restated history) run before anything is built. |
| **Warehouse** | A single SQLite file with a star schema (4 dimensions, 2 facts, Gold aggregates), reconciled to the raw files with zero mismatches. The website, the API and the question box all read it, so they can't disagree. |
| **Serve** | FastAPI in a container on **AWS Lambda** (14 endpoints, API keys, rate limits, an answer cache). The saved logistic regression is stored as plain coefficients and applied with NumPy, so a live answer can be checked against the stored forecast. |
| **Release** | Each new warehouse goes to a versioned **S3** bucket behind a pointer file that is written last, so the API picks up new data with no rebuild and never reads a half-written release. |
| **Operate** | GitHub Actions for CI, the monthly run and keyless OIDC deploys; CloudWatch alarms with email alerts; a daily canary; an MLflow model registry; an optional Dagster job over the same stages. |

Four detailed diagrams and the reasoning behind each choice are in [`docs/architecture.md`](docs/architecture.md).

## How the models were judged

The modelling plan (targets, baselines, metrics, pass marks) was **written down before any model ran**, and
nothing was changed after the first result.

- **Three tasks:** national share (ridge, exponential smoothing), share for 122 specialty × age × gender
  segments (logistic regression, gradient boosting, random forest) and a segment decline alert.
- **Walk-forward testing:** always train on the past and test on the next month, 41 to 48 times, with a fresh
  model each time and settings tuned only inside the training window.
- **Resampling whole months** 2,000 times, with a stricter bar for more comparisons. A model serves only if it
  beats the best simple rule reliably; otherwise the rule serves, and that is reported as a result.
- **No peeking at the future:** tests rewrite every value after a forecast date and require the forecast not to
  move, and a deliberately leaky feature must be caught.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/national_scoreboard_dark.png">
  <img alt="Mean absolute error by method at 1, 3 and 6 months: same as last month 0.124, 0.145 and 0.205; no trained model reliably lower" src="docs/images/national_scoreboard_light.png">
</picture>

| Task | 1 month | 3 months | 6 months |
|---|---|---|---|
| National share | Same as last month | Same as last month | Same as last month |
| Segment share | Logistic regression (+0.53%) | Logistic regression (+0.32%) | Last month's share |
| Decline alert | Logistic regression, as a flag | Not used | Not used |

SHAP shows the segment model leans mostly on the segment's own recent share (37%), its long-run share (18%) and
its specialty and market context (17%). Model cards: [segment share](docs/model_card_segment_share.md),
[national share](docs/model_card_national_share.md), [decline alert](docs/model_card_decline_alert.md).

## Engineering highlights

- **About 1,800 automated tests**, plus an end-to-end job that runs the real data through every pipeline stage
  twice and requires byte-identical output.
- **Reproducible:** the same data, code and seed give identical results, and every run records the versions of
  its data, code and environment.
- **Handled a real data refresh:** when a new extract arrived with restated history, renamed headers and unseen
  categories, the loaders stopped instead of guessing. Monitoring caught that earlier forecasts had drifted
  (13.9% high on the new months against 5.5% in testing). See [`docs/rerun_nov_2026.md`](docs/rerun_nov_2026.md).
- **Load-tested:** 193 requests per second at 50 users, with a 95th-percentile time of about 190 ms on a laptop
  ([`docs/loadtest.md`](docs/loadtest.md)).
- **171 public files** (about 24 GB) from CMS, CDC, SEC and FDA, profiled and loaded with release-date rules so
  no feature can use information before it was public.
- **Every decision recorded:** 130+ entries in the [decision log](docs/decision_log.md), with what was rejected and why.

## Tech stack

| Layer | Tools |
|---|---|
| Data and warehouse | Python, pandas, openpyxl, Pandera, SQLAlchemy, SQLite (star schema, Bronze/Silver/Gold) |
| Modelling | scikit-learn, statsmodels, SHAP, MLflow |
| Serving | FastAPI, Mangum, NumPy, Streamlit, Altair (Vega-Lite), pyvis, Claude API |
| Packaging | Docker (pipeline, website, API and an AWS Lambda image), Docker Compose |
| Cloud | AWS Lambda, S3, ECR, CloudWatch, SNS, CloudFormation |
| Automation | GitHub Actions (CI, monthly run, OIDC deploys, daily canary), Dagster |
| Quality | pytest, ruff, Locust |

## Run it yourself

Python 3.12 is the tested baseline and the packages are pinned ([`docs/environment.md`](docs/environment.md)).

```bash
git clone https://github.com/Saakshaat007/oa-market-intelligence.git
cd oa-market-intelligence
pip install -r requirements.txt && pip install --no-deps -e .
```

```bash
oa-publish                                   # rebuild, check and publish the warehouse (about 35 s)
python -m pytest -m "not e2e"                # the test suite
docker compose up --build                    # website on :8501, API on :8000 (docs at /docs)
```

The API alone, with a key:

```bash
API_KEYS=my-key docker compose up --build api
curl -H "X-API-Key: my-key" http://localhost:8000/v1/forecasts/national
```

More: [Docker images](docs/docker.md) · [monthly runbook](docs/runbook.md) · [AWS deployment](docs/deployment.md) ·
[Dagster](docs/orchestration.md) · [MLflow](docs/tracking.md)

## Repository map

```text
src/oa_market_intelligence/   pipeline, warehouse, features, modelling, monitoring, API and website logic
app/                          the Streamlit website (12 pages)
data/raw/                     the IQVIA extracts
data/reference/               product taxonomy, mappings and stored model results
data/published/               the published warehouse, the public-data subset and the run log
infra/aws/                    CloudFormation templates (4 stacks)
.github/workflows/            CI, monthly pipeline, deploy and daily canary
notebooks/                    executed analysis notebooks (EDA to modelling)
docs/                         architecture, findings, model cards, decision log and more
tests/                        about 1,800 tests
loadtest/                     the Locust load test
```

## Honest limits

- **The data end in September 2026**, so the forecasts (October 2026, December 2026, March 2027) are a method
  and a baseline, not a current view. The data provider also restates history: a later extract changed about
  27% of earlier values.
- **Panel coverage is unconfirmed.** If it changed in 2023 or 2024, every model learned from a series with a break in it.
- **The gains are small.** The segment model beats the simple rule by about 0.5% of log-loss and runs high.
- **The question box** was checked with a scripted client and a 28-question set, not a full evaluation.
- **Not built, on purpose:** Kubernetes, Spark, a feature store, SageMaker and Terraform. Nothing in a
  150K-row, monthly problem needs them.

## Data

- **Main dataset:** an IQVIA NMTA patient-visit extract (72 months, Oct 2020 to Sep 2026, 167 products,
  53 specialties) in [`data/raw/`](data/raw/). It's licensed data, used with permission and included here so the
  work reproduces. Please don't reuse it outside this project: the MIT [licence](LICENSE) covers the code and
  docs only, not this data or anything derived from it.
  - The visit counts are aggregated, with no patient-level records.
  - The two `Branded Generic` reference workbooks were rebuilt from the CSV files supplied with the extract, so
    their Grand Total row is a stand-in.
- **Product taxonomy:** a hand-built map of 172 products to treatment categories, in [`data/reference/`](data/reference/).
- **Public data:** FDA approval dates from openFDA, plus CMS Medicare billing, Open Payments, ASP prices, CDC
  PLACES and SEC filings. A committed 6 MB subset rebuilds offline.

---

<div align="center">

Built by **[Saakshaat Saini](https://github.com/Saakshaat007)** · developed with Tushar

</div>
