#!/bin/bash
set -e

# A volume mount arrives with root permissions and wipes the directories created at build time
mkdir -p /app/reports/screenshots /app/reports/traces /app/reports/allure-results
chown -R tester:tester /app/reports

exec gosu tester pytest "$@"
