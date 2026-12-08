'use client'

import { useApiMutation } from '@/hooks'
import { qk } from '@/lib'
import { removeAvatar, setAvatar } from '../api'

const SIZE = 256

/** Cắt giữa thành ảnh vuông 256px, nén WebP: file gửi lên nhỏ (vài chục KB) dù ảnh gốc từ điện thoại vài MB. */
async function squareWebp(file: File): Promise<Blob> {
  const img = await createImageBitmap(file).catch(() => { throw new Error('Không đọc được ảnh này. Hãy chọn ảnh JPG, PNG hoặc WebP.') })
  const side = Math.min(img.width, img.height)
  const canvas = document.createElement('canvas')
  canvas.width = canvas.height = SIZE
  canvas.getContext('2d')!.drawImage(img, (img.width - side) / 2, (img.height - side) / 2, side, side, 0, 0, SIZE, SIZE)
  img.close()
  return new Promise((resolve, reject) => canvas.toBlob((b) => (b ? resolve(b) : reject(new Error('Không nén được ảnh.'))), 'image/webp', 0.85))
}

export const useSetAvatar = () => useApiMutation(async (file: File) => setAvatar(await squareWebp(file)), [qk.me])
export const useRemoveAvatar = () => useApiMutation(() => removeAvatar(), [qk.me])
