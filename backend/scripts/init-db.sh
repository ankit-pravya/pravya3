#!/bin/bash
# Pravya DB Init Script
# Run from: docker compose exec backend bash scripts/init-db.sh
# OR:       docker compose exec backend python scripts/init_db.py

set -e

DB_HOST="${DB_HOST:-postgres}"
DB_PORT="${DB_PORT:-5432}"
DB_USER="${DB_USER:-pravya}"
DB_NAME="${DB_NAME:-pravya_db}"

echo "=== Pravya Database Initialization ==="
echo "Host: $DB_HOST:$DB_PORT  DB: $DB_NAME  User: $DB_USER"
echo ""

# Use Python to run the SQL since psql may not be in the backend container
python3 << 'PYEOF'
import asyncio
import os
import sys

async def init():
    import asyncpg

    db_url = os.environ.get("DATABASE_URL", "")
    # Parse asyncpg URL from SQLAlchemy format
    # postgresql+asyncpg://user:pass@host:port/db -> postgresql://user:pass@host:port/db
    dsn = db_url.replace("postgresql+asyncpg://", "postgresql://")

    print("Connecting to database...")
    conn = await asyncpg.connect(dsn)

    try:
        # 1. Create extensions
        print("Creating extensions...")
        await conn.execute('CREATE EXTENSION IF NOT EXISTS "uuid-ossp"')
        await conn.execute('CREATE EXTENSION IF NOT EXISTS "pgcrypto"')
        await conn.execute('CREATE EXTENSION IF NOT EXISTS "pg_trgm"')
        print("  ✓ Extensions created")

        # 2. Run initial schema
        print("Running initial schema (001)...")
        schema_path = os.path.join(os.path.dirname(__file__), "..", "alembic", "versions", "001_initial_schema.sql")
        if not os.path.exists(schema_path):
            schema_path = "/app/alembic/versions/001_initial_schema.sql"

        with open(schema_path, "r") as f:
            sql = f.read()

        # Split on semicolons and run each statement
        statements = [s.strip() for s in sql.split(";") if s.strip() and not s.strip().startswith("--")]
        for i, stmt in enumerate(statements):
            # Skip extension creates (already done above)
            if "CREATE EXTENSION" in stmt:
                continue
            try:
                await conn.execute(stmt)
            except asyncpg.exceptions.DuplicateTableError:
                pass  # Table already exists
            except asyncpg.exceptions.DuplicateObjectError:
                pass  # Type/enum already exists
            except Exception as e:
                err_msg = str(e)
                if "already exists" in err_msg:
                    pass
                else:
                    print(f"  Warning on statement {i}: {err_msg[:120]}")
        print("  ✓ Initial schema applied")

        # 3. Run extended profile schema
        print("Running extended profile schema (002)...")
        ext_path = os.path.join(os.path.dirname(__file__), "..", "alembic", "versions", "002_extended_profile.sql")
        if not os.path.exists(ext_path):
            ext_path = "/app/alembic/versions/002_extended_profile.sql"

        with open(ext_path, "r") as f:
            sql = f.read()

        statements = [s.strip() for s in sql.split(";") if s.strip() and not s.strip().startswith("--")]
        for i, stmt in enumerate(statements):
            try:
                await conn.execute(stmt)
            except asyncpg.exceptions.DuplicateTableError:
                pass
            except asyncpg.exceptions.DuplicateObjectError:
                pass
            except Exception as e:
                err_msg = str(e)
                if "already exists" in err_msg:
                    pass
                else:
                    print(f"  Warning on statement {i}: {err_msg[:120]}")
        print("  ✓ Extended profile schema applied")

        # 4. Create alembic_version table and stamp it
        print("Stamping alembic version...")
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS alembic_version (
                version_num VARCHAR(32) NOT NULL,
                CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num)
            )
        """)
        await conn.execute("DELETE FROM alembic_version")
        await conn.execute("INSERT INTO alembic_version (version_num) VALUES ('0001_initial')")
        print("  ✓ Alembic version stamped: 0001_initial")

        # 5. Verify
        tables = await conn.fetch(
            "SELECT tablename FROM pg_tables WHERE schemaname = 'public' ORDER BY tablename"
        )
        print(f"\n✅ Database initialized successfully! {len(tables)} tables created.")

    finally:
        await conn.close()

asyncio.run(init())
PYEOF

echo ""
echo "=== Done! Now run: python -m seed ==="
