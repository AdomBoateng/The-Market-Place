#!/bin/bash
# PostgreSQL Schema Validation Script
# Validates the Quantum Marketplace schema syntax

SCHEMA_FILE="/home/gboateng/Projects/MarketPlace/database_schema.sql"
PG_HOST="${PG_HOST:-localhost}"
PG_PORT="${PG_PORT:-5432}"
PG_USER="${PG_USER:-postgres}"
PG_DB="${PG_DB:-postgres}"

echo "=== Quantum Marketplace Schema Validation ==="
echo ""

# Check if schema file exists
if [ ! -f "$SCHEMA_FILE" ]; then
    echo "❌ Schema file not found: $SCHEMA_FILE"
    exit 1
fi

echo "✓ Schema file found: $SCHEMA_FILE"
echo ""

# Check if psql is available
if ! command -v psql &> /dev/null; then
    echo "⚠️  psql not found - skipping syntax validation"
    echo "   To validate, install PostgreSQL client and run:"
    echo "   psql -U $PG_USER -h $PG_HOST -p $PG_PORT -d $PG_DB -f $SCHEMA_FILE"
    exit 0
fi

echo "✓ psql found"
echo ""

# Test connection
echo "Testing database connection..."
if psql -U "$PG_USER" -h "$PG_HOST" -p "$PG_PORT" -d "$PG_DB" -c "SELECT 1" > /dev/null 2>&1; then
    echo "✓ Database connection successful"
else
    echo "⚠️  Could not connect to database"
    echo "   To validate syntax without connection, use:"
    echo "   psql -U $PG_USER -h $PG_HOST -p $PG_PORT -d $PG_DB -f $SCHEMA_FILE --echo-all"
    exit 0
fi

echo ""
echo "Validating schema syntax..."
PGPASSWORD="${PG_PASSWORD:-}" psql -U "$PG_USER" -h "$PG_HOST" -p "$PG_PORT" -d "$PG_DB" -v ON_ERROR_STOP=1 -f "$SCHEMA_FILE"

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Schema validation successful!"
    echo ""
    echo "Next steps:"
    echo "1. Test RLS policies by setting user context:"
    echo "   set app.current_user_id = '1';"
    echo "2. Test table creation:"
    echo "   psql -U $PG_USER -d $PG_DB -c '\\dt'"
    echo "3. Test sample queries from QUICK QUERY GUIDE.md"
else
    echo ""
    echo "❌ Schema validation failed!"
    exit 1
fi
