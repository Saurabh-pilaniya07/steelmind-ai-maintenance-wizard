from pathlib import Path
import pandas as pd
import numpy as np

# =====================================================
# PATHS
# =====================================================

BASE_DIR = Path("data")

SYNTHETIC_DIR = BASE_DIR / "synthetic"

KB_DIR = BASE_DIR / "knowledge_base"

MANUALS_DIR = KB_DIR / "manuals"
SOPS_DIR = KB_DIR / "sops"
PLAYBOOKS_DIR = KB_DIR / "playbooks"
ANALYTICS_DIR = KB_DIR / "analytics_docs"

for folder in [
    MANUALS_DIR,
    SOPS_DIR,
    PLAYBOOKS_DIR,
    ANALYTICS_DIR
]:
    folder.mkdir(parents=True, exist_ok=True)

# =====================================================
# LOAD DATA
# =====================================================

equipment_df = pd.read_csv(
    SYNTHETIC_DIR / "equipment_master.csv"
)

failure_df = pd.read_csv(
    SYNTHETIC_DIR / "failure_records.csv"
)

maintenance_df = pd.read_csv(
    SYNTHETIC_DIR / "maintenance_history.csv"
)

spares_df = pd.read_csv(
    SYNTHETIC_DIR / "spare_parts_inventory.csv"
)

alerts_df = pd.read_csv(
    SYNTHETIC_DIR / "anomaly_alerts.csv"
)

# =====================================================
# HELPERS
# =====================================================

def save_doc(path, content):

    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

# =====================================================
# EQUIPMENT MANUALS
# =====================================================

equipment_types = sorted(
    equipment_df["equipment_type"].unique()
)

for equipment in equipment_types:

    failures = failure_df[
        failure_df["equipment_type"] == equipment
    ]

    top_failures = (
        failures["failure_type"]
        .value_counts()
        .head(5)
        .index
        .tolist()
    )

    doc = f"""
# {equipment} Manual

## Overview

{equipment} is a critical asset used within steel manufacturing operations.

## Common Failure Modes

{chr(10).join(['- ' + x for x in top_failures])}

## Inspection Checklist

- Visual Inspection
- Temperature Check
- Vibration Check
- Electrical Check
- Safety Validation

## Maintenance Best Practices

- Follow preventive maintenance schedule
- Maintain lubrication standards
- Monitor sensor readings regularly

## Safety Notes

Always isolate equipment before inspection.

## References

Related SOPs and Failure Playbooks.
"""

    save_doc(
        MANUALS_DIR / f"{equipment.lower().replace(' ','_')}_manual.md",
        doc
    )

# =====================================================
# SOPS
# =====================================================

sop_names = [

    "bearing_replacement",
    "lubrication",
    "motor_inspection",
    "electrical_fault",
    "cooling_system",
    "hydraulic_maintenance",
    "pressure_system",
    "conveyor_inspection",
    "gearbox_maintenance",
    "compressor_maintenance"

]

for sop in sop_names:

    doc = f"""
# {sop.replace('_',' ').title()} SOP

## Purpose

Standard operating procedure for {sop.replace('_',' ')}.

## Required Tools

- PPE
- Inspection Kit
- Maintenance Toolkit

## Procedure

1. Isolate equipment
2. Verify safety conditions
3. Execute maintenance task
4. Validate operation
5. Document completion

## Safety Notes

Follow Lockout/Tagout procedures.

## Escalation Criteria

Escalate if abnormal conditions persist.
"""

    save_doc(
        SOPS_DIR / f"{sop}_sop.md",
        doc
    )

# =====================================================
# FAILURE PLAYBOOKS
# =====================================================

failure_types = sorted(
    failure_df["failure_type"].unique()
)

for failure in failure_types:

    subset = failure_df[
        failure_df["failure_type"] == failure
    ]

    avg_cost = round(
        subset["repair_cost"].mean(),
        2
    )

    avg_downtime = round(
        subset["downtime_hours"].mean(),
        2
    )

    common_root = (
        subset["root_cause"]
        .mode()[0]
    )

    doc = f"""
# {failure} Playbook

## Symptoms

Associated sensor anomalies and alerts.

## Root Cause

Most Common:

{common_root}

## Historical Statistics

Occurrences:
{len(subset)}

Average Downtime:
{avg_downtime} hours

Average Repair Cost:
{avg_cost}

## Diagnosis Steps

1. Validate sensor readings
2. Review alert history
3. Inspect equipment

## Recommended Actions

Follow relevant SOP and maintenance guide.

## Risk Level

High if unresolved.
"""

    save_doc(
        PLAYBOOKS_DIR /
        f"{failure.lower().replace(' ','_')}_playbook.md",
        doc
    )

# =====================================================
# ANALYTICS DOCS
# =====================================================

top_failures = (
    failure_df["failure_type"]
    .value_counts()
)

content = f"""
# Top Failure Modes Analysis

## Most Frequent Failures

{top_failures.to_string()}

## Recommendation

Focus preventive maintenance on
high-frequency failure modes.
"""

save_doc(
    ANALYTICS_DIR / "top_failure_modes.md",
    content
)

# -----------------------------------------------------

downtime = (
    failure_df
    .groupby("failure_type")["downtime_hours"]
    .mean()
    .sort_values(ascending=False)
)

content = f"""
# Downtime Analysis

## Average Downtime By Failure

{downtime.to_string()}
"""

save_doc(
    ANALYTICS_DIR / "downtime_analysis.md",
    content
)

# -----------------------------------------------------

costs = (
    failure_df
    .groupby("failure_type")["repair_cost"]
    .mean()
    .sort_values(ascending=False)
)

content = f"""
# Repair Cost Analysis

## Average Repair Cost

{costs.to_string()}
"""

save_doc(
    ANALYTICS_DIR / "repair_cost_analysis.md",
    content
)

# -----------------------------------------------------

critical_spares = (
    spares_df[
        spares_df["critical_spare"] == "Yes"
    ]
)

content = f"""
# Critical Spare Analysis

Critical Spare Count:

{len(critical_spares)}

Recommendation:

Monitor stock levels and
reorder before shortage.
"""

save_doc(
    ANALYTICS_DIR /
    "critical_spare_analysis.md",
    content
)

# -----------------------------------------------------

alerts = (
    alerts_df["alert_type"]
    .value_counts()
)

content = f"""
# Alert Trends

{alerts.to_string()}

Recommendation:

Investigate recurring alerts.
"""

save_doc(
    ANALYTICS_DIR /
    "alert_trends.md",
    content
)

# =====================================================
# SUMMARY
# =====================================================

manual_count = len(
    list(MANUALS_DIR.glob("*.md"))
)

sop_count = len(
    list(SOPS_DIR.glob("*.md"))
)

playbook_count = len(
    list(PLAYBOOKS_DIR.glob("*.md"))
)

analytics_count = len(
    list(ANALYTICS_DIR.glob("*.md"))
)

print("=" * 60)
print("KNOWLEDGE BASE GENERATED")
print("=" * 60)

print(f"Manuals      : {manual_count}")
print(f"SOPs         : {sop_count}")
print(f"Playbooks    : {playbook_count}")
print(f"Analytics    : {analytics_count}")

print("=" * 60)