\set ON_ERROR_STOP on

\getenv app_pwd TC_APP_PASSWORD
\getenv migration_pwd TC_MIGRATION_PASSWORD

-- =====================================================
-- TRUST-QA
-- Sprint 3 - Step 3
-- Testcontainers PostgreSQL initialization
-- =====================================================

-- -----------------------------------------------------
-- 1. Create application role
-- -----------------------------------------------------

CREATE ROLE trustqa_app
    LOGIN
    PASSWORD :'app_pwd';

-- -----------------------------------------------------
-- 2. Create Flyway migration role
-- -----------------------------------------------------

CREATE ROLE trustqa_migrator
    LOGIN
    PASSWORD :'migration_pwd';

-- -----------------------------------------------------
-- 3. Restrict database access
-- -----------------------------------------------------

REVOKE CONNECT
ON DATABASE trustqa_it
FROM PUBLIC;

GRANT CONNECT
ON DATABASE trustqa_it
TO trustqa_app, trustqa_migrator;

-- -----------------------------------------------------
-- 4. Restrict public schema creation
-- -----------------------------------------------------

REVOKE CREATE
ON SCHEMA public
FROM PUBLIC;

-- -----------------------------------------------------
-- 5. Create application schema
-- -----------------------------------------------------

CREATE SCHEMA trustqa;

-- -----------------------------------------------------
-- 6. Configure application permissions
-- -----------------------------------------------------

GRANT USAGE
ON SCHEMA trustqa
TO trustqa_app;

-- -----------------------------------------------------
-- 7. Configure migration permissions
-- -----------------------------------------------------

GRANT USAGE, CREATE
ON SCHEMA trustqa
TO trustqa_migrator;

-- -----------------------------------------------------
-- 8. Configure application search path
-- -----------------------------------------------------

ALTER ROLE trustqa_app
IN DATABASE trustqa_it
SET search_path TO trustqa;

-- -----------------------------------------------------
-- 9. Configure migration search path
-- -----------------------------------------------------

ALTER ROLE trustqa_migrator
IN DATABASE trustqa_it
SET search_path TO trustqa;