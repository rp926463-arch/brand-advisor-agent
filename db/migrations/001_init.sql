CREATE TABLE IF NOT EXISTS metrics_snapshots (
    id              SERIAL PRIMARY KEY,
    snapshot_date   DATE NOT NULL DEFAULT CURRENT_DATE,
    platform        VARCHAR(20) NOT NULL,
    total_followers INTEGER,
    total_posts     INTEGER,
    profile_views   INTEGER,
    raw_data        JSONB,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (snapshot_date, platform)
);

CREATE TABLE IF NOT EXISTS article_metrics (
    id              SERIAL PRIMARY KEY,
    snapshot_date   DATE NOT NULL DEFAULT CURRENT_DATE,
    platform        VARCHAR(20) NOT NULL,
    external_id     VARCHAR(255) NOT NULL,
    title           TEXT,
    url             TEXT,
    published_at    TIMESTAMPTZ,
    claps           INTEGER,
    views           INTEGER,
    reads           INTEGER,
    read_ratio      FLOAT,
    word_count      INTEGER,
    impressions     INTEGER,
    reactions       INTEGER,
    comments        INTEGER,
    shares          INTEGER,
    tags            TEXT[],
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (snapshot_date, platform, external_id)
);

CREATE TABLE IF NOT EXISTS content_calendar (
    id              SERIAL PRIMARY KEY,
    title           TEXT NOT NULL,
    platform        VARCHAR(20) NOT NULL,
    content_type    VARCHAR(30) NOT NULL DEFAULT 'post',
    status          VARCHAR(20) NOT NULL DEFAULT 'idea',
    topic           TEXT,
    outline         TEXT,
    draft_text      TEXT,
    tags            TEXT[],
    target_date     DATE,
    published_date  DATE,
    external_url    TEXT,
    notes           TEXT,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS notification_log (
    id                  SERIAL PRIMARY KEY,
    notification_type   VARCHAR(50) NOT NULL,
    channel             VARCHAR(20) NOT NULL DEFAULT 'telegram',
    payload             TEXT,
    sent_at             TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    success             BOOLEAN NOT NULL DEFAULT TRUE,
    error_message       TEXT
);

CREATE INDEX IF NOT EXISTS idx_metrics_snapshots_date ON metrics_snapshots(snapshot_date DESC);
CREATE INDEX IF NOT EXISTS idx_article_metrics_date ON article_metrics(snapshot_date DESC, platform);
CREATE INDEX IF NOT EXISTS idx_content_calendar_status ON content_calendar(status, target_date);
CREATE INDEX IF NOT EXISTS idx_notification_log_type ON notification_log(notification_type, sent_at DESC);
