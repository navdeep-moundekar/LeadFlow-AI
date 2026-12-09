# Implementation and readiness plan
Assumptions: three simulated regions, 20 reps each, North pilot; actual CRM contract and fixed launch date unavailable. T is approved launch date.

| Time | Gate | Owner |
|---|---|---|
| T-6 weeks | Model handover: artifact hash, feature schema, reproducible training, holdout baseline | Data science |
| T-5 | CRM sandbox mapping, idempotent writes, contact consent, pipeline validation | Engineering |
| T-4 | UAT, training and rollback drill | Sales operations |
| T-3 | Shadow, no scores visible; 5 business days passing checks | Operations |
| T-2 | North pilot; 5 business days, >=85% trained active reps, no critical incident | Sales manager |
| T | Full rollout after sign-off; otherwise delay | Sponsor |

## RACI
R responsible, A accountable, C consulted, I informed.
| Work | DS | Engineering | Ops | Sales | Sponsor |
|---|---|---|---|---|---|
| Model handover | R/A | C | I | I | I |
| CRM/pipeline | C | R/A | C | C | I |
| Monitoring | C | R | A | I | I |
| UAT/training | C | C | R | A | I |
| Go-live | C | R | R | C | A |

## UAT and implementation checklist
- [ ] Confirm feature availability before scoring, version/hash and reproduce baseline.
- [ ] Validate CRM mapping, unique IDs, idempotency, consent and access control.
- [ ] Missing schema blocks promotion; volume outside ±20%, freshness >24h, missingness > baseline +5 percentage points and median drift >20% trigger review.
- [ ] Test shadow hides all scores, pilot only exposes North, full exposes all, rollback hides all.
- [ ] Verify status and override audit records; train reps and managers.
- [ ] Obtain signed approval, incident contact list and tested restore procedure.

## Monitoring dashboard specification
Data engineering: schema, volume, missingness and freshness every batch; alert operations immediately on failure. DS: drift weekly; review AUC, precision, recall, calibration monthly once labels mature; investigate AUC drop >0.05 or sustained drift. Sales managers: daily score usage, overrides, follow-up and weekly conversion by region; target >=85% active adoption. Engineering: p95 latency <500ms, availability >=99.9% proposed, monitor continuously. Retrain only after confirmed deterioration, new labels, validation and approval. Prototype implements manual checks and audit events, not automated alert delivery or all live KPIs.

## Training pack
Managers: 45-minute session on prioritization, dashboard, escalation and adoption coaching. Reps: 30-minute demo of CRM scores, high/medium/low bands, consent, overrides and recording outcomes; five scenario questions with >=80% pass. Scores are advisory; never override contact restrictions. Capture feedback and review weekly.

## Rollback
Stop score exposure, revert to unscored routing, notify sales and engineering, preserve audit and outcomes, restore last approved model/pipeline after diagnosis and repeat shadow checks. Demo rollback changes visibility only; production rollback requires routing and artifact restoration.

## Experiment
Randomize eligible leads 1:1 within region, prevent cross-arm contamination, use intention-to-treat conversion within a fixed 30-day outcome window. Two-sided alpha 0.05, power 80%, target 10% relative lift. Use planner with real baseline and daily eligible volume; add 30 days for outcome maturation. Cluster randomization requires design-effect adjustment. No simulated outcome is evidence of real lift.

## Readiness review
No-go until CRM/security tests, actual monitoring, owner sign-off, training, rollback drill and fixed launch date confirmed. Remaining risks: domain shift, delayed labels, low adoption, score misuse, pipeline outages and experiment contamination. This is a local prototype, not approved production software.
