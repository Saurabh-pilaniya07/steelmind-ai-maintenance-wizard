### Dataset Family
                sensor_readings_2024_01.csv
                sensor_readings_2024_02.csv
                sensor_readings_2024_03.csv
                ...
                sensor_readings_2025_12.csv

        Total: 24 monthly files
        Total Target Records : 100,000+ Records Per Month

        Target: 4000-4500 records per month

        Columns : reading_id, timestamp, equipment_id, equipment_type, temperature, vibration, pressure, current, rpm, humidity, health_score, anomaly_flag
        
        Timestamp Window : 2024-01-01  to  2025-12-31


## Health Score Categories
        Healthy : 85-100
        Warning : 70-84
        Degraded : 50-69
        Critical : 0-49


## Anomaly Distribution
        Normal : 97%
        Anomalous : 3%
        

## Anomaly Types
        - Overheating
        - Bearing Failure Pattern
        - Rotor Imbalance
        - Pressure Spike
        - Electrical Fault
        - Cooling Failure
        - Hydraulic Leakage


## Data Relationships
                equipment_master.csv

                        ↓

                sensor_readings_.csv

                        ↓

                anomaly_alerts.csv

                        ↓

                failure_records.csv


### Future Consumers
## Dataset Consumer	    Usage
   Prediction Agent	    Failure Prediction
   Alert Agent	            Alert Generation
   Dashboard	            Trends
   Diagnosis Agent	    Root Cause Analysis
   Risk Agent	            Risk Assessment