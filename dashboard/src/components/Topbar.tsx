import { ChevronRight, Moon, Sun } from 'lucide-react'

import type { Route } from '../hooks/useRoute'
import { useI18n, type Lang, type MessageKey } from '../lib/i18n'
import { useTheme } from '../lib/theme'

const titles: Record<Route['name'], MessageKey> = {
  campaigns: 'page.campaigns',
  campaign: 'page.campaign',
  chat: 'page.chat',
}

const languages = [
  { value: 'fa', label: 'فا', name: 'فارسی' },
  { value: 'en', label: 'EN', name: 'English' },
] as const satisfies readonly { value: Lang; label: string; name: string }[]

export function Topbar({ route }: { route: Route }) {
  const { t, lang, setLang } = useI18n()
  const { theme, toggle } = useTheme()
  const nextTheme = t(theme === 'dark' ? 'theme.light' : 'theme.dark')

  return (
    <header className="workspace-bar">
      <div className="workspace-bar__path">
        {route.name === 'campaign' && (
          <>
            <a href="#/campaigns">{t('nav.campaigns')}</a>
            <ChevronRight className="dir-flip" aria-hidden="true" />
          </>
        )}
        <span>{t(titles[route.name])}</span>
      </div>

      <div className="workspace-bar__tools">
        <div className="workspace-languages" role="group" aria-label={t('lang.aria')}>
          {languages.map(({ value, label, name }) => (
            <button type="button" key={value} lang={value} title={name} aria-label={name} aria-pressed={lang === value} onClick={() => setLang(value)}>
              {label}
            </button>
          ))}
        </div>
        <button type="button" className="btn btn--ghost workspace-theme" onClick={toggle} aria-label={nextTheme} title={nextTheme}>
          {theme === 'dark' ? <Sun aria-hidden="true" /> : <Moon aria-hidden="true" />}
        </button>
      </div>
    </header>
  )
}
