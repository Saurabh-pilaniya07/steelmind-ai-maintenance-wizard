## User Query Example
        - Motor MTR-0145 temperature is 122°C and vibration is 9.4 mm/s.
        - What should I do?

## Step 1
# Orchestrator Agent

Responsibilities: - Understand query
                  - Identify equipment
                  - Determine required agents

Decision: - Diagnosis Agent
          - Prediction Agent
          - Risk Agent
          - Knowledge Agent

    must be invoked.

## Step 2
# Diagnosis Agent

Uses: - sensor_readings.csv
      - failure_records.csv
      - anomaly_alerts.csv

Produces: 
        - Likely Failure: Bearing Failure
        - Confidence: 92%
        - Evidence: High temperature + high vibration

## Step 3
# Prediction Agent

Uses: - sensor history
      - health score
      - failure history

Produces: 
        - Failure Probability: 87%
        - Estimated RUL: 5 days

## Step 4
# Risk Agent

Uses: - criticality
      - spare inventory
      - failure severity

Produces:
        - Risk Score: Critical
        - Estimated Downtime: 36 hours
        - Business Impact: High

## Step 5
# Knowledge Agent

Uses: - RAG
      - Manuals
      - SOPs
      - Playbooks

Produces: - Relevant SOP
          - Bearing Replacement Procedure
          - Safety Steps

## Step 6
# Maintenance Planner Agent

Uses: - maintenance_history.csv
      - spare_parts_inventory.csv

Produces: - Recommended Action
          - Required Spare Parts
          - Estimated Cost
          - Estimated Duration

## Step 7
# Orchestrator Agent
                Combines outputs.

Returns: - Issue Summary
         - Root Cause
         - Failure Probability
         - Risk Assessment
         - Maintenance Plan
         - Required Parts
         - Supporting Evidence

## Tool Mapping
# Diagnosis Agent

Tools: - Pandas
       - Failure Analytics
       - Rule Engine

# Prediction Agent

Tools: - XGBoost
       - Random Forest
       - Time Series Analysis

# Risk Agent

Tools: - Risk Scoring Engine

# Knowledge Agent

Tools: - ChromaDB
       - Sentence Transformers
       - LLM

# Maintenance Planner

Tools: - Maintenance History Analytics
       - Inventory Analytics

# Final Goal
    Create a system where:

                        One User Query
                               ↓
                        Multiple Agents
                               ↓
                        Collaborative Reasoning
                               ↓
                        Final Explainable Answer