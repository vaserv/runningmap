# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: functional.spec.ts >> Route Generation - London >> should generate a loop route
- Location: e2e/functional.spec.ts:69:9

# Error details

```
Error: expect(locator).toHaveClass(expected) failed

Locator: locator('#route-choices')
Expected pattern: /visible/
Received string:  ""
Timeout: 30000ms

Call log:
  - Expect "toHaveClass" with timeout 30000ms
  - waiting for locator('#route-choices')
    63 × locator resolved to <div id="route-choices"></div>
       - unexpected value ""

```

```yaml
- textbox "Search for a location...": Hyde Park London
- button "Search"
- button "📍 My Location"
- heading "🏃 Route Planner" [level=3]
- text: Distance
- spinbutton "Distance": "5"
- text: Unit
- combobox "Unit":
  - option "Kilometres" [selected]
  - option "Miles"
- text: Route Type
- combobox "Route Type":
  - option "Out & Back"
  - option "Loop" [selected]
- text: Show on route
- button "🚽 Toilets"
- button "🛒 Shops"
- button "🚰 Water"
- button "Generate Routes"
- heading "🌤️ Weather" [level=4]
- text: Next 12 Hours 12:00 ⛅ 19°C 13:00 🌤️ 21°C 14:00 🌤️ 22°C 15:00 🌤️ 22°C 16:00 🌤️ 23°C 17:00 🌤️ 23°C 18:00 🌤️ 23°C 19:00 ☀️ 22°C 20:00 ☀️ 21°C 21:00 ☀️ 20°C 22:00 ☀️ 19°C 23:00 ☀️ 19°C 5-Day Forecast Thu, May 21 ☁️ 23° / 13° Fri, May 22 ☁️ 27° / 16° Sat, May 23 ☁️ 29° / 19° Sun, May 24 ☀️ 31° / 22° Mon, May 25 ☁️ 33° / 22°
- button "Marker"
- text: Hyde Park, Knightsbridge, City of Westminster, Greater London, England, United Kingdom
- button "Close popup"
- button "Zoom in"
- button "Zoom out"
- link "Leaflet":
  - /url: https://leafletjs.com
- text: ©
- link "OpenStreetMap":
  - /url: https://www.openstreetmap.org/copyright
- text: contributors
- heading "⛰️ Elevation Profile" [level=4]
```

# Test source

```ts
  1   | import { test, expect } from '@playwright/test';
  2   | 
  3   | const cities = [
  4   |   { name: 'London', search: 'Hyde Park London', park: 'Richmond Park London' },
  5   |   { name: 'Eindhoven', search: 'Eindhoven Stadswandelpark', park: 'Genneper Parken Eindhoven' },
  6   | ];
  7   | 
  8   | test.describe('Search - Functional', () => {
  9   |   test('should search for a location and place a marker - London', async ({ page }) => {
  10  |     await page.goto('/');
  11  |     const searchInput = page.locator('#search-input');
  12  |     await searchInput.fill('London');
  13  |     await page.locator('#search-btn').click();
  14  | 
  15  |     const popup = page.locator('.leaflet-popup-content');
  16  |     await expect(popup).toBeVisible({ timeout: 10000 });
  17  |     await expect(popup).toContainText('London');
  18  |   });
  19  | 
  20  |   test('should search for a location and place a marker - Eindhoven', async ({ page }) => {
  21  |     await page.goto('/');
  22  |     const searchInput = page.locator('#search-input');
  23  |     await searchInput.fill('Eindhoven');
  24  |     await searchInput.press('Enter');
  25  | 
  26  |     const popup = page.locator('.leaflet-popup-content');
  27  |     await expect(popup).toBeVisible({ timeout: 10000 });
  28  |     await expect(popup).toContainText('Eindhoven');
  29  |   });
  30  | 
  31  |   test('should handle empty search gracefully', async ({ page }) => {
  32  |     await page.goto('/');
  33  |     await page.locator('#search-btn').click();
  34  |     const popup = page.locator('.leaflet-popup-content');
  35  |     await expect(popup).not.toBeVisible();
  36  |   });
  37  | });
  38  | 
  39  | for (const city of cities) {
  40  |   test.describe(`Route Generation - ${city.name}`, () => {
  41  |     test('should generate route options and display choices', async ({ page }) => {
  42  |       await page.goto('/');
  43  | 
  44  |       const searchInput = page.locator('#search-input');
  45  |       await searchInput.fill(city.search);
  46  |       await page.locator('#search-btn').click();
  47  |       await page.locator('.leaflet-popup-content').waitFor({ timeout: 10000 });
  48  | 
  49  |       await page.locator('#route-distance').fill('3');
  50  |       await page.locator('#route-unit').selectOption('km');
  51  |       await page.locator('#route-type').selectOption('out-and-back');
  52  | 
  53  |       await page.locator('#generate-route-btn').click();
  54  |       await expect(page.locator('#generate-route-btn')).toBeDisabled();
  55  | 
  56  |       const choices = page.locator('#route-choices');
  57  |       await expect(choices).toHaveClass(/visible/, { timeout: 30000 });
  58  | 
  59  |       const choiceBtns = page.locator('.route-choice-btn');
  60  |       const count = await choiceBtns.count();
  61  |       expect(count).toBeGreaterThanOrEqual(1);
  62  |       expect(count).toBeLessThanOrEqual(3);
  63  | 
  64  |       await expect(choiceBtns.first()).toHaveClass(/selected/);
  65  |       await expect(page.locator('#generate-route-btn')).toBeEnabled();
  66  |       await expect(page.locator('#generate-route-btn')).toHaveText('Generate Routes');
  67  |     });
  68  | 
  69  |     test('should generate a loop route', async ({ page }) => {
  70  |       await page.goto('/');
  71  | 
  72  |       const searchInput = page.locator('#search-input');
  73  |       await searchInput.fill(city.search);
  74  |       await page.locator('#search-btn').click();
  75  |       await page.locator('.leaflet-popup-content').waitFor({ timeout: 10000 });
  76  | 
  77  |       await page.locator('#route-distance').fill('5');
  78  |       await page.locator('#route-type').selectOption('loop');
  79  |       await page.locator('#generate-route-btn').click();
  80  | 
  81  |       const choices = page.locator('#route-choices');
> 82  |       await expect(choices).toHaveClass(/visible/, { timeout: 30000 });
      |                             ^ Error: expect(locator).toHaveClass(expected) failed
  83  |     });
  84  | 
  85  |     test('should allow switching between route choices', async ({ page }) => {
  86  |       await page.goto('/');
  87  | 
  88  |       const searchInput = page.locator('#search-input');
  89  |       await searchInput.fill(city.park);
  90  |       await page.locator('#search-btn').click();
  91  |       await page.locator('.leaflet-popup-content').waitFor({ timeout: 10000 });
  92  | 
  93  |       await page.locator('#route-distance').fill('5');
  94  |       await page.locator('#generate-route-btn').click();
  95  | 
  96  |       const choices = page.locator('.route-choice-btn');
  97  |       await choices.first().waitFor({ timeout: 30000 });
  98  | 
  99  |       const count = await choices.count();
  100 |       if (count > 1) {
  101 |         await choices.nth(1).click();
  102 |         await expect(choices.nth(1)).toHaveClass(/selected/);
  103 |         await expect(choices.first()).not.toHaveClass(/selected/);
  104 |       }
  105 |     });
  106 | 
  107 |     test('should show elevation button after route selection', async ({ page }) => {
  108 |       await page.goto('/');
  109 | 
  110 |       const searchInput = page.locator('#search-input');
  111 |       await searchInput.fill(city.search);
  112 |       await page.locator('#search-btn').click();
  113 |       await page.locator('.leaflet-popup-content').waitFor({ timeout: 10000 });
  114 | 
  115 |       await page.locator('#route-distance').fill('3');
  116 |       await page.locator('#generate-route-btn').click();
  117 | 
  118 |       const choices = page.locator('.route-choice-btn');
  119 |       await choices.first().waitFor({ timeout: 30000 });
  120 | 
  121 |       const elevBtn = page.locator('#show-elevation-btn');
  122 |       await expect(elevBtn).toBeVisible();
  123 |     });
  124 | 
  125 |     test('should show draggable waypoints on selected route', async ({ page }) => {
  126 |       await page.goto('/');
  127 | 
  128 |       const searchInput = page.locator('#search-input');
  129 |       await searchInput.fill(city.search);
  130 |       await page.locator('#search-btn').click();
  131 |       await page.locator('.leaflet-popup-content').waitFor({ timeout: 10000 });
  132 | 
  133 |       await page.locator('#route-distance').fill('3');
  134 |       await page.locator('#generate-route-btn').click();
  135 | 
  136 |       const choices = page.locator('.route-choice-btn');
  137 |       await choices.first().waitFor({ timeout: 30000 });
  138 | 
  139 |       // Draggable waypoint markers should appear on the route
  140 |       const wpMarkers = page.locator('.waypoint-marker');
  141 |       await expect(wpMarkers.first()).toBeVisible({ timeout: 5000 });
  142 |       const count = await wpMarkers.count();
  143 |       expect(count).toBeGreaterThanOrEqual(1);
  144 |       expect(count).toBeLessThanOrEqual(5);
  145 |     });
  146 |   });
  147 | 
  148 |   test.describe(`Amenities - ${city.name}`, () => {
  149 |     test('should show amenity toggles in route panel', async ({ page }) => {
  150 |       await page.goto('/');
  151 | 
  152 |       // Amenities should be visible in the panel always
  153 |       await expect(page.locator('[data-amenity="toilets"]')).toBeVisible();
  154 |       await expect(page.locator('[data-amenity="supermarkets"]')).toBeVisible();
  155 |       await expect(page.locator('[data-amenity="water"]')).toBeVisible();
  156 |     });
  157 | 
  158 |     test('should toggle amenity markers on and off after route generation', async ({ page }) => {
  159 |       await page.goto('/');
  160 | 
  161 |       const searchInput = page.locator('#search-input');
  162 |       await searchInput.fill(city.search);
  163 |       await page.locator('#search-btn').click();
  164 |       await page.locator('.leaflet-popup-content').waitFor({ timeout: 10000 });
  165 | 
  166 |       await page.locator('#route-distance').fill('2');
  167 |       await page.locator('#generate-route-btn').click();
  168 | 
  169 |       const choices = page.locator('.route-choice-btn');
  170 |       await choices.first().waitFor({ timeout: 30000 });
  171 | 
  172 |       // Toggle toilets on
  173 |       const toiletBtn = page.locator('[data-amenity="toilets"]');
  174 |       await toiletBtn.click();
  175 |       await expect(toiletBtn).toHaveClass(/active/);
  176 | 
  177 |       // Toggle toilets off
  178 |       await toiletBtn.click();
  179 |       await expect(toiletBtn).not.toHaveClass(/active/);
  180 |     });
  181 |   });
  182 | }
```