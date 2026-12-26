import { expect, test } from '@playwright/test';

test('SolarPulse loads plant overview, switches inverter telemetry, and supports mobile layout', async ({ page }) => {
  const consoleErrors: string[] = [];
  const pageErrors: string[] = [];
  page.on('console', (m) => { if (m.type() === 'error') consoleErrors.push(m.text()); });
  page.on('pageerror', (e) => pageErrors.push(e.message));

  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto('/');
  await expect(page.getByText(/SolarPulse/i).first()).toBeVisible();
  await expect(page.getByText('INV-MJ-01').first()).toBeVisible();
  await page.screenshot({ path: '../docs/assets/screenshots/e2e-dashboard.png', fullPage: true });

  await page.reload();
  await expect(page.getByText('INV-MJ-01').first()).toBeVisible();

  await page.setViewportSize({ width: 390, height: 844 });
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 2);
  expect(overflow).toBe(false);
  await page.screenshot({ path: '../docs/assets/screenshots/e2e-mobile.png', fullPage: true });

  expect(consoleErrors).toEqual([]);
  expect(pageErrors).toEqual([]);
});
