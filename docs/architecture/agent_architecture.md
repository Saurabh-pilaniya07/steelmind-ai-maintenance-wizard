### SteelMind AI Multi-Agent System
## Orchestrator Agent

Responsibilities: - Receive user query
                  - Route tasks
                  - Combine outputs
                  - Generate final response

## Diagnosis Agent

Inputs: - Sensor Data
        - Failure History
        - Alerts

Responsibilities: - Detect issue
                  - Root cause analysis
                  - Failure classification

Outputs: - Likely Failure
         - Confidence
         - Evidence

## Prediction Agent

Inputs: - Sensor Trends
        - Health Score

Responsibilities: - Failure probability
                  - Remaining useful life
                  - Future risk

Outputs: - Failure Probability
         - RUL
         - Risk Forecast

## Risk Agent

Inputs: - Failure Data
        - Spare Inventory
        - Criticality

Responsibilities: - Risk scoring
                  - Downtime estimation
                  - Business impact

Outputs: - Risk Score
         - Impact Score
         - Priority

## Maintenance Planner Agent

Inputs: - Failure Type
        - Maintenance History
        - Spare Availability

Responsibilities: - Recommend action
                  - Recommend schedule
                  - Recommend spare parts

Outputs: - Maintenance Plan
         - Estimated Cost
         - Estimated Duration

## Knowledge Agent

Inputs: - Manuals
        - SOPs
        - Playbooks
        - RAG Layer

Responsibilities: - Retrieve knowledge
                  - Provide references
                  - Explain recommendations

Outputs: - Relevant Documents
         - Supporting Evidence

# Shared Components
    ChromaDB : Vector database.

    Embedding Model : all-MiniLM-L6-v2

    LLM : For local development: Llama 3 8B Instruct

    For demo: GPT-4o

# Final Response Structure

The orchestrator should return: - Issue Summary
                                - Root Cause
                                - Risk Score
                                - Predicted Failure
                                - Maintenance Recommendation
                                - Required Spare Parts
                                - Supporting Evidence