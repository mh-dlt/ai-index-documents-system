import { AlertTriangle, ArrowRight, Inbox, RefreshCw, SearchX } from 'lucide-react'

import type { Campaign } from '../lib/api'
import { useI18n } from '../lib/i18n'

const VISIBLE_KEYWORDS = 3

type Props = {
  campaigns: Campaign[]
  loading: boolean
  error: string | null
  onRetry: () => void
  onNew: () => void
  filtered: boolean
  onClear: () => void
}

export function CampaignList({ campaigns, loading, error, onRetry, onNew, filtered, onClear }: Props) {
  const { t, n, rel, abs } = useI18n()

  if (loading) {
    return (
      <div className="campaigns-loading" role="status">
        <p>{t('list.loadingSr')}</p>
        {[0, 1, 2].map((row) => (
          <div className="campaigns-loading__row" key={row} aria-hidden="true">
            <span /><span /><span /><span /><span />
          </div>
        ))}
      </div>
    )
  }

  if (error) {
    const title = t('error.campaigns')
    return (
      <div className="campaigns-state campaigns-state--error">
        <span className="campaigns-state__icon"><AlertTriangle aria-hidden="true" /></span>
        <div role="alert">
          <h3>{title}</h3>
          {error !== title && <p dir="auto">{error}</p>}
        </div>
        <button type="button" className="btn btn--ghost btn--sm" onClick={onRetry}>
          <RefreshCw aria-hidden="true" />
          {t('error.retry')}
        </button>
      </div>
    )
  }

  if (campaigns.length === 0) {
    return (
      <div className="campaigns-state">
        <span className="campaigns-state__icon">
          {filtered ? <SearchX aria-hidden="true" /> : <Inbox aria-hidden="true" />}
        </span>
        <div>
          <h3>{t(filtered ? 'empty.filtered.title' : 'empty.none.title')}</h3>
          <p>{t(filtered ? 'empty.filtered.text' : 'empty.none.text')}</p>
        </div>
        <button type="button" className={`btn btn--${filtered ? 'ghost' : 'primary'} btn--sm`} onClick={filtered ? onClear : onNew}>
          {t(filtered ? 'empty.filtered.action' : 'empty.none.action')}
        </button>
      </div>
    )
  }

  const descriptionLabel = t('detail.description')
  const categoryLabel = t('detail.category')
  const keywordsLabel = t('detail.keywords')
  const dateLabel = t('detail.createdAt')

  return (
    <table className="campaigns-table" role="table" aria-label={t('list.aria')}>
      <thead role="rowgroup">
        <tr role="row">
          <th scope="col" role="columnheader">{t('form.title')}</th>
          <th scope="col" role="columnheader">{descriptionLabel}</th>
          <th scope="col" role="columnheader">{categoryLabel}</th>
          <th scope="col" role="columnheader">{keywordsLabel}</th>
          <th scope="col" role="columnheader">{dateLabel}</th>
        </tr>
      </thead>
      <tbody role="rowgroup">
        {campaigns.map((campaign) => {
          const keywords = campaign.keywords ?? []
          const remaining = keywords.length - VISIBLE_KEYWORDS
          const relative = rel(campaign.created_at)

          return (
            <tr key={campaign.id} role="row" className="campaigns-table__row-link">
              <th scope="row" role="rowheader">
                <a className="campaigns-table__link" href={`#/campaigns/${encodeURIComponent(campaign.id)}`}>
                  <bdi>{campaign.title?.trim() || t('row.untitled')}</bdi>
                  <ArrowRight className="dir-flip" aria-hidden="true" />
                </a>
              </th>
              <td role="cell">
                <span className="campaigns-table__mobile-label" aria-hidden="true">{descriptionLabel}</span>
                {campaign.description?.trim() ? (
                  <p className="campaigns-table__description" dir="auto" title={campaign.description}>{campaign.description}</p>
                ) : <span aria-label={t('detail.noDescription')}>–</span>}
              </td>
              <td role="cell">
                <span className="campaigns-table__mobile-label" aria-hidden="true">{categoryLabel}</span>
                {campaign.category ? <bdi className="chip">{campaign.category}</bdi> : '–'}
              </td>
              <td role="cell">
                <span className="campaigns-table__mobile-label" aria-hidden="true">{keywordsLabel}</span>
                <div className="campaigns-table__keywords">
                  {keywords.slice(0, VISIBLE_KEYWORDS).map((keyword, index) => (
                    <bdi className="chip" key={`${index}:${keyword}`}>{keyword}</bdi>
                  ))}
                  {remaining > 0 && (
                    <span className="chip chip--mono" dir="ltr" aria-label={t('detail.more', { count: n(remaining) })}>
                      {t('row.more', { count: n(remaining) })}
                    </span>
                  )}
                  {keywords.length === 0 && <span aria-label={t('detail.noKeywords')}>–</span>}
                </div>
              </td>
              <td role="cell" className="campaigns-table__date">
                <span className="campaigns-table__mobile-label" aria-hidden="true">{dateLabel}</span>
                {relative ? (
                  <time className="num" dateTime={campaign.created_at} title={abs(campaign.created_at)}>{relative}</time>
                ) : '–'}
              </td>
            </tr>
          )
        })}
      </tbody>
    </table>
  )
}
