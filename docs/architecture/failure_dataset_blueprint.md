### Dataset - "failure_records.csv"
    Target Rows : 5000
    Columns : failure_id, equipment_id, equipment_type, plant_section, failure_type, severity, root_cause, downtime_hours, repair_cost, failure_date, resolved_date, engineer, maintenance_action

    Severity Levels : - Low
                      - Medium
                      - High
                      - Critical

    Root Causes : - Bearing Wear
                  - Poor Lubrication
                  - Electrical Short
                  - Cooling System Failure
                  - Misalignment
                  - Pressure Build-up
                  - Hydraulic Seal Damage

    Maintenance Actions : - Bearing Replacement
                          - Lubrication
                          - Motor Rewinding
                          - Seal Replacement
                          - Alignment Correction
                          - Cooling System Repair


## Relationships
        equipment_master
                ↓
        failure_records
                ↓
        maintenance_history