import { type Page } from '@playwright/test';
import { test, expect } from './fixtures';

type Waypoint = [number, number];
type RouteRequest = { waypoints: Waypoint[]; radius: number };

async function mockRouting(
  page: Page,
  distanceFor: (direction: number, attempt: number) => number | undefined,
  geometryFor: (waypoints: Waypoint[], direction: number) => Waypoint[] = waypoints => waypoints,
) {
  const requests = new Map<number, RouteRequest[]>();
  await page.addInitScript(() => { Math.random = () => 0; });
  await page.route('**/api/providers', route => route.fulfill({
    json: { routing_base_url: '/test-routing' },
  }));
  await page.route('https://tile.openstreetmap.org/**', route => route.abort());
  await page.route('https://api.open-meteo.com/**', route => route.fulfill({ status: 503 }));
  await page.route('https://overpass-api.de/**', route => route.fulfill({ json: { elements: [] } }));
  await page.route('**/test-routing/**', route => {
    const path = new URL(route.request().url()).pathname;
    const waypoints = path.split('/').at(-1)!.split(';')
      .map(pair => pair.split(',').map(Number) as Waypoint);
    const start = waypoints[0];
    const opposite = waypoints[Math.floor(waypoints.length / 2)];
    const direction = Math.sign(opposite[0] - start[0]);
    const radius = Math.hypot(opposite[0] - start[0], opposite[1] - start[1]);
    const attempts = requests.get(direction) ?? [];
    attempts.push({ waypoints, radius });
    requests.set(direction, attempts);
    const distance = distanceFor(direction, attempts.length);
    if (distance === undefined) return route.fulfill({ status: 503 });
    return route.fulfill({
      json: { code: 'Ok', routes: [{
        distance,
        geometry: { type: 'LineString', coordinates: geometryFor(waypoints, direction) },
      }] },
    });
  });
  return requests;
}

test('extends short out-and-back routes, returns to the start, and selects the closest fit', async ({ page }) => {
  const requests = await mockRouting(page, (direction, attempt) => {
    if (attempt === 1) return 3000;
    return direction === 0 ? 4880 : direction === 1 ? 5100 : 5000;
  });

  await page.goto('/');
  await page.locator('#route-type').selectOption('out-and-back');
  await page.locator('#generate-route-btn').click();
  const choices = page.locator('.route-choice-btn');
  await expect(choices).toHaveText([/5\.00 km/, /5\.10 km/, /4\.88 km/]);
  await expect(choices.first()).toHaveClass(/selected/);

  expect(requests.size).toBe(3);
  for (const attempts of requests.values()) {
    expect(attempts).toHaveLength(2);
    expect(attempts[1].radius).toBeGreaterThan(attempts[0].radius * 1.5);
    for (const { waypoints } of attempts) {
      expect(waypoints).toHaveLength(3);
      expect(waypoints.at(-1)).toEqual(waypoints[0]);
    }
  }
});

test('starts a loop on the ring and prefers a nearby distance with less retracing', async ({ page }) => {
  const requests = await mockRouting(
    page,
    direction => direction === 1 ? 5000 : 5100,
    (waypoints, direction) => direction === 1
      ? [...waypoints.slice(0, 6), ...waypoints.slice(0, 5).reverse()]
      : waypoints,
  );

  await page.goto('/');
  await page.locator('#generate-route-btn').click();
  const choices = page.locator('.route-choice-btn');
  await expect(choices).toHaveText([/5\.10 km/, /5\.10 km/, /5\.00 km/]);
  await expect(choices.first()).toHaveClass(/selected/);
  expect(requests.get(1)).toHaveLength(3);
  expect(requests.get(1)![0].waypoints).not.toEqual(requests.get(1)![1].waypoints);

  const { waypoints } = requests.get(0)![0];
  expect(waypoints).toHaveLength(11);
  expect(waypoints.at(-1)).toEqual(waypoints[0]);
  const longitudeScale = Math.cos(waypoints[0][1] * Math.PI / 180);
  const segments = waypoints.slice(1).map(([lng, lat], i) =>
    Math.hypot((lng - waypoints[i][0]) * longitudeScale, lat - waypoints[i][1]));
  expect(Math.max(...segments) / Math.min(...segments)).toBeLessThan(1.03);
});

test('fits a loop in miles and keeps a valid route if refinement fails', async ({ page }) => {
  const requests = await mockRouting(page, (direction, attempt) => {
    if (attempt === 1) return 2500;
    if (direction === 0) return undefined;
    return attempt === 2 ? 4000 : 3219;
  });

  await page.goto('/');
  await page.locator('#route-unit').selectOption('miles');
  await page.locator('#route-distance').fill('2');
  await page.locator('#route-type').selectOption('loop');
  await page.locator('#generate-route-btn').click();
  await expect(page.locator('.route-choice-btn')).toHaveText([/2\.00 mi/, /2\.00 mi/, /1\.55 mi/]);

  expect(requests.size).toBe(3);
  expect(requests.get(0)).toHaveLength(2);
  for (const direction of [-1, 1]) {
    const attempts = requests.get(direction)!;
    expect(attempts).toHaveLength(3);
    expect(attempts[2].radius).toBeGreaterThan(attempts[0].radius);
    expect(attempts[2].radius).toBeLessThan(attempts[1].radius);
    expect(attempts[2].waypoints.at(-1)).toEqual(attempts[2].waypoints[0]);
  }
});
