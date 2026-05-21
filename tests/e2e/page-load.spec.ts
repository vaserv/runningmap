import { test, expect } from '@playwright/test';

test.describe('Page Load - Regression', () => {
  test('should load the homepage with correct title', async ({ page }) => {
    await page.goto('/');
    await expect(page).toHaveTitle('Running Planner');
  });

  test('should display the search bar', async ({ page }) => {
    await page.goto('/');
    const searchInput = page.locator('#search-input');
    await expect(searchInput).toBeVisible();
    await expect(searchInput).toHaveAttribute('placeholder', 'Search for a location...');
  });

  test('should display the search button', async ({ page }) => {
    await page.goto('/');
    const searchBtn = page.locator('#search-btn');
    await expect(searchBtn).toBeVisible();
    await expect(searchBtn).toHaveText('Search');
  });

  test('should display the locate me button', async ({ page }) => {
    await page.goto('/');
    const locateBtn = page.locator('#locate-btn');
    await expect(locateBtn).toBeVisible();
    await expect(locateBtn).toContainText('My Location');
  });

  test('should display the map', async ({ page }) => {
    await page.goto('/');
    const map = page.locator('#map');
    await expect(map).toBeVisible();
  });

  test('should have a generate route button', async ({ page }) => {
    await page.goto('/');
    const btn = page.locator('#generate-route-btn');
    await expect(btn).toBeVisible();
    await expect(btn).toHaveText('Generate Routes');
  });

  test('should display the elevation profile panel (hidden initially)', async ({ page }) => {
    await page.goto('/');
    const elevPanel = page.locator('#elevation-panel');
    await expect(elevPanel).not.toHaveClass(/visible/);
  });
});
