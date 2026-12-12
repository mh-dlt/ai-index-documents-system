import { LayoutList, MessageSquare, Radio } from 'lucide-react'

import type { Route } from '../hooks/useRoute'
import { useI18n, type MessageKey } from '../lib/i18n'

const links = [
  { href: '#/campaigns', label: 'nav.campaigns', icon: LayoutList },
  { href: '#/chat', label: 'nav.chat', icon: MessageSquare },
] as const satisfies readonly { href: string; label: MessageKey; icon: typeof LayoutList }[]

export function Sidebar({ route }: { route: Route }) {
  const { t } = useI18n()

  return (
    <aside className="workspace-rail">
      <a className="workspace-brand" href="#/campaigns">
        <span className="workspace-brand__mark"><Radio aria-hidden="true" /></span>
        <span className="workspace-brand__name">{t('app.title')}</span>
      </a>

      <nav className="workspace-nav" aria-label={t('nav.aria')}>
        <p>{t('nav.workspace')}</p>
        {links.map(({ href, label, icon: Icon }) => {
          const current = href === '#/chat' ? route.name === 'chat' : route.name !== 'chat'

          return (
            <a href={href} key={href} aria-current={current ? (route.name === 'campaign' ? 'location' : 'page') : undefined}>
              <Icon aria-hidden="true" />
              <span>{t(label)}</span>
            </a>
          )
        })}
      </nav>
    </aside>
  )
}
