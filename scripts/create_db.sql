-- Creates database, user, and grants for local development
-- Adjust names/passwords as needed

CREATE DATABASE task_manager;

DO $$
BEGIN
   IF NOT EXISTS (
      SELECT FROM pg_catalog.pg_roles WHERE rolname = 'taskuser'
   ) THEN
      CREATE ROLE taskuser LOGIN PASSWORD 'taskpass';
   END IF;
END
$$;

GRANT ALL PRIVILEGES ON DATABASE task_manager TO taskuser;
