import { test, expect } from './fixtures';

test.describe('Route Planner - Regression', () => {
  test('should have distance input defaulting to 5', async ({ page }) => {
    await page.goto('/');
    const distInput = page.locator('#route-distance');
    await expect(distInput).toHaveValue('5');
  });

  test('should have unit selector with km and miles', async ({ page }) => {
    await page.goto('/');
    const unitSelect = page.locator('#route-unit');
    await expect(unitSelect).toBeVisible();
    const options = unitSelect.locator('option');
    await expect(options).toHaveCount(2);
    await expect(options.nth(0)).toHaveText('Kilometres');
    await expect(options.nth(1)).toHaveText('Miles');
  });

  test('should default to kilometres', async ({ page }) => {
    await page.goto('/');
    const unitSelect = page.locator('#route-unit');
    await expect(unitSelect).toHaveValue('km');
  });

  test('should have route type selector with out-and-back and loop', async ({ page }) => {
    await page.goto('/');
    const typeSelect = page.locator('#route-type');
    await expect(typeSelect).toBeVisible();
    const options = typeSelect.locator('option');
    await expect(options).toHaveCount(2);
    await expect(options.nth(0)).toHaveText('Out & Back');
    await expect(options.nth(1)).toHaveText('Loop');
  });

  test('should default to loop', async ({ page }) => {
    await page.goto('/');
    const typeSelect = page.locator('#route-type');
    await expect(typeSelect).toHaveValue('loop');
  });

  test('should have a generate route button', async ({ page }) => {
    await page.goto('/');
    const btn = page.locator('#generate-route-btn');
    await expect(btn).toBeVisible();
    await expect(btn).toHaveText('Generate Routes');
    await expect(btn).toBeEnabled();
  });

  test('should allow changing distance', async ({ page }) => {
    await page.goto('/');
    const distInput = page.locator('#route-distance');
    await distInput.fill('10');
    await expect(distInput).toHaveValue('10');
  });

  test('should allow switching to miles', async ({ page }) => {
    await page.goto('/');
    const unitSelect = page.locator('#route-unit');
    await unitSelect.selectOption('miles');
    await expect(unitSelect).toHaveValue('miles');
  });

  test('should allow switching to out-and-back', async ({ page }) => {
    await page.goto('/');
    const typeSelect = page.locator('#route-type');
    await typeSelect.selectOption('out-and-back');
    await expect(typeSelect).toHaveValue('out-and-back');
  });
});
