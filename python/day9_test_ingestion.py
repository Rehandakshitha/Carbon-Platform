
from copy import deepcopy
from datetime import datetime, timezone
import os
from pathlib import Path
from threading import Event
import json
import subprocess
import time
import uuid

from dotenv import load_dotenv
import paho.mqtt.client as mqtt

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env", override=False)

# ==========================================
# DAY 9 - MQTT INGESTION NEGATIVE TESTS
# ==========================================

MQTT_HOST = os.environ.get("CARBON_MQTT_HOST", "127.0.0.1")
MQTT_PORT = int(os.environ.get("CARBON_MQTT_PORT", "1883"))

DEVICE_ID = os.environ.get(
    "CARBON_MQTT_DEVICE_ID", "SENSOR_001"
)

DB_CONTAINER = os.environ.get(
    "CARBON_DB_CONTAINER", "climate-postgres"
)
DB_USER = os.environ.get("CARBON_DB_USER", "climate")
DB_NAME = os.environ.get("CARBON_DB_NAME", "carbon_platform_dev")

VALID_TOPIC = (
    f"carbon/day9/devices/"
    f"{DEVICE_ID}/telemetry"
)

connected = Event()
connection_error = []


# ==========================================
# 1. GET A PREVIOUSLY STORED MESSAGE
# ==========================================

def get_stored_message():

    command = [
        "docker", "exec", DB_CONTAINER,
        "psql",
        "-U", DB_USER,
        "-d", DB_NAME,
        "-At",
        "-c",
        (
            "SELECT payload::text "
            "FROM carbon.iot_ingestion_messages "
            "WHERE device_id = 'SENSOR_001' "
            "ORDER BY received_at DESC, message_id DESC "
            "LIMIT 1;"
        ),
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=True,
        timeout=20,
    )

    output = result.stdout.strip()

    if not output:
        raise ValueError(
            "No previously processed message found"
        )

    payload = json.loads(output)

    if payload.get("device_id") != DEVICE_ID:
        raise ValueError(
            "Unexpected stored device ID"
        )

    return payload


# ==========================================
# 2. CREATE NEW TEST MESSAGE
# ==========================================

def make_test_message(original):

    message = deepcopy(original)

    message["message_id"] = str(uuid.uuid4())

    message["timestamp_utc"] = (
        datetime.now(timezone.utc)
        .isoformat(timespec="seconds")
        .replace("+00:00", "Z")
    )

    return message


# ==========================================
# 3. MQTT CALLBACK
# ==========================================

def on_connect(
    client,
    userdata,
    flags,
    reason_code,
    properties,
):

    if reason_code == 0:
        connected.set()
    else:
        connection_error.append(str(reason_code))
        connected.set()


# ==========================================
# 4. PUBLISH ONE TEST MESSAGE
# ==========================================

def publish_test(client, label, topic, payload):

    if isinstance(payload, dict):
        payload = json.dumps(
            payload,
            allow_nan=False,
        )

    print("\nTEST:", label)

    result = client.publish(
        topic=topic,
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
            "MQTT acknowledgment not received"
        )

    print("Published to broker successfully")

    # Allow the ingestion service time
    # to process the message.
    time.sleep(1)


# ==========================================
# 5. RUN NEGATIVE TESTS
# ==========================================

def main():

    print("=== DAY 9: INGESTION NEGATIVE TESTS ===")

    original = get_stored_message()

    print(
        "Stored message found:",
        original["message_id"]
    )

    client = mqtt.Client(
        callback_api_version=(
            mqtt.CallbackAPIVersion.VERSION2
        ),
        client_id=(
            f"carbon-day9-tester-{uuid.uuid4().hex[:8]}"
        ),
        protocol=mqtt.MQTTv311,
    )

    client.on_connect = on_connect

    try:
        client.connect(
            MQTT_HOST,
            MQTT_PORT,
            keepalive=60,
        )

        client.loop_start()

        if not connected.wait(timeout=10):
            raise TimeoutError(
                "Cannot connect to MQTT broker"
            )

        if connection_error:
            raise ConnectionError(
                connection_error[0]
            )

        print("Connected to MQTT broker")

        # ----------------------------------
        # TEST 1: EXACT DUPLICATE
        # ----------------------------------

        publish_test(
            client,
            "1 - Duplicate message ID",
            VALID_TOPIC,
            original,
        )

        # ----------------------------------
        # TEST 2: INVALID HUMIDITY
        # ----------------------------------

        invalid_humidity = make_test_message(
            original
        )

        invalid_humidity[
            "measurements"
        ]["humidity_pct"] = 150

        publish_test(
            client,
            "2 - Invalid humidity (150%)",
            VALID_TOPIC,
            invalid_humidity,
        )

        # ----------------------------------
        # TEST 3: UNKNOWN DEVICE
        # ----------------------------------

        unknown_device = make_test_message(
            original
        )

        unknown_device["device_id"] = (
            "SENSOR_999"
        )

        unknown_topic = (
            "carbon/day9/devices/"
            "SENSOR_999/telemetry"
        )

        publish_test(
            client,
            "3 - Unregistered device",
            unknown_topic,
            unknown_device,
        )

        # ----------------------------------
        # TEST 4: WRONG MQTT TOPIC
        # ----------------------------------

        wrong_topic_message = (
            make_test_message(original)
        )

        publish_test(
            client,
            "4 - Topic/device mismatch",
            unknown_topic,
            wrong_topic_message,
        )

        # ----------------------------------
        # TEST 5: INVALID JSON
        # ----------------------------------

        publish_test(
            client,
            "5 - Invalid JSON",
            VALID_TOPIC,
            "{this is not valid JSON}",
        )

        print("\n=== TEST PUBLICATION COMPLETE ===")
        print("Test messages sent:", 5)

        print(
            "Check ingestion-service output "
            "to confirm rejection/skipping."
        )

        print(
            "Broker acknowledgments do not "
            "prove database validation."
        )

    finally:
        client.disconnect()
        client.loop_stop()


if __name__ == "__main__":
    main()
