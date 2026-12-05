
from pathlib import Path
from datetime import datetime, timezone
from threading import Event
import json
import random
import time
import uuid

import os
from dotenv import load_dotenv
import paho.mqtt.client as mqtt

from jsonschema import (
    Draft202012Validator,
    FormatChecker,
)


# ==========================================
# DAY 9 - IOT SENSOR SIMULATOR
# ==========================================

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env", override=False)

SCHEMA_FILE = (
    ROOT / "iot" / "schemas"
    / "sensor_payload_v1.schema.json"
)

OUTPUT_DIR = ROOT / "data" / "raw" / "iot"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = (
    OUTPUT_DIR / "day9_simulated_messages.jsonl"
)

# MQTT settings
MQTT_HOST = os.environ.get("CARBON_MQTT_HOST", "127.0.0.1")
MQTT_PORT = int(os.environ.get("CARBON_MQTT_PORT", "1883"))

DEVICE_ID = os.environ.get(
    "CARBON_MQTT_DEVICE_ID", "SENSOR_001"
)

TOPIC = (
    f"carbon/day9/devices/"
    f"{DEVICE_ID}/telemetry"
)

# Publish five messages, two seconds apart.
MESSAGE_COUNT = 5
INTERVAL_SECONDS = 2

# Used only for repeatable sample measurements.
random_generator = random.Random(42)


# ==========================================
# 1. LOAD JSON SCHEMA
# ==========================================

def load_validator():

    if not SCHEMA_FILE.exists():
        raise FileNotFoundError(
            f"Schema missing: {SCHEMA_FILE}"
        )

    with SCHEMA_FILE.open(
        "r",
        encoding="utf-8",
    ) as file:
        schema = json.load(file)

    Draft202012Validator.check_schema(schema)

    return Draft202012Validator(
        schema,
        format_checker=FormatChecker(),
    )


# ==========================================
# 2. GENERATE SENSOR MEASUREMENTS
# ==========================================

def generate_message():

    temperature = round(
        random_generator.uniform(26, 32),
        2,
    )

    humidity = round(
        random_generator.uniform(65, 90),
        2,
    )

    soil_moisture = round(
        random_generator.uniform(30, 60),
        2,
    )

    timestamp = (
        datetime.now(timezone.utc)
        .isoformat(timespec="seconds")
        .replace("+00:00", "Z")
    )

    return {
        "schema_version": "1.0",
        "message_id": str(uuid.uuid4()),
        "device_id": DEVICE_ID,
        "timestamp_utc": timestamp,
        "measurements": {
            "temperature_c": temperature,
            "humidity_pct": humidity,
            "soil_moisture_pct": soil_moisture,
        },
    }


# ==========================================
# 3. VALIDATE SENSOR MESSAGE
# ==========================================

def validate_message(validator, message):

    errors = list(
        validator.iter_errors(message)
    )

    if errors:
        for error in errors:
            print("Validation error:", error.message)

        raise ValueError(
            "Generated sensor message is invalid"
        )


# ==========================================
# 4. MQTT CONNECTION CALLBACK
# ==========================================

connected = Event()
connection_error = []


def on_connect(
    client,
    userdata,
    flags,
    reason_code,
    properties,
):

    if reason_code == 0:
        print("SUCCESS: Connected to MQTT broker")
        connected.set()

    else:
        connection_error.append(str(reason_code))
        connected.set()


# ==========================================
# 5. RUN THE SIMULATOR
# ==========================================

def main():

    print("=== DAY 9: SENSOR SIMULATOR ===")
    print("Device:", DEVICE_ID)
    print("Broker:", MQTT_HOST)
    print("Port:", MQTT_PORT)
    print("Topic:", TOPIC)
    print("Messages to send:", MESSAGE_COUNT)

    validator = load_validator()

    client = mqtt.Client(
        callback_api_version=(
            mqtt.CallbackAPIVersion.VERSION2
        ),
        client_id=f"carbon-sim-{uuid.uuid4().hex[:10]}",
        protocol=mqtt.MQTTv311,
    )

    client.on_connect = on_connect

    try:

        print("\nConnecting to MQTT broker...")

        client.connect(
            MQTT_HOST,
            MQTT_PORT,
            keepalive=60,
        )

        client.loop_start()

        if not connected.wait(timeout=10):
            raise TimeoutError(
                "MQTT connection timed out"
            )

        if connection_error:
            raise ConnectionError(
                f"MQTT connection rejected: "
                f"{connection_error[0]}"
            )

        print("\n=== PUBLISHING SENSOR DATA ===")

        for number in range(1, MESSAGE_COUNT + 1):

            message = generate_message()

            # Check the JSON structure before
            # publishing anything.
            validate_message(
                validator,
                message,
            )

            payload = json.dumps(
                message,
                allow_nan=False,
            )

            # QoS 1 requests acknowledgment
            # from the MQTT broker.
            result = client.publish(
                topic=TOPIC,
                payload=payload,
                qos=1,
                retain=False,
            )

            if result.rc != mqtt.MQTT_ERR_SUCCESS:
                raise RuntimeError(
                    f"MQTT publish failed: {result.rc}"
                )

            result.wait_for_publish(timeout=10)

            if not result.is_published():
                raise TimeoutError(
                    "Publish acknowledgment not received"
                )

            # Store a local audit copy after
            # acknowledgment from the broker.
            with OUTPUT_FILE.open(
                "a",
                encoding="utf-8",
            ) as file:
                file.write(payload + "\n")

            values = message["measurements"]

            print(
                f"Message {number}/{MESSAGE_COUNT}: "
                f"Temp={values['temperature_c']} C, "
                f"Humidity={values['humidity_pct']}%, "
                f"Soil={values['soil_moisture_pct']}%"
            )

            if number < MESSAGE_COUNT:
                time.sleep(INTERVAL_SECONDS)

        print("\n=== FINAL RESULT ===")
        print("Messages published:", MESSAGE_COUNT)
        print("JSON schema validation: PASSED")
        print("MQTT broker acknowledgments: RECEIVED")
        print("Local audit file:", OUTPUT_FILE)

        print(
            "\nSUCCESS: Sensor simulation completed"
        )

        print("PostgreSQL database unchanged")

    finally:

        client.disconnect()
        client.loop_stop()


if __name__ == "__main__":
    main()
