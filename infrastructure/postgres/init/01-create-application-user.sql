-- ==========================================
-- TRUST-QA PostgreSQL initialization
-- ==========================================

\set ON_ERROR_STOP on

-- Read environment variables

\getenv app_user APP_DB_USER

\getenv app_password APP_DB_PASSWORD

\getenv database_name POSTGRES_DB


-- ==========================================
-- Create application database user
-- ==========================================

CREATE ROLE :"app_user"

    WITH LOGIN

    PASSWORD :'app_password'

    NOSUPERUSER

    NOCREATEDB

    NOCREATEROLE

    NOREPLICATION

    NOBYPASSRLS;


-- ==========================================
-- Configure database access
-- ==========================================

REVOKE CONNECT
ON DATABASE :"database_name"
FROM PUBLIC;


GRANT CONNECT
ON DATABASE :"database_name"
TO :"app_user";


-- ==========================================
-- Create dedicated application schema
-- ==========================================

CREATE SCHEMA IF NOT EXISTS trustqa;


-- ==========================================
-- Restrict schema creation
-- ==========================================

REVOKE CREATE
ON SCHEMA public
FROM PUBLIC;


-- ==========================================
-- Grant application schema access
-- ==========================================

GRANT USAGE
ON SCHEMA trustqa
TO :"app_user";


-- ==========================================
-- Grant access to existing tables
-- ==========================================

GRANT SELECT, INSERT, UPDATE, DELETE

ON ALL TABLES IN SCHEMA trustqa

TO :"app_user";


-- ==========================================
-- Grant access to existing sequences
-- ==========================================

GRANT USAGE, SELECT

ON ALL SEQUENCES IN SCHEMA trustqa

TO :"app_user";


-- ==========================================
-- Grant access to future tables
-- ==========================================

ALTER DEFAULT PRIVILEGES
IN SCHEMA trustqa

GRANT SELECT, INSERT, UPDATE, DELETE

ON TABLES

TO :"app_user";


-- ==========================================
-- Grant access to future sequences
-- ==========================================

ALTER DEFAULT PRIVILEGES
IN SCHEMA trustqa

GRANT USAGE, SELECT

ON SEQUENCES

TO :"app_user";


-- ==========================================
-- Configure application schema search path
-- ==========================================

ALTER ROLE :"app_user"

IN DATABASE :"database_name"

SET search_path TO trustqa;


-- ==========================================
-- Initialization completed
-- ==========================================

\echo 'TRUST-QA database initialization completed.'