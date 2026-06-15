# SteelMind AI
## Agentic Industrial Maintenance Intelligence Platform for Steel Manufacturing

---

# Overview

SteelMind AI is an intelligent maintenance support platform designed for industrial equipment operating in steel manufacturing environments.

The platform combines:

- Predictive Maintenance
- Failure Diagnosis
- Risk Assessment
- Spare Parts Intelligence
- Maintenance Planning
- Alert Monitoring
- Knowledge Retrieval (RAG)
- Feedback Learning

into a unified AI-driven decision support system.

The objective is to help reliability engineers, maintenance teams, and plant managers reduce downtime, improve equipment availability, optimize maintenance planning, and enhance operational efficiency.

---

# Problem Statement

Industrial steel plants operate thousands of critical assets including:

- Pumps
- Motors
- Compressors
- Conveyors
- Fans
- Hydraulic Systems
- Cooling Systems

Unexpected equipment failures can result in:

- Production losses
- Increased maintenance costs
- Safety risks
- Inventory shortages
- Reduced plant availability

There is a need for an intelligent, context-aware maintenance support system capable of:

- Detecting anomalies
- Predicting failures
- Assessing business risk
- Recommending maintenance actions
- Providing engineering knowledge
- Optimizing spare inventory

SteelMind AI addresses these challenges through a multi-agent architecture.

---

# System Architecture

```text
                    ┌────────────────────┐
                    │  Sensor Data       │
                    └─────────┬──────────┘
                              │
                              ▼
                    ┌────────────────────┐
                    │ Diagnosis Agent    │
                    └─────────┬──────────┘
                              │
                              ▼
                    ┌────────────────────┐
                    │ Risk Agent         │
                    └─────────┬──────────┘
                              │
                              ▼
                    ┌────────────────────┐
                    │ Prediction Agent   │
                    └─────────┬──────────┘
                              │
                              ▼
                    ┌────────────────────┐
                    │ Maintenance Agent  │
                    └─────────┬──────────┘
                              │
                              ▼
                    ┌────────────────────┐
                    │ Alert Center       │
                    └─────────┬──────────┘
                              │
                              ▼
                    ┌────────────────────┐
                    │ Spare Intelligence │
                    └─────────┬──────────┘
                              │
                              ▼
                    ┌────────────────────┐
                    │ Knowledge Agent    │
                    │ (RAG + Gemini)     │
                    └─────────┬──────────┘
                              │
                              ▼
                    ┌────────────────────┐
                    │ Streamlit UI       │
                    └────────────────────┘
```

---

# Key Features

- Multi-Agent Maintenance Intelligence
- Predictive Maintenance using XGBoost
- Failure Diagnosis Engine
- Remaining Useful Life Estimation
- Risk Assessment Framework
- Retrieval-Augmented Generation (RAG)
- Gemini 2.5 Flash Integration
- ChromaDB Vector Search
- Alert Monitoring and Prioritization
- Spare Parts Intelligence
- Inventory Optimization
- Maintenance Planning
- Feedback Learning System
- Executive Reliability Dashboard
- Interactive Streamlit Interface

---

# Technology Stack

## Programming Language

- Python

## Frontend

- Streamlit

## Machine Learning

- Scikit-Learn
- XGBoost
- SHAP

## Data Processing

- Pandas
- NumPy

## Visualization

- Plotly
- Matplotlib

## Vector Database

- ChromaDB

## Embedding Model

- Sentence Transformers
- all-MiniLM-L6-v2

## LLM

- Gemini 2.5 Flash
- Google GenAI API

## Agent Framework

- LangChain
- LangGraph
- LangChain Community

## Utilities

- Joblib
- OpenPyXL
- tqdm
- python-dotenv

---

# Multi-Agent Architecture

## Orchestrator Agent

Coordinates all agents and manages the end-to-end maintenance workflow.

Responsibilities:

- Workflow orchestration
- Agent coordination
- Incident analysis
- Consolidated recommendations

---

## Diagnosis Agent

Performs rule-based equipment diagnosis.

Supported failures:

- Bearing Failure
- Motor Overheating
- Pressure Spike
- Hydraulic Leakage
- Electrical Fault

Outputs:

- Failure Type
- Confidence
- Risk Level
- Evidence

---

## Risk Agent

Calculates business and operational risk.

Risk Score Formula:

```text
Risk Score = (Failure Risk × 50%) + (Equipment Criticality × 30%) + (Spare Risk × 20%)
```

Outputs:

- Risk Score
- Priority
- Business Impact
- Downtime Estimate

---

## Prediction Agent

Uses XGBoost for predictive maintenance.

Outputs:

- Failure Probability
- Failure Prediction
- Remaining Useful Life (RUL)
- Recommended Action Window

---

## Maintenance Planner Agent

Generates maintenance recommendations.

Outputs:

- Maintenance Type
- Recommended Action
- Estimated Duration
- Estimated Cost
- Spare Requirements

---

## Alert Agent

Manages and analyzes plant alerts.

Features:

- Alert Monitoring
- Severity Distribution
- Resolution Tracking
- Critical Alert Queue

---

## Knowledge Agent

Retrieval-Augmented Generation (RAG) system.

Capabilities:

- SOP Retrieval
- Engineering Guidance
- Failure Troubleshooting
- Maintenance Knowledge Search

Technology:

- ChromaDB
- Sentence Transformers
- Gemini 2.5 Flash

---

## Feedback Agent

Captures engineer feedback and recommendation effectiveness.

Tracks:

- Ratings
- Resolution Status
- Comments
- Recommendation Quality

---

# Data Flow

```text
Sensor Data
    ↓
Feature Engineering
    ↓
Failure Diagnosis
    ↓
Risk Assessment
    ↓
Failure Prediction
    ↓
Maintenance Planning
    ↓
Alert Generation
    ↓
Spare Intelligence
    ↓
Knowledge Retrieval
    ↓
Engineer Feedback
```

---

# Dataset Overview

## Sensor Readings

Columns:

```text
reading_id
timestamp
equipment_id
equipment_type
plant_section
manufacturer
criticality
temperature
vibration
pressure
current
rpm
humidity
health_score
anomaly_flag
failure_type
```

---

## Equipment Master

```text
equipment_id
equipment_name
equipment_type
plant_section
manufacturer
installation_date
criticality
rated_power_kw
expected_life_years
status
```

---

## Failure Records

```text
failure_id
equipment_id
equipment_type
plant_section
failure_type
severity
root_cause
downtime_hours
repair_cost
failure_date
resolved_date
engineer
maintenance_action
```

---

## Maintenance History

```text
maintenance_id
equipment_id
equipment_type
maintenance_type
maintenance_date
engineer
work_order_id
maintenance_action
duration_hours
cost
parts_used
status
remarks
```

---

## Spare Parts Inventory

```text
spare_id
spare_name
equipment_type
stock_available
reorder_level
supplier
lead_time_days
cost
warehouse_location
critical_spare
last_restock_date
```

---

# Health Score Logic

Health Score ranges from:

```text
0 → Failed Equipment
100 → Perfect Equipment
```

Initial Score:

```python
health = 100
```

Penalties:

| Condition | Penalty |
|------------|----------|
| Temperature > 90 | -35 |
| Temperature > 80 | -15 |
| Vibration > 8 | -35 |
| Vibration > 5 | -15 |
| Current > 250 | -35 |
| Current > 200 | -15 |
| Pressure > 15 | -25 |
| Pressure < 2 | -25 |

Random noise:

```python
health += random(-5,+5)
```

Final score:

```text
0 ≤ Health Score ≤ 100
```

---

# Alert Generation Logic

Alerts are generated from detected anomalies.

Supported Alerts:

- Overheating Alert
- High Vibration Alert
- Pressure Spike Alert
- Electrical Fault Alert
- Cooling Failure Alert
- Hydraulic Leakage Alert
- Lubrication Alert

Severity Levels:

```text
Low
Medium
High
Critical
```

Status Distribution:

| Status | Probability |
|----------|------------|
| Open | 15% |
| In Progress | 20% |
| Resolved | 65% |

---

# Failure Prediction Model

## Algorithm

```text
XGBoost Classifier
```

## Input Features

```text
temperature
vibration
pressure
current
rpm
humidity
health_score
```

## Target Variable

```text
failure_binary

0 = Normal
1 = Failure
```

---

# Prediction Pipeline

```text
Sensor Readings
        ↓
Feature Extraction
        ↓
XGBoost Model
        ↓
Failure Probability
        ↓
Failure / Normal Prediction
        ↓
RUL Estimation
        ↓
Maintenance Recommendation
```

---

# Remaining Useful Life (RUL)

| Health Score | RUL |
|--------------|------|
| ≥95 | 180 Days |
| ≥85 | 120 Days |
| ≥75 | 90 Days |
| ≥65 | 60 Days |
| ≥50 | 30 Days |
| ≥35 | 14 Days |
| ≥20 | 7 Days |
| <20 | 3 Days |

---

# Model Performance

| Metric | Value |
|----------|----------|
| Accuracy | 1.00 |
| Precision | 1.00 |
| Recall | 1.00 |
| F1 Score | 1.00 |

### Note

The model is trained and evaluated on synthetic data generated from predefined industrial failure scenarios.

Performance metrics demonstrate system functionality and are not representative of real-world production deployment performance.

---

# Application Modules

## 1. Dashboard

The Executive Dashboard provides a real-time overview of plant reliability, maintenance performance, operational risks, and asset health.

Key capabilities:

- Total Asset Monitoring
- Active Alert Monitoring
- Critical Asset Tracking
- MTBF / MTTR Monitoring
- Availability Tracking
- Health Score Monitoring
- AI Generated Executive Insights
- Failure Trend Analysis
- Plant Performance Monitoring
- Reliability KPIs
- Risk Prioritization

Business value:

Provides management-level visibility into plant reliability and maintenance performance from a single screen.

---

## 2. Equipment Explorer

Provides a complete 360° view of every equipment asset.

Key capabilities:

- Equipment Profile
- Asset Metadata
- Manufacturer Information
- Criticality Assessment
- Maintenance History
- Failure History
- Failure Distribution Analysis
- Maintenance Cost Analysis
- Asset Status Monitoring

Business value:

Allows engineers to investigate asset history and reliability performance before maintenance decisions.

---

## 3. Incident Analysis

AI-powered incident investigation and root cause analysis workspace.

Key capabilities:

- Equipment Selection
- Live Sensor Input
- Failure Diagnosis
- Confidence Scoring
- Risk Assessment
- Failure Probability Prediction
- Remaining Useful Life Estimation
- Maintenance Planning
- Spare Recommendation
- Detailed Incident Report

Agents involved:

- Diagnosis Agent
- Risk Agent
- Prediction Agent
- Maintenance Agent
- Orchestrator Agent

Business value:

Accelerates engineering decision-making during abnormal operating conditions and equipment failures.

---

## 4. Knowledge Assistant

Retrieval-Augmented Generation (RAG) based engineering assistant.

Key capabilities:

- Maintenance Question Answering
- SOP Retrieval
- Troubleshooting Guidance
- Failure Analysis Support
- Repair Recommendations
- Spare Part Guidance
- Knowledge Source Traceability

Technology:

- ChromaDB
- Sentence Transformers
- Gemini 2.5 Flash

Business value:

Provides engineers with instant access to maintenance knowledge and operational best practices.

---

## 5. Feedback Learning

Captures feedback on AI recommendations and maintenance outcomes.

Key capabilities:

- Engineer Feedback Submission
- Recommendation Rating
- Resolution Tracking
- Feedback Analytics
- Resolution Rate Monitoring
- Recommendation Effectiveness Measurement
- Continuous Improvement Tracking

Business value:

Creates a feedback loop that enables future optimization of maintenance recommendations.

---

## 6. Alert Center

Centralized alert monitoring and operational risk management system.

Key capabilities:

- Alert Monitoring
- Severity Analysis
- Status Tracking
- Health Distribution Analysis
- Alert Type Analysis
- Plant-wise Alert Analysis
- Open Critical Alert Queue
- High-Risk Equipment Identification
- Recent Alert Monitoring

Business value:

Provides operational visibility into ongoing equipment risks and maintenance priorities.

---

## 7. Predictive Maintenance

Advanced predictive analytics platform for asset reliability management.

Key capabilities:

- Failure Probability Prediction
- Remaining Useful Life Estimation
- Asset Risk Scoring
- Critical Asset Identification
- Failure Forecasting
- Maintenance Intelligence
- Spare Readiness Analysis
- Supply Chain Risk Monitoring
- Reliability Metrics
- Availability Analysis
- Maintenance Cost Analytics

Machine Learning Model:

- XGBoost Classifier

Business value:

Enables proactive maintenance planning and reduction of unplanned downtime.

---

## 8. Spare Intelligence

Inventory optimization and spare parts decision-support platform.

Key capabilities:

- Inventory Health Monitoring
- Stockout Risk Detection
- Reorder Intelligence
- Supplier Analytics
- Spare Demand Forecasting
- Procurement Risk Analysis
- Predicted Spare Consumption
- ABC Inventory Analysis
- Inventory Value Monitoring
- Lead Time Analysis

Business value:

Ensures spare availability while minimizing inventory carrying costs.

---

# Platform Screens

The SteelMind AI platform consists of eight integrated modules:

| Module | Purpose |
|----------|----------|
| Dashboard | Executive overview of plant reliability and operational health |
| Equipment Explorer | Asset profile, maintenance history, and failure history |
| Incident Analysis | AI-powered diagnosis, prediction, and maintenance planning |
| Knowledge Assistant | RAG-based engineering knowledge retrieval |
| Feedback Learning | Recommendation feedback and continuous improvement |
| Alert Center | Alert monitoring and operational risk management |
| Predictive Maintenance | Failure prediction and remaining useful life estimation |
| Spare Intelligence | Inventory optimization and procurement intelligence |

Together, these modules provide end-to-end maintenance decision support for steel manufacturing operations.

---

# Installation

## Clone Repository

```bash
git clone <repository_url>
cd SteelMind-AI
```

## Create Virtual Environment

```bash
python -m venv venv
```

### Windows

```bash
venv\Scripts\activate
```

### Linux/Mac

```bash
source venv/bin/activate
```

---

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

# Configuration

Create a `.env` file:

```env
GEMINI_API_KEY=YOUR_API_KEY
```

or configure Streamlit secrets.

---

# Running The Application

```bash
streamlit run app/streamlit_app.py
```

Application launches in the browser.

---

# Sample Input

```json
{
  "temperature": 122,
  "vibration": 9.4,
  "pressure": 0,
  "current": 180,
  "rpm": 1600,
  "humidity": 55,
  "health_score": 45
}
```

---

# Sample Output

```json
{
  "prediction": "Failure",
  "failure_probability": 99.45,
  "health_score": 45,
  "remaining_useful_life_days": 14,
  "recommended_action_window": "Immediate Action Required"
}
```

---

# Alignment with Problem Statement

The project was developed to address the need for an intelligent maintenance support system in steel manufacturing environments.

SteelMind AI satisfies the major requirements through the following capabilities:

| Requirement | Implemented Module |
|------------|-------------------|
| Equipment Monitoring | Dashboard |
| Failure Diagnosis | Incident Analysis |
| Predictive Maintenance | Predictive Maintenance |
| Remaining Useful Life Estimation | Prediction Agent |
| Maintenance Planning | Maintenance Planner Agent |
| Alert Monitoring | Alert Center |
| Spare Optimization | Spare Intelligence |
| Knowledge Retrieval | Knowledge Assistant |
| Feedback Learning | Feedback Learning |
| Risk Assessment | Risk Agent |
| Multi-Agent Reasoning | Orchestrator Agent |

The platform integrates predictive analytics, engineering knowledge retrieval, maintenance planning, risk assessment, and inventory intelligence into a unified maintenance ecosystem.

---

# Assumptions

- Equipment data represents a steel manufacturing environment.
- Failure scenarios are synthetic but realistic.
- Historical records are available for analysis.
- Sensor readings are continuously collected.
- Spare inventory information is maintained.

---

# Limitations

- Uses synthetic data.
- Health score is rule-based.
- RUL estimation is heuristic-based.
- Alert generation is simulation-driven.
- Real-world deployment requires live sensor integration.
- Model performance may differ on production data.

---

# Future Enhancements

- Real-time IoT integration
- Time-series forecasting models
- Deep learning-based RUL estimation
- SAP/ERP integration
- Automated work order generation
- Mobile application support
- Multi-plant deployment
- Streaming analytics pipeline

---

# Conclusion

SteelMind AI demonstrates an end-to-end intelligent maintenance ecosystem for steel manufacturing operations. By combining predictive analytics, retrieval-augmented knowledge systems, maintenance planning, risk assessment, and spare intelligence, the platform provides actionable insights that can help reduce downtime, improve reliability, and optimize maintenance operations.