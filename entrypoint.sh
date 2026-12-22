#!/bin/bash
set -e

# Volume mount приходит с правами root и стирает каталоги, созданные при сборке образа
mkdir -p /app/reports/screenshots /app/reports/traces /app/reports/allure-results
chown -R tester:tester /app/reports

exec gosu tester pytest "$@"
