import glob from 'fast-glob'
import nextMDX from '@next/mdx'
import { remarkPlugins } from './mdx/remark.mjs'
import { rehypePlugins } from './mdx/rehype.mjs'
import { recmaPlugins } from './mdx/recma.mjs'

const withMDX = nextMDX({
  options: {
    remarkPlugins,
    rehypePlugins,
    recmaPlugins,
    providerImportSource: '@mdx-js/react',
  },
})

// Only advertise translations backed by an MDX page in both languages.
const docRoutes = new Set(
  glob.sync('**/*.mdx', { cwd: 'src/pages/documentation' })
    .map((file) => file.replace(/(\/index)?\.mdx$/, ''))
)
const unpairedDocs = [...docRoutes]
  .filter((route) => !docRoutes.has(route.replace(/^(en|zh)\b/, (lang) => lang === 'en' ? 'zh' : 'en')))
  .map((route) => `/documentation/${route}`)

/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  env: { unpairedDocs: JSON.stringify(unpairedDocs) },
  pageExtensions: ['js', 'jsx', 'ts', 'tsx', 'mdx'],
  experimental: {
    scrollRestoration: true,
  },
  i18n: {
    locales: ['en', 'zh'],
    defaultLocale: 'en',
    localeDetection: false,
  },
  async redirects() {
    return [
      {
        source: '/documentation/en/api_reference/zh/getting_started',
        destination: '/documentation/zh/api_reference/getting_started',
        permanent: true,
      },
      {
        source: '/documentation/en/example_app/zh',
        destination: '/documentation/zh/example_app',
        permanent: true,
      },
      {
        source: '/documentation',
        destination: '/documentation/en',
        permanent: true,
      },
    ]
  },
}

export default withMDX(nextConfig)
