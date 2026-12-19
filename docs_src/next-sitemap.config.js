/** @type {import('next-sitemap').IConfig} */
const siteUrl = (
  process.env.NEXT_PUBLIC_SITE_URL || 'https://robyn.tech'
).replace(/\/+$/, '')

module.exports = {
  siteUrl,
  generateRobotsTxt: false,
  generateIndexSitemap: false,
  outDir: 'public',
  exclude: [
    '/api/*',
    '/zh',
    '/zh/*',
    '/documentation/en/api_reference/zh/getting_started',
    '/documentation/en/example_app/zh',
  ],
}
