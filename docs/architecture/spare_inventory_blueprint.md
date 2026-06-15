### Dataset - "spare_parts_inventory.csv"
 Target Rows : 3000
 Columns : spare_id, spare_name, equipment_type, stock_available, reorder_level, supplier, lead_time_days, cost, warehouse_location, critical_spare, last_restock_date

 Suppliers : - Siemens Parts Division
             - ABB Industrial
             - Bosch Rexroth
             - Schneider Services
             - Mitsubishi Components
             - Emerson Industrial


 Warehouse Locations : - WH-A
                       - WH-B
                       - WH-C
                       - WH-D
                       - Central Warehouse

 Critical Spare : - Yes
                  - No


## Relationship
        equipment_master
                ↓
        spare_parts_inventory
                ↓
        risk_assessment