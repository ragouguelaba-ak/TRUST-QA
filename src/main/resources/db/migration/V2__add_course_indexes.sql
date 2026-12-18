-- ==========================================
-- TRUST-QA
-- Migration V2
-- Course database indexes
-- ==========================================

CREATE INDEX idx_courses_status

ON trustqa.courses (status);