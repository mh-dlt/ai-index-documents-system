import { useEffect, useState } from 'react'

import { eventsSocketUrl, normalizeEvent, type AgentEvent } from '../lib/api'

export type ConnectionStatus = 'connecting' | 'live' | 'offline'

export type FeedItem = {
  event: AgentEvent
  isLive: boolean
}

const MAX_EVENTS = 200
const MAX_RECONNECT_DELAY = 15_000

type SocketPayload =
  | { type: 'snapshot'; events: unknown[] }
  | { type: 'event'; event: unknown }
  | { type: 'error'; message?: string }
  | Record<string, unknown>

/* The optional reset key lets a caller clear the feed when the stored
   events were wiped on the server (e.g. after a campaign edit). */
export function useEventStream(campaignId: string, resetKey?: number) {
  const [items, setItems] = useState<FeedItem[]>([])
  const [status, setStatus] = useState<ConnectionStatus>('connecting')

  useEffect(() => {
    let socket: WebSocket | null = null
    let reconnectTimer: number | undefined
    let attempts = 0
    let disposed = false

    /* The socket must keep receiving forever: no data and transient errors
       are both fine, the feed just stays empty or keeps what it has. */
    const seen = new Set<string>()

    setItems([])
    setStatus('connecting')

    const remember = (event: AgentEvent): boolean => {
      if (seen.has(event.id)) {
        return false
      }

      seen.add(event.id)
      return true
    }

    const connect = () => {
      if (disposed) {
        return
      }

      setStatus('connecting')

      let current: WebSocket

      try {
        current = new WebSocket(eventsSocketUrl(campaignId))
      } catch {
        // An unusable URL must not stop the retry loop.
        setStatus('offline')
        attempts += 1
        reconnectTimer = window.setTimeout(
          connect,
          Math.min(1000 * 2 ** (attempts - 1), MAX_RECONNECT_DELAY),
        )
        return
      }

      socket = current

      current.onopen = () => {
        if (disposed) {
          current.close()
          return
        }

        attempts = 0
        setStatus('live')
      }

      current.onmessage = (message) => {
        if (disposed) {
          return
        }

        let payload: SocketPayload

        try {
          payload = JSON.parse(message.data as string) as SocketPayload
        } catch {
          // Malformed frames are ignored; the stream stays alive.
          return
        }

        if (payload.type === 'snapshot' && Array.isArray(payload.events)) {
          const fresh: FeedItem[] = []

          for (const raw of payload.events) {
            const event = normalizeEvent(raw)

            if (event && remember(event)) {
              fresh.push({ event, isLive: false })
            }
          }

          if (fresh.length > 0) {
            setItems(fresh.slice(0, MAX_EVENTS))
          }

          return
        }

        if (payload.type === 'event') {
          const event = normalizeEvent(payload.event)

          if (event && remember(event)) {
            setItems((previous) =>
              [{ event, isLive: true }, ...previous].slice(0, MAX_EVENTS),
            )
          }

          return
        }

        /* Error frames and anything unknown are intentionally swallowed:
           the page keeps its content and the status chip keeps its state. */
      }

      current.onclose = () => {
        if (disposed) {
          return
        }

        setStatus('offline')
        attempts += 1
        reconnectTimer = window.setTimeout(
          connect,
          Math.min(1000 * 2 ** (attempts - 1), MAX_RECONNECT_DELAY),
        )
      }

      current.onerror = () => {
        // The close handler drives reconnection; nothing to render here.
      }
    }

    connect()

    return () => {
      disposed = true
      window.clearTimeout(reconnectTimer)

      if (socket && socket.readyState !== WebSocket.CONNECTING) {
        socket.close()
      }
    }
  }, [campaignId, resetKey])

  return { items, status }
}
