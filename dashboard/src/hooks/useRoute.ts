import { useEffect, useState } from 'react'

export type Route =
  | { name: 'campaigns' }
  | { name: 'chat' }
  | { name: 'campaign'; id: string }

function parseRoute(hash: string): Route {
  const segments = hash.replace(/^#\/?/, '').split('/').filter(Boolean)

  if (segments[0] === 'chat') {
    return { name: 'chat' }
  }

  if (segments[0] === 'campaigns' && segments[1]) {
    return { name: 'campaign', id: segments[1] }
  }

  return { name: 'campaigns' }
}

export function useRoute(): Route {
  const [route, setRoute] = useState<Route>(() =>
    parseRoute(window.location.hash),
  )

  useEffect(() => {
    const handleChange = () => setRoute(parseRoute(window.location.hash))

    window.addEventListener('hashchange', handleChange)
    return () => window.removeEventListener('hashchange', handleChange)
  }, [])

  return route
}
