import { test as base } from '@playwright/test';

export { expect } from '@playwright/test';

export const test = base.extend({
  page: async ({ page }, use) => {
    if (process.env.CI) {
      const leaflet = 'https://unpkg.com/leaflet@1.9.4/dist/';
      await page.route(`${leaflet}**`, route => {
        const asset = new URL(route.request().url()).pathname.split('/dist/')[1];
        return route.fulfill({ path: require.resolve(`leaflet/dist/${asset}`) });
      });
      await page.route('https://tile.openstreetmap.org/**', route => route.abort());
      await page.route('https://api.open-meteo.com/**', route => route.fulfill({ status: 503 }));
    }
    await use(page);
  },
});
