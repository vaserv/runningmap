FROM mcr.microsoft.com/playwright:v1.60.0-noble

WORKDIR /tests

COPY package.json package-lock.json* ./
RUN npm ci

COPY playwright.config.ts ./
COPY e2e/ ./e2e/

CMD ["npx", "playwright", "test", "--reporter=list"]
