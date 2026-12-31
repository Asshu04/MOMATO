# PostgreSQL migration record

1. Preserved the original archive and started from the completed full-stack source. SQL Server was never contacted. The earlier audit concerns that historical source.
2. Replaced backend/database.py with PostgreSQL and psycopg configuration. Removed SQL Server DDL and the SQLite fallback. Converted cart locking to PostgreSQL row locking.
3. Added alembic.ini and migrations/versions/0001_postgres_baseline.py. Reviewed generated SQLAlchemy metadata and added missing column checks and initial fees explicitly. Verified migration repeatability and reversal on throwaway data.
4. Added the API Dockerfile, frontend build and Nginx configuration, compose.yaml and Start-MOMATO.cmd. Added a database-backed health check and corrected login throttling for the /api prefix.
5. Extended API and browser checks. See TESTING_GUIDE.md for executed tests and remaining platform checks. Next run the packaged stack on Docker Desktop and verify persistence through a restart.
