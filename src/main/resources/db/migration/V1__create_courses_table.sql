-- ==========================================
-- TRUST-QA
-- Migration V1
-- Create courses table
-- ==========================================

CREATE TABLE trustqa.courses (

    id UUID PRIMARY KEY,

    code VARCHAR(50) NOT NULL,

    title VARCHAR(200) NOT NULL,

    description VARCHAR(2000),

    duration_minutes INTEGER NOT NULL,

    status VARCHAR(20) NOT NULL DEFAULT 'DRAFT',

    created_at TIMESTAMPTZ NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    updated_at TIMESTAMPTZ NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    version BIGINT NOT NULL DEFAULT 0,

    CONSTRAINT uk_courses_code

        UNIQUE (code)
);


-- Application database permissions

GRANT SELECT, INSERT, UPDATE, DELETE

ON trustqa.courses

TO trustqa_app;