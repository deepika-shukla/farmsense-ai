-- FarmSense AI — AlloyDB Schema
-- Run this against your AlloyDB PostgreSQL instance.
-- Requires the pgvector extension and AlloyDB AI (google_ml_integration).

-- ─── Extensions ─────────────────────────────────────────────────
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS google_ml_integration;

-- ─── Crop Knowledge Base ─────────────────────────────────────────
-- Stores agronomic documents: disease profiles, pest guides, farming practices.
CREATE TABLE IF NOT EXISTS crop_knowledge (
    id              SERIAL PRIMARY KEY,
    crop            VARCHAR(100),
    category        VARCHAR(50) CHECK (category IN ('disease', 'pest', 'nutrition', 'irrigation', 'harvest', 'general')),
    title           VARCHAR(255) NOT NULL,
    content         TEXT NOT NULL,
    source          VARCHAR(255),
    country_codes   VARCHAR(10)[],           -- NULL = applicable to all regions
    language        VARCHAR(10) DEFAULT 'en',
    embedding       vector(768),             -- Vertex AI text-embedding-004 (768-dim)
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW()
);

-- ScaNN index for fast approximate nearest-neighbour vector search
CREATE INDEX IF NOT EXISTS crop_knowledge_embedding_idx
    ON crop_knowledge
    USING scann (embedding cosine);

-- ─── Government Schemes ───────────────────────────────────────────
CREATE TABLE IF NOT EXISTS govt_schemes (
    id              SERIAL PRIMARY KEY,
    scheme_id       VARCHAR(50) UNIQUE NOT NULL,
    scheme_name     VARCHAR(255) NOT NULL,
    country_code    CHAR(2) NOT NULL,
    benefit         TEXT,
    eligibility     TEXT,
    how_to_apply    TEXT,
    deadline        VARCHAR(100),
    contact         TEXT,
    content         TEXT NOT NULL,           -- Full concatenated text for embedding
    embedding       vector(768),
    active          BOOLEAN DEFAULT TRUE,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS govt_schemes_country_idx ON govt_schemes (country_code);
CREATE INDEX IF NOT EXISTS govt_schemes_embedding_idx
    ON govt_schemes
    USING scann (embedding cosine);

-- ─── Farmer Interaction Log ───────────────────────────────────────
-- Used for analytics and personalisation — no PII stored.
CREATE TABLE IF NOT EXISTS farmer_interactions (
    id              BIGSERIAL PRIMARY KEY,
    session_id      VARCHAR(128) NOT NULL,
    query_type      VARCHAR(20) CHECK (query_type IN ('disease', 'advisory', 'market', 'scheme')),
    crop            VARCHAR(100),
    country_code    CHAR(2),
    language_code   VARCHAR(10),
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS farmer_interactions_session_idx ON farmer_interactions (session_id);
CREATE INDEX IF NOT EXISTS farmer_interactions_created_idx ON farmer_interactions (created_at DESC);

-- ─── Auto-embed trigger (AlloyDB AI) ─────────────────────────────
-- Uses AlloyDB AI's built-in Vertex AI integration to generate embeddings
-- automatically when a new knowledge document is inserted.

CREATE OR REPLACE FUNCTION embed_crop_knowledge()
RETURNS TRIGGER AS $$
BEGIN
    NEW.embedding := google_ml.embedding(
        'text-embedding-004',
        NEW.title || '. ' || NEW.content
    )::vector;
    NEW.updated_at := NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER crop_knowledge_embed_trigger
    BEFORE INSERT OR UPDATE OF content ON crop_knowledge
    FOR EACH ROW EXECUTE FUNCTION embed_crop_knowledge();


CREATE OR REPLACE FUNCTION embed_govt_scheme()
RETURNS TRIGGER AS $$
BEGIN
    NEW.embedding := google_ml.embedding(
        'text-embedding-004',
        NEW.scheme_name || '. ' || NEW.content
    )::vector;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER govt_scheme_embed_trigger
    BEFORE INSERT OR UPDATE OF content ON govt_schemes
    FOR EACH ROW EXECUTE FUNCTION embed_govt_scheme();
