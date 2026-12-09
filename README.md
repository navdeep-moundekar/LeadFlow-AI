<div align="center">

# LeadFlow AI
### Intelligent Lead Scoring & Controlled ML Deployment

**From historical customer data to actionable sales intelligence.**

![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12-3776AB?logo=python&logoColor=white)
![Scikit-learn](https://img.shields.io/badge/Scikit--learn-ML-F7931E?logo=scikitlearn&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-REST%20API-009688?logo=fastapi&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?logo=sqlite&logoColor=white)
![Status](https://img.shields.io/badge/Status-Local%20Prototype-64748B)

[Overview](#overview) · [Features](#features) · [Architecture](#architecture) · [Results](#model-performance) · [Getting started](#getting-started)

</div>

## Overview

LeadFlow AI is an end-to-end machine learning and MLOps web application that estimates the likelihood of customer conversion and demonstrates how a validated model can be introduced into sales operations safely. Rather than stopping at a trained classifier, the project integrates prediction, a simulated CRM, data quality checks, deployment approval gates, audit logging and experiment planning into one local application.

### Business problem

Sales teams receive more enquiries than they can follow up with equally. Prioritizing leads can help allocate attention, but a model alone cannot solve poor adoption or unreliable data pipelines. This project addresses a deployment case involving 60 sales representatives across three regions, with a staged release designed to reduce operational risk. The company scenario is simulated; the historical dataset comes from the education sector, not the target software company.

## Features

| Module | What it does |
|---|---|
| Overview | Regional lead counts, activity, model metrics and readiness status |
| CRM Leads | Search and filter leads; record sales status and override reasons |
| Score Lab | Generate a conversion score from customer attributes and engagement |
| Model Evaluation | Inspect holdout metrics, confusion matrix and score distribution |
| Pipeline Monitor | Run baseline checks and inject five types of data failures |
| Rollout Control | Advance from shadow to North pilot to full rollout with approval gates |
| A/B Planner | Estimate sample size and enrollment duration for a conversion experiment |
| Activity Log | Inspect recent predictions, sales actions, checks and rollout events |

## Architecture

```mermaid
flowchart TD
    A[Historical lead CSV] --> B[Preprocessing and stratified split]
    B --> C[Logistic Regression and Random Forest]
    C --> D[Cross-validation and holdout evaluation]
    D --> E[Saved model and metrics]
    D --> F[Holdout records]
    E --> G[FastAPI backend]
    F --> H[(SQLite CRM)]
    H <--> G
    A --> I[Manual pipeline checks]
    I --> G
    G <--> J[Browser dashboard]
    G --> K[Rollout controls and audit events]
```

## Dataset and machine learning

The supplied historical dataset contains 9,240 rows and 37 columns. The binary target is `Converted` (0 or 1). Training uses 11 features; identifiers and selected post-contact assessment fields are excluded to reduce leakage risk. Original conversion labels are preserved.

| Feature type | Inputs |
|---|---|
| Numerical | TotalVisits, Total Time Spent on Website, Page Views Per Visit |
| Categorical | Lead Origin, Lead Source, Do Not Email, Do Not Call, Specialization, What is your current occupation, Country, City |

The training script also requires `Lead Number` to create holdout lead identifiers.

1. Load the CSV and normalize `Select` placeholders to missing values in memory.
2. Split into 7,392 training and 1,848 test records using stratification and random seed 42.
3. Impute numerical values with the median and standardize them; impute categorical values with `Unknown` and one-hot encode them.
4. Compare Logistic Regression and Random Forest using three-fold stratified cross-validation and ROC-AUC.
5. Fit the selected model on the training set and evaluate on the held-out set.
6. Export the fitted preprocessing/model pipeline, metrics and scored holdout records.

## Model performance

**Selected model: Random Forest v1.0** — 100 trees, minimum leaf size 8, random seed 42.

| Candidate | Mean CV ROC-AUC |
|---|---:|
| Logistic Regression | 86.80% |
| **Random Forest** | **87.97%** |

| Holdout metric | Result |
|---|---:|
| Accuracy | 79.87% |
| ROC-AUC | 86.14% |
| Precision | 77.87% |
| Recall | 66.71% |
| F1-score | 71.86% |
| Brier score | 0.1472 |

Confusion matrix at a 0.5 classification threshold:

| Actual / predicted | Not converted | Converted |
|---|---:|---:|
| Not converted | 1,001 | 135 |
| Converted | 237 | 475 |

These results are from the bundled `artifacts/metrics.json`, not a new benchmark or evidence of business lift. Random stratified validation is not a substitute for temporal validation on the target company's data.

### Lead score interpretation

The model's estimated positive-class probability is multiplied by 100. The prototype assigns High priority at 75 or above, Medium at 40 to below 75, and Low below 40. Scores are advisory and are not guaranteed calibrated probabilities. Contact restrictions must still be respected.

## Controlled deployment

| Phase | CRM score visibility |
|---|---|
| Shadow | Hidden in all regions |
| Pilot | Visible in North only |
| Full | Visible across North, West and South |
| Rollback | Return to shadow |

Promotion requires the latest pipeline check to pass and explicit simulated UAT/owner approval. The demo rollback changes score visibility, not the deployed model artifact. The separate [rollout plan](docs/ROLLOUT.md) covers proposed production responsibilities, timeline, training, monitoring and readiness criteria.

### Pipeline monitoring

| Check | Demo passing rule |
|---|---|
| Schema | All 11 model features present |
| Freshness | Simulated age no more than 24 hours |
| Volume | Within 20% of the source row count |
| Missingness | No more than training baseline + 5 percentage points |
| Drift | Relative median change no more than 20% for website time |

Use `baseline` for normal operation, or `schema`, `missing`, `volume`, `stale`, `drift` to simulate failures. These are manual demonstrations, not live production monitoring. The volume and drift references are read from the current source CSV.

### Experiment planning

The A/B planner estimates equal-sized control and treatment groups using a two-sided 5% significance level and 80% power. Enter baseline conversion, desired relative lift (for example, 10%) and daily eligible lead volume. The output estimates enrollment duration; add the proposed 30-day conversion observation window. The tool does not execute an experiment or measure actual lift.

## Technology stack

| Layer | Technologies |
|---|---|
| Data processing | Python, Pandas, NumPy |
| Machine learning | Scikit-learn, Joblib |
| Backend | FastAPI, Uvicorn |
| Database | SQLite |
| Frontend | HTML, CSS, JavaScript |
| Testing | HTTPX, Python smoke tests |
| Deployment | Windows launcher, optional Docker |

## Project structure

```text
LeadFlow-AI/
├── data/
│   ├── Lead Scoring.csv              # Authorized source dataset
│   └── Leads Data Dictionary.xlsx    # Reference documentation
├── artifacts/
│   ├── model.joblib                  # Fitted ML pipeline
│   ├── metrics.json                  # Evaluation results
│   ├── holdout.csv                   # Scored test records
│   └── crm.db                        # Generated at runtime
├── static/
│   └── index.html                    # HTML, CSS and JavaScript UI
├── docs/
│   └── ROLLOUT.md                    # Deployment and readiness plan
├── tests/
│   └── smoke.py                      # Backend smoke tests
├── app.py                            # REST API, CRM and rollout logic
├── train.py                          # Model training and evaluation
├── run.py                            # Application launcher
├── Start.bat                         # Windows double-click launcher
├── requirements.txt                  # Python dependencies
├── Dockerfile                        # Optional container configuration
├── .gitignore                        # Git exclusions
└── README.md                         # Project documentation
```

Supporting repository files such as `LICENSE`, `CONTRIBUTING.md` and `SECURITY.md` may also be included. Dataset and generated artifacts may be absent from a public clone.

## Getting started

### 1. Prepare the project

Extract the ready-to-run archive or clone your repository. Open its root folder in VS Code. Use system Python 3.11 or 3.12; no virtual environment is required.

### 2. Install dependencies once, if needed

```bash
python -m pip install -r requirements.txt
```

### 3. Prepare model artifacts (only if missing)

If cloning a public repository, obtain an authorized copy of the source dataset and place it at `data/Lead Scoring.csv`. Run:

```bash
python train.py
```

The ready-to-run archive already contains the trained artifacts, so this step is unnecessary for normal startup.

### 4. Launch

```bash
python run.py
```

Alternatively, double-click `Start.bat` on Windows.

- Application: <http://127.0.0.1:8000>
- Interactive API documentation: <http://127.0.0.1:8000/docs>
- Stop: press `Ctrl+C` in the terminal.

No installation or model retraining occurs during normal startup.

## Demonstration walkthrough

1. Open **Model Evaluation** to inspect the saved metrics.
2. Open **Score Lab**, enter customer details and generate a score.
3. In **Pipeline Monitor**, select `baseline` and run checks.
4. In **Rollout Control**, confirm simulated approval and advance to pilot.
5. In **CRM Leads**, compare North with other regions, then advance to full rollout and record a sales action.
6. Inject a pipeline failure, inspect the result and demonstrate rollback to shadow. Run baseline again before another promotion.
7. Open **A/B Planner** and **Activity Log** to inspect experiment assumptions and recent events.

If baseline fails, inspect the individual check results rather than bypassing the gate. A failing latest check blocks promotion; it does not automatically roll back the current phase.

## Updating the dataset

Stop the server, back up the original data and replace or edit `data/Lead Scoring.csv`. Preserve the required feature names, binary `Converted` target and unique `Lead Number` identifiers. Retrain using `python train.py`. Back up `artifacts/crm.db` and remove it only if you want to reseed the CRM with the new holdout records; this deletes local sales actions and rollout history. Restart with `python run.py`. The Excel dictionary is reference-only.

## REST API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/dashboard` | Regional statistics, phase and recent events |
| GET | `/api/metrics` | Saved model metrics |
| GET | `/api/leads` | Search/filter CRM leads |
| POST | `/api/leads/{id}/action` | Update lead status and override reason |
| GET | `/api/schema` | Feature names and category choices |
| POST | `/api/predict` | Generate a lead score |
| POST | `/api/checks` | Run pipeline validation |
| POST | `/api/rollout` | Advance or roll back deployment |
| GET | `/api/experiment` | Calculate experiment requirements |

## Testing

With the server stopped and data/model artifacts available:

```bash
python -m tests.smoke
```

Back up the local CRM first if its state matters: smoke tests may modify rollout settings and logs.

## Limitations and roadmap

This is a local, single-user academic prototype. Regions, representative assignments and CRM activities are simulated. It does not include authentication, authorization, external CRM integration, scheduled alerts, automated retraining, or a live randomized experiment. Do not expose it to the public internet. Production use requires security controls, a real data contract, temporal validation, calibration, adoption monitoring and operational sign-off.

Potential future improvements include a dataset upload interface, model registry, scheduled drift checks, role-based access, automated alerts, and real CRM integration.

## Data rights and license

Confirm redistribution rights before publishing the source dataset, fitted model or holdout records. The public-repository Git ignore configuration excludes these pending permission. The MIT license, if adopted, applies to original software only and does not grant rights to third-party data or derived artifacts. See `LICENSE` if included.

## Author

**Navdeep Moundekar** — AI/ML and Data Science project.

<div align="center">

*LeadFlow AI — connecting machine learning with responsible business deployment.*

</div>
