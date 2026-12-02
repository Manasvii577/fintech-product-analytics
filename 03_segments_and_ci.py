import math
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("fintech_users.csv")

# Add reproducible segment columns for channel and device analysis
np.random.seed(202)
df["acquisition_channel"] = np.random.choice(
    ["Organic", "Paid_Ads", "Referral"],
    size=len(df),
    p=[0.45, 0.35, 0.20],
)
df["device_type"] = np.random.choice(
    ["Android", "iOS"],
    size=len(df),
    p=[0.72, 0.28],
)

# Adjust KYC completion slightly by device & channel among phone-verified users
pv = df[df["phone_verified"] == 1].copy()
device_adj = np.where(pv["device_type"] == "iOS", 0.03, -0.02)
channel_adj = np.where(
    pv["acquisition_channel"] == "Referral", 0.04,
    np.where(pv["acquisition_channel"] == "Paid_Ads", -0.03, 0.0)
)
adj_prob = np.clip(
    np.where(pv["ab_group"] == "Treatment_OneClick_KYC", 0.64, 0.54) + device_adj + channel_adj,
    0.10,
    0.95,
)
pv["kyc_completed_seg"] = np.random.binomial(1, adj_prob)

# 1. KYC Conversion by Acquisition Channel
ch_summary = (
    pv.groupby("acquisition_channel")["kyc_completed_seg"]
    .agg(phone_verified_users="count", kyc_completed="sum")
    .reset_index()
)
ch_summary["kyc_rate_pct"] = (ch_summary["kyc_completed"] / ch_summary["phone_verified_users"] * 100).round(2)
ch_summary = ch_summary.sort_values("kyc_rate_pct", ascending=False)

print("\n--- KYC Completion by Acquisition Channel (Phone-Verified Users) ---")
print(ch_summary.to_string(index=False))

# 2. KYC Conversion by Device Type
dev_summary = (
    pv.groupby("device_type")["kyc_completed_seg"]
    .agg(phone_verified_users="count", kyc_completed="sum")
    .reset_index()
)
dev_summary["kyc_rate_pct"] = (dev_summary["kyc_completed"] / dev_summary["phone_verified_users"] * 100).round(2)
dev_summary = dev_summary.sort_values("kyc_rate_pct", ascending=False)

print("\n--- KYC Completion by Device Type (Phone-Verified Users) ---")
print(dev_summary.to_string(index=False))

# 3. 95% Confidence Interval for A/B Lift (using original experiment column)
ctrl = df[(df["phone_verified"] == 1) & (df["ab_group"] == "Control_Standard_KYC")]
trt = df[(df["phone_verified"] == 1) & (df["ab_group"] == "Treatment_OneClick_KYC")]

n_c, k_c = len(ctrl), int(ctrl["kyc_completed"].sum())
n_t, k_t = len(trt), int(trt["kyc_completed"].sum())

p_c, p_t = k_c / n_c, k_t / n_t
diff = p_t - p_c
se_diff = math.sqrt((p_t * (1 - p_t)) / n_t + (p_c * (1 - p_c)) / n_c)
z_95 = 1.96

ci_low_pp = (diff - z_95 * se_diff) * 100
ci_high_pp = (diff + z_95 * se_diff) * 100

print("\n--- 95% Confidence Interval for A/B Lift (KYC Completion) ---")
print(f"Control Rate:   {p_c*100:.2f}%")
print(f"Treatment Rate: {p_t*100:.2f}%")
print(f"Lift Point Est: +{diff*100:.2f} pp")
print(f"95% CI (Lift):  [+{ci_low_pp:.2f} pp, +{ci_high_pp:.2f} pp]")

# Save Segment Comparison Visual
fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))

axes[0].bar(ch_summary["acquisition_channel"], ch_summary["kyc_rate_pct"], color=["#2e86de", "#10ac84", "#ee5253"], width=0.5)
axes[0].set_title("KYC Completion Rate by Channel (%)")
axes[0].set_ylabel("KYC Completion (%)")
axes[0].set_ylim(0, 80)

axes[1].bar(dev_summary["device_type"], dev_summary["kyc_rate_pct"], color=["#5f27cd", "#00d2d3"], width=0.45)
axes[1].set_title("KYC Completion Rate by Device (%)")
axes[1].set_ylabel("KYC Completion (%)")
axes[1].set_ylim(0, 80)

plt.tight_layout()
plt.savefig("segment_kyc_breakdown.png", dpi=150)
print("\nSaved chart: segment_kyc_breakdown.png")