# FinTech User Onboarding Funnel, Cohort Retention & A/B Testing

End-to-end product analytics case study on a `50,000`-user FinTech dataset using **Python**, **NumPy**, **Pandas**, and **Matplotlib**.

## Key Findings
- **Onboarding Funnel Bottleneck:** Out of `50,000` app installs, `13,163` users (`26.33%`) completed their first transaction, with **KYC Completion** (`58.75%` step conversion from `39,003` phone-verified users to `22,913` KYC-completed users) acting as the primary funnel bottleneck.
- **Statistical A/B Test (`One-Click KYC`):** Treatment reached **63.77%** KYC completion (`12,430 / 19,491`) vs. **53.73%** in Control (`10,483 / 19,512`)—a **+10.05 percentage point** (`+18.70%` relative) lift (`Z = 20.15`, `p < 0.001`, statistically significant at `alpha = 0.05`).
- **Cohort Retention:** Monthly signup cohorts (`2026-01` to `2026-06`) show steep post-activation drop-off from `M0` (`100%`) to `M1` (`~49.9%–54.0%`), flattening into gradual long-term retention (`26.7%` at `M5` for the `2026-01` cohort).

## Project Structure
- `01_generate_and_funnel.py` — Generates `fintech_users.csv` (`50,000` users), computes onboarding conversion funnel metrics, and exports `onboarding_funnel.png`.
- `02_ab_test_and_cohorts.py` — Runs two-proportion z-test on KYC completion, computes monthly cohort retention tables, and exports `cohort_retention.png`.
- `onboarding_funnel.png` & `cohort_retention.png` — Visual charts for funnel drop-offs and cohort retention.