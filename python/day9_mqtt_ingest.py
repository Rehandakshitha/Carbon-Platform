
from pathlib import Path
from datetime import datetime, timezone
from decimal import Decimal
import json
import os
import uuid

import psycopg
from dotenv import load_dotenv
from psycopg.types.json import Jsonb

import paho.mqtt.client as mqtt

from jsonschema import (
    Draft202012Validator,
    FormatChecker,
)


# ==========================================
# DAY 9 - MQTT TO POSTGRESQL INGESTION
# ==========================================

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env", override=False)

SCHEMA_FILE = (
    ROOT / "iot" / "schemas"
    / "sensor_payload_v1.schema.json"
)

MQTT_HOST = os.environ.get("CARBON_MQTT_HOST", "127.0.0.1")
MQTT_PORT = int(os.environ.get("CARBON_MQTT_PORT", "1883"))

TOPIC_FILTER = os.environ.get(
    "CARBON_MQTT_TOPIC_FILTER",
    "carbon/day9/devices/+/telemetry"
)

DB_CONFIG = {
    "host": os.environ.get("CARBON_DB_HOST", "127.0.0.1"),
    "port": int(os.environ.get("CARBON_DB_PORT", "5433")),
    "dbname": os.environ.get(
        "CARBON_DB_NAME", "carbon_platform_dev"
    ),
    "user": os.environ.get("CARBON_DB_USER", "climate"),
    "password": os.environ.get(
        "CARBON_DB_PASSWORD"
    ),
    "connect_timeout": 10,
}
DATABASE_URL = os.environ.get("CARBON_DATABASE_URL")


def connect_database():
    if DATABASE_URL:
        return psycopg.connect(
            DATABASE_URL,
            connect_timeout=10
        )
    return psycopg.connect(**DB_CONFIG)

# Physical device has three logical channels.
CHANNELS = {
    "temperature_c": (
        "TEMP", "temperature", "degC"
    ),
    "humidity_pct": (
        "HUM", "relative_humidity", "%"
    ),
    "soil_moisture_pct": (
        "SOIL", "soil_moisture", "%"
    ),
}

stats = {
    "accepted_messages": 0,
    "duplicates": 0,
    "rejected_messages": 0,
    "inserted_readings": 0,
}


# ==========================================
# 1. LOAD SENSOR SCHEMA
# ==========================================

def load_validator():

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


VALIDATOR = load_validator()


# ==========================================
# 2. VALIDATE INCOMING MESSAGE
# ==========================================

def reject_constant(value):
    raise ValueError(
        f"Invalid JSON numeric constant: {value}"
    )


def parse_message(topic, payload_bytes):

    if len(payload_bytes) > 16384:
        raise ValueError(
            "MQTT payload exceeds size limit"
        )

    payload = json.loads(
        payload_bytes.decode("utf-8"),
        parse_constant=reject_constant,
    )

    VALIDATOR.validate(payload)

    device_id = payload["device_id"]

    expected_topic = (
        f"carbon/day9/devices/"
        f"{device_id}/telemetry"
    )

    if topic != expected_topic:
        raise ValueError(
            "MQTT topic and device ID do not match"
        )

    message_id = uuid.UUID(
        payload["message_id"]
    )

    observed_at = datetime.fromisoformat(
        payload["timestamp_utc"].replace(
            "Z", "+00:00"
        )
    )

    if observed_at.tzinfo is None:
        raise ValueError(
            "Timestamp must include UTC timezone"
        )

    if observed_at > datetime.now(timezone.utc):
        raise ValueError(
            "Future sensor timestamp rejected"
        )

    return payload, message_id, observed_at


# ==========================================
# 3. VERIFY REGISTERED SENSOR CHANNELS
# ==========================================

def get_registered_sensors(cursor, device_id):

    codes = [
        f"{device_id}_{suffix}"
        for suffix, _, _ in CHANNELS.values()
    ]

    cursor.execute(
        """
        SELECT
            s.sensor_id,
            s.device_code,
            s.sensor_type,
            s.expected_unit,
            s.sensor_status,
            p.plot_code,
            f.farm_code
        FROM carbon.sensors AS s
        JOIN carbon.plots AS p
            ON p.plot_id = s.plot_id
        JOIN carbon.farms AS f
            ON f.farm_id = p.farm_id
        WHERE s.device_code = ANY(%s)
        """,
        (codes,),
    )

    rows = cursor.fetchall()

    registry = {
        row[1]: row
        for row in rows
    }

    if len(registry) != 3:
        raise ValueError(
            "Device does not have three "
            "registered sensor channels"
        )

    for field, (
        suffix, sensor_type, unit
    ) in CHANNELS.items():

        code = f"{device_id}_{suffix}"

        row = registry.get(code)

        if row is None:
            raise ValueError(
                f"Unregistered sensor: {code}"
            )

        (
            sensor_id,
            device_code,
            actual_type,
            actual_unit,
            status,
            plot_code,
            farm_code,
        ) = row

        if actual_type != sensor_type:
            raise ValueError(
                f"Sensor type mismatch: {code}"
            )

        if actual_unit != unit:
            raise ValueError(
                f"Sensor unit mismatch: {code}"
            )

        if status != "active":
            raise ValueError(
                f"Inactive sensor: {code}"
            )

        # Limit this prototype to our
        # synthetic Day 9 test plot.
        if (
            plot_code != "DAY9_DEMO_PLOT"
            or farm_code != "DAY9_DEMO_FARM"
        ):
            raise ValueError(
                f"Unexpected sensor location: {code}"
            )

    return registry


# ==========================================
# 4. STORE MESSAGE AND READINGS
# ==========================================

def save_message(topic, payload_bytes):

    payload, message_id, observed_at = (
        parse_message(topic, payload_bytes)
    )

    device_id = payload["device_id"]

    # The connection context commits only
    # if all database operations succeed.
    # Otherwise, it rolls back.
    with connect_database() as conn:

        with conn.cursor() as cursor:

            cursor.execute(
                """
                SELECT payload
                FROM carbon.iot_ingestion_messages
                WHERE message_id = %s
                """,
                (message_id,),
            )

            previous = cursor.fetchone()

            if previous is not None:

                if previous[0] != payload:
                    raise ValueError(
                        "Message ID reused with "
                        "different payload"
                    )

                return "duplicate", 0

            registry = get_registered_sensors(
                cursor,
                device_id,
            )

            # Register the message only after
            # validating its sensor channels.
            cursor.execute(
                """
                INSERT INTO carbon.iot_ingestion_messages (
                    message_id,
                    device_id,
                    topic,
                    observed_at,
                    payload
                )
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (message_id) DO NOTHING
                RETURNING message_id
                """,
                (
                    message_id,
                    device_id,
                    topic,
                    observed_at,
                    Jsonb(payload),
                ),
            )

            inserted = cursor.fetchone()

            if inserted is None:
                return "duplicate", 0

            inserted_count = 0

            for field, (
                suffix, sensor_type, unit
            ) in CHANNELS.items():

                code = f"{device_id}_{suffix}"

                sensor_id = registry[code][0]

                value = Decimal(
                    str(
                        payload["measurements"][field]
                    )
                )

                cursor.execute(
                    """
                    INSERT INTO carbon.readings (
                        sensor_id,
                        observed_at,
                        value,
                        unit,
                        quality_flag
                    )
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (
                        sensor_id,
                        observed_at,
                        value,
                        unit,
                        "synthetic_validated",
                    ),
                )

                inserted_count += 1

    return "accepted", inserted_count


# ==========================================
# 5. MQTT CALLBACKS
# ==========================================

def on_connect(
    client,
    userdata,
    flags,
    reason_code,
    properties,
):

    if reason_code != 0:
        print(
            "ERROR: MQTT connection rejected:",
            reason_code,
        )
        return

    print("Connected to MQTT broker")

    result, _ = client.subscribe(
        TOPIC_FILTER,
        qos=1,
    )

    if result != mqtt.MQTT_ERR_SUCCESS:
        print(
            "ERROR: MQTT subscription failed"
        )


def on_subscribe(
    client,
    userdata,
    mid,
    reason_codes,
    properties,
):

    if any(
        code.is_failure
        for code in reason_codes
    ):
        print("ERROR: MQTT subscription rejected")
        return

    print("\nREADY: Waiting for sensor messages...")
    print("Topic:", TOPIC_FILTER)


def on_message(client, userdata, message):

    print("\nReceived:", message.topic)

    try:

        status, reading_count = save_message(
            message.topic,
            message.payload,
        )

        if status == "duplicate":

            stats["duplicates"] += 1

            print(
                "SKIPPED: Duplicate message ID"
            )

        else:

            stats["accepted_messages"] += 1

            stats["inserted_readings"] += (
                reading_count
            )

            print(
                "SUCCESS: Message stored"
            )

            print(
                "Readings inserted:",
                reading_count
            )

    except Exception as error:

        stats["rejected_messages"] += 1

        print("REJECTED:", error)


# ==========================================
# 6. START INGESTION SERVICE
# ==========================================

def main():

    print("=== DAY 9: MQTT DATABASE INGESTION ===")

    if not DATABASE_URL and not DB_CONFIG["password"]:
        raise RuntimeError(
            "CARBON_DB_PASSWORD is not set"
        )

    # Check database connectivity before
    # starting the MQTT subscriber.
    with connect_database() as conn:

        with conn.cursor() as cursor:

            cursor.execute(
                """
                SELECT COUNT(*)
                FROM carbon.iot_ingestion_messages
                """
            )

            existing = cursor.fetchone()[0]

    print("Database connection: SUCCESS")
    print("Existing processed messages:", existing)

    client = mqtt.Client(
        callback_api_version=(
            mqtt.CallbackAPIVersion.VERSION2
        ),
        client_id="carbon-day9-db-ingestor",
        protocol=mqtt.MQTTv311,
    )

    client.on_connect = on_connect
    client.on_subscribe = on_subscribe
    client.on_message = on_message

    try:

        client.connect(
            MQTT_HOST,
            MQTT_PORT,
            keepalive=60,
        )

        print("Connecting to MQTT...")

        # Keeps the subscriber running until
        # you stop it with Ctrl+C.
        client.loop_forever()

    except KeyboardInterrupt:
        print("\nStopping ingestion service...")

    finally:
        client.disconnect()

        print("\n=== INGESTION SUMMARY ===")

        for key, value in stats.items():
            print(f"{key}: {value}")

        print("\nIngestion service stopped")


if __name__ == "__main__":
    main()
