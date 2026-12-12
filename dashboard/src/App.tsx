import { useCallback, useEffect, useRef, useState } from 'react'

import { CampaignDialog } from './components/CampaignDialog'
import { CampaignPage } from './components/CampaignPage'
import { CampaignsPage } from './components/CampaignsPage'
import { ChatPanel } from './components/ChatPanel'
import { ErrorBoundary } from './components/ErrorBoundary'
import { Sidebar } from './components/Sidebar'
import { Topbar } from './components/Topbar'
import { useRoute } from './hooks/useRoute'
import {
  deleteAllCampaigns,
  listCampaigns,
  type Campaign,
} from './lib/api'
import { useI18n } from './lib/i18n'

export default function App() {
  const route = useRoute()
  const { t } = useI18n()
  const mainRef = useRef<HTMLElement>(null)
  const [campaigns, setCampaigns] = useState<Campaign[]>([])
  const [campaignsLoading, setCampaignsLoading] = useState(true)
  const [campaignsError, setCampaignsError] = useState<string | null>(null)
  const [dialogOpen, setDialogOpen] = useState(false)
  const [flash, setFlash] = useState<string | null>(null)

  /* The list is fetched once; a language switch must not refetch it, so the
     fallback message is read through a ref instead of a dependency. */
  const tRef = useRef(t)
  tRef.current = t

  const loadCampaigns = useCallback(() => {
    setCampaignsLoading(true)
    setCampaignsError(null)

    listCampaigns()
      .then((list) => {
        setCampaigns(list)
      })
      .catch((error: unknown) => {
        setCampaignsError(
          error instanceof Error ? error.message : tRef.current('error.campaigns'),
        )
      })
      .finally(() => {
        setCampaignsLoading(false)
      })
  }, [])

  useEffect(() => {
    loadCampaigns()
  }, [loadCampaigns])

  const routeKey = route.name === 'campaign' ? `campaign:${route.id}` : route.name

  useEffect(() => {
    window.scrollTo({ top: 0 })
  }, [routeKey])

  useEffect(() => {
    if (!flash) {
      return
    }

    const timer = window.setTimeout(() => setFlash(null), 6000)
    return () => window.clearTimeout(timer)
  }, [flash])

  const handleCreated = useCallback((campaign: Campaign) => {
    setCampaigns((previous) => [campaign, ...previous])
    setFlash(campaign.title ?? '')
    setDialogOpen(false)
  }, [])

  const handleEdited = useCallback((campaign: Campaign) => {
    setCampaigns((previous) =>
      previous.map((item) => (item.id === campaign.id ? campaign : item)),
    )
  }, [])

  const handleDeleted = useCallback((campaignId: string) => {
    setCampaigns((previous) =>
      previous.filter((item) => item.id !== campaignId),
    )
  }, [])

  const handleDeletedAll = useCallback(async () => {
    if ((await deleteAllCampaigns()) === false) {
      throw new Error(tRef.current('error.campaigns'))
    }
    setCampaigns([])
    setFlash(null)
  }, [])

  return (
    <>
      <a
        className="skip"
        href="#main"
        onClick={(event) => {
          event.preventDefault()
          mainRef.current?.focus()
        }}
      >
        {t('app.skip')}
      </a>

      <div className="workspace">
        <Sidebar route={route} />

        <div className="workspace-main">
          <Topbar route={route} />

          <main
            id="main"
            ref={mainRef}
            tabIndex={-1}
            className={route.name === 'chat' ? 'page page--fill' : 'page'}
          >
            <ErrorBoundary
              message={t('error.boundary')}
              retryLabel={t('error.retry')}
              key={routeKey}
            >
              {route.name === 'campaigns' && (
                <CampaignsPage
                  campaigns={campaigns}
                  loading={campaignsLoading}
                  error={campaignsError}
                  onRetry={loadCampaigns}
                  onNew={() => setDialogOpen(true)}
                  onDeleteAll={handleDeletedAll}
                  flash={flash}
                />
              )}

              {route.name === 'campaign' && (
                <CampaignPage
                  campaignId={route.id}
                  onEdited={handleEdited}
                  onDeleted={handleDeleted}
                />
              )}

              {route.name === 'chat' && <ChatPanel />}
            </ErrorBoundary>
          </main>
        </div>
      </div>

      <CampaignDialog
        open={dialogOpen}
        onClose={() => setDialogOpen(false)}
        onCreated={handleCreated}
      />
    </>
  )
}
