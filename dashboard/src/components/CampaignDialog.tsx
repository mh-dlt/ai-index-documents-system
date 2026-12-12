import { useEffect, useId, useLayoutEffect, useRef, useState, type FormEvent, type KeyboardEvent } from 'react'
import { AlertTriangle, Check, Paperclip, Trash2, X } from 'lucide-react'

import {
  createCampaign,
  createFiles,
  updateCampaign,
  type Campaign,
} from '../lib/api'
import { ACCEPTED_DOCUMENTS } from '../lib/files'
import { useI18n } from '../lib/i18n'
import '../campaign-detail.css'

const DELETE_LABELS = {
  fa: { campaign: 'حذف کمپین', description: 'این عملیات قابل بازگشت نیست.' },
  en: { campaign: 'Delete campaign', description: 'This action cannot be undone.' },
} as const

export function DeleteConfirmation({ kind, name, onDismiss, onDelete }: {
  kind: 'campaign' | 'file'
  name: string
  onDismiss: (deleted: boolean) => void
  onDelete: () => Promise<void>
}) {
  const { t, lang } = useI18n()
  const labels = DELETE_LABELS[lang]
  const id = useId()
  const dialogRef = useRef<HTMLDialogElement>(null)
  const cancelRef = useRef<HTMLButtonElement>(null)
  const pendingRef = useRef(false)
  const [pending, setPending] = useState(false)
  const [failed, setFailed] = useState(false)

  useLayoutEffect(() => {
    const dialog = dialogRef.current
    dialog?.showModal()
    cancelRef.current?.focus()
    return () => dialog?.close()
  }, [])

  const dismiss = (deleted: boolean) => {
    dialogRef.current?.close()
    onDismiss(deleted)
  }

  const confirm = async () => {
    if (pendingRef.current) return
    pendingRef.current = true
    setPending(true)
    setFailed(false)
    try {
      await onDelete()
      dismiss(true)
    } catch {
      setFailed(true)
    } finally {
      pendingRef.current = false
      setPending(false)
    }
  }

  const title = kind === 'campaign' ? labels.campaign : t('files.delete')

  return (
    <dialog
      ref={dialogRef}
      className="cd-dialog cd-dialog--confirm"
      role="alertdialog"
      aria-labelledby={`${id}-title`}
      aria-describedby={`${id}-description`}
      onCancel={(event) => {
        event.preventDefault()
        if (!pendingRef.current) dismiss(false)
      }}
    >
      <header className="cd-dialog-head">
        <h2 id={`${id}-title`}><Trash2 aria-hidden="true" />{title}</h2>
      </header>
      <div className="cd-dialog-body cd-confirm-copy" id={`${id}-description`}>
        <p><bdi>{name}</bdi></p>
        <p>{labels.description}</p>
        {failed && <p className="alert" role="alert">{t(kind === 'campaign' ? 'error.deleteCampaign' : 'files.failed')}</p>}
      </div>
      <footer className="cd-dialog-foot">
        <button ref={cancelRef} className="btn btn--ghost" type="button" aria-disabled={pending} onClick={() => { if (!pendingRef.current) dismiss(false) }}>
          {t('form.cancel')}
        </button>
        <button className="btn btn--danger" type="button" aria-disabled={pending} onClick={confirm}>
          {pending && <span className="cd-spinner" aria-hidden="true" />}
          <span aria-live="polite">{pending ? t('form.submitting') : title}</span>
        </button>
      </footer>
    </dialog>
  )
}

const MAX_KEYWORDS = 50
const MAX_KEYWORD_LENGTH = 64

type Props = {
  open: boolean
  onClose: () => void
  /* When a campaign is passed the dialog edits it; otherwise it creates one. */
  campaign?: Campaign | null
  onCreated?: (campaign: Campaign) => void
  onSaved?: (campaign: Campaign) => void
}

type Status = { tone: 'muted' | 'error' | 'ok'; text: string }

export function CampaignDialog({ open, onClose, onCreated, campaign, onSaved }: Props) {
  const { t } = useI18n()
  const id = useId()
  const editing = Boolean(campaign)
  const dialogRef = useRef<HTMLDialogElement>(null)
  const titleRef = useRef<HTMLInputElement>(null)
  const fileInputRef = useRef<HTMLInputElement>(null)
  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')
  const [category, setCategory] = useState('general')
  const [keywords, setKeywords] = useState<string[]>([])
  const [files, setFiles] = useState<File[]>([])
  const [draft, setDraft] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [titleError, setTitleError] = useState<string | null>(null)
  const [status, setStatus] = useState<Status | null>(null)

  useEffect(() => {
    const dialog = dialogRef.current

    if (!dialog) {
      return
    }

    if (open && !dialog.open) {
      dialog.showModal()
      titleRef.current?.focus()
    }

    if (!open && dialog.open) {
      dialog.close()
    }
  }, [open])

  /* The edit form opens prefilled with the campaign as the list has it. */
  useEffect(() => {
    if (!open || !campaign) {
      return
    }

    setTitle(campaign.title ?? '')
    setDescription(campaign.description ?? '')
    setCategory(campaign.category)
    setKeywords([...(campaign.keywords ?? [])])
    setFiles([])
    setDraft('')
    setTitleError(null)
    setStatus(null)
  }, [open, campaign])

  const addKeyword = (raw: string) => {
    const value = raw.trim().toLowerCase().slice(0, MAX_KEYWORD_LENGTH)

    if (!value || keywords.includes(value) || keywords.length >= MAX_KEYWORDS) {
      return
    }

    setKeywords((previous) => [...previous, value])
  }

  const removeKeyword = (value: string) => {
    setKeywords((previous) => previous.filter((item) => item !== value))
  }

  const addFiles = (selected: FileList | null) => {
    /* Snapshot the FileList right away: clearing the input (value = '')
       empties the live FileList, and this updater may run after that. */
    const picked = selected ? Array.from(selected) : []

    if (!picked.length) {
      return
    }

    setFiles((previous) => [...previous, ...picked])
  }

  const removeFile = (index: number) => {
    setFiles((previous) => previous.filter((_, item) => item !== index))
  }

  const handleKeywordKey = (event: KeyboardEvent<HTMLInputElement>) => {
    if (event.nativeEvent.isComposing) return

    if (event.key === 'Enter' || event.key === ',' || event.key === '\u060c') {
      event.preventDefault()
      addKeyword(draft)
      setDraft('')
      return
    }

    if (event.key === 'Backspace' && draft === '') {
      setKeywords((previous) => previous.slice(0, -1))
    }
  }

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault()
    if (submitting) return

    const trimmedTitle = title.trim()

    if (!trimmedTitle) {
      setTitleError(t('form.titleRequired'))
      setStatus({ tone: 'error', text: t('form.failed') })
      titleRef.current?.focus()
      return
    }

    const extra = draft.trim().toLowerCase().slice(0, MAX_KEYWORD_LENGTH)
    const submittedKeywords = extra && keywords.length < MAX_KEYWORDS && !keywords.includes(extra)
      ? [...keywords, extra]
      : keywords

    setTitleError(null)
    setSubmitting(true)
    setStatus({ tone: 'muted', text: editing ? t('form.updating') : t('form.sending') })

    try {
      if (campaign) {
        const updated = await updateCampaign({
          id: campaign.id,
          title: trimmedTitle,
          description: description.trim(),
          category: category.trim() || 'general',
          keywords: submittedKeywords,
        })

        onSaved?.(updated)
        setStatus({ tone: 'ok', text: t('form.saved') })
        setDraft('')
        return
      }

      const created = await createCampaign({
        title: trimmedTitle,
        description: description.trim(),
        category: category.trim() || 'general',
        keywords: submittedKeywords,
      })

      /* The endpoint takes the whole batch under one `files` field. */
      if (files.length > 0) {
        await createFiles(created.id, files)
      }

      onCreated?.(created)
      setStatus({ tone: 'ok', text: t('form.success') })

      setTitle('')
      setDescription('')
      setCategory('general')
      setKeywords([])
      setFiles([])
      setDraft('')
    } catch (error) {
      setStatus({
        tone: 'error',
        text: error instanceof Error ? error.message : t('form.error'),
      })
    } finally {
      setSubmitting(false)
    }
  }

  const keywordsFull = keywords.length >= MAX_KEYWORDS

  return (
    <dialog
      ref={dialogRef}
      className="cd-dialog"
      aria-labelledby={`${id}-heading`}
      aria-describedby={`${id}-intro`}
      onCancel={(event) => {
        event.preventDefault()
        if (!submitting) onClose()
      }}
      onClick={(event) => {
        if (!submitting && event.target === dialogRef.current) {
          onClose()
        }
      }}
    >
      <div className="cd-dialog-head">
        <div>
          <h2 id={`${id}-heading`}>
            {editing ? t('dialog.editTitle') : t('dialog.title')}
          </h2>
          <p id={`${id}-intro`}>{editing ? t('dialog.editSubtitle') : t('dialog.subtitle')}</p>
        </div>
        <button
          type="button"
          className="btn btn--ghost cd-icon-button"
          onClick={onClose}
          disabled={submitting}
          aria-label={t('dialog.close')}
        >
          <X aria-hidden="true" />
        </button>
      </div>

      <form className="cd-dialog-form" onSubmit={handleSubmit} noValidate>
        <fieldset className="cd-dialog-body cd-fields" disabled={submitting}>
          <div className="field">
            <label htmlFor={`${id}-title`}>
              {t('form.title')} <span>{t('form.required')}</span>
            </label>
            <input
              id={`${id}-title`}
              ref={titleRef}
              dir="auto"
              required
              value={title}
              onChange={(event) => {
                setTitle(event.target.value)
                setTitleError(null)
              }}
              maxLength={200}
              placeholder={t('form.titlePlaceholder')}
              aria-invalid={titleError ? 'true' : undefined}
              aria-describedby={titleError ? `${id}-title-error` : undefined}
            />
            {titleError && (
              <p className="field__error" id={`${id}-title-error`}>
                <AlertTriangle aria-hidden="true" />
                {titleError}
              </p>
            )}
          </div>

          <div className="field">
            <label htmlFor={`${id}-description`}>{t('form.description')}</label>
            <textarea
              id={`${id}-description`}
              dir="auto"
              value={description}
              onChange={(event) => setDescription(event.target.value)}
              maxLength={2000}
              rows={3}
              placeholder={t('form.descriptionPlaceholder')}
            />
          </div>

          <div className="field">
            <label htmlFor={`${id}-category`}>
              {t('form.category')} <span>{t('form.categoryHint')}</span>
            </label>
            <input
              id={`${id}-category`}
              dir="auto"
              value={category}
              onChange={(event) => setCategory(event.target.value)}
              maxLength={64}
              placeholder="general"
            />
          </div>

          <div className="field">
            <label htmlFor={`${id}-keywords`}>{t('form.keywords')}</label>

            <div className="field__group">
              {keywords.length > 0 && (
                <ul className="cd-tags">
                  {keywords.map((keyword) => (
                    <li key={keyword} className="tag" dir="auto">
                      <span>{keyword}</span>
                      <button
                        type="button"
                        className="tag__x"
                        onClick={() => removeKeyword(keyword)}
                        aria-label={t('form.remove', { keyword })}
                      >
                        <X aria-hidden="true" />
                      </button>
                    </li>
                  ))}
                </ul>
              )}

              <input
                id={`${id}-keywords`}
                dir="auto"
                value={draft}
                onChange={(event) => setDraft(event.target.value)}
                onKeyDown={handleKeywordKey}
                disabled={keywordsFull}
                maxLength={MAX_KEYWORD_LENGTH}
                placeholder={
                  keywordsFull
                    ? t('form.keywordsFull')
                    : t('form.keywordsPlaceholder')
                }
              />
            </div>
          </div>

          <div className="field">
            <div className="cd-field-label">
              {t('form.documents')}{' '}
              <span>{t('form.documentsHint')}</span>
            </div>

            {/* An existing campaign keeps its documents in the page's own
                panel, where every file can be previewed and replaced. */}
            {editing ? (
              <p className="field__note">{t('files.hintEdit')}</p>
            ) : (
              <div className="field__group">
                {files.length > 0 && (
                  <ul className="cd-tags">
                    {files.map((file, index) => (
                      <li
                        key={`${file.name}:${index}`}
                        className="tag"
                        dir="auto"
                      >
                        <span>{file.name}</span>
                        <button
                          type="button"
                          className="tag__x"
                          onClick={() => removeFile(index)}
                          aria-label={t('form.removeFile', { name: file.name })}
                        >
                          <X aria-hidden="true" />
                        </button>
                      </li>
                    ))}
                  </ul>
                )}

                <button
                  type="button"
                  className="btn btn--ghost"
                  onClick={() => fileInputRef.current?.click()}
                >
                  <Paperclip aria-hidden="true" />
                  {t('form.documentsAdd')}
                </button>

                <input
                  ref={fileInputRef}
                  type="file"
                  multiple
                  hidden
                  accept={ACCEPTED_DOCUMENTS}
                  onChange={(event) => {
                    addFiles(event.target.files)
                    event.target.value = ''
                  }}
                />
              </div>
            )}
          </div>

          {status && (
            <p
              className={`form__status form__status--${status.tone}`}
              role={status.tone === 'error' ? 'alert' : 'status'}
            >
              {status.text}
            </p>
          )}
        </fieldset>

        <div className="cd-dialog-foot">
          <button
            type="button"
            className="btn btn--ghost"
            onClick={onClose}
            disabled={submitting}
          >
            {t('form.cancel')}
          </button>
          <button className="btn btn--primary" type="submit" disabled={submitting}>
            {submitting ? (
              <span className="cd-spinner" aria-hidden="true" />
            ) : (
              <Check aria-hidden="true" />
            )}
            {submitting
              ? t('form.submitting')
              : editing
                ? t('form.submitEdit')
                : t('form.submit')}
          </button>
        </div>
      </form>
    </dialog>
  )
}
