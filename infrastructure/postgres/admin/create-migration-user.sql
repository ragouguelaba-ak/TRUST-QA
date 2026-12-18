-- ==========================================
-- TRUST-QA Flyway Migration Account
-- ==========================================

\set ON_ERROR_STOP on

-- Read migration password from environment

\getenv migration_password MIGRATION_DB_PASSWORD

-- Create the role when it does not exist

SELECT 'CREATE ROLE trustqa_migrator LOGIN'
WHERE NOT EXISTS (

    SELECT 1

    FROM pg_roles

    WHERE rolname = 'trustqa_migrator'

)
\gexec


-- Configure migration account privileges

ALTER ROLE trustqa_migrator

    WITH LOGIN

    PASSWORD :'migration_password'

    NOSUPERUSER

    NOCREATEDB

    NOCREATEROLE

    NOREPLICATION

    NOBYPASSRLS;


-- Allow database connection

GRANT CONNECT

ON DATABASE trustqa

TO trustqa_migrator;


-- Allow creation of database objects

GRANT USAGE, CREATE

ON SCHEMA trustqa

TO trustqa_migrator;


-- Configure schema search path

ALTER ROLE trustqa_migrator

IN DATABASE trustqa

SET search_path TO trustqa;


-- Ensure the application cannot create objects

REVOKE CREATE

ON SCHEMA trustqa

FROM trustqa_app;


-- Display migration account information

SELECT

    rolname,

    rolsuper,

    rolcreatedb,

    rolcreaterole,

    rolcanlogin

FROM pg_roles

WHERE rolname = 'trustqa_migrator';


\echo 'TRUST-QA migration account configured.'