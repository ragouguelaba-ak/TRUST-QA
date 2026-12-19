\set ON_ERROR_STOP on

\getenv app_password APP_PW
\getenv migration_password MIG_PW

-- =====================================================
-- TRUST-QA
-- Sprint 3 - Step 7
-- Performance database initialization
-- =====================================================

-- -----------------------------------------------------
-- 1. Application account
-- -----------------------------------------------------

CREATE ROLE trustqa_app
    LOGIN
    PASSWORD :'app_password';

-- -----------------------------------------------------
-- 2. Migration account
-- -----------------------------------------------------

CREATE ROLE trustqa_migrator
    LOGIN
    PASSWORD :'migration_password';

-- -----------------------------------------------------
-- 3. Restrict database access
-- -----------------------------------------------------

REVOKE CONNECT
ON DATABASE trustqa_perf
FROM PUBLIC;

GRANT CONNECT
ON DATABASE trustqa_perf
TO trustqa_app, trustqa_migrator;

-- -----------------------------------------------------
-- 4. Restrict public schema
-- -----------------------------------------------------

REVOKE CREATE
ON SCHEMA public
FROM PUBLIC;

-- -----------------------------------------------------
-- 5. Create application schema
-- -----------------------------------------------------

CREATE SCHEMA trustqa;

-- -----------------------------------------------------
-- 6. Application permissions
-- -----------------------------------------------------

GRANT USAGE
ON SCHEMA trustqa
TO trustqa_app;

-- -----------------------------------------------------
-- 7. Migration permissions
-- -----------------------------------------------------

GRANT USAGE, CREATE
ON SCHEMA trustqa
TO trustqa_migrator;

-- -----------------------------------------------------
-- 8. Application search path
-- -----------------------------------------------------

ALTER ROLE trustqa_app
IN DATABASE trustqa_perf
SET search_path TO trustqa;

-- -----------------------------------------------------
-- 9. Migration search path
-- -----------------------------------------------------

ALTER ROLE trustqa_migrator
IN DATABASE trustqa_perf
SET search_path TO trustqa;