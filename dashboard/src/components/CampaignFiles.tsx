import {
  useCallback,
  useEffect,
  useRef,
  useState,
  type DragEvent,
} from 'react'
import {
  AlertTriangle,
  Check,
  Eye,
  File as FileIcon,
  FileCode2,
  FileImage,
  FileSpreadsheet,
  FileText,
  RefreshCw,
  Trash2,
  Upload,
} from 'lucide-react'

import {
  createFiles,
  deleteFile,
  getCampaignFiles,
  updateFile,
  type CampaignFile,
} from '../lib/api'
import { ACCEPTED_DOCUMENTS, fileExtension, fileKind } from '../lib/files'
import { useI18n } from '../lib/i18n'
import { FilePreview } from './FilePreview'
import { DeleteConfirmation } from './CampaignDialog'

type Props = {
  campaignId: string
}

/* One tile per format family, so a list of ten documents still reads at a
   glance without loading a single byte of the objects themselves. */
function KindIcon({ name }: { name: string }) {
  const kind = fileKind(name)
  const extension = fileExtension(name)

  if (kind === 'image') {
    return <FileImage aria-hidden="true" />
  }

  if (kind === 'pdf') {
    return <FileText aria-hidden="true" />
  }

  if (extension === 'csv') {
    return <FileSpreadsheet aria-hidden="true" />
  }

  if (kind === 'text' || kind === 'html') {
    return <FileCode2 aria-hidden="true" />
  }

  return <FileIcon aria-hidden="true" />
}

export function CampaignFiles({ campaignId }: Props) {
  const { t, n, rel, abs } = useI18n()
  const tRef = useRef(t)
  tRef.current = t
  const [records, setRecords] = useState<CampaignFile[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [notice, setNotice] = useState<string | null>(null)
  const [busy, setBusy] = useState<string | null>(null)
  const [uploading, setUploading] = useState(false)
  const [confirming, setConfirming] = useState<CampaignFile | null>(null)
  const [preview, setPreview] = useState<CampaignFile | null>(null)
  const [dragging, setDragging] = useState(false)
  const addInputRef = useRef<HTMLInputElement>(null)
  const addButtonRef = useRef<HTMLButtonElement>(null)
  const replaceInputRef = useRef<HTMLInputElement>(null)
  const replaceTargetRef = useRef<CampaignFile | null>(null)

  const load = useCallback(() => {
    setLoading(true)

    return getCampaignFiles(campaignId)
      .then((list) => {
        setRecords(list)
        setError(null)
      })
      .catch((cause: unknown) => {
        setError(
          cause instanceof Error ? cause.message : tRef.current('files.failed'),
        )
      })
      .finally(() => {
        setLoading(false)
      })
  }, [campaignId])

  useEffect(() => {
    load()
  }, [load])

  /* A result line is feedback, not a record: it leaves on its own. */
  useEffect(() => {
    if (!notice) {
      return
    }

    const timer = window.setTimeout(() => setNotice(null), 5000)
    return () => window.clearTimeout(timer)
  }, [notice])

  const upload = (picked: FileList | File[] | null) => {
    const files = picked ? Array.from(picked) : []

    if (!files.length || uploading || busy) {
      return
    }

    setUploading(true)
    setNotice(null)
    setError(null)

    createFiles(campaignId, files)
      .then(() => {
        setNotice(tRef.current('files.uploaded'))
        return load()
      })
      .catch((cause: unknown) => {
        setError(
          cause instanceof Error ? cause.message : tRef.current('files.failed'),
        )
      })
      .finally(() => {
        setUploading(false)
      })
  }

  const startReplace = (record: CampaignFile) => {
    replaceTargetRef.current = record
    replaceInputRef.current?.click()
  }

  const replace = (record: CampaignFile, file: File) => {
    setBusy(record.id)
    setNotice(null)
    setError(null)

    updateFile(record.id, file)
      .then(() => {
        setNotice(tRef.current('files.replaced'))
        return load()
      })
      .catch((cause: unknown) => {
        setError(
          cause instanceof Error ? cause.message : tRef.current('files.failed'),
        )
      })
      .finally(() => {
        setBusy(null)
      })
  }

  const remove = async (record: CampaignFile) => {
    setNotice(null)
    setError(null)
    if (!(await deleteFile(record.id)).status) throw new Error()
    setRecords((previous) => previous.filter((file) => file.id !== record.id))
    setNotice(tRef.current('files.deleted'))
    await load()
  }

  const handleDrop = (event: DragEvent<HTMLDivElement>) => {
    event.preventDefault()
    setDragging(false)

    upload(event.dataTransfer.files)
  }

  return (
    <section className="cd-panel cd-files" aria-labelledby="cd-files-title">
      <div className="cd-panel-head">
        <h2 id="cd-files-title">
          <FileText aria-hidden="true" />
          {t('detail.documents')}
        </h2>
        {!loading && !error && <span className="cd-muted num">{t('files.count', { count: n(records.length) })}</span>}
      </div>

      <div className="cd-files-tools">
        <button
          ref={addButtonRef}
          type="button"
          className="btn btn--primary btn--sm"
          onClick={() => addInputRef.current?.click()}
          disabled={uploading || busy !== null}
        >
          {uploading ? <span className="cd-spinner" aria-hidden="true" /> : <Upload aria-hidden="true" />}
          {uploading ? t('files.adding') : t('files.add')}
        </button>
      </div>

      {notice && (
        <p className="files__note files__note--ok" role="status">
          <Check aria-hidden="true" />
          {notice}
        </p>
      )}

      {error && (
        <p className="files__note files__note--bad" role="alert">
          <AlertTriangle aria-hidden="true" />
          {error}
        </p>
      )}

      <div
        className="files__body"
        onDragOver={(event) => {
          if (!event.dataTransfer.types.includes('Files')) return
          event.preventDefault()
          setDragging(!uploading && !busy)
        }}
        onDragLeave={(event) => {
          if (!event.currentTarget.contains(event.relatedTarget as Node | null)) {
            setDragging(false)
          }
        }}
        onDrop={handleDrop}
      >
        <div className="files__scroll" aria-busy={loading}>
          {loading && records.length === 0 && (
            <p className="cd-empty" role="status">{t('detail.loading')}</p>
          )}

          {!loading && !error && records.length === 0 && (
            <div className="cd-empty">
              <FileIcon aria-hidden="true" />
              <p>{t('detail.noDocuments')}</p>
            </div>
          )}
          {!loading && error && (
            <div className="cd-files-retry">
              <button className="btn btn--ghost btn--sm" type="button" onClick={load}>{t('error.retry')}</button>
            </div>
          )}

          {/* The list stays mounted while a reload runs, so an upload or a
              replacement does not blank the panel under the pointer. */}
          {records.length > 0 && (
            <ul className="files__list" role="list">
              {records.map((record) => (
                <li className="files__row" key={record.id}>
                  <span className="files__tile">
                    <KindIcon name={record.name} />
                  </span>

                  <div className="files__main">
                    {/* The block keeps the row's direction so a Latin name
                        still starts at the row's start edge. */}
                    <p className="files__name" title={record.name}>
                      <bdi>{record.name}</bdi>
                    </p>

                    <p className="files__meta">
                      <span
                        className="chip cd-tone"
                        data-tone={record.is_proccessed ? 'ok' : 'warning'}
                      >
                        {record.is_proccessed
                          ? t('files.processed')
                          : t('files.pending')}
                      </span>
                      <time className="files__when num" dateTime={record.updated_at} title={abs(record.updated_at)}>
                        {rel(record.updated_at)}
                      </time>
                    </p>
                  </div>

                  <div className="files__actions">
                    {busy === record.id ? (
                      <span role="status"><span className="cd-spinner" aria-hidden="true" /><span className="sr-only">{t('form.submitting')}</span></span>
                    ) : (
                      <>
                        <button
                          type="button"
                          className="btn btn--ghost cd-icon-button"
                          onClick={() => setPreview(record)}
                          aria-label={t('files.preview')}
                          aria-description={record.name}
                          title={t('files.preview')}
                        >
                          <Eye aria-hidden="true" />
                        </button>
                        <button
                          type="button"
                          className="btn btn--ghost cd-icon-button"
                          onClick={() => startReplace(record)}
                          disabled={uploading || busy !== null}
                          aria-label={t('files.replace')}
                          aria-description={record.name}
                          title={t('files.replace')}
                        >
                          <RefreshCw aria-hidden="true" />
                        </button>
                        <button
                          type="button"
                          className="btn btn--ghost cd-icon-button cd-delete-trigger"
                          onClick={() => setConfirming(record)}
                          disabled={uploading || busy !== null}
                          aria-label={t('files.delete')}
                          aria-description={record.name}
                          title={t('files.delete')}
                        >
                          <Trash2 aria-hidden="true" />
                        </button>
                      </>
                    )}
                  </div>
                </li>
              ))}
            </ul>
          )}
        </div>

        {dragging && <div className="files__drop">{t('files.drop')}</div>}
      </div>

      <input
        ref={addInputRef}
        type="file"
        multiple
        hidden
        accept={ACCEPTED_DOCUMENTS}
        onChange={(event) => {
          upload(event.target.files)
          event.target.value = ''
        }}
      />

      <input
        ref={replaceInputRef}
        type="file"
        hidden
        accept={ACCEPTED_DOCUMENTS}
        onChange={(event) => {
          const file = event.target.files?.[0]
          const target = replaceTargetRef.current
          event.target.value = ''
          replaceTargetRef.current = null

          if (file && target) {
            replace(target, file)
          }
        }}
      />

      <FilePreview
        record={preview}
        replacing={uploading || busy !== null}
        onClose={() => setPreview(null)}
        onReplace={replace}
      />
      {confirming && (
        <DeleteConfirmation
          kind="file"
          name={confirming.name}
          onDelete={() => remove(confirming)}
          onDismiss={(deleted) => {
            setConfirming(null)
            if (deleted) addButtonRef.current?.focus()
          }}
        />
      )}
    </section>
  )
}
