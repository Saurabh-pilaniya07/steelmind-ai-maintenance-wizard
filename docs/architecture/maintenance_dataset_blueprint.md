## Dataset - "maintenance_history.csv"
    Target Rows : 10000
    Columns : maintenance_id, equipment_id, equipment_type, maintenance_type, maintenance_date, engineer, work_order_id, maintenance_action, duration_hours, cost, parts_used, status, remarks

    Maintenance Types : - Preventive
                        - Predictive
                        - Corrective
                        - Emergency
    
    Status : - Completed
             - In Progress
             - Cancelled

    Parts Used Examples : - Bearing Kit
                          - Hydraulic Seal
                          - Motor Coil
                          - Cooling Fan
                          - Lubricant
                          - Pressure Valve

## Relationship
        equipment_master
                ↓
        failure_records
                ↓
        maintenance_history