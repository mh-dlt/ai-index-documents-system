import { useCallback, useEffect, useMemo, useRef, useState } from 'react'

import {
  chatSocketUrl,
  createConversation,
  deleteAllConversations,
  deleteAllMessages,
  deleteConversation,
  deleteMessage,
  getConversation,
  getMessage,
  getMessages,
  getMessagesByCriteria,
  listConversations,
  sendMessage,
  updateConversationTitle,
  updateMessage,
  type Campaign,
  type ChatMessageRecord,
  type Conversation,
} from '../lib/api'

export type ChatMessage = {
  id: string
  role: 'user' | 'assistant' | 'error'
  text: string
  ads?: Campaign[]
  optimistic?: boolean
}

export type ConversationStatus = 'connecting' | 'live' | 'offline'

const MAX_RECONNECT_DELAY = 15_000

function toChatMessage(record: ChatMessageRecord): ChatMessage {
  return {
    id: record.id,
    role: record.role,
    text: record.message,
  }
}

/* The conversation list lives on the server and arrives over the
   websocket; nothing about the chats is stored in the browser. */
export function useConversations() {
  const [conversations, setConversations] = useState<Conversation[]>([])
  const [status, setStatus] = useState<ConversationStatus>('connecting')
  const [activeId, setActiveId] = useState<string | null>(null)
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [loadingMessages, setLoadingMessages] = useState(false)
  const [messagesError, setMessagesError] = useState(false)
  const [loadingHistory, setLoadingHistory] = useState(true)
  const [pending, setPending] = useState(false)

  const activeIdRef = useRef<string | null>(null)
  const viewRef = useRef(0)
  const openView = useCallback((id: string | null) => {
    activeIdRef.current = id
    setActiveId(id)
    setMessages([])
    setMessagesError(false)
    setLoadingMessages(false)
    return ++viewRef.current
  }, [])

  /* The socket must keep receiving forever: transient errors leave the
     list as it is, and the retry loop reconnects with backoff. */
  useEffect(() => {
    let socket: WebSocket | null = null
    let reconnectTimer: number | undefined
    let attempts = 0
    let disposed = false

    const connect = () => {
      if (disposed) {
        return
      }

      setStatus('connecting')

      let current: WebSocket

      try {
        current = new WebSocket(chatSocketUrl())
      } catch {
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

        let payload: unknown

        try {
          payload = JSON.parse(message.data as string)
        } catch {
          return
        }

        const snapshot = payload as { type?: string; conversations?: unknown }

        if (
          snapshot.type === 'snapshot' &&
          Array.isArray(snapshot.conversations)
        ) {
          setConversations(snapshot.conversations as Conversation[])
          setLoadingHistory(false)
        }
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
    }

    connect()

    return () => {
      disposed = true
      window.clearTimeout(reconnectTimer)

      if (socket && socket.readyState !== WebSocket.CONNECTING) {
        socket.close()
      }
    }
  }, [])

  /* The history is fetched once over REST as well, so the list is not
     empty until the first websocket snapshot arrives. */
  useEffect(() => {
    let active = true

    listConversations()
      .then((list) => {
        if (active) {
          setConversations(list)
        }
      })
      .catch(() => {
        // The websocket stream is the fallback source of the list.
      })
      .finally(() => {
        if (active) setLoadingHistory(false)
      })

    return () => {
      active = false
    }
  }, [])

  /* Newest conversation first, like a chat product's history list. */
  const ordered = useMemo(
    () =>
      [...conversations].sort(
        (a, b) =>
          new Date(b.updated_at).getTime() - new Date(a.updated_at).getTime(),
      ),
    [conversations],
  )

  const active = ordered.find((item) => item.id === activeId) ?? null

  /* Messages always come back from the database after a mutation, so the
     ids the edit and delete controls use are the stored ones. The ads of a
     fresh answer ride along on the last assistant message. */
  const reload = useCallback(
    (conversationId: string, view: number, adsForLast?: Campaign[]) => {
      return getMessagesByCriteria(conversationId)
        .then((records) => {
          if (viewRef.current !== view) return
          const next = records.map(toChatMessage)
          const last = next[next.length - 1]

          if (adsForLast && last && last.role === 'assistant') {
            last.ads = adsForLast
          }

          setMessages((previous) => {
            const existing = new Map(previous.map((message) => [message.id, message.ads]))
            return next.map((message) => ({
              ...message,
              ads: message.ads ?? existing.get(message.id),
            }))
          })
        })
        .catch(() => {
          // A failed reload keeps whatever the panel already shows.
        })
    },
    [],
  )

  const startNew = useCallback(() => {
    const view = openView(null)

    return createConversation()
      .then((conversation) => {
        if (viewRef.current === view) openView(conversation.id)
      })
      .catch(() => {
        // A failed create falls back to an unsaved new chat.
      })
  }, [openView])

  /* Messages always come from the database when a conversation is opened. */
  const select = useCallback((id: string) => {
    const view = openView(id)
    setLoadingMessages(true)

    getMessages(id)
      .then((records) => {
        if (viewRef.current === view) setMessages(records.map(toChatMessage))
      })
      .catch(() => {
        if (viewRef.current === view) setMessagesError(true)
      })
      .finally(() => {
        if (viewRef.current === view) setLoadingMessages(false)
      })
  }, [openView])

  const remove = useCallback((id: string) => {
    return deleteConversation(id)
      .then(() => {
        setConversations((previous) => previous.filter((item) => item.id !== id))
        if (activeIdRef.current === id) openView(null)
      })
  }, [openView])

  const removeAll = useCallback(() => {
    return deleteAllConversations()
      .then(() => {
        setConversations([])
        openView(null)
      })
  }, [openView])

  /* The rename input opens with the title as the server has it. */
  const readConversation = useCallback(
    (id: string) => getConversation(id),
    [],
  )

  const rename = useCallback((id: string, title: string) => {
    return updateConversationTitle(id, title).then(() => {
      setConversations((previous) => previous.map((item) => item.id === id ? { ...item, title } : item))
    })
  }, [])

  /* The edit box opens with the message text as the server has it. */
  const readMessage = useCallback((messageId: string) => getMessage(messageId), [])

  /* Editing rewinds the chat on the server (every message after the
     edited one is removed), so the panel reloads the stored messages. */
  const editMessage = useCallback(
    (conversationId: string, messageId: string, message: string) => {
      const view = viewRef.current
      return updateMessage(conversationId, messageId, message).then(() => reload(conversationId, view))
    },
    [reload],
  )

  const deleteMsg = useCallback(
    (conversationId: string, messageId: string) => {
      const view = viewRef.current
      return deleteMessage(messageId).then((deleted) => {
        if (!deleted) throw new Error('Message was not deleted')
        if (viewRef.current === view) setMessages((previous) => previous.filter((message) => message.id !== messageId))
        return reload(conversationId, view)
      })
    },
    [reload],
  )

  const clearMessages = useCallback((conversationId: string) => {
    const view = viewRef.current
    return deleteAllMessages(conversationId)
      .then(() => {
        if (viewRef.current === view) {
          setMessages([])
        }
      })
  }, [])

  const send = useCallback(
    async (text: string) => {
      const trimmed = text.trim()

      if (!trimmed || pending) {
        return
      }

      setPending(true)
      const view = viewRef.current
      setMessages((previous) => [
        ...previous,
        { id: crypto.randomUUID(), role: 'user', text: trimmed, optimistic: true },
      ])

      try {
        const response = await sendMessage(trimmed, activeIdRef.current)
        if (viewRef.current !== view) return

        setMessages((previous) => [
          ...previous,
          {
            id: crypto.randomUUID(),
            role: 'assistant',
            text: response.answer,
            ads: response.ads,
            optimistic: true,
          },
        ])

        if (response.conversation_id) {
          activeIdRef.current = response.conversation_id
          setActiveId(response.conversation_id)
          await reload(response.conversation_id, view, response.ads)
        }
      } catch (error) {
        if (viewRef.current !== view) return
        setMessages((previous) => [
          ...previous,
          {
            id: crypto.randomUUID(),
            role: 'error',
            text:
              error instanceof Error
                ? error.message
                : 'Could not send the message',
          },
        ])
      } finally {
        setPending(false)
      }
    },
    [pending, reload],
  )

  return {
    conversations: ordered,
    status,
    active,
    activeId,
    messages,
    loadingMessages,
    messagesError,
    loadingHistory,
    pending,
    startNew,
    select,
    remove,
    removeAll,
    readConversation,
    rename,
    readMessage,
    editMessage,
    deleteMsg,
    clearMessages,
    send,
  }
}
