-- ==========================================
-- TRUST-QA
-- Migration V3
-- Database integrity constraints
-- ==========================================

ALTER TABLE trustqa.courses

    ADD CONSTRAINT ck_courses_duration

        CHECK (
            duration_minutes >= 1
        ),

    ADD CONSTRAINT ck_courses_status

        CHECK (
            status IN (
                'DRAFT',
                'PUBLISHED',
                'ARCHIVED'
            )
        ),

    ADD CONSTRAINT ck_courses_code

        CHECK (
            code ~ '[^[:space:]]'
        ),

    ADD CONSTRAINT ck_courses_title

        CHECK (
            title ~ '[^[:space:]]'
        ),

    ADD CONSTRAINT ck_courses_version

        CHECK (
            version >= 0
        );