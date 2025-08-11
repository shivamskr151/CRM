// PostHog import - will be loaded dynamically if available
import { createResource } from 'frappe-ui'

declare global {
  interface Window {
    posthog: any
  }
}
type PosthogSettings = {
  posthog_project_id: string
  posthog_host: string
  enable_telemetry: boolean
  telemetry_site_age: number
}
interface CaptureOptions {
  data: {
    user: string
    [key: string]: string | number | boolean | object
  }
}

let posthog: typeof window.posthog = window.posthog || null

// Posthog Settings
let posthogSettings = createResource({
  url: 'crm.api.get_posthog_settings',
  cache: 'posthog_settings',
  onSuccess: (ps: PosthogSettings) => initPosthog(ps),
})

let isTelemetryEnabled = () => {
  if (!posthogSettings.data) return false

  return (
    posthogSettings.data.enable_telemetry &&
    posthogSettings.data.posthog_project_id &&
    posthogSettings.data.posthog_host
  )
}

// Posthog Initialization
function initPosthog(ps: PosthogSettings) {
  if (!isTelemetryEnabled()) return

  // Check if PostHog is available
  if (typeof window.posthog === 'undefined') {
    console.warn('PostHog not available, telemetry disabled')
    return
  }

  try {
    posthog.init(ps.posthog_project_id, {
      api_host: ps.posthog_host,
      person_profiles: 'identified_only',
      autocapture: false,
      capture_pageview: true,
      capture_pageleave: true,
      enable_heatmaps: false,
      disable_session_recording: true,
      advanced_disable_decide: true,
      loaded: (ph: typeof posthog) => {
        window.posthog = ph
        ph.identify(window.location.hostname)
      },
    })
  } catch (error) {
    console.warn('Failed to initialize PostHog:', error)
  }
}

// Posthog Functions
function capture(
  event: string,
  options: CaptureOptions = { data: { user: '' } },
) {
  if (!isTelemetryEnabled()) return
  if (window.posthog) {
    window.posthog.capture(`crm_${event}`, options)
  }
}

function startRecording() {
}

function stopRecording() {
}

// Posthog Plugin
function posthogPlugin(app: any) {
  app.config.globalProperties.posthog = posthog
  // Only fetch settings if PostHog is available
  if (typeof window.posthog !== 'undefined') {
    posthogSettings.fetch()
  }
}

export {
  posthog,
  posthogSettings,
  posthogPlugin,
  capture,
  startRecording,
  stopRecording,
}
