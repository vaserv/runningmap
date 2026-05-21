FROM mcr.microsoft.com/playwright:v1.45.0-jammy

WORKDIR /tests

COPY package.json package-lock.json* ./
RUN npm ci

COPY playwright.config.ts ./
COPY e2e/ ./e2e/

CMD ["npx", "playwright", "test", "--reporter=list"]
