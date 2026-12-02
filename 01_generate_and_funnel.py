import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

np.random.seed(42)
n_users = 50000

# Generate realistic FinTech user cohort & A/B experiment data
signup_months = np.random.choice(
    ["2026-01", "2026-02", "2026-03", "2026-04", "2026-05", "2026-06"],
    size=n_users,
    p=[0.14, 0.15, 0.17, 0.18, 0.18, 0.18],
)
ab_group = np.random.choice(["Control_Standard_KYC", "Treatment_OneClick_KYC"], size=n_users)

# Funnel stage progression probabilities
app_install = np.ones(n_users, dtype=int)
phone_verified = np.random.binomial(1, 0.78, n_users)

# KYC completion differs by A/B variant
kyc_prob = np.where(ab_group == "Treatment_OneClick_KYC", 0.64, 0.54)
kyc_completed = phone_verified * np.random.binomial(1, kyc_prob)

bank_linked = kyc_completed * np.random.binomial(1, 0.72, n_users)
first_txn = bank_linked * np.random.binomial(1, 0.81, n_users)

df = pd.DataFrame({
    "user_id": [f"U{100000 + i}" for i in range(n_users)],
    "signup_month": signup_months,
    "ab_group": ab_group,
    "app_install": app_install,
    "phone_verified": phone_verified,
    "kyc_completed": kyc_completed,
    "bank_linked": bank_linked,
    "first_txn": first_txn,
})

df.to_csv("fintech_users.csv", index=False)

# Overall Funnel Summary
stages = ["app_install", "phone_verified", "kyc_completed", "bank_linked", "first_txn"]
labels = ["1. App Install", "2. Phone Verified", "3. KYC Completed", "4. Bank Linked", "5. First Transaction"]
counts = [int(df[s].sum()) for s in stages]

funnel_df = pd.DataFrame({
    "stage": labels,
    "users": counts,
    "pct_of_installs": [round(100 * c / counts[0], 2) for c in counts],
})
funnel_df["step_conversion_pct"] = (
    funnel_df["users"] / funnel_df["users"].shift(1).fillna(funnel_df["users"]) * 100
).round(2)

print("\n--- FinTech Onboarding Conversion Funnel ---")
print(funnel_df.to_string(index=False))

# Save Funnel Visual
plt.figure(figsize=(9, 4.8))
plt.barh(funnel_df["stage"][::-1], funnel_df["pct_of_installs"][::-1], color="#1f77b4")
plt.xlabel("Users Retained from Install (%)")
plt.title("FinTech User Onboarding Funnel (50,000 Users)")
for idx, val in enumerate(funnel_df["pct_of_installs"][::-1]):
    plt.text(val + 1, idx, f"{val}%", va="center", fontweight="bold")
plt.xlim(0, 112)
plt.tight_layout()
plt.savefig("onboarding_funnel.png", dpi=150)
print("\nSaved dataset: fintech_users.csv & chart: onboarding_funnel.png")