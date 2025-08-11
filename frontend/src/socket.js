import { io } from 'socket.io-client'
import { getCachedListResource } from 'frappe-ui/src/resources/listResource'
import { getCachedResource } from 'frappe-ui/src/resources/resources'

// Default socketio port
const DEFAULT_SOCKETIO_PORT = 9000

// Function to get socketio port with fallback
function getSocketioPort() {
  try {
    // Try to import the local config file first
    const config = require('../site_config.json')
    return config.socketio_port || DEFAULT_SOCKETIO_PORT
  } catch (error) {
    try {
      // Fallback to the original path
      const config = require('../../../../sites/common_site_config.json')
      return config.socketio_port || DEFAULT_SOCKETIO_PORT
    } catch (fallbackError) {
      console.warn('Could not load site config, using default socketio_port:', DEFAULT_SOCKETIO_PORT)
      return DEFAULT_SOCKETIO_PORT
    }
  }
}

export function initSocket() {
  let host = window.location.hostname
  let siteName = window.site_name
  let socketio_port = getSocketioPort()
  let port = window.location.port ? `:${socketio_port}` : ''
  let protocol = port ? 'http' : 'https'
  let url = `${protocol}://${host}${port}/${siteName}`

  let socket = io(url, {
    withCredentials: true,
    reconnectionAttempts: 5,
  })
  socket.on('refetch_resource', (data) => {
    if (data.cache_key) {
      let resource =
        getCachedResource(data.cache_key) ||
        getCachedListResource(data.cache_key)
      if (resource) {
        resource.reload()
      }
    }
  })
  return socket
}