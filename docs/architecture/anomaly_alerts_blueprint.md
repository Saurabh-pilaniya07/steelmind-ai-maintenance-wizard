### Dataset - "anomaly_alerts.csv"
 Target Rows : 3000
 Columns : alert_id, equipment_id, equipment_type, plant_section, alert_timestamp, alert_type, severity, health_score, recommended_action, assigned_engineer, status, resolution_time_hours

 Alert Types : - Overheating Alert
               - High Vibration Alert
               - Pressure Spike Alert
               - Electrical Fault Alert
               - Cooling Failure Alert
               - Hydraulic Leakage Alert
               - Lubrication Alert

 Status : - Open
          - In Progress
          - Resolved

 Severity : - Low
            - Medium
            - High
            - Critical


## Relationship
        sensor_readings
                ↓
        anomaly_alerts
                ↓
        maintenance_history