# LiftLoop

Closed-loop incrementality measurement for in-store Retail Media campaigns.

A brand ran a campaign across a set of Intermarché / Bricomarché stores. Did it
actually move sales, or would those sales have happened anyway? LiftLoop answers
that with a matched-market design: compare the exposed stores against similar
control stores that did not run the campaign, and report the incremental lift
with a confidence interval — the unified measurement number the delivery side and
the brand both need.

## Method

Difference-in-differences on a per-store sales panel:

```
counterfactual = exposed_pre × (control_flight / control_pre)
relative_lift  = exposed_flight / counterfactual − 1
```

Anything that moved both groups (seasonality, weather, a national promo) cancels
out; what remains is the campaign effect. The point estimate is computed in
BigQuery; the 95% CI and p-value come from a **store-level bootstrap** rather than
a normality assumption the sales data rarely meets. See `src/liftloop/lift.py`
and `tests/test_lift.py`.

## Data flow

```
 device impressions ─┐
 loyalty baskets    ─┤ dbt → store_daily_sales → campaign_lift (pre/flight panel)
 campaign calendar  ─┘                                 │
 matched controls ──────────────────────────────────► │
                                                       ▼
                              estimate_lift()  ──►  marts.campaign_lift_result
                              (Vertex AI job for very large campaigns)
```

## Why exposed vs control

You cannot read lift off exposed stores alone — their sales also rise for reasons
that have nothing to do with the campaign. `src/liftloop/matching.py` selects
control stores within the same banner and country, nearest on pre-period sales,
each used once, so the two groups are comparable before the flight begins.

## Local vs Vertex AI

Most campaigns run the local diff-in-diff estimator in seconds. Campaigns above
`vertex_store_threshold` exposed stores are handed to a Vertex AI custom job
(`src/liftloop/vertex.py`) that fits a learned counterfactual (synthetic control)
and writes its result back to the same table — same contract, heavier model.

## Layout

| Path | What it is |
|------|------------|
| `src/liftloop/lift.py`        | Diff-in-diff estimator + bootstrap CI / p-value |
| `src/liftloop/matching.py`    | Control-store selection |
| `src/liftloop/attribution.py` | Load the campaign panel from BigQuery, write the result |
| `src/liftloop/vertex.py`      | Submit the scaled model as a Vertex AI custom job |
| `src/liftloop/pipeline.py`    | Entrypoint, routes local vs Vertex by campaign size |
| `dbt/models/`                 | `store_daily_sales`, `campaign_exposure`, `campaign_lift` |
| `terraform/`                  | BigQuery result table + Vertex staging/registry/IAM |
| `.gitlab-ci.yml`              | ruff → pytest → `dbt build` |

## Run locally

```bash
pip install -e ".[dev]"
pytest -q
liftloop --campaign-id CMP-2026-ACTIVIA --flight-days 14 --no-build
```

> Portfolio project. Schemas and identifiers are illustrative, not production data.
