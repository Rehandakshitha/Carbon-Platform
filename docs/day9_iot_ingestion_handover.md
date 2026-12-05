# Day 9 - IoT Data Ingestion Handover

## Project
Carbon Platform - District-Level Tree CO2 Absorption Model

## Status
COMPLETED - PROVISIONAL DEVELOPMENT PROTOTYPE

## Objective
Build an IoT data ingestion pipeline using MQTT,
simulated environmental sensors, device registration,
message validation, and PostgreSQL storage.

## Architecture
Python Sensor Simulator
    |
    v
Mosquitto MQTT Broker
    |
    v
Python MQTT Ingestion Service
    |
    v
PostgreSQL / PostGIS Database

## Components Implemented

### 1. MQTT Broker
- Software: Eclipse Mosquitto 2.1.2
- Docker container: carbon-mqtt
- Port: 1883, bound to localhost
- Publish/subscribe communication: Tested successfully
- Production authentication: Not configured

### 2. Sensor Payload Schema
File: iot/schemas/sensor_payload_v1.schema.json

Required information:
- Schema version
- Unique message ID
- Device ID
- UTC timestamp
- Temperature in Celsius
- Relative humidity percentage
- Soil moisture percentage

Invalid schema examples were successfully rejected.

### 3. PostgreSQL Device Registry
Database: carbon_platform_dev
Schema: carbon

Synthetic test farm: DAY9_DEMO_FARM
Synthetic test plot: DAY9_DEMO_PLOT

Registered logical sensor channels:
- SENSOR_001_TEMP: temperature, degC
- SENSOR_001_HUM: relative humidity, %
- SENSOR_001_SOIL: soil moisture, %

### 4. Sensor Simulator
File: python/day9_sensor_simulator.py

- Generates synthetic environmental measurements
- Validates JSON before publishing
- Uses MQTT QoS 1
- Publishes messages to the MQTT broker
- Saves a local JSONL audit copy

Test results:
- Messages published: 5
- Messages received by subscriber: 5
- Broker acknowledgments received: 5

### 5. MQTT to PostgreSQL Ingestion
File: python/day9_mqtt_ingest.py

- Subscribes to sensor telemetry topics
- Validates JSON structure
- Checks device registration and active status
- Checks MQTT topic and device ID consistency
- Detects duplicate message IDs
- Inserts messages and readings transactionally

Database verification:
- Processed messages: 5
- Temperature readings: 5
- Humidity readings: 5
- Soil moisture readings: 5
- Total readings: 15

### 6. Negative Message Testing
File: python/day9_test_ingestion.py

Test results:
- Duplicate message: SKIPPED
- Invalid humidity: REJECTED
- Unknown device: REJECTED
- Topic/device mismatch: REJECTED
- Invalid JSON: REJECTED

Final database counts remained unchanged:
- Processed messages: 5
- Readings: 15

## Quality and Security Limitations

1. All sensor measurements are synthetic.
2. No physical IoT devices were used.
3. MQTT authentication and TLS are not configured.
4. The ingestion service is a local prototype.
5. MQTT QoS 1 can deliver duplicate messages.
6. Message-ID duplicate detection has been tested.
7. Durable retry and database outage recovery are not implemented.
8. A 48-hour unattended reliability test has not been performed.
9. Sensor calibration and real-device verification are pending.
10. Database access credentials must remain private.

## Final Result

The Day 9 prototype successfully demonstrates:

Simulated Sensors -> MQTT -> Validation -> PostgreSQL

The local functional and negative tests passed.

Production readiness and uninterrupted message delivery
have NOT been established.

## Remaining Production Work
- Implement durable retries and failure recovery
- Add MQTT authentication and TLS
- Perform extended reliability testing
- Test real sensor devices and calibration
- Review operational monitoring and alerting

## Conclusion
Day 9 prototype deliverables completed successfully.

Scientific and production review remain pending.
