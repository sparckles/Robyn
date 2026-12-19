import { useEffect, useRef } from 'react'

import { Footer, GithubButton } from '@/components/Footer'
import { Header } from '@/components/Header'

import '@/styles/tailwind.css'
import '@/styles/documentation.css'
import 'focus-visible'
import Router, { useRouter } from 'next/router'
import { docLanguage } from '@/lib/docLocales'

import { MDXProvider } from '@mdx-js/react'

import { Layout } from '@/components/documentation/Layout'
import { Layout as ReleaseLayout } from '@/components/releases/Layout'
import * as mdxComponents from '@/components/documentation/mdx'
import { useMobileNavigationStore } from '@/components/documentation/MobileNavigation'

import { Analytics } from '@vercel/analytics/react'

function usePrevious(value) {
  let ref = useRef()

  useEffect(() => {
    ref.current = value
  }, [value])

  return ref.current
}

function onRouteChange() {
  useMobileNavigationStore.getState().close()
}

Router.events.on('routeChangeStart', onRouteChange)
Router.events.on('hashChangeStart', onRouteChange)
export default function App({ Component, pageProps, router }) {
  let previousPathname = usePrevious(router.pathname)
  let router_ = useRouter()

  useEffect(() => {
    // Next also resets lang during query hydration, without routeChangeComplete.
    const root = document.documentElement
    const language = docLanguage(router.pathname) || 'en'
    function syncLanguage() {
      if (root.lang !== language) root.lang = language
    }

    syncLanguage()
    const observer = new MutationObserver(syncLanguage)
    observer.observe(root, { attributes: true, attributeFilter: ['lang'] })
    return () => observer.disconnect()
  }, [router.pathname])

  if (router_.pathname.includes('documentation')) {
    return (
      <>
        <Header />
        <MDXProvider components={mdxComponents}>
          <Layout {...pageProps}>
            <Component {...pageProps} />
          </Layout>
        </MDXProvider>
        <Analytics />
      </>
    )
  } else if (router_.pathname.includes('release')) {
    return (
      <>
        <Header />
        <ReleaseLayout>
          <Component {...pageProps} />
        </ReleaseLayout>
        <Footer />
        <Analytics />
      </>
    )
  }

  return (
    <>
      <div className="fixed inset-0 flex justify-center sm:px-8">
        <div className="flex w-full">
          <div className="w-full bg-black" />
        </div>
      </div>
      <div className="relative">
        <Header />
        <main>
          <Component previousPathname={previousPathname} {...pageProps} />
        </main>
        <Footer />
      </div>
      <Analytics />
    </>
  )
}
