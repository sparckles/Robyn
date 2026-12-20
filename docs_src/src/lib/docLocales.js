const unpairedDocs = new Set(JSON.parse(process.env.unpairedDocs))

// The language is part of the documentation route, independent of Next's locale.
export function docLanguage(path) {
  return path.match(/^\/documentation\/(en|zh)(?:\/|$)/)?.[1]
}

export function translatedPath(path, language) {
  if (!docLanguage(path)) return null
  const target = path.replace(/^\/documentation\/(en|zh)/, `/documentation/${language}`)
  if (docLanguage(path) !== language && unpairedDocs.has(path.split('#')[0])) return null
  return target
}
