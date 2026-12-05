
-- ============================================
-- DAY 9 - IOT DEVICE REGISTRY
-- Carbon Platform
-- ============================================

-- All records are synthetic demonstration data.
-- No real farms or physical sensors are involved.

BEGIN;

-- ============================================
-- 1. REGISTER DEMONSTRATION FARM
-- ============================================

INSERT INTO carbon.farms (
    farm_code,
    farm_name,
    district_id,
    location,
    area_ha
)
SELECT
    'DAY9_DEMO_FARM',
    'Day 9 Synthetic IoT Test Farm',
    district_id,
    ST_SetSRID(
        ST_MakePoint(80.028636, 6.848237),
        4326
    ),
    0.7823
FROM carbon.districts
WHERE LOWER(TRIM(district_name)) = 'colombo'
ORDER BY district_id
LIMIT 1
ON CONFLICT (farm_code) DO NOTHING;


-- ============================================
-- 2. REGISTER DEMONSTRATION PLOT
-- ============================================

INSERT INTO carbon.plots (
    farm_id,
    plot_code,
    boundary,
    area_ha,
    land_use
)
SELECT
    farm_id,
    'DAY9_DEMO_PLOT',
    ST_Multi(
        ST_MakeEnvelope(
            80.028236,
            6.847837,
            80.029036,
            6.848637,
            4326
        )
    ),
    0.7823,
    'synthetic_iot_test'
FROM carbon.farms
WHERE farm_code = 'DAY9_DEMO_FARM'
ON CONFLICT (farm_id, plot_code) DO NOTHING;


-- ============================================
-- 3. REGISTER THREE SENSOR CHANNELS
-- ============================================

INSERT INTO carbon.sensors (
    device_code,
    plot_id,
    sensor_type,
    expected_unit,
    sensor_status
)
SELECT
    devices.device_code,
    plots.plot_id,
    devices.sensor_type,
    devices.expected_unit,
    'active'
FROM carbon.plots AS plots

JOIN carbon.farms AS farms
    ON plots.farm_id = farms.farm_id

CROSS JOIN (
    VALUES
        (
            'SENSOR_001_TEMP',
            'temperature',
            'degC'
        ),
        (
            'SENSOR_001_HUM',
            'relative_humidity',
            '%'
        ),
        (
            'SENSOR_001_SOIL',
            'soil_moisture',
            '%'
        )
) AS devices(
    device_code,
    sensor_type,
    expected_unit
)

WHERE farms.farm_code = 'DAY9_DEMO_FARM'
  AND plots.plot_code = 'DAY9_DEMO_PLOT'

ON CONFLICT (device_code) DO NOTHING;


-- ============================================
-- 4. VERIFY REGISTERED DEMO RECORDS
-- ============================================

DO $$
DECLARE
    farm_count INTEGER;
    plot_count INTEGER;
    sensor_count INTEGER;
BEGIN

    SELECT COUNT(*)
    INTO farm_count
    FROM carbon.farms
    WHERE farm_code = 'DAY9_DEMO_FARM';

    SELECT COUNT(*)
    INTO plot_count
    FROM carbon.plots p
    JOIN carbon.farms f
        ON p.farm_id = f.farm_id
    WHERE f.farm_code = 'DAY9_DEMO_FARM'
      AND p.plot_code = 'DAY9_DEMO_PLOT';

    SELECT COUNT(*)
    INTO sensor_count
    FROM carbon.sensors s
    JOIN carbon.plots p
        ON s.plot_id = p.plot_id
    JOIN carbon.farms f
        ON p.farm_id = f.farm_id
    WHERE f.farm_code = 'DAY9_DEMO_FARM'
      AND p.plot_code = 'DAY9_DEMO_PLOT'
      AND (
        (s.device_code = 'SENSOR_001_TEMP'
         AND s.sensor_type = 'temperature'
         AND s.expected_unit = 'degC'
         AND s.sensor_status = 'active')
        OR
        (s.device_code = 'SENSOR_001_HUM'
         AND s.sensor_type = 'relative_humidity'
         AND s.expected_unit = '%'
         AND s.sensor_status = 'active')
        OR
        (s.device_code = 'SENSOR_001_SOIL'
         AND s.sensor_type = 'soil_moisture'
         AND s.expected_unit = '%'
         AND s.sensor_status = 'active')
      );

    IF farm_count <> 1
       OR plot_count <> 1
       OR sensor_count <> 3
    THEN
        RAISE EXCEPTION
            'Registry verification failed: farms=%, plots=%, sensors=%',
            farm_count,
            plot_count,
            sensor_count;
    END IF;

    RAISE NOTICE
        'Registry verified: 1 farm, 1 plot, 3 sensors';
END $$;

COMMIT;


-- ============================================
-- 5. DISPLAY REGISTRATION RESULTS
-- ============================================

SELECT
    f.farm_code,
    p.plot_code,
    s.sensor_id,
    s.device_code,
    s.sensor_type,
    s.expected_unit,
    s.sensor_status
FROM carbon.sensors s

JOIN carbon.plots p
    ON s.plot_id = p.plot_id

JOIN carbon.farms f
    ON p.farm_id = f.farm_id

WHERE f.farm_code = 'DAY9_DEMO_FARM'
  AND p.plot_code = 'DAY9_DEMO_PLOT'

ORDER BY s.device_code;
