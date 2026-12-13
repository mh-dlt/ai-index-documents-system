import { useEffect, useId, useRef, useState } from 'react'
import {
  AlertTriangle,
  ChevronRight,
  Hash,
  Pencil,
  Sparkles,
  Tag,
  Trash2,
} from 'lucide-react'

import { useEventStream } from '../hooks/useEventStream'
import {
  deleteCampaign,
  getCampaign,
  type Campaign,
} from '../lib/api'
import { shortId } from '../lib/format'
import { useI18n } from '../lib/i18n'
import { CampaignDialog, DeleteConfirmation } from './CampaignDialog'
import { CampaignFiles } from './CampaignFiles'
import { EventFeed } from './EventFeed'
import '../campaign-detail.css'

type Props = {
  campaignId: string
  onEdited: (campaign: Campaign) => void
  onDeleted: (campaignId: string) => void
}

const KEYWORD_LIMIT = 12

function Keywords({ items, accent }: { items: string[]; accent?: boolean }) {
  const { t, n } = useI18n()
  const [open, setOpen] = useState(false)
  const extraId = useId()
  const safe = items ?? []
  const hidden = Math.max(0, safe.length - KEYWORD_LIMIT)

  return (
    <div className="cd-keywords">
      <ul className="cd-tags" role="list">
        {safe.slice(0, KEYWORD_LIMIT).map((keyword, index) => (
          <li className={accent ? 'chip cd-tone' : 'chip'} data-tone={accent ? 'accent' : undefined} key={`${keyword}:${index}`}>
            <bdi>{keyword}</bdi>
          </li>
        ))}
      </ul>
      {hidden > 0 && (
        <>
          <ul className="cd-tags" id={extraId} hidden={!open} role="list">
            {safe.slice(KEYWORD_LIMIT).map((keyword, index) => (
              <li className={accent ? 'chip cd-tone' : 'chip'} data-tone={accent ? 'accent' : undefined} key={`${keyword}:${index}`}>
                <bdi>{keyword}</bdi>
              </li>
            ))}
          </ul>
          <button type="button" className="btn btn--ghost btn--sm" aria-expanded={open} aria-controls={extraId} onClick={() => setOpen(!open)}>
            {open ? t('detail.less') : t('detail.more', { count: n(hidden) })}
          </button>
        </>
      )}
    </div>
  )
}

export function CampaignPage({ campaignId, onEdited, onDeleted }: Props) {
  const { t, n, rel, abs } = useI18n()
  const tRef = useRef(t)
  tRef.current = t
  const [campaign, setCampaign] = useState<Campaign | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [editing, setEditing] = useState(false)
  const [confirming, setConfirming] = useState(false)
  const [retry, setRetry] = useState(0)
  const [revision, setRevision] = useState(0)
  const { items, status } = useEventStream(campaignId, revision)

  useEffect(() => {
    let active = true

    setCampaign(null)
    setLoading(true)
    setError(null)
    setEditing(false)
    setConfirming(false)
    setRevision(0)

    getCampaign(campaignId)
      .then((result) => {
        if (active) {
          setCampaign(result)
        }
      })
      .catch((cause: unknown) => {
        if (active) {
          setError(
            cause instanceof Error ? cause.message : tRef.current('error.campaign'),
          )
        }
      })
      .finally(() => {
        if (active) {
          setLoading(false)
        }
      })

    return () => {
      active = false
    }
  }, [campaignId, retry])

  const handleSaved = (updated: Campaign) => {
    setEditing(false)
    setCampaign(updated)

    // Any change sends the campaign back to the agents from scratch:
    // its events were wiped on the server, so the feed restarts.
    setRevision((value) => value + 1)
    onEdited(updated)
  }

  return (
    <div className="campaign-detail">
      <header className="cd-header">
        <a className="cd-back" href="#/campaigns">
          <ChevronRight className="dir-flip" aria-hidden="true" />
          {t('detail.back')}
        </a>

        <div className="cd-heading">
          <h1><bdi>{campaign?.title ?? t('page.campaign')}</bdi></h1>

          {campaign && (
            <div className="cd-actions">
              <button
                type="button"
                className="btn btn--ghost"
                onClick={() => setEditing(true)}
              >
                <Pencil aria-hidden="true" />
                {t('detail.edit')}
              </button>

              <button
                type="button"
                className="btn btn--ghost cd-delete-trigger"
                onClick={() => setConfirming(true)}
              >
                <Trash2 aria-hidden="true" />
                {t('detail.delete')}
              </button>
            </div>
          )}
        </div>

        {campaign && (
          <dl className="cd-meta">
            <div><dt>{t('detail.category')}</dt><dd><bdi>{campaign.category}</bdi></dd></div>
            <div><dt>{t('detail.createdAt')}</dt><dd><time className="num" dateTime={campaign.created_at} title={rel(campaign.created_at)}>{abs(campaign.created_at)}</time></dd></div>
            <div><dt>{t('detail.id')}</dt><dd><bdi className="chip chip--mono" dir="ltr" title={campaign.id}>{shortId(campaign.id)}</bdi></dd></div>
          </dl>
        )}
      </header>

      {loading && <p className="cd-page-state" role="status">{t('detail.loading')}</p>}
      {!loading && error && (
        <div className="cd-page-state">
          <p className="alert" role="alert"><AlertTriangle aria-hidden="true" />{error}</p>
          <button type="button" className="btn btn--ghost" onClick={() => setRetry((value) => value + 1)}>{t('error.retry')}</button>
        </div>
      )}

      {!loading && campaign && (
        <div className="cd-layout">
          <div className="cd-side">
            <section className="cd-panel" aria-labelledby="cd-brief-title">
              <div className="cd-panel-head">
                <h2 id="cd-brief-title">
                  <Tag aria-hidden="true" />
                  {t('detail.brief')}
                </h2>
              </div>
              <div className="cd-brief">
                <div>
                  <h3>{t('detail.description')}</h3>
                  <p className={campaign.description ? 'cd-description' : 'cd-muted'}>
                    <bdi>{campaign.description || t('detail.noDescription')}</bdi>
                  </p>
                </div>

                <div>
                  <h3>
                    <Hash aria-hidden="true" />
                    {t('detail.keywords')}
                    <span className="chip num">{n((campaign.keywords ?? []).length)}</span>
                  </h3>
                  {(campaign.keywords ?? []).length > 0 ? (
                    <Keywords items={campaign.keywords} />
                  ) : (
                    <p className="cd-muted">{t('detail.noKeywords')}</p>
                  )}
                </div>

                <div>
                  <h3>
                    <Sparkles aria-hidden="true" />
                    {t('detail.enhanced')}
                    <span className="chip cd-tone num" data-tone="accent">{n((campaign.enhanced_keywords ?? []).length)}</span>
                  </h3>
                  {(campaign.enhanced_keywords ?? []).length > 0 ? (
                    <Keywords items={campaign.enhanced_keywords} accent />
                  ) : (
                    <p className="cd-muted">{t('detail.noEnhanced')}</p>
                  )}
                </div>
              </div>
            </section>

            <CampaignFiles key={campaignId} campaignId={campaignId} />
          </div>
          {/* آخر در DOM: در فارسی (RTL) ستون دوم سمت چپ و در انگلیسی (LTR) سمت راست می‌افتد */}
          <EventFeed items={items} status={status} />
        </div>
      )}

      <CampaignDialog
        open={editing}
        campaign={campaign}
        onClose={() => setEditing(false)}
        onSaved={handleSaved}
      />
      {confirming && campaign && (
        <DeleteConfirmation
          kind="campaign"
          name={campaign.title ?? campaign.id}
          onDismiss={() => setConfirming(false)}
          onDelete={async () => {
            if (!(await deleteCampaign(campaignId))) throw new Error()
            onDeleted(campaignId)
            window.location.hash = '#/campaigns'
          }}
        />
      )}
    </div>
  )
}
