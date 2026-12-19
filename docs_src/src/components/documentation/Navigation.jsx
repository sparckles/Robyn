import { translatedPath } from '@/lib/docLocales'
import { useRef } from 'react'
import Link from 'next/link'
import { useRouter } from 'next/router'
import clsx from 'clsx'
import { AnimatePresence, motion, useIsPresent } from 'framer-motion'

import { useIsInsideMobileNavigation } from '@/components/documentation/MobileNavigation'
import { useSectionStore } from '@/components/documentation/SectionProvider'
import { Tag } from '@/components/documentation/Tag'
import LanguageSelector from '@/components/documentation/LanguageSelector'
import { remToPx } from '@/lib/remToPx'

function useInitialValue(value, condition = true) {
  let initialValue = useRef(value).current
  return condition ? initialValue : value
}

function TopLevelNavItem({ href, children }) {
  return (
    <li className="md:hidden">
      <Link
        href={href}
        className="block py-1 text-sm text-zinc-400 transition hover:text-white"
      >
        {children}
      </Link>
    </li>
  )
}

function NavLink({ href, tag, active, isAnchorLink = false, children }) {
  return (
    <Link
      href={href}
      aria-current={active ? 'page' : undefined}
      className={clsx(
        'flex justify-between gap-2 py-1 pr-3 text-sm transition',
        isAnchorLink ? 'pl-7' : 'pl-4',
        active ? 'text-white' : 'text-zinc-400 hover:text-white'
      )}
    >
      <span className="truncate">{children}</span>
      {tag && (
        <Tag variant="small" color="zinc">
          {tag}
        </Tag>
      )}
    </Link>
  )
}

function VisibleSectionHighlight({ group, pathname }) {
  let [sections, visibleSections] = useInitialValue(
    [
      useSectionStore((s) => s.sections),
      useSectionStore((s) => s.visibleSections),
    ],
    useIsInsideMobileNavigation()
  )

  let isPresent = useIsPresent()
  let firstVisibleSectionIndex = Math.max(
    0,
    [{ id: '_top' }, ...sections].findIndex(
      (section) => section.id === visibleSections[0]
    )
  )
  let itemHeight = remToPx(2)
  let height = isPresent
    ? Math.max(1, visibleSections.length) * itemHeight
    : itemHeight
  let top =
    group.links.findIndex((link) => link.href === pathname) * itemHeight +
    firstVisibleSectionIndex * itemHeight

  return (
    <motion.div
      layout
      initial={{ opacity: 0 }}
      animate={{ opacity: 1, transition: { delay: 0.2 } }}
      exit={{ opacity: 0 }}
      className="bg-white/2.5 absolute inset-x-0 top-0 will-change-transform"
      style={{ borderRadius: 8, height, top }}
    />
  )
}

function ActivePageMarker({ group, pathname }) {
  let itemHeight = remToPx(2)
  let offset = remToPx(0.25)
  let activePageIndex = group.links.findIndex((link) => link.href === pathname)
  let top = offset + activePageIndex * itemHeight

  return (
    <motion.div
      layout
      className="absolute left-2 h-6 w-px bg-orange-500"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1, transition: { delay: 0.2 } }}
      exit={{ opacity: 0 }}
      style={{ top }}
    />
  )
}

function NavigationGroup({ group, className }) {
  // If this is the mobile navigation then we always render the initial
  // state, so that the state does not change during the close animation.
  // The state will still update when we re-open (re-render) the navigation.
  let isInsideMobileNavigation = useIsInsideMobileNavigation()
  let [router, sections] = useInitialValue(
    [useRouter(), useSectionStore((s) => s.sections)],
    isInsideMobileNavigation
  )

  let isActiveGroup =
    group.links.findIndex((link) => link.href === router.pathname) !== -1

  return (
    <li className={clsx('relative mt-6', className)}>
      <motion.h2 layout="position" className="text-xs font-semibold text-white">
        {group.title}
      </motion.h2>
      <div className="relative mt-3 pl-2">
        <AnimatePresence initial={!isInsideMobileNavigation}>
          {isActiveGroup && (
            <VisibleSectionHighlight group={group} pathname={router.pathname} />
          )}
        </AnimatePresence>
        <motion.div
          layout
          className="absolute inset-y-0 left-2 w-px bg-white/5"
        />
        <AnimatePresence initial={false}>
          {isActiveGroup && (
            <ActivePageMarker group={group} pathname={router.pathname} />
          )}
        </AnimatePresence>
        <ul role="list" className="border-l border-transparent">
          {group.links.map((link) => (
            <motion.li key={link.href} layout="position" className="relative">
              <NavLink href={link.href} active={link.href === router.pathname}>
                {link.title}
              </NavLink>
              <AnimatePresence mode="popLayout" initial={false}>
                {link.href === router.pathname && sections.length > 0 && (
                  <motion.ul
                    role="list"
                    initial={{ opacity: 0 }}
                    animate={{
                      opacity: 1,
                      transition: { delay: 0.1 },
                    }}
                    exit={{
                      opacity: 0,
                      transition: { duration: 0.15 },
                    }}
                  >
                    {sections.map((section) => (
                      <li key={section.id}>
                        <NavLink
                          href={`${link.href}#${section.id}`}
                          tag={section.tag}
                          isAnchorLink
                        >
                          {section.title}
                        </NavLink>
                      </li>
                    ))}
                  </motion.ul>
                )}
              </AnimatePresence>
            </motion.li>
          ))}
        </ul>
      </div>
    </li>
  )
}

export const navigation = [
  {
    title: 'Documentation',
    links: [{ title: 'Introduction', href: '/documentation' }],
  },

  {
    title: 'Example Application',
    links: [
      { title: 'Getting Started', href: '/documentation/en/example_app' },
      {
        title: 'Modeling Routes',
        href: '/documentation/en/example_app/modeling_routes',
      },

      {
        title: 'Authentication and Authorization',
        href: '/documentation/en/example_app/authentication',
      },
      {
        title: 'Middlewares',
        href: '/documentation/en/example_app/authentication-middlewares',
      },
      {
        title: 'Real Time Notifications',
        href: '/documentation/en/example_app/real_time_notifications',
      },
      {
        title: 'Monitoring and Logging',
        href: '/documentation/en/example_app/monitoring_and_logging',
      },
      { title: 'Deployment', href: '/documentation/en/example_app/deployment' },
      {
        title: 'OpenAPI Documentation',
        href: '/documentation/en/example_app/openapi',
      },
      { title: 'Templates', href: '/documentation/en/example_app/templates' },
      {
        title: 'SubRouters',
        href: '/documentation/en/example_app/subrouters',
      },
    ],
  },
  {
    title: 'API Reference',
    links: [
      {
        href: '/documentation/en/api_reference/',
        title: 'Installation',
      },
      {
        href: '/documentation/en/api_reference/getting_started',
        title: 'Getting Started',
      },
      {
        href: '/documentation/en/api_reference/cheatsheet',
        title: 'Cheatsheet',
      },
      {
        href: '/documentation/en/api_reference/response-objects',
        title: 'Response Objects',
      },
      {
        href: '/documentation/en/api_reference/request_object',
        title: 'The Request Object',
      },
      {
        href: '/documentation/en/api_reference/robyn_env',
        title: 'The Robyn Env file',
      },
      {
        href: '/documentation/en/api_reference/middlewares',
        title: 'Middlewares, Events and Websockets',
      },
      {
        href: '/documentation/en/api_reference/authentication',
        title: 'Authentication',
      },
      {
        href: '/documentation/en/api_reference/sessions',
        title: 'Sessions',
      },
      {
        href: '/documentation/en/api_reference/const_requests',
        title: 'Const Requests and Multi Core Scaling',
      },
      {
        href: '/documentation/en/api_reference/cors',
        title: 'CORS',
      },
      {
        href: '/documentation/en/api_reference/templating',
        title: 'Templating',
      },
      {
        title: 'Redirection',
        href: '/documentation/en/api_reference/redirection',
      },
      {
        href: '/documentation/en/api_reference/static-files',
        title: 'Static Files',
      },
      {
        href: '/documentation/en/api_reference/file-uploads',
        title: 'File Uploads',
      },
      {
        href: '/documentation/en/api_reference/form_data',
        title: 'Form Data',
      },
      {
        href: '/documentation/en/api_reference/websockets',
        title: 'Websockets',
      },
      {
        href: '/documentation/en/api_reference/server_sent_events',
        title: 'Server-Sent Events',
      },
      {
        href: '/documentation/en/api_reference/exceptions',
        title: 'Exceptions',
      },
      {
        href: '/documentation/en/api_reference/testing',
        title: 'Testing',
      },
      {
        href: '/documentation/en/api_reference/scaling',
        title: 'Scaling the Application',
      },
      {
        href: '/documentation/en/api_reference/timeout_configuration',
        title: 'Timeout Configuration',
      },
      {
        href: '/documentation/en/api_reference/advanced_features',
        title: 'Advanced Features',
      },
      {
        href: '/documentation/en/api_reference/advanced_routing',
        title: 'Advanced Routing',
      },
      {
        href: '/documentation/en/api_reference/architecture_deep_dive',
        title: 'Architecture Deep Dive',
      },
      {
        href: '/documentation/en/api_reference/multiprocess_execution',
        title: 'Multiprocess Execution',
      },
      {
        href: '/documentation/en/api_reference/using_rust_directly',
        title: 'Direct Rust Usage',
      },
      {
        href: '/documentation/en/api_reference/graphql-support',
        title: 'GraphQL Support',
      },
      {
        href: '/documentation/en/api_reference/openapi',
        title: 'OpenAPI Documentation',
      },
      {
        href: '/documentation/en/api_reference/pydantic',
        title: 'Pydantic Integration',
      },
      {
        href: '/documentation/en/api_reference/dependency_injection',
        title: 'Dependency Injection',
      },
      {
        href: '/documentation/en/api_reference/mcps',
        title: 'MCPs',
      },
      {
        href: '/documentation/en/api_reference/ai',
        title: 'AI',
      },
      {
        href: '/documentation/en/api_reference/agents',
        title: 'AI Agents',
      },
    ],
  },
  {
    title: 'Community Resources',
    links: [
      {
        href: '/documentation/en/community-resources#talks',
        title: 'Talks',
      },
      {
        href: '/documentation/en/community-resources#blogs',
        title: 'Blogs',
      },
    ],
  },
  {
    title: 'Architecture',
    links: [
      {
        href: '/documentation/en/architecture',
        title: 'Architecture',
      },
    ],
  },
  {
    title: 'Framework Comparison',
    links: [
      {
        href: '/documentation/en/framework_performance_comparison',
        title: 'Performance Comparison',
      },
    ],
  },
  {
    title: 'Hosting',
    links: [
      {
        href: '/documentation/en/hosting#railway',
        title: 'Railway',
      },
      {
        href: '/documentation/en/hosting#exposing-ports',
        title: 'Exposing Ports',
      },
    ],
  },
  {
    title: 'Plugins',
    links: [
      {
        href: '/documentation/en/plugins',
        title: 'Plugins',
      },
    ],
  },
  {
    title: 'Future Roadmap',
    links: [
      {
        href: '/documentation/en/api_reference/future-roadmap',
        title: 'Upcoming Features',
      },
    ],
  },
]

// Add translations for navigation titles
const navigationTitles = {
  en: {
    Documentation: 'Documentation',
    'Example Application': 'Example Application',
    'API Reference': 'API Reference',
    'Community Resources': 'Community Resources',
    Architecture: 'Architecture',
    'Framework Comparison': 'Framework Comparison',
    Hosting: 'Hosting',
    Plugins: 'Plugins',
    'Future Roadmap': 'Future Roadmap',
  },
  zh: {
    'Documentation': '文档',
    'Example Application': '应用示例',
    'API Reference': 'API 参考',
    'Community Resources': '社区资源',
    'Architecture': '架构',
    'Framework Comparison': '性能对比',
    'Hosting': '托管',
    'Plugins': '插件',
    'Future Roadmap': '未来发展路线图'
  }
}

// Add translations for navigation titles and link titles
const translations = {
  en: {
    titles: navigationTitles.en,
    links: {
      'Getting Started': 'Getting Started',
      Cheatsheet: 'Cheatsheet',
      'Modeling Routes': 'Modeling Routes',
      'Authentication and Authorization': 'Authentication and Authorization',
      Middlewares: 'Middlewares',
      'Real Time Notifications': 'Real Time Notifications',
      'Monitoring and Logging': 'Monitoring and Logging',
      Deployment: 'Deployment',
      'OpenAPI Documentation': 'OpenAPI Documentation',
      Templates: 'Templates',
      SubRouters: 'SubRouters',
      Installation: 'Installation',
      'Response Objects': 'Response Objects',
      'The Request Object': 'The Request Object',
      'The Robyn Env file': 'The Robyn Env file',
      'Middlewares, Events and Websockets':
        'Middlewares, Events and Websockets',
      Authentication: 'Authentication',
      'Const Requests and Multi Core Scaling':
        'Const Requests and Multi Core Scaling',
      CORS: 'CORS',
      Templating: 'Templating',
      Redirection: 'Redirection',
      'Static Files': 'Static Files',
      'File Uploads': 'File Uploads',
      'Form Data': 'Form Data',
      Websockets: 'Websockets',
      Exceptions: 'Exceptions',
      'Testing': 'Testing',
      'Scaling the Application': 'Scaling the Application',
      'Timeout Configuration': 'Timeout Configuration',
      'Advanced Features': 'Advanced Features',
      'Advanced Routing': 'Advanced Routing',
      'Architecture Deep Dive': 'Architecture Deep Dive',
      'Multiprocess Execution': 'Multiprocess Execution',
      'Direct Rust Usage': 'Direct Rust Usage',
      'GraphQL Support': 'GraphQL Support',
      'Dependency Injection': 'Dependency Injection',
      'Pydantic Integration': 'Pydantic Integration',
      'AI': 'AI',
      'AI Agents': 'AI Agents',
      Talks: 'Talks',
      Blogs: 'Blogs',
      Introduction: 'Introduction',
      'Upcoming Features': 'Upcoming Features',
      Railway: 'Railway',
      'Exposing Ports': 'Exposing Ports',
    },
  },
  zh: {
    titles: navigationTitles.zh,
    links: {
      'Getting Started': '开始',
      Cheatsheet: '速查表',
      'Modeling Routes': '路由建模',
      'Authentication and Authorization': '身份验证',
      'Middlewares': '身份验证中间件',
      'Real Time Notifications': '即时通讯',
      'Monitoring and Logging': '监控和日志',
      Deployment: '部署',
      'OpenAPI Documentation': 'OpenAPI 文档',
      Templates: '模板',
      SubRouters: '子路由',
      Installation: '安装',
      'Response Objects': '响应对象',
      'The Request Object': '请求对象',
      'The Robyn Env file': 'Robyn 环境文件',
      'Middlewares, Events and Websockets': '中间件、事件和 WebSocket',
      Authentication: '身份验证',
      'Const Requests and Multi Core Scaling': '常量请求和多核心扩展',
      CORS: '跨域资源共享',
      Templating: '模板系统',
      Redirection: '重定向',
      'Static Files': '静态文件',
      'File Uploads': '文件上传',
      'Form Data': '表单数据',
      'Websockets': 'WebSocket',
      'Server-Sent Events': '服务器发送事件',
      'Exceptions': '异常处理',
      'Testing': '测试',
      'Scaling the Application': '多核扩展',
      'Timeout Configuration': '超时配置',
      'Advanced Features': '高级特性',
      'Advanced Routing': '高级路由',
      'Architecture Deep Dive': '架构深度剖析',
      'Multiprocess Execution': '多进程执行',
      'Direct Rust Usage': '直接使用 Rust',
      'GraphQL Support': 'GraphQL 支持',
      'Dependency Injection': '依赖注入',
      'Pydantic Integration': 'Pydantic 集成',
      'AI': 'AI',
      'AI Agents': 'AI 代理',
      'Talks': '演讲',
      'Blogs': '博客',
      'Introduction': '引入',
      'Upcoming Features': '即将推出的功能',
      'Railway': 'Railway',
      'Exposing Ports': '开放端口'
    }
  }
}

export function Navigation(props) {
  const router = useRouter()
  const currentLanguage = router.asPath.includes('/zh') ? 'zh' : 'en'

  const getLocalizedHref = (href) => {
    if (href === '/documentation') {
      return `/documentation/${currentLanguage}`
    }
    return translatedPath(href, currentLanguage) || href
  }

  // Create localized navigation with translated titles and link titles
  const localizedNavigation = navigation.map((group) => ({
    ...group,
    title: translations[currentLanguage].titles[group.title] || group.title,
    links: group.links.map((link) => ({
      ...link,
      title: translations[currentLanguage].links[link.title] || link.title,
      href: getLocalizedHref(link.href),
    })),
  }))

  return (
    <nav {...props}>
      <div className="flex items-center justify-between px-4 py-2">
        <LanguageSelector />
      </div>
      <ul role="list">
        <TopLevelNavItem href="/">API</TopLevelNavItem>
        <TopLevelNavItem href="#">
          {currentLanguage === 'zh' ? '文档' : 'Documentation'}
        </TopLevelNavItem>
        <TopLevelNavItem href="#">
          {currentLanguage === 'zh' ? '支持' : 'Support'}
        </TopLevelNavItem>
        {localizedNavigation.map((group, groupIndex) => (
          <NavigationGroup
            key={group.title}
            group={group}
            className={groupIndex === 0 && 'md:mt-0'}
          />
        ))}
      </ul>
    </nav>
  )
}
