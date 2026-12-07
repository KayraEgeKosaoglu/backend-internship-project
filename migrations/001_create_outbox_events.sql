
BEGIN;

CREATE TABLE IF NOT EXISTS outbox_events (

    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    event_id UUID NOT NULL UNIQUE,

    event_type VARCHAR(50) NOT NULL,

    order_id INTEGER NOT NULL,

    payload JSONB NOT NULL,

    status VARCHAR(20) NOT NULL DEFAULT 'pending',

    retry_count INTEGER NOT NULL DEFAULT 0,

    last_error TEXT,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    published_at TIMESTAMPTZ,

    next_retry_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT chk_outbox_status
        CHECK (status IN ('pending', 'published', 'failed')),

    CONSTRAINT chk_outbox_retry_count
        CHECK (retry_count >= 0)

);

CREATE INDEX IF NOT EXISTS idx_outbox_pending
ON outbox_events (next_retry_at, id)
WHERE status = 'pending';

COMMIT;
