
-- DAY 9: MQTT message tracking
-- Synthetic development environment

BEGIN;

CREATE TABLE IF NOT EXISTS carbon.iot_ingestion_messages (
    message_id UUID PRIMARY KEY,
    device_id TEXT NOT NULL,
    topic TEXT NOT NULL,
    observed_at TIMESTAMPTZ NOT NULL,
    payload JSONB NOT NULL,
    received_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_iot_messages_device_time
ON carbon.iot_ingestion_messages (
    device_id,
    observed_at DESC
);

COMMIT;

SELECT
    'IoT message tracking table ready' AS result;
