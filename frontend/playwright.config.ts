import { defineConfig } from '@playwright/test'
import { resolve } from 'node:path'

export default defineConfig({
  testDir: './e2e',
  outputDir: process.env.PAPERPROOF_QA_OUTPUT || resolve('test-results'),
  use: {
    baseURL: process.env.PAPERPROOF_QA_URL || 'http://127.0.0.1:8017',
    channel: process.env.PAPERPROOF_BROWSER || 'chrome',
    trace: 'retain-on-failure',
    launchOptions: { args: ['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream'] }
  },
  workers: 1,
  timeout: 40_000,
  reporter: 'line'
})
