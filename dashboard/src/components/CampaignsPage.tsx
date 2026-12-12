import { useId, useMemo, useRef, useState } from 'react'
import { AlertTriangle, Check, Ellipsis, Plus, Search, Trash2 } from 'lucide-react'

import type { Campaign } from '../lib/api'
import { useI18n, type Lang } from '../lib/i18n'
import { CampaignList } from './CampaignList'
import '../campaigns.css'

const labels = {
  fa: {
    allCategories: 'همه دسته‌بندی‌ها',
    actions: 'عملیات فهرست',
    deleteTitle: 'همه کمپین‌ها حذف شوند؟',
    deleteWarning: 'همه کمپین‌ها، حتی مواردی که فیلتر پنهان کرده است، برای همیشه حذف می‌شوند. این کار قابل بازگشت نیست.',
    deleteConfirm: 'حذف قطعی همه کمپین‌ها',
    deleting: 'در حال حذف کمپین‌ها…',
    deleted: 'همه کمپین‌ها حذف شدند.',
    deleteError: 'حذف همه کمپین‌ها ناموفق بود. دوباره تلاش کنید.',
  },
  en: {
    allCategories: 'All categories',
    actions: 'List actions',
    deleteTitle: 'Delete all campaigns?',
    deleteWarning: 'This permanently deletes every campaign, including those hidden by filters. This cannot be undone.',
    deleteConfirm: 'Permanently delete all campaigns',
    deleting: 'Deleting campaigns…',
    deleted: 'All campaigns were deleted.',
    deleteError: 'Could not delete all campaigns. Try again.',
  },
} satisfies Record<Lang, Record<string, string>>

function searchText(value: string) {
  return value.normalize('NFKC').toLowerCase()
    .replaceAll('\u064a', '\u06cc').replaceAll('\u0643', '\u06a9')
    .replace(/[\u200c\s]+/g, ' ')
    .trim()
}

type Props = {
  campaigns: Campaign[]
  loading: boolean
  error: string | null
  onRetry: () => void
  onNew: () => void
  onDeleteAll: () => Promise<void>
  flash: string | null
}

export function CampaignsPage({
  campaigns,
  loading,
  error,
  onRetry,
  onNew,
  onDeleteAll,
  flash,
}: Props) {
  const { t, n, rel, abs, lang, locale } = useI18n()
  const copy = labels[lang]
  const [query, setQuery] = useState('')
  const [category, setCategory] = useState<string | null>(null)
  const [deletion, setDeletion] = useState<'idle' | 'pending' | 'success' | 'error'>('idle')
  const deleting = deletion === 'pending'
  const createRef = useRef<HTMLButtonElement>(null)
  const searchRef = useRef<HTMLInputElement>(null)
  const actionsRef = useRef<HTMLDetailsElement>(null)
  const dialogRef = useRef<HTMLDialogElement>(null)
  const cancelRef = useRef<HTMLButtonElement>(null)
  const listId = useId()
  const dialogId = useId()

  const { categories, keywords, enhanced, latest } = useMemo(() => {
    const categories = new Map<string, number>()
    let keywords = 0
    let enhanced = 0
    let latest: Campaign | undefined
    let latestTime = -Infinity

    for (const campaign of campaigns) {
      categories.set(campaign.category, (categories.get(campaign.category) ?? 0) + 1)
      keywords += (campaign.keywords ?? []).length
      enhanced += (campaign.enhanced_keywords ?? []).length
      const timestamp = Date.parse(campaign.created_at)
      if (timestamp > latestTime) {
        latest = campaign
        latestTime = timestamp
      }
    }

    return { categories, keywords, enhanced, latest }
  }, [campaigns])

  const selected = category !== null && categories.has(category) ? category : null
  const needle = searchText(query)
  const isFiltered = needle !== '' || selected !== null
  const filtered = useMemo(() => campaigns.filter((campaign) => (
    (selected === null || campaign.category === selected) && (!needle || [
      campaign.title ?? '', campaign.description ?? '', campaign.category,
      ...(campaign.keywords ?? []), ...(campaign.enhanced_keywords ?? []),
    ].some((value) => searchText(value).includes(needle)))
  )), [campaigns, selected, needle])
  const categoryOptions = useMemo(() => (
    [...categories.keys()].sort((a, b) => a.localeCompare(b, locale))
  ), [categories, locale])
  const ready = !loading && !error
  const hasActions = ready && campaigns.length > 0
  const deleted = deletion === 'success' && campaigns.length === 0

  function clearFilters() {
    setQuery('')
    setCategory(null)
  }

  async function confirmDelete() {
    if (deleting) return

    setDeletion('pending')
    try {
      await onDeleteAll()
      clearFilters()
      setDeletion('success')
      dialogRef.current?.close()
    } catch {
      setDeletion('error')
    }
  }

  return (
    <div className="campaigns-page">
      <header className="campaigns-page__header">
        <div>
          <p className="campaigns-page__eyebrow">{t('campaigns.kicker')}</p>
          <h1>{t('campaigns.title')}</h1>
          <p className="campaigns-page__lede">{t('campaigns.lede')}</p>
        </div>
        <button ref={createRef} type="button" className="btn btn--primary campaigns-page__create" onClick={onNew}>
          <Plus aria-hidden="true" />
          {t('action.newCampaign')}
        </button>
      </header>

      <div role="status" className="campaigns-page__feedback">
        {(deleted || flash !== null) && (
          <p>
            <Check aria-hidden="true" />
            <span>{deleted
              ? copy.deleted
              : t('flash.created', { title: `\u2068${flash || t('row.untitled')}\u2069` })}</span>
          </p>
        )}
      </div>

      <dl className="campaigns-summary" aria-label={t('stats.aria')}>
        <div><dt>{t('stats.campaigns')}</dt><dd className="num">{ready ? n(campaigns.length) : '–'}</dd></div>
        <div><dt>{t('detail.category')}</dt><dd className="num">{ready ? n(categories.size) : '–'}</dd></div>
        <div><dt>{t('stats.keywords')}</dt><dd className="num">{ready ? n(keywords) : '–'}</dd></div>
        <div><dt>{t('stats.enhanced')}</dt><dd className="num">{ready ? n(enhanced) : '–'}</dd></div>
        <div>
          <dt>{t('stats.last')}</dt>
          <dd>{ready && latest ? (
            <time dateTime={latest.created_at} title={abs(latest.created_at)}>{rel(latest.created_at)}</time>
          ) : '–'}</dd>
        </div>
      </dl>

      <section className="campaigns-ledger" aria-labelledby={listId}>
        <header className="campaigns-ledger__header">
          <h2 id={listId}>{t('list.title')}</h2>
          <p className="campaigns-ledger__count" role="status">
            {ready && t(filtered.length === 1 ? 'count.campaignOne' : 'count.campaigns', { count: n(filtered.length) })}
          </p>
          {hasActions && (
            <details
              className="campaigns-actions"
              ref={actionsRef}
              onBlur={(event) => {
                if (!event.currentTarget.contains(event.relatedTarget)) event.currentTarget.open = false
              }}
              onKeyDown={(event) => {
                if (event.key === 'Escape' && event.currentTarget.open) {
                  event.stopPropagation()
                  event.currentTarget.open = false
                  event.currentTarget.querySelector('summary')?.focus()
                }
              }}
            >
              <summary className="btn btn--ghost campaigns-actions__toggle" aria-label={copy.actions} title={copy.actions}>
                <Ellipsis aria-hidden="true" />
              </summary>
              <div className="campaigns-actions__panel">
                <button type="button" className="btn btn--ghost" onClick={() => {
                  if (actionsRef.current) actionsRef.current.open = false
                  setDeletion('idle')
                  dialogRef.current?.showModal()
                  cancelRef.current?.focus()
                }}>
                  <Trash2 aria-hidden="true" />
                  {t('campaigns.deleteAll')}
                </button>
              </div>
            </details>
          )}
        </header>

        {hasActions && (
          <div className="campaigns-ledger__filters">
            <label className="campaigns-ledger__search">
              <span className="sr-only">{t('search.label')}</span>
              <Search aria-hidden="true" />
              <input ref={searchRef} dir="auto" type="search" value={query} onChange={(event) => setQuery(event.target.value)} placeholder={t('search.placeholder')} />
            </label>
            <label className="campaigns-ledger__category">
              <span className="sr-only">{t('filter.aria')}</span>
              <select value={selected === null ? '' : `:${selected}`} onChange={(event) => {
                setCategory(event.target.value === '' ? null : event.target.value.slice(1))
              }}>
                <option value="">{copy.allCategories}</option>
                {categoryOptions.map((name) => (
                  <option key={name} dir="auto" value={`:${name}`}>{name || '–'} ({n(categories.get(name) ?? 0)})</option>
                ))}
              </select>
            </label>
          </div>
        )}

        <CampaignList
          campaigns={filtered}
          loading={loading}
          error={error}
          onRetry={onRetry}
          onNew={onNew}
          filtered={hasActions && isFiltered}
          onClear={() => {
            clearFilters()
            searchRef.current?.focus()
          }}
        />
      </section>

      <dialog
        ref={dialogRef}
        className="campaigns-confirm"
        aria-labelledby={dialogId}
        aria-describedby={`${dialogId}-description`}
        onCancel={(event) => {
          if (deleting) event.preventDefault()
        }}
        onClose={() => (actionsRef.current?.querySelector('summary') ?? createRef.current)?.focus()}
      >
        <Trash2 className="campaigns-confirm__icon" aria-hidden="true" />
        <h2 id={dialogId}>{copy.deleteTitle}</h2>
        <p id={`${dialogId}-description`}>{copy.deleteWarning}</p>
        <div role="status">{deleting && <p>{copy.deleting}</p>}</div>
        {deletion === 'error' && <p className="campaigns-confirm__error" role="alert"><AlertTriangle aria-hidden="true" />{copy.deleteError}</p>}
        <div className="campaigns-confirm__actions">
          <button ref={cancelRef} type="button" className="btn btn--ghost" aria-disabled={deleting} onClick={() => {
            if (!deleting) dialogRef.current?.close()
          }}>{t('form.cancel')}</button>
          <button type="button" className="btn btn--danger" aria-disabled={deleting} onClick={confirmDelete}>{copy.deleteConfirm}</button>
        </div>
      </dialog>
    </div>
  )
}
