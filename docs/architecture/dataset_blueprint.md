## Dataset 1 — Equipment Master
 File - "equipment_master.csv"
 Target Rows : 1000
 Purpose : Master registry of all plant equipment.
 Primary Key : equipment_id

## Dataset 2 — Sensor Readings
 File - "sensor_readings.csv"
 Target Rows : 50000
 Purpose : Time-series monitoring data for all equipment.
 Primary Key : reading_id

## Dataset 3 — Maintenance History
 File - "maintenance_history.csv"
 Target Rows : 5000
 Purpose : Historical maintenance activities.
 Primary Key : maintenance_id

## Dataset 4 — Failure Records
 File - "failure_records.csv"
 Target Rows : 2000
 Purpose : Historical equipment failures.
 Primary Key : failure_id

## Dataset 5 — Spare Parts Inventory
 File - "spare_parts_inventory.csv"
 Target Rows : 1000
 Purpose : Spare availability and procurement information.
 Primary Key : spare_id

## Dataset 6 — Anomaly Alerts
 File - "anomaly_alerts.csv"
 Target Rows : 1500
 Purpose : Historical anomaly detections and alerts.
 Primary Key : alert_id


## Dataset Relationships
 equipment_master
      │
      ├── sensor_readings
      │
      ├── maintenance_history
      │
      ├── failure_records
      │
      ├── anomaly_alerts
      │
      └── spare_parts_inventory


### Future Usage Mapping

## Dataset	                Used By
   equipment_master	        All Agents
   sensor_readings	        Prediction Agent, Dashboard
   maintenance_history	    RAG Agent, Diagnosis Agent
   failure_records	        Diagnosis Agent, Prediction Agent
   spare_parts_inventory	Risk Agent, Planning Agent
   anomaly_alerts	        Alert Agent, Dashboard