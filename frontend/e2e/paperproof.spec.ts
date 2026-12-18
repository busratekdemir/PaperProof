import { test, expect, type Page } from '@playwright/test'
import { resolve } from 'node:path'
import { readFile } from 'node:fs/promises'

const original = resolve('../datasets/synthetic/DEMO-001/00.jpg')
const recapture = resolve('../datasets/synthetic/DEMO-001/01.jpg')
const output = process.env.PAPERPROOF_QA_SCREENSHOTS

async function nav(page: Page, label: string) {
  await page.locator('nav').getByRole('link', { name: label, exact: true }).click()
}

test('masaüstü paneli, DEMO modelleri ve rapor indirme', async ({ page }) => {
  const issues: string[] = []
  page.on('pageerror', error => issues.push(error.message))
  page.on('console', entry => {
    if (entry.type() === 'error') issues.push(entry.text())
  })
  await page.setViewportSize({ width: 1487, height: 1058 })
  await page.goto('/')
  await expect(page).toHaveTitle(/PaperProof/)
  await expect(page.getByRole('heading', { name: 'Fiziksel belge doğrulama' })).toBeVisible()
  await expect(page.getByText('Yerel ağ')).toBeVisible()
  await expect(page.getByRole('combobox', { name: 'Veri kümesi' })).toHaveValue('demo')
  if (output) await page.screenshot({ path: resolve(output, 'masaustu.png') })
  await nav(page, 'AutoML Merkezi')
  await expect(page.getByRole('heading', { name: /AutoGluon Tabular/ })).toBeVisible()
  await expect(page.getByRole('row').filter({ hasText: 'ExtraTrees' })).toBeVisible()
  await nav(page, 'Algoritma Karşılaştırma')
  await expect(page.getByRole('row').filter({ hasText: 'SIFT' })).toBeVisible()
  await nav(page, 'Akademik Raporlar')
  await page.getByLabel('Deney grafiği').selectOption('roc')
  const roc = page.getByRole('img', { name: 'ROC eğrileri' })
  await expect(roc).toBeVisible()
  await expect.poll(() => roc.evaluate(img => (img as HTMLImageElement).naturalWidth)).toBeGreaterThan(0)
  const [download] = await Promise.all([
    page.waitForEvent('download'),
    page.getByRole('link', { name: 'CSV', exact: true }).click()
  ])
  expect(download.suggestedFilename()).toBe('roc.csv')
  expect((await readFile((await download.path())!)).length).toBeGreaterThan(50)
  await nav(page, 'Deney Yönetimi')
  await expect(page.getByRole('button', { name: 'Eğit ve deneyi başlat' })).toBeEnabled()
  expect(issues).toEqual([])
})

test('mobil çekmece, PDF, kamera ve galeriden yükleme', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 })
  await page.goto('/')
  await page.getByRole('button', { name: 'Menüyü aç' }).click()
  const drawer = page.getByRole('dialog')
  await drawer.getByRole('link', { name: 'Kamera Kalibrasyonu' }).click()
  await expect(page).toHaveURL(/#kamera$/)
  await expect(drawer).toBeHidden()
  const [download] = await Promise.all([
    page.waitForEvent('download'),
    page.getByRole('link', { name: 'A4 şablonunu indir' }).click()
  ])
  expect((await readFile((await download.path())!)).subarray(0, 5).toString()).toBe('%PDF-')
  await page.getByRole('button', { name: 'Kamerayı aç' }).click()
  await expect(page.locator('video')).toBeVisible()
  await expect.poll(() => page.locator('video').evaluate(v => (v as HTMLVideoElement).videoWidth)).toBeGreaterThan(0)
  await page.getByRole('button', { name: 'Fotoğraf çek' }).click()
  await expect(page.getByRole('img', { name: 'Çekim önizlemesi' })).toBeVisible()
  await expect(page.locator('video')).toBeHidden()
  const [picker] = await Promise.all([
    page.waitForEvent('filechooser'),
    page.getByRole('button', { name: 'Dosya seç' }).click()
  ])
  await picker.setFiles(original)
  await page.getByRole('button', { name: 'Kaliteyi ölç' }).click()
  await expect(page.getByRole('heading', { name: 'Çekim kalitesi' })).toBeVisible()
  await expect(page.getByRole('img', { name: 'Seçilen bölgeler' })).toBeVisible()
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true)
  if (output) {
    await page.getByRole('heading', { name: 'Çekim kalitesi' }).evaluate(
      heading => heading.scrollIntoView({ block: 'center' }))
    await page.screenshot({ path: resolve(output, 'mobil.png') })
  }
  await page.getByLabel('Veri kümesi', {exact:true}).selectOption('real')
  await expect(page.getByLabel('Sentetik DEMO örneği')).toHaveCount(0)
})

test('kayıt, bağımsız doğrulama, laboratuvar ve zincir denetimi', async ({ page }) => {
  test.skip(!process.env.PAPERPROOF_QA_URL, 'Yazma testi yalıtılmış test istasyonu gerektirir.')
  const name = 'Playwright DEMO İzole Kayıt'
  await page.goto('/#kayit')
  await page.getByLabel('Belge adı').fill(name)
  await page.locator('input[type=file]').setInputFiles(original)
  await page.getByRole('button', { name: 'Belgeyi kaydet' }).click()
  await expect(page.getByRole('heading', { name: name + ' kaydedildi' })).toBeVisible()
  await nav(page, 'Belge Doğrula')
  await page.getByLabel('Kayıtlı belge').selectOption({ label: name })
  await page.locator('input[type=file]').setInputFiles(recapture)
  await page.getByRole('button', { name: 'Belgeyi doğrula' }).click()
  await expect(page.getByRole('heading', { name: 'DEMO · Doğrulandı' })).toBeVisible()
  await expect(page.getByText(/Zincir kaydı tutarlı/)).toBeVisible()
  await nav(page, 'Görüntü Analizi')
  await page.getByLabel('Yöntem · inceleme modu').selectOption('A')
  await page.getByLabel('Sentetik DEMO örneği').selectOption('3')
  await page.getByRole('button', { name: 'Analiz et' }).click()
  await expect(page.getByRole('img', { name: 'Benzerlik ısı haritası' })).toBeVisible()
  await expect(page.getByRole('heading', { name: 'Bölge ağırlıkları' })).toBeVisible()
  await nav(page, 'Belge Kütüphanesi')
  await page.getByRole('searchbox', { name: 'Belge ara' }).fill(name)
  await expect(page.locator('.docrow')).toHaveCount(1)
  await page.getByRole('button', { name: 'Bütünlüğü denetle' }).click()
  await expect(page.getByText(/yerel sürüm tutarlı/)).toBeVisible()
  await nav(page, 'Blockchain Explorer')
  await expect(page.getByText(/Hardhat · Ağ/)).toBeVisible()
  await expect(page.getByRole('heading', { name, exact: true })).toBeVisible()
  await nav(page, 'Belge Kütüphanesi')
  page.once('dialog', dialog => dialog.accept())
  await page.getByRole('button', { name: 'Kaydı iptal et' }).click()
  await expect(page.getByText(/İptal edildi/)).toBeVisible()
})
