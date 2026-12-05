BEGIN;

-- ==========================================
-- 1. DATA SUBMISSIONS
-- ==========================================

CREATE TABLE IF NOT EXISTS
carbon.add_data_submissions (

    submission_id BIGINT
        GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    record_type TEXT NOT NULL
        CHECK (
            record_type IN (
                'tree',
                'measurement'
            )
        ),

    payload JSONB NOT NULL
        CHECK (
            jsonb_typeof(payload) = 'object'
        ),

    status TEXT NOT NULL DEFAULT 'draft'
        CHECK (
            status IN (
                'draft',
                'submitted',
                'approved',
                'rejected'
            )
        ),

    created_by TEXT NOT NULL,

    submitted_at TIMESTAMPTZ,

    reviewed_by TEXT,

    reviewed_at TIMESTAMPTZ,

    review_reason TEXT,

    created_at TIMESTAMPTZ
        NOT NULL DEFAULT NOW(),

    updated_at TIMESTAMPTZ
        NOT NULL DEFAULT NOW(),

    CONSTRAINT add_data_review_required
        CHECK (
            status NOT IN (
                'approved',
                'rejected'
            )
            OR (
                reviewed_by IS NOT NULL
                AND reviewed_at IS NOT NULL
            )
        ),

    CONSTRAINT add_data_rejection_reason_required
        CHECK (
            status <> 'rejected'
            OR NULLIF(
                BTRIM(review_reason), ''
            ) IS NOT NULL
        )
);


-- ==========================================
-- 2. AUDIT HISTORY
-- ==========================================

CREATE TABLE IF NOT EXISTS
carbon.add_data_audit_events (

    audit_id BIGINT
        GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    submission_id BIGINT NOT NULL
        REFERENCES
        carbon.add_data_submissions(
            submission_id
        )
        ON DELETE RESTRICT,

    action TEXT NOT NULL
        CHECK (
            action IN (
                'created',
                'edited',
                'submitted',
                'approved',
                'rejected'
            )
        ),

    actor_id TEXT NOT NULL,

    actor_role TEXT NOT NULL,

    previous_status TEXT,

    new_status TEXT NOT NULL,

    event_details JSONB
        NOT NULL DEFAULT '{}'::jsonb,

    created_at TIMESTAMPTZ
        NOT NULL DEFAULT NOW()
);


-- ==========================================
-- 3. INDEXES
-- ==========================================

CREATE INDEX IF NOT EXISTS
idx_add_data_submissions_status
ON carbon.add_data_submissions(status);

CREATE INDEX IF NOT EXISTS
idx_add_data_audit_submission
ON carbon.add_data_audit_events(
    submission_id
);

COMMIT;