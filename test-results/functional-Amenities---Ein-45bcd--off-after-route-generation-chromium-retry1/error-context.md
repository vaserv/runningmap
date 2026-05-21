# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: functional.spec.ts >> Amenities - Eindhoven >> should toggle amenity markers on and off after route generation
- Location: e2e/functional.spec.ts:158:9

# Error details

```
Error: browserType.launch: Executable doesn't exist at /ms-playwright/chromium_headless_shell-1223/chrome-linux/headless_shell
╔════════════════════════════════════════════════════════╗
║ Looks like Playwright was just updated to 1.60.0.      ║
║ Please update docker image as well.                    ║
║ -  current: mcr.microsoft.com/playwright:v1.45.0-jammy ║
║ - required: mcr.microsoft.com/playwright:v1.60.0-jammy ║
║                                                        ║
║ <3 Playwright Team                                     ║
╚════════════════════════════════════════════════════════╝
```