import { useEffect, useId, useRef, useState } from 'react'
import {
  AlertTriangle,
  ExternalLink,
  File as FileIcon,
  RefreshCw,
  X,
} from 'lucide-react'

import { getFileUrl, type CampaignFile } from '../lib/api'
import { ACCEPTED_DOCUMENTS, fileExtension, fileKind } from '../lib/files'
import { useI18n } from '../lib/i18n'

const PREVIEW_LABELS = {
  fa: { inlineError: 'نمایش فایل در این پنجره ممکن نیست. فایل را در تب جدید باز کنید.' },
  en: { inlineError: 'The file could not be displayed here. Open it in a new tab.' },
} as const

type Props = {
  /* The record being previewed; null keeps the dialog closed. */
  record: CampaignFile | null
  replacing: boolean
  onClose: () => void
  /* The panel performs the replacement; the dialog only picks the file. */
  onReplace: (record: CampaignFile, file: File) => void
}

type Status = 'loading' | 'ready' | 'error'

export function FilePreview({ record, replacing, onClose, onReplace }: Props) {
  const { t, lang, rel, abs } = useI18n()
  const id = useId()
  const dialogRef = useRef<HTMLDialogElement>(null)
  const closeRef = useRef<HTMLButtonElement>(null)
  const replaceInputRef = useRef<HTMLInputElement>(null)
  const [url, setUrl] = useState<string | null>(null)
  const [status, setStatus] = useState<Status>('loading')
  const [text, setText] = useState<string | null>(null)
  const [inlineError, setInlineError] = useState(false)
  const [attempt, setAttempt] = useState(0)
  const open = Boolean(record)
  const kind = record ? fileKind(record.name) : 'other'

  useEffect(() => {
    const dialog = dialogRef.current

    if (!dialog) {
      return
    }

    if (open && !dialog.open) {
      dialog.showModal()
      closeRef.current?.focus()
      return
    }

    if (!open && dialog.open) {
      dialog.close()
    }
  }, [open])

  /* The link is short-lived, so every opening asks for a fresh one. */
  useEffect(() => {
    setUrl(null)
    setText(null)
    setInlineError(false)
    setStatus('loading')

    if (!record) {
      return
    }

    let active = true

    getFileUrl(record.id)
      .then((value) => {
        if (!active) {
          return
        }

        /* The store answers with `false` when it cannot sign the object. */
        if (!value) {
          setStatus('error')
          return
        }

        setUrl(value)
        setStatus('ready')
      })
      .catch(() => {
        if (active) {
          setStatus('error')
        }
      })

    return () => {
      active = false
    }
  }, [record, attempt])

  /* Text is shown in the panel's own type instead of a browser frame. */
  useEffect(() => {
    if (!url || kind !== 'text') {
      return
    }

    const controller = new AbortController()

    fetch(url, { signal: controller.signal })
      .then((response) => {
        if (!response.ok) throw new Error()
        return response.text()
      })
      .then((value) => {
        if (!controller.signal.aborted) {
          setText(value)
        }
      })
      .catch(() => {
        // The frame below still renders it when the store refuses the fetch.
      })

    return () => controller.abort()
  }, [url, kind])

  const extension = record ? fileExtension(record.name) : ''

  return (
    <dialog
      ref={dialogRef}
      className="cd-dialog cd-dialog--wide"
      aria-labelledby={`${id}-title`}
      onCancel={(event) => {
        event.preventDefault()
        onClose()
      }}
      onClick={(event) => {
        if (event.target === dialogRef.current) {
          onClose()
        }
      }}
    >
      <header className="cd-dialog-head">
        <div>
          <h2 id={`${id}-title`}>
            <bdi>{record?.name ?? t('files.preview')}</bdi>
          </h2>
          {record && (
            <p className="cd-preview-meta">
              {extension && <bdi className="chip chip--mono" dir="ltr">{extension.toUpperCase()}</bdi>}
              <time dateTime={record.updated_at} title={abs(record.updated_at)}>{t('files.updated', { when: rel(record.updated_at) })}</time>
            </p>
          )}
        </div>

        <button
          type="button"
          ref={closeRef}
          className="btn btn--ghost cd-icon-button"
          onClick={onClose}
          aria-label={t('dialog.close')}
        >
          <X aria-hidden="true" />
        </button>
      </header>

      <div className="cd-dialog-body cd-preview-body">
        <div className="cd-preview">
          {status === 'loading' && (
            <p className="cd-empty" role="status">
              <span className="cd-spinner" aria-hidden="true" />
              {t('files.previewLoading')}
            </p>
          )}

          {status === 'error' && (
            <div className="cd-empty">
              <p className="cd-preview-error" role="alert"><AlertTriangle aria-hidden="true" />{t('files.previewError')}</p>
              <button type="button" className="btn btn--ghost" onClick={() => {
                closeRef.current?.focus()
                setAttempt((value) => value + 1)
              }}>{t('error.retry')}</button>
            </div>
          )}

          {status === 'ready' && inlineError && (
            <div className="cd-empty">
              <p role="status">{PREVIEW_LABELS[lang].inlineError}</p>
            </div>
          )}

          {status === 'ready' && url && !inlineError && kind === 'image' && (
            <img className="cd-preview-image" src={url} alt={record?.name ?? ''} onError={() => setInlineError(true)} />
          )}

          {status === 'ready' && url && !inlineError && (kind === 'pdf' || kind === 'html' || (kind === 'text' && text === null)) && (
            <iframe
              className="cd-preview-frame"
              src={url}
              title={record?.name ?? t('files.preview')}
              sandbox={kind !== 'pdf' ? '' : undefined}
              onError={() => setInlineError(true)}
            />
          )}

          {status === 'ready' && kind === 'text' && text !== null && (
            <pre className="cd-preview-text" dir="auto">
              {text}
            </pre>
          )}

          {status === 'ready' && kind === 'other' && (
            <div className="cd-empty">
              <FileIcon aria-hidden="true" />
              <p>{t('files.noPreview')}</p>
            </div>
          )}
        </div>
      </div>

      <footer className="cd-dialog-foot">
        <button
          type="button"
          className="btn btn--ghost"
          onClick={() => replaceInputRef.current?.click()}
          disabled={!record || replacing}
        >
          <RefreshCw aria-hidden="true" />
          {t('files.replace')}
        </button>

        <input
          ref={replaceInputRef}
          type="file"
          hidden
          accept={ACCEPTED_DOCUMENTS}
          onChange={(event) => {
            const file = event.target.files?.[0]
            event.target.value = ''

            if (file && record && !replacing) {
              onReplace(record, file)
              onClose()
            }
          }}
        />

        {url && (
          <a
            className="btn btn--ghost"
            href={url}
            target="_blank"
            rel="noopener noreferrer"
          >
            <ExternalLink aria-hidden="true" />
            {t('files.openTab')}
          </a>
        )}

        <button type="button" className="btn btn--primary" onClick={onClose}>
          {t('dialog.close')}
        </button>
      </footer>
    </dialog>
  )
}
