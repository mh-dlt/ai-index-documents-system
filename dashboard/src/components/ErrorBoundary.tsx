import { Component, type ErrorInfo, type ReactNode } from 'react'
import { AlertTriangle, RefreshCw } from 'lucide-react'

type Props = {
  message: string
  retryLabel: string
  children: ReactNode
}

type State = {
  error: Error | null
}

/* The last line of defense: a rendering error in any page must show an
   inline alert, never an empty shell. */
export class ErrorBoundary extends Component<Props, State> {
  state: State = { error: null }

  static getDerivedStateFromError(error: Error): State {
    return { error }
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    console.error('[dashboard] render error:', error, info.componentStack)
  }

  render() {
    const { error } = this.state

    if (!error) {
      return this.props.children
    }

    return (
      <div className="card__body" role="alert">
        <div className="alert">
          <AlertTriangle aria-hidden="true" />
          <span>{this.props.message}</span>
          <button
            type="button"
            className="btn btn--ghost btn--sm"
            onClick={() => this.setState({ error: null })}
          >
            <RefreshCw aria-hidden="true" />
            {this.props.retryLabel}
          </button>
        </div>
      </div>
    )
  }
}
