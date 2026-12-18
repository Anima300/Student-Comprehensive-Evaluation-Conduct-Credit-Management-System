export function filenameFromDisposition(disposition) {
  if (!disposition) return null
  const utf8 = /filename\*=UTF-8''([^;]+)/i.exec(disposition)
  if (utf8) {
    try {
      return decodeURIComponent(utf8[1].replace(/["']/g, ''))
    } catch (error) {
      return utf8[1]
    }
  }
  const plain = /filename="?([^";]+)"?/i.exec(disposition)
  return plain ? plain[1] : null
}

export function saveBlobResponse(response, fallbackName) {
  const disposition = response.headers?.['content-disposition']
  const fileName = filenameFromDisposition(disposition) || fallbackName
  const blob = response.data instanceof Blob ? response.data : new Blob([response.data])
  const url = window.URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = fileName
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  window.URL.revokeObjectURL(url)
}
