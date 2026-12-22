# Версия образа должна совпадать с playwright в requirements.txt: в нём лежат нужные браузеры
FROM mcr.microsoft.com/playwright/python:v1.66.1-noble

LABEL maintainer="yhtyyar"
LABEL description="DemoQA Playwright Automation Framework"

WORKDIR /app

# gosu — для безопасного переключения на tester в entrypoint
RUN apt-get update && apt-get install -y --no-install-recommends gosu \
    && rm -rf /var/lib/apt/lists/*

# Только runtime-зависимости (кэшируются отдельным слоем)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN groupadd -r tester && useradd -r -g tester -d /home/tester -s /bin/bash tester \
    && mkdir -p /home/tester \
    && chown -R tester:tester /app /home/tester

# entrypoint: создаёт каталоги отчётов, отдаёт их пользователю tester и запускает pytest от его имени
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

ENV BASE_URL=https://demoqa.com \
    BROWSER=chromium \
    BROWSER_CHANNEL="" \
    HEADLESS=true \
    TIMEOUT=30000 \
    SCREENSHOT_ON_FAIL=true

ENTRYPOINT ["/entrypoint.sh"]
CMD ["-m", "smoke", "-v"]
