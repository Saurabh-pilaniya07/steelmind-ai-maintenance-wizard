### Plant Sections

Our steel plant will contain:
- Raw Material Handling
- Coke Oven Plant
- Blast Furnace
- Steel Melting Shop
- Continuous Casting
- Rolling Mill
- Power Plant
- Water Treatment Plant
- Finished Goods Yard


### Equipment Types
- Motor
- Pump
- Conveyor
- Fan
- Compressor
- Gearbox
- Hydraulic System
- Crane
- Blower
- Heat Exchanger


### Criticality Levels
- Low
- Medium
- High
- Critical


### Sensor Types
- Temperature (°C)
- Vibration (mm/s)
- Pressure (bar)
- Current (Amp)
- RPM
- Humidity (%)
- Health Score (0-100)


### Failure Types
- Bearing Failure
- Rotor Imbalance
- Lubrication Failure
- Motor Overheating
- Electrical Fault
- Hydraulic Leakage
- Seal Failure
- Shaft Misalignment
- Pressure Drop
- Cooling Failure


### Maintenance Types
- Preventive
- Predictive
- Corrective
- Emergency


### Risk Levels
- Low
- Medium
- High
- Critical


### Manufacturers
- Siemens
- ABB
- Schneider Electric
- Hitachi
- Bosch Rexroth
- Mitsubishi Electric
- WEG
- Emerson


### Equipment-Failure Mapping

## Equipment	    Possible Failures
   Motor	        Bearing Failure, Overheating, Electrical Fault
   Pump	            Seal Failure, Pressure Drop, Bearing Failure
   Conveyor	        Motor Overheating, Misalignment, Bearing Failure
   Compressor	    Pressure Drop, Cooling Failure, Lubrication Failure
   Gearbox	        Lubrication Failure, Shaft Misalignment


### Equipment Sensor Mapping

## Equipment Type	    Sensors
   Motor	            Temperature, Vibration, Current, RPM
   Pump	                Pressure, Temperature, Vibration, Current
   Conveyor	            Temperature, Vibration, Current, RPM
   Fan	                Temperature, Vibration, RPM
   Compressor	        Pressure, Temperature, Vibration, Current
   Gearbox	            Temperature, Vibration
   Hydraulic System	    Pressure, Temperature
   Crane	            Current, Temperature, Vibration
   Blower	            Pressure, Temperature, RPM
   Heat Exchanger	    Temperature, Pressure


### Normal Operating Ranges

## Sensor	       Normal Range
   Temperature	   40-85 °C
   Vibration	   1-5 mm/s
   Pressure	       2-12 bar
   Current	       20-200 A
   RPM	           500-3000
   Humidity	       20-80 %
   Health Score	   70-100


### Failure Indicators

##  Failure Type	      Indicators
    Bearing Failure	      High vibration, rising temperature
    Motor Overheating	  High temperature, high current
    Rotor Imbalance	      High vibration, unstable RPM
    Lubrication Failure	  High temperature, increasing vibration
    Pressure Drop	      Low pressure, reduced performance
    Seal Failure	      Pressure fluctuations
    Electrical Fault	  High current, sudden shutdown
    Cooling Failure	      Rapid temperature increase
    Hydraulic Leakage	  Falling pressure
    Shaft Misalignment	  High vibration, abnormal RPM


### Risk Scoring Logic

## Condition	            Risk Impact
   Critical Equipment	    +40
   High Severity Failure	+25
   Spare Not Available	    +20
   Lead Time > 15 Days	    +15
   RUL < 7 Days	            +30
   Anomaly Detected	        +15


### Maintenance Recommendation Logic

## Failure	               Recommendation
   Bearing Failure	       Replace bearing, inspect shaft
   Lubrication Failure	   Re-lubricate, inspect seals
   Motor Overheating	   Inspect cooling system
   Pressure Drop	       Inspect valves and pipelines
   Electrical Fault	       Electrical diagnostics
   Cooling Failure	       Inspect cooling circuit
   Shaft Misalignment	   Alignment correction
   Hydraulic Leakage	   Seal replacement