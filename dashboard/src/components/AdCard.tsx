import { ArrowUpRight } from 'lucide-react'

import type { Campaign } from '../lib/api'
import { useI18n } from '../lib/i18n'

const VISIBLE_KEYWORDS = 3

export function AdCard({ ad }: { ad: Campaign }) {
  const { t, n } = useI18n()
  const keywords = ad.keywords ?? []
  const shown = keywords.slice(0, VISIBLE_KEYWORDS)
  const hidden = keywords.length - shown.length

  return (
    <a className="chat-ad" href={`#/campaigns/${encodeURIComponent(ad.id)}`}>
      <span className="chat-ad__top">
        <span className="chat-ad__title" dir="auto">
          {ad.title ?? t('row.untitled')}
        </span>
        <ArrowUpRight aria-hidden="true" />
      </span>

      {ad.description && (
        <span className="chat-ad__desc" dir="auto">
          {ad.description}
        </span>
      )}

      {(ad.category || shown.length > 0) && (
        <span className="chat-ad__tags">
          {ad.category && <span className="chip chat-ad__category" dir="auto">{ad.category}</span>}
          {shown.map((keyword, index) => (
            <span className="chip" key={`${index}:${keyword}`} dir="auto">
              {keyword}
            </span>
          ))}
          {hidden > 0 && (
            <span className="chip num">{t('row.more', { count: n(hidden) })}</span>
          )}
        </span>
      )}
    </a>
  )
}
