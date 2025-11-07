#!/bin/bash

# Health check script for Indian Stocks Expert API
# This script checks the health of all services

set -e

API_URL="${API_URL:-http://localhost:8000}"
SLACK_WEBHOOK="${SLACK_WEBHOOK:-}"

echo "========================================="
echo "Health Check - $(date)"
echo "========================================="

# Function to send Slack notification
send_slack_notification() {
    local message="$1"
    local status="$2"

    if [ -n "${SLACK_WEBHOOK}" ]; then
        curl -X POST "${SLACK_WEBHOOK}" \
            -H 'Content-Type: application/json' \
            -d "{\"text\": \"[${status}] Indian Stocks API: ${message}\"}" \
            2>/dev/null || true
    fi
}

# Check API health
echo -n "Checking API health... "
API_RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" "${API_URL}/api/v1/health" || echo "000")

if [ "${API_RESPONSE}" = "200" ]; then
    echo "✓ OK"
else
    echo "✗ FAILED (HTTP ${API_RESPONSE})"
    send_slack_notification "API health check failed (HTTP ${API_RESPONSE})" "ERROR"
    exit 1
fi

# Check Database
echo -n "Checking database connection... "
DB_STATUS=$(curl -s "${API_URL}/api/v1/health" | python3 -c "import sys, json; print(json.load(sys.stdin)['services']['database'])" 2>/dev/null || echo "error")

if [ "${DB_STATUS}" = "connected" ]; then
    echo "✓ OK"
else
    echo "✗ FAILED"
    send_slack_notification "Database connection failed" "ERROR"
fi

# Check Redis
echo -n "Checking Redis connection... "
REDIS_STATUS=$(curl -s "${API_URL}/api/v1/health" | python3 -c "import sys, json; print(json.load(sys.stdin)['services']['redis'])" 2>/dev/null || echo "error")

if [ "${REDIS_STATUS}" = "connected" ]; then
    echo "✓ OK"
else
    echo "✗ FAILED (non-critical)"
fi

# Check disk space
echo -n "Checking disk space... "
DISK_USAGE=$(df -h / | awk 'NR==2 {print $5}' | sed 's/%//')

if [ "${DISK_USAGE}" -lt 80 ]; then
    echo "✓ OK (${DISK_USAGE}% used)"
elif [ "${DISK_USAGE}" -lt 90 ]; then
    echo "⚠ WARNING (${DISK_USAGE}% used)"
    send_slack_notification "Disk usage is high: ${DISK_USAGE}%" "WARNING"
else
    echo "✗ CRITICAL (${DISK_USAGE}% used)"
    send_slack_notification "Disk usage is critical: ${DISK_USAGE}%" "ERROR"
fi

# Check memory
echo -n "Checking memory... "
if command -v free &> /dev/null; then
    MEM_USAGE=$(free | awk '/Mem:/ {printf "%.0f", $3/$2 * 100}')
    if [ "${MEM_USAGE}" -lt 80 ]; then
        echo "✓ OK (${MEM_USAGE}% used)"
    else
        echo "⚠ WARNING (${MEM_USAGE}% used)"
        send_slack_notification "Memory usage is high: ${MEM_USAGE}%" "WARNING"
    fi
else
    echo "⊘ SKIPPED (free command not available)"
fi

echo "========================================="
echo "Health check completed successfully"
echo "========================================="
