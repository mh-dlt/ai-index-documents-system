import { useMemo } from 'react'
import { Activity, AlertTriangle, Check, Zap } from 'lucide-react'

import type { ConnectionStatus, FeedItem } from '../hooks/useEventStream'
import type { AgentEventType } from '../lib/api'
import { useI18n, type MessageKey } from '../lib/i18n'

const EVENT_META: Record<
  string,
  { label: MessageKey; tone: string; icon: typeof Zap }
> = {
  agent_started: { label: 'feed.started', tone: 'accent', icon: Zap },
  agent_completed: { label: 'feed.completed', tone: 'ok', icon: Check },
  agent_failed: { label: 'feed.failed', tone: 'bad', icon: AlertTriangle },
}

/* An unrecognized event type must still render, never crash the page. */
const FALLBACK_META = { label: 'feed.other' as MessageKey, tone: 'muted', icon: Activity }

const KNOWN_EVENT_TYPES = ['agent_started', 'agent_completed', 'agent_failed']

const STATUS_META: Record<ConnectionStatus, { label: MessageKey; tone: string }> = {
  connecting: { label: 'feed.connecting', tone: 'warning' },
  live: { label: 'feed.live', tone: 'ok' },
  offline: { label: 'feed.offline', tone: 'bad' },
}

type Props = {
  items: FeedItem[]
  status: ConnectionStatus
}

export function EventFeed({ items, status }: Props) {
  const { t, n, rel, abs } = useI18n()

  const counts = useMemo(() => {
    const base: Record<AgentEventType, number> = {
      agent_started: 0,
      agent_completed: 0,
      agent_failed: 0,
    }

    for (const item of items) {
      if (KNOWN_EVENT_TYPES.includes(item.event.event_type)) {
        base[item.event.event_type as AgentEventType] += 1
      }
    }

    return base
  }, [items])

  const statusMeta = STATUS_META[status]
  const latest = items[0]?.isLive ? items[0].event : null

  return (
    <section className="cd-panel cd-activity" aria-labelledby="cd-feed-title">
      <div className="cd-panel-head">
        <h2 id="cd-feed-title">
          <Activity aria-hidden="true" />
          {t('feed.title')}
        </h2>
        <span className="chip cd-tone cd-connection" data-tone={statusMeta.tone} role="status">
          {t(statusMeta.label)}
        </span>
      </div>

      <dl className="cd-totals">
        <div data-tone="accent"><dt>{t('feed.started')}</dt><dd className="num">{n(counts.agent_started)}</dd></div>
        <div data-tone="ok"><dt>{t('feed.completed')}</dt><dd className="num">{n(counts.agent_completed)}</dd></div>
        <div data-tone="bad"><dt>{t('feed.failed')}</dt><dd className="num">{n(counts.agent_failed)}</dd></div>
      </dl>
      <div className="sr-only" role="status">
        {latest && <span key={latest.id}>{t((Object.hasOwn(EVENT_META, latest.event_type) ? EVENT_META[latest.event_type] : FALLBACK_META).label)}{' '}{latest.agent && <bdi>{latest.agent}</bdi>}{' '}{latest.message && <bdi>{latest.message}</bdi>}</span>}
      </div>

      <div className="cd-feed-scroll" tabIndex={items.length ? 0 : undefined} role={items.length ? 'region' : undefined} aria-label={items.length ? t('feed.aria') : undefined}>
        {items.length === 0 ? (
          <div className="cd-empty cd-feed-empty">
            <span className="cd-empty-icon" aria-hidden="true">
              <Activity />
            </span>
            <h3>{t('feed.emptyTitle')}</h3>
            <p>{t('feed.emptyText')}</p>
          </div>
        ) : (
          <ol className="cd-timeline" role="list">
            {items.map(({ event, isLive }) => {
              const meta = Object.hasOwn(EVENT_META, event.event_type) ? EVENT_META[event.event_type] : FALLBACK_META
              const Icon = meta.icon

              return (
                <li
                  key={event.id}
                  className="cd-event"
                  data-live={isLive || undefined}
                >
                  <span className="cd-event-marker cd-tone" data-tone={meta.tone} aria-hidden="true">
                    <Icon />
                  </span>

                  <div className="cd-event-body">
                    <div className="cd-event-head">
                      <span className="cd-event-label cd-tone" data-tone={meta.tone}>{t(meta.label)}</span>
                      {event.agent && (
                        <bdi className="cd-event-agent">{event.agent}</bdi>
                      )}
                      <time
                        className="cd-event-time num"
                        dateTime={event.timestamp}
                        title={abs(event.timestamp)}
                      >
                        {rel(event.timestamp)}
                      </time>
                    </div>

                    <p
                      className={event.message ? 'cd-event-message' : 'cd-muted'}
                    >
                      <bdi>{event.message || t('feed.noMessage')}</bdi>
                    </p>
                  </div>
                </li>
              )
            })}
          </ol>
        )}
      </div>
    </section>
  )
}
