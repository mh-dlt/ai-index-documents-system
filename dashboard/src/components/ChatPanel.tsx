import { useEffect, useId, useLayoutEffect, useRef, useState, type KeyboardEvent } from 'react'
import { AlertTriangle, ArrowUp, Check, History, Megaphone, Pencil, Plus, Sparkles, Trash2, X } from 'lucide-react'

import { useConversations, type ChatMessage } from '../hooks/useConversations'
import { useI18n, type MessageKey } from '../lib/i18n'
import { AdCard } from './AdCard'
import '../chat.css'

const PROMPTS: MessageKey[] = ['chat.prompt1', 'chat.prompt2', 'chat.prompt3']
const MOBILE_HISTORY = '(max-width: 760px)'

const labels = {
  fa: {
    workspace: 'میز گفتگو', user: 'شما', agent: 'ایجنت', starters: 'پیشنهاد برای شروع', sponsored: 'حمایت‌شده',
    loadError: 'پیام‌های این گفتگو بارگذاری نشدند.', actionError: 'عملیات انجام نشد. دوباره تلاش کنید.',
    keys: 'ارسال با Enter، سطر جدید با Shift + Enter',
  },
  en: {
    workspace: 'Conversation desk', user: 'You', agent: 'Agent', starters: 'Conversation starters', sponsored: 'Sponsored',
    loadError: 'Could not load messages for this conversation.', actionError: 'That action failed. Try again.',
    keys: 'Enter to send, Shift + Enter for a new line',
  },
}

function isComposing(event: KeyboardEvent) {
  return event.nativeEvent.isComposing || event.keyCode === 229
}

export function ChatPanel() {
  const { t, n, rel, lang } = useI18n()
  const copy = labels[lang]
  const id = useId()
  const {
    conversations, status, active, activeId, messages, loadingHistory, loadingMessages, messagesError,
    pending, startNew, select, remove, removeAll, readConversation, rename, readMessage, editMessage,
    deleteMsg, clearMessages, send,
  } = useConversations()
  const [mobile, setMobile] = useState(() => window.matchMedia(MOBILE_HISTORY).matches)
  const [historyOpen, setHistoryOpen] = useState(false)
  const [draft, setDraft] = useState('')
  const [editor, setEditor] = useState<{ id: string; text: string } | null>(null)
  const [titleEdit, setTitleEdit] = useState<{ id: string; text: string } | null>(null)
  const [busy, setBusy] = useState(false)
  const [actionError, setActionError] = useState(false)
  const dialogRef = useRef<HTMLDialogElement>(null)
  const closeRef = useRef<HTMLButtonElement>(null)
  const historyToggle = useRef<HTMLButtonElement>(null)
  const historyHeading = useRef<HTMLHeadingElement>(null)
  const logRef = useRef<HTMLDivElement>(null)
  const textareaRef = useRef<HTMLTextAreaElement>(null)
  const editRef = useRef<HTMLTextAreaElement>(null)
  const renameRef = useRef<HTMLInputElement>(null)
  const nearEnd = useRef(true)
  const operation = useRef(false)
  const editSource = useRef<{ id: string; text: string } | null>(null)
  const titleSource = useRef<{ id: string; text: string } | null>(null)
  const blocked = pending || busy
  const composerBlocked = blocked || loadingMessages || messagesError || editor !== null

  useEffect(() => {
    const media = window.matchMedia(MOBILE_HISTORY)
    const sync = () => {
      setMobile(media.matches)
      if (!media.matches && dialogRef.current?.open) {
        dialogRef.current.close()
        setHistoryOpen(false)
        requestAnimationFrame(() => historyHeading.current?.focus({ preventScroll: true }))
      }
    }
    media.addEventListener('change', sync)
    sync()
    return () => media.removeEventListener('change', sync)
  }, [])

  useLayoutEffect(() => {
    const log = logRef.current
    if (log && nearEnd.current) log.scrollTop = log.scrollHeight
  }, [messages, loadingMessages, pending])

  useLayoutEffect(() => {
    const field = textareaRef.current
    if (!field) return
    field.style.blockSize = 'auto'
    field.style.blockSize = `${field.scrollHeight}px`
  }, [draft])

  const editingId = editor?.id
  const renamingId = titleEdit?.id
  useLayoutEffect(() => {
    if (editingId) editRef.current?.focus({ preventScroll: true })
  }, [editingId])

  useLayoutEffect(() => {
    if (renamingId) renameRef.current?.focus({ preventScroll: true })
  }, [renamingId])

  const openHistory = () => {
    dialogRef.current?.showModal()
    setHistoryOpen(true)
    closeRef.current?.focus()
  }

  const closeHistory = () => dialogRef.current?.close()

  const focusAction = (attribute: 'data-edit-message' | 'data-rename-thread', value: string) => {
    requestAnimationFrame(() => {
      const root = dialogRef.current?.open ? dialogRef.current : logRef.current?.closest('.chat-workspace')
      const button = root?.querySelector<HTMLButtonElement>(`[${attribute}="${CSS.escape(value)}"]`)
      const fallback = attribute === 'data-edit-message' ? logRef.current : dialogRef.current?.open ? closeRef.current : historyHeading.current
      const target = button && !button.disabled ? button : fallback
      target?.focus({ preventScroll: true })
    })
  }

  const run = async (action: () => Promise<unknown>, onSuccess?: () => void) => {
    if (operation.current) return
    operation.current = true
    setBusy(true)
    setActionError(false)
    try {
      await action()
      onSuccess?.()
    } catch {
      setActionError(true)
    } finally {
      operation.current = false
      setBusy(false)
    }
  }

  const resetThread = () => {
    editSource.current = null
    setEditor(null)
    setDraft('')
    setActionError(false)
    nearEnd.current = true
  }

  const newChat = () => {
    resetThread()
    closeHistory()
    void run(startNew)
  }

  const selectThread = (conversationId: string) => {
    if (conversationId !== activeId || messagesError) {
      resetThread()
      select(conversationId)
    }
    closeHistory()
  }

  const submit = () => {
    const text = draft.trim()
    if (!text || composerBlocked || operation.current) return
    nearEnd.current = true
    setDraft('')
    textareaRef.current?.focus({ preventScroll: true })
    void run(() => send(text))
  }

  const startEdit = (message: ChatMessage) => {
    const initial = { id: message.id, text: message.text }
    editSource.current = initial
    setEditor(initial)
    void readMessage(message.id).then((record) => {
      if (editSource.current === initial) setEditor((current) => current === initial ? { ...initial, text: record.message } : current)
    }).catch(() => {})
  }

  const finishEdit = (messageId: string) => {
    editSource.current = null
    setEditor(null)
    focusAction('data-edit-message', messageId)
  }

  const saveEdit = () => {
    if (!activeId || !editor?.text.trim()) return
    void run(() => editMessage(activeId, editor.id, editor.text.trim()), () => finishEdit(editor.id))
  }

  const startRename = (conversationId: string, title: string | null) => {
    const initial = { id: conversationId, text: title ?? '' }
    titleSource.current = initial
    setTitleEdit(initial)
    void readConversation(conversationId).then((record) => {
      if (titleSource.current === initial) setTitleEdit((current) => current === initial ? { ...initial, text: record.title ?? '' } : current)
    }).catch(() => {})
  }

  const finishRename = (save: boolean, restoreFocus = true) => {
    if (!titleEdit || !titleSource.current) return
    titleSource.current = null
    setTitleEdit(null)
    if (save && titleEdit.text.trim()) {
      void run(() => rename(titleEdit.id, titleEdit.text.trim()), restoreFocus ? () => focusAction('data-rename-thread', titleEdit.id) : undefined)
    } else if (restoreFocus) {
      focusAction('data-rename-thread', titleEdit.id)
    }
  }

  const history = (
    <>
      <header className="chat-workspace__history-head">
        <h2 id={`${id}-history-title`} ref={historyHeading} tabIndex={-1}>{t('chat.history')}</h2>
        <span className="chat-workspace__count num">{n(conversations.length)}</span>
        {mobile && (
          <button ref={closeRef} type="button" className="chat-icon" onClick={closeHistory} aria-label={t('chat.closeHistory')}>
            <X aria-hidden="true" />
          </button>
        )}
      </header>
      <div className="chat-workspace__history-tools">
        <button type="button" className="btn btn--ghost btn--sm chat-workspace__new" onClick={newChat} disabled={blocked}>
          <Plus aria-hidden="true" />{t('chat.new')}
        </button>
        {conversations.length > 0 && (
          <button type="button" className="chat-icon chat-icon--danger" disabled={blocked} onClick={() => {
            void run(removeAll, () => { resetThread(); (dialogRef.current?.open ? closeRef.current : historyHeading.current)?.focus() })
          }} aria-label={t('chat.deleteAll')} title={t('chat.deleteAll')}>
            <Trash2 aria-hidden="true" />
          </button>
        )}
      </div>
      {actionError && historyOpen && <p className="chat-workspace__action-error chat-workspace__notice" role="alert">{copy.actionError}</p>}
      {conversations.length === 0 ? (
        <p className="chat-workspace__history-empty" role="status">
          {loadingHistory ? t('list.loading') : status === 'offline' ? t('status.offline') : t('chat.historyEmpty')}
        </p>
      ) : (
        <ul className="chat-workspace__history-list">
          {conversations.map((conversation) => (
            <li key={conversation.id} className="chat-workspace__thread" data-active={conversation.id === activeId || undefined}>
              {titleEdit?.id === conversation.id ? (
                <input ref={renameRef} className="chat-workspace__rename" dir="auto" value={titleEdit.text}
                  onChange={(event) => setTitleEdit({ ...titleEdit, text: event.target.value })}
                  onBlur={() => finishRename(true, false)}
                  onKeyDown={(event) => {
                    if (isComposing(event)) return
                    if (event.key === 'Enter' || event.key === 'Escape') {
                      event.preventDefault()
                      event.stopPropagation()
                      finishRename(event.key === 'Enter')
                    }
                  }} maxLength={100} aria-label={t('chat.rename')} />
              ) : (
                <>
                  <button type="button" className="chat-workspace__thread-label" aria-current={conversation.id === activeId ? 'true' : undefined}
                    onClick={() => selectThread(conversation.id)} disabled={blocked}>
                    <bdi>{conversation.title ?? t('row.untitled')}</bdi>
                    <time dateTime={conversation.updated_at}>{rel(conversation.updated_at)}</time>
                  </button>
                  <button type="button" className="chat-icon" data-rename-thread={conversation.id} disabled={blocked}
                    onClick={() => startRename(conversation.id, conversation.title)} aria-label={t('chat.rename')} title={t('chat.rename')}>
                    <Pencil aria-hidden="true" />
                  </button>
                  <button type="button" className="chat-icon chat-icon--danger" disabled={blocked} onClick={() => {
                    void run(() => remove(conversation.id), () => {
                      if (conversation.id === activeId) resetThread()
                      const focusTarget = dialogRef.current?.open ? closeRef.current : historyHeading.current
                      focusTarget?.focus()
                    })
                  }} aria-label={t('chat.delete')} title={t('chat.delete')}>
                    <Trash2 aria-hidden="true" />
                  </button>
                </>
              )}
            </li>
          ))}
        </ul>
      )}
    </>
  )

  return (
    <section className="chat-workspace" aria-label={t('chat.aria')}>
      {mobile ? (
        <dialog ref={dialogRef} id={`${id}-history`} className="chat-workspace__drawer" aria-labelledby={`${id}-history-title`}
          onClose={() => {
            setHistoryOpen(false)
            historyToggle.current?.focus({ preventScroll: true })
          }} onClick={(event) => { if (event.target === event.currentTarget) closeHistory() }}>
          <div className="chat-workspace__history">{history}</div>
        </dialog>
      ) : (
        <aside className="chat-workspace__history" aria-labelledby={`${id}-history-title`}>{history}</aside>
      )}

      <div className="chat-workspace__main">
        <header className="chat-workspace__bar">
          <span className="chat-workspace__mark"><Sparkles aria-hidden="true" /></span>
          <div className="chat-workspace__identity">
            <p className="chat-workspace__eyebrow">{copy.workspace}</p>
            <h1>{active?.title ? <bdi>{active.title}</bdi> : t('chat.agent')}</h1>
          </div>
          {activeId && messages.length > 0 && (
            <button type="button" className="chat-icon chat-icon--danger" disabled={blocked} onClick={() => {
              void run(() => clearMessages(activeId), () => { resetThread(); textareaRef.current?.focus() })
            }} aria-label={t('chat.clearMessages')} title={t('chat.clearMessages')}>
              <Trash2 aria-hidden="true" />
            </button>
          )}
          {mobile && (
            <button ref={historyToggle} type="button" className="chat-icon chat-workspace__history-toggle" onClick={openHistory}
              aria-label={t('chat.history')} aria-haspopup="dialog" aria-controls={`${id}-history`} aria-expanded={historyOpen}>
              <History aria-hidden="true" />
            </button>
          )}
        </header>

        {actionError && !historyOpen && <p className="chat-workspace__action-error chat-workspace__notice" role="alert">{copy.actionError}</p>}
        <div ref={logRef} className="chat-workspace__log" tabIndex={0} role="region" aria-label={t('chat.aria')}
          onScroll={(event) => {
            const log = event.currentTarget
            nearEnd.current = log.scrollHeight - log.scrollTop - log.clientHeight < 72
          }}>
          <div className="chat-workspace__column">
            {loadingMessages ? (
              <p className="chat-workspace__progress" role="status"><span aria-hidden="true" />{t('list.loading')}</p>
            ) : messagesError ? (
              <div className="chat-workspace__notice">
                <p role="alert">{copy.loadError}</p>
                <button type="button" className="btn btn--ghost btn--sm" onClick={() => {
                  if (activeId) select(activeId)
                  logRef.current?.focus({ preventScroll: true })
                }}>{t('error.retry')}</button>
              </div>
            ) : messages.length === 0 && !pending ? (
              <div className="chat-workspace__intro">
                <span className="chat-workspace__intro-mark"><Sparkles aria-hidden="true" /></span>
                <h2>{t('chat.introTitle')}</h2>
                <p>{t('chat.introText')}</p>
                <ul className="chat-workspace__prompts" aria-label={copy.starters}>
                  {PROMPTS.map((prompt) => (
                    <li key={prompt}>
                      <button type="button" onClick={() => {
                        setDraft(t(prompt))
                        textareaRef.current?.focus({ preventScroll: true })
                      }} disabled={composerBlocked}>
                        {t(prompt)}
                      </button>
                    </li>
                  ))}
                </ul>
              </div>
            ) : (
              <ol className="chat-workspace__messages" aria-live="polite" aria-relevant="additions">
                {messages.map((message) => (
                  <li key={message.id} className="chat-workspace__message" data-role={message.role}>
                    {message.role === 'error' ? (
                      <p className="chat-workspace__notice"><AlertTriangle aria-hidden="true" /><bdi>{message.text}</bdi></p>
                    ) : (
                      <>
                        <article className="chat-workspace__article" aria-label={message.role === 'user' ? copy.user : copy.agent}>
                          {message.role === 'assistant' && (
                            <header className="chat-workspace__byline"><Sparkles aria-hidden="true" /><span>{copy.agent}</span></header>
                          )}
                          {editor?.id === message.id ? (
                            <form className="chat-workspace__edit" onSubmit={(event) => { event.preventDefault(); saveEdit() }}>
                              <textarea ref={editRef} dir="auto" aria-label={t('chat.edit')} maxLength={8000} rows={4}
                                value={editor.text} readOnly={busy} onChange={(event) => setEditor({ ...editor, text: event.target.value })}
                                onKeyDown={(event) => {
                                  if (isComposing(event) || busy) return
                                  if (event.key === 'Escape') { event.preventDefault(); finishEdit(message.id) }
                                  if (event.key === 'Enter' && !event.shiftKey) { event.preventDefault(); saveEdit() }
                                }} />
                              <div>
                                <button type="button" className="btn btn--ghost btn--sm" disabled={busy} onClick={() => finishEdit(message.id)}>{t('chat.cancelEdit')}</button>
                                <button type="submit" className="btn btn--primary btn--sm" disabled={busy || !editor.text.trim()}>
                                  <Check aria-hidden="true" />{busy ? t('chat.saving') : t('chat.saveEdit')}
                                </button>
                              </div>
                            </form>
                          ) : <p className="chat-workspace__text" dir="auto">{message.text}</p>}
                        </article>
                        {activeId && !message.optimistic && editor?.id !== message.id && (
                          <div className="chat-workspace__message-tools">
                            {message.role === 'user' && (
                              <button type="button" className="chat-icon" data-edit-message={message.id} disabled={blocked || editor !== null}
                                onClick={() => startEdit(message)} aria-label={t('chat.edit')} title={t('chat.edit')}><Pencil aria-hidden="true" /></button>
                            )}
                            <button type="button" className="chat-icon chat-icon--danger" disabled={blocked || editor !== null}
                              onClick={() => void run(() => deleteMsg(activeId, message.id), () => logRef.current?.focus({ preventScroll: true }))}
                              aria-label={t('chat.deleteMessage')} title={t('chat.deleteMessage')}><Trash2 aria-hidden="true" /></button>
                          </div>
                        )}
                        {!!message.ads?.length && (
                          <aside className="chat-workspace__sponsored" aria-label={copy.sponsored}>
                            <h3><Megaphone aria-hidden="true" />{copy.sponsored}<span>{t('chat.ads')}</span></h3>
                            <ul>{message.ads.map((ad) => <li key={ad.id}><AdCard ad={ad} /></li>)}</ul>
                          </aside>
                        )}
                      </>
                    )}
                  </li>
                ))}
              </ol>
            )}
            {pending && <p className="chat-workspace__progress" role="status"><span aria-hidden="true" />{t('chat.writing')}</p>}
          </div>
        </div>

        <form className="chat-workspace__composer" onSubmit={(event) => { event.preventDefault(); submit() }}>
          <div className="chat-workspace__composer-inner">
            <label htmlFor={`${id}-message`} className="sr-only">{t('chat.placeholder')}</label>
            <textarea id={`${id}-message`} ref={textareaRef} dir="auto" aria-describedby={`${id}-keys`} value={draft}
              onChange={(event) => setDraft(event.target.value)} onKeyDown={(event) => {
                if (event.key === 'Enter' && !event.shiftKey && !isComposing(event)) { event.preventDefault(); submit() }
              }} maxLength={8000} rows={1} placeholder={t('chat.placeholder')} />
            <button type="submit" className="btn btn--primary chat-workspace__send" disabled={composerBlocked || !draft.trim()}
              aria-label={t('chat.send')} title={t('chat.send')}><ArrowUp aria-hidden="true" /></button>
          </div>
          <p id={`${id}-keys`} className="chat-workspace__keys">{copy.keys}</p>
        </form>
      </div>
    </section>
  )
}
