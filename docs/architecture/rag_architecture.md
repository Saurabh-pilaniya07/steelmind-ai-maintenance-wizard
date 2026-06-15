### Objective
        Build a Retrieval-Augmented Generation system for SteelMind AI.

    The system must answer: - What caused this failure?
                            - What maintenance action is recommended?
                            - What similar failures happened before?
                            - What spare parts are required?
                            - What SOP should be followed?
                            - What risk does this failure create?


### Knowledge Sources

## Equipment Manuals : 
                        - Motor Manual
                        - Pump Manual
                        - Conveyor Manual
                        - Compressor Manual
                        - Gearbox Manual
                        - Hydraulic System Manual

## SOP Documents : 
                    - Bearing Replacement SOP
                    - Lubrication SOP
                    - Motor Inspection SOP
                    - Cooling System SOP
                    - Hydraulic Maintenance SOP

## Failure Playbooks : 
                        - Bearing Failure Playbook
                        - Motor Overheating Playbook
                        - Electrical Fault Playbook
                        - Pressure Spike Playbook
                        - Cooling Failure Playbook

## Historical Records : 
                        - failure_records.csv
                        - maintenance_history.csv
                        - anomaly_alerts.csv

## Retrieval Flow
        User Question
            ↓
        Embedding
            ↓
        Vector Search
            ↓
        Relevant Chunks
            ↓
           LLM
            ↓
        Answer


# Vector Database : ChromaDB
# Embedding Model : sentence-transformers (all-MiniLM-L6-v2)

## Future Agents : 
                    - Diagnosis Agent
                    - Maintenance Agent
                    - Risk Agent
                    - Planner Agent

All agents will use the same vector database.