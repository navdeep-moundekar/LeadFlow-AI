# LeadFlow AI
End-to-end local lead scoring and controlled deployment prototype.

## Run on Windows (system Python)
Use Python 3.11 or 3.12. Install dependencies once if not already installed: `python -m pip install -r requirements.txt`. No virtual environment is needed.

Run `python run.py` or double-click `Start.bat`. Open http://127.0.0.1:8000. API documentation: http://127.0.0.1:8000/docs. Stop with Ctrl+C. No installation or retraining occurs at startup. To retrain while stopped, run `python train.py`. Delete `artifacts/crm.db` while stopped only if you want to reset the simulated CRM (deletes demo actions).

## Demonstration
1. Open Model Evaluation: actual held-out metrics from the supplied dataset.
2. Score Lab: enter engagement and lead details, generate a score.
3. Pipeline Monitor: run baseline, then inject schema, missing, volume, stale or drift failures.
4. Run baseline again; Rollout Control: approve and advance to North pilot. CRM scores become visible only in North.
5. Advance to full, record CRM actions, inspect Activity Log. Roll back to shadow.
6. A/B Planner: enter actual assumed baseline and eligible daily lead volume.

## Architecture
CSV → placeholder normalization → train/test split → imputation/encoding pipeline → CV model selection → holdout evaluation → versioned joblib artifact → FastAPI → SQLite CRM → browser UI. Pipeline checks and rollout control feed the audit log.

## Data and limitations
The supplied education-sector dataset is a proxy, not Gurgaon company data. Original conversion labels are preserved. The CRM is seeded only with held-out records; regions and rep assignments are simulated. Post-contact assessment fields and identifiers are excluded from model inputs; verify remaining feature availability at scoring time. Random stratified splitting is not a temporal production validation. Scores are estimated probabilities, not guaranteed calibrated probabilities. No actual business lift is measured. The model artifact is trusted local code; never load untrusted joblib files. Local single-user demo: no authentication, authorization, external CRM, scheduled alerts, real deployment or automatic retraining. Do not expose to the public internet. Production needs security, independent temporal validation, calibration, actual CRM contract, operational owners and sign-off. Check source data license before publishing the CSV or model publicly.
