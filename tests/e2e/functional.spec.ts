import { test, expect } from '@playwright/test';

const cities = [
  { name: 'London', search: 'Hyde Park London', park: 'Richmond Park London' },
  { name: 'Eindhoven', search: 'Eindhoven Stadswandelpark', park: 'Genneper Parken Eindhoven' },
];

test.describe('Search - Functional', () => {
  test('should search for a location and place a marker - London', async ({ page }) => {
    await page.goto('/');
    const searchInput = page.locator('#search-input');
    await searchInput.fill('London');
    await page.locator('#search-btn').click();

    const popup = page.locator('.leaflet-popup-content');
    await expect(popup).toBeVisible({ timeout: 10000 });
    await expect(popup).toContainText('London');
  });

  test('should search for a location and place a marker - Eindhoven', async ({ page }) => {
    await page.goto('/');
    const searchInput = page.locator('#search-input');
    await searchInput.fill('Eindhoven');
    await searchInput.press('Enter');

    const popup = page.locator('.leaflet-popup-content');
    await expect(popup).toBeVisible({ timeout: 10000 });
    await expect(popup).toContainText('Eindhoven');
  });

  test('should handle empty search gracefully', async ({ page }) => {
    await page.goto('/');
    await page.locator('#search-btn').click();
    const popup = page.locator('.leaflet-popup-content');
    await expect(popup).not.toBeVisible();
  });
});

for (const city of cities) {
  test.describe(`Route Generation - ${city.name}`, () => {
    test('should generate route options and display choices', async ({ page }) => {
      await page.goto('/');

      const searchInput = page.locator('#search-input');
      await searchInput.fill(city.search);
      await page.locator('#search-btn').click();
      await page.locator('.leaflet-popup-content').waitFor({ timeout: 10000 });

      await page.locator('#route-distance').fill('3');
      await page.locator('#route-unit').selectOption('km');
      await page.locator('#route-type').selectOption('out-and-back');

      await page.locator('#generate-route-btn').click();
      await expect(page.locator('#generate-route-btn')).toBeDisabled();

      const choices = page.locator('#route-choices');
      await expect(choices).toHaveClass(/visible/, { timeout: 30000 });

      const choiceBtns = page.locator('.route-choice-btn');
      const count = await choiceBtns.count();
      expect(count).toBeGreaterThanOrEqual(1);
      expect(count).toBeLessThanOrEqual(3);

      await expect(choiceBtns.first()).toHaveClass(/selected/);
      await expect(page.locator('#generate-route-btn')).toBeEnabled();
      await expect(page.locator('#generate-route-btn')).toHaveText('Generate Routes');
    });

    test('should generate a loop route', async ({ page }) => {
      await page.goto('/');

      const searchInput = page.locator('#search-input');
      await searchInput.fill(city.search);
      await page.locator('#search-btn').click();
      await page.locator('.leaflet-popup-content').waitFor({ timeout: 10000 });

      await page.locator('#route-distance').fill('5');
      await page.locator('#route-type').selectOption('loop');
      await page.locator('#generate-route-btn').click();

      const choices = page.locator('#route-choices');
      await expect(choices).toHaveClass(/visible/, { timeout: 30000 });
    });

    test('should allow switching between route choices', async ({ page }) => {
      await page.goto('/');

      const searchInput = page.locator('#search-input');
      await searchInput.fill(city.park);
      await page.locator('#search-btn').click();
      await page.locator('.leaflet-popup-content').waitFor({ timeout: 10000 });

      await page.locator('#route-distance').fill('5');
      await page.locator('#generate-route-btn').click();

      const choices = page.locator('.route-choice-btn');
      await choices.first().waitFor({ timeout: 30000 });

      const count = await choices.count();
      if (count > 1) {
        await choices.nth(1).click();
        await expect(choices.nth(1)).toHaveClass(/selected/);
        await expect(choices.first()).not.toHaveClass(/selected/);
      }
    });

    test('should show elevation button after route selection', async ({ page }) => {
      await page.goto('/');

      const searchInput = page.locator('#search-input');
      await searchInput.fill(city.search);
      await page.locator('#search-btn').click();
      await page.locator('.leaflet-popup-content').waitFor({ timeout: 10000 });

      await page.locator('#route-distance').fill('3');
      await page.locator('#generate-route-btn').click();

      const choices = page.locator('.route-choice-btn');
      await choices.first().waitFor({ timeout: 30000 });

      const elevBtn = page.locator('#show-elevation-btn');
      await expect(elevBtn).toBeVisible();
    });

    test('should show draggable waypoints on selected route', async ({ page }) => {
      await page.goto('/');

      const searchInput = page.locator('#search-input');
      await searchInput.fill(city.search);
      await page.locator('#search-btn').click();
      await page.locator('.leaflet-popup-content').waitFor({ timeout: 10000 });

      await page.locator('#route-distance').fill('3');
      await page.locator('#generate-route-btn').click();

      const choices = page.locator('.route-choice-btn');
      await choices.first().waitFor({ timeout: 30000 });

      // Draggable waypoint markers should appear on the route
      const wpMarkers = page.locator('.waypoint-marker');
      await expect(wpMarkers.first()).toBeVisible({ timeout: 5000 });
      const count = await wpMarkers.count();
      expect(count).toBeGreaterThanOrEqual(1);
      expect(count).toBeLessThanOrEqual(5);
    });
  });

  test.describe(`Amenities - ${city.name}`, () => {
    test('should show amenity toggles in route panel', async ({ page }) => {
      await page.goto('/');

      // Amenities should be visible in the panel always
      await expect(page.locator('[data-amenity="toilets"]')).toBeVisible();
      await expect(page.locator('[data-amenity="supermarkets"]')).toBeVisible();
      await expect(page.locator('[data-amenity="water"]')).toBeVisible();
    });

    test('should toggle amenity markers on and off after route generation', async ({ page }) => {
      await page.goto('/');

      const searchInput = page.locator('#search-input');
      await searchInput.fill(city.search);
      await page.locator('#search-btn').click();
      await page.locator('.leaflet-popup-content').waitFor({ timeout: 10000 });

      await page.locator('#route-distance').fill('2');
      await page.locator('#generate-route-btn').click();

      const choices = page.locator('.route-choice-btn');
      await choices.first().waitFor({ timeout: 30000 });

      // Toggle toilets on
      const toiletBtn = page.locator('[data-amenity="toilets"]');
      await toiletBtn.click();
      await expect(toiletBtn).toHaveClass(/active/);

      // Toggle toilets off
      await toiletBtn.click();
      await expect(toiletBtn).not.toHaveClass(/active/);
    });
  });
}

test.describe('Elevation Profile - Functional', () => {
  test('elevation panel should be hidden until requested', async ({ page }) => {
    await page.goto('/');
    const elevPanel = page.locator('#elevation-panel');
    await expect(elevPanel).not.toHaveClass(/visible/);
  });

  test('should show elevation panel when button clicked - London', async ({ page }) => {
    await page.goto('/');

    const searchInput = page.locator('#search-input');
    await searchInput.fill('Box Hill Surrey');
    await page.locator('#search-btn').click();
    await page.locator('.leaflet-popup-content').waitFor({ timeout: 10000 });

    await page.locator('#route-distance').fill('5');
    await page.locator('#generate-route-btn').click();

    const choices = page.locator('.route-choice-btn');
    await choices.first().waitFor({ timeout: 30000 });

    await page.locator('#show-elevation-btn').click();
    const elevPanel = page.locator('#elevation-panel');
    await expect(elevPanel).toHaveClass(/visible/, { timeout: 15000 });
  });

  test('should show elevation panel when button clicked - Eindhoven', async ({ page }) => {
    await page.goto('/');

    const searchInput = page.locator('#search-input');
    await searchInput.fill('Eindhoven Stadswandelpark');
    await page.locator('#search-btn').click();
    await page.locator('.leaflet-popup-content').waitFor({ timeout: 10000 });

    await page.locator('#route-distance').fill('3');
    await page.locator('#generate-route-btn').click();

    const choices = page.locator('.route-choice-btn');
    await choices.first().waitFor({ timeout: 30000 });

    await page.locator('#show-elevation-btn').click();
    const elevPanel = page.locator('#elevation-panel');
    await expect(elevPanel).toHaveClass(/visible/, { timeout: 15000 });
  });
});
