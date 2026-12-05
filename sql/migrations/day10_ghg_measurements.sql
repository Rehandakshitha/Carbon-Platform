
-- ============================================
-- DAY 10 - THIRD-PARTY GHG DATA STORAGE
-- Carbon Platform
-- ============================================

-- Stores external GHG measurements separately
-- from our calculated tree CO2 removals.
--
-- The first records will be SYNTHETIC TEST DATA.

BEGIN;

-- ============================================
-- 1. CREATE GHG MEASUREMENTS TABLE
-- ============================================

CREATE TABLE IF NOT EXISTS
carbon.third_party_ghg_measurements (

    measurement_id UUID PRIMARY KEY,

    provider_id TEXT NOT NULL,

    data_origin TEXT NOT NULL,

    site_id TEXT NOT NULL,

    measured_at TIMESTAMPTZ NOT NULL,

    gas TEXT NOT NULL,

    measurement_type TEXT NOT NULL,

    value NUMERIC NOT NULL,

    unit TEXT NOT NULL,

    method TEXT NOT NULL,

    uncertainty NUMERIC NOT NULL,

    instrument_id TEXT NOT NULL,

    provider_version TEXT NOT NULL,

    -- Preserve source record as JSON.
    source_payload JSONB NOT NULL,

    received_at TIMESTAMPTZ
        NOT NULL DEFAULT NOW(),

    -- Basic database quality constraints.
    CONSTRAINT ghg_gas_check
        CHECK (
            gas IN ('CO2', 'CH4', 'N2O')
        ),

    CONSTRAINT ghg_type_check
        CHECK (
            measurement_type IN (
                'concentration',
                'flux'
            )
        ),

    CONSTRAINT ghg_origin_check
        CHECK (
            data_origin IN (
                'synthetic',
                'third_party'
            )
        ),

    CONSTRAINT ghg_uncertainty_check
        CHECK (uncertainty >= 0),

    CONSTRAINT ghg_value_check
        CHECK (
            measurement_type <> 'concentration'
            OR value >= 0
        ),

    CONSTRAINT ghg_unit_check
        CHECK (
            (
                measurement_type = 'concentration'
                AND unit IN ('ppm', 'ppb')
            )
            OR
            (
                measurement_type = 'flux'
                AND unit = 'umol/m2/s'
            )
        )
);


-- ============================================
-- 2. CREATE INDEXES
-- ============================================

CREATE INDEX IF NOT EXISTS
idx_ghg_site_time
ON carbon.third_party_ghg_measurements (
    site_id,
    measured_at DESC
);

CREATE INDEX IF NOT EXISTS
idx_ghg_provider
ON carbon.third_party_ghg_measurements (
    provider_id
);

CREATE INDEX IF NOT EXISTS
idx_ghg_gas
ON carbon.third_party_ghg_measurements (
    gas
);


-- ============================================
-- 3. ADD TABLE DESCRIPTION
-- ============================================

COMMENT ON TABLE
carbon.third_party_ghg_measurements
IS
'Third-party GHG concentration and flux records.
Values are preserved from providers and must not
be confused with modelled tree CO2 removals.';


COMMIT;


-- ============================================
-- 4. VERIFY TABLE CREATION
-- ============================================

SELECT
    'SUCCESS: GHG measurements table ready'
    AS result;

SELECT
    COUNT(*) AS ghg_records
FROM carbon.third_party_ghg_measurements;
