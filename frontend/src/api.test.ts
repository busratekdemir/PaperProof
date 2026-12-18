import { afterEach, describe, expect, it, vi } from 'vitest'
import { api, pct } from './api'

afterEach(() => vi.unstubAllGlobals())

describe('Yerel API istemcisi', () => {
  it('veri türünü URL içinde korur ve formu yalnızca POST ile yollar', async () => {
    const request = vi.fn().mockResolvedValue(new Response('{"ok":true}'))
    vi.stubGlobal('fetch', request)
    const picture = new FormData()
    await expect(api('real', 'collect', picture)).resolves.toEqual({ ok: true })
    expect(request).toHaveBeenCalledWith('/api/real/collect', { method: 'POST', body: picture })
  })

  it('API hatasını Türkçe arayüze taşır', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(
      new Response('{"detail":"Belge bulunamadı."}', { status: 404 })))
    await expect(api('demo', 'documents/unknown')).rejects.toThrow('Belge bulunamadı.')
  })

  it('eksik değer ile ölçülen sıfırı birbirinden ayırır', () => {
    expect(pct()).toBe('—')
    expect(pct(0)).toBe('%0')
  })
})
