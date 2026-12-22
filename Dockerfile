# The image version must match playwright in requirements.txt: it ships the matching browsers
FROM mcr.microsoft.com/playwright/python:v1.66.1-noble

LABEL maintainer="yhtyyar"
LABEL description="DemoQA Playwright Automation Framework"

WORKDIR /app

# gosu — to drop privileges to the tester user in the entrypoint
RUN apt-get update && apt-get install -y --no-install-recommends gosu \
    && rm -rf /var/lib/apt/lists/*

# Runtime dependencies only (cached as a separate layer)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN groupadd -r tester && useradd -r -g tester -d /home/tester -s /bin/bash tester \
    && mkdir -p /home/tester \
    && chown -R tester:tester /app /home/tester

# entrypoint: creates the report directories, hands them to the tester user and runs pytest as that user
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
