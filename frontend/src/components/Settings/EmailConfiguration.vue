<template>
  <div class="flex h-full flex-col gap-6 p-8 text-ink-gray-8">
    <div class="flex justify-between">
      <div class="flex flex-col gap-1 w-9/12">
        <h2 class="flex gap-2 text-xl font-semibold leading-none h-5">
          {{ __('Email Configuration') }}
        </h2>
        <p class="text-p-base text-ink-gray-6">
          {{ __('Configure SMTP settings for sending invitation emails and other notifications') }}
        </p>
      </div>
    </div>

    <div class="flex-1 flex flex-col gap-8 overflow-y-auto">
      <!-- Current Configuration Status -->
      <div class="bg-white rounded-lg border border-gray-200 p-6">
        <div class="flex items-center justify-between mb-4">
          <h3 class="text-lg font-medium text-gray-900">
            {{ __('Current Configuration') }}
          </h3>
          <div class="flex gap-2">
            <Button
              :label="__('Refresh Status')"
              variant="outline"
              @click="loadEmailStatus"
              :loading="statusResource.loading"
            />
            <Button
              :label="__('Configure Default')"
              variant="solid"
              @click="configureDefaultEmail"
              :loading="configureEmailResource.loading"
            />
            <Button
              :label="__('Test Email')"
              variant="outline"
              @click="testEmail"
              :loading="testEmailResource.loading"
            />
            <Button
              :label="__('Test Invitation')"
              variant="outline"
              @click="testInvitationEmail"
              :loading="testInvitationResource.loading"
            />
          </div>
        </div>

        <div v-if="emailStatus" class="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
          <div>
            <label class="block text-xs text-ink-gray-5 mb-1.5">
              {{ __('SMTP Server') }}
            </label>
            <div class="p-3 bg-gray-50 rounded border">
              {{ emailStatus.smtp_config?.smtp_server || 'Not configured' }}
            </div>
          </div>
          <div>
            <label class="block text-xs text-ink-gray-5 mb-1.5">
              {{ __('SMTP Port') }}
            </label>
            <div class="p-3 bg-gray-50 rounded border">
              {{ emailStatus.smtp_config?.smtp_port || 'Not configured' }}
              <span v-if="emailStatus.smtp_config?.use_ssl_for_outgoing" class="text-xs text-gray-500 ml-1">(SSL)</span>
            </div>
          </div>
          <div>
            <label class="block text-xs text-ink-gray-5 mb-1.5">
              {{ __('Email Address') }}
            </label>
            <div class="p-3 bg-gray-50 rounded border">
              {{ emailStatus.smtp_config?.email_id || 'Not configured' }}
            </div>
          </div>
          <div>
            <label class="block text-xs text-ink-gray-5 mb-1.5">
              {{ __('Status') }}
            </label>
            <div class="p-3 rounded border" :class="emailStatus.smtp_configured ? 'bg-green-50 border-green-200' : 'bg-red-50 border-red-200'">
              <span :class="emailStatus.smtp_configured ? 'text-green-700' : 'text-red-700'">
                {{ emailStatus.smtp_configured ? 'Configured' : 'Not Configured' }}
              </span>
            </div>
          </div>
        </div>

        <!-- Status Indicators -->
        <div class="mt-4 grid grid-cols-1 md:grid-cols-3 gap-4">
          <div class="flex items-center p-3 bg-gray-50 rounded border">
            <div class="flex-shrink-0">
              <svg class="h-5 w-5" :class="emailStatus?.email_template_exists ? 'text-green-500' : 'text-red-500'" viewBox="0 0 20 20" fill="currentColor">
                <path fill-rule="evenodd" d="M4 4a2 2 0 012-2h4.586A2 2 0 0112 2.586L15.414 6A2 2 0 0116 7.414V16a2 2 0 01-2 2H6a2 2 0 01-2-2V4zm2 6a1 1 0 011-1h6a1 1 0 110 2H7a1 1 0 01-1-1zm1 3a1 1 0 100 2h6a1 1 0 100-2H7z" clip-rule="evenodd" />
              </svg>
            </div>
            <div class="ml-3">
              <p class="text-sm font-medium text-gray-900">Email Template</p>
              <p class="text-xs text-gray-500">{{ emailStatus?.email_template_exists ? 'Available' : 'Missing' }}</p>
            </div>
          </div>

          <div class="flex items-center p-3 bg-gray-50 rounded border">
            <div class="flex-shrink-0">
              <svg class="h-5 w-5" :class="emailStatus?.email_queue_count > 0 ? 'text-blue-500' : 'text-gray-400'" viewBox="0 0 20 20" fill="currentColor">
                <path d="M2.003 5.884L10 9.882l7.997-3.998A2 2 0 0016 4H4a2 2 0 00-1.997 1.884z" />
                <path d="M18 8.118l-8 4-8-4V14a2 2 0 002 2h12a2 2 0 002-2V8.118z" />
              </svg>
            </div>
            <div class="ml-3">
              <p class="text-sm font-medium text-gray-900">Email Queue</p>
              <p class="text-xs text-gray-500">{{ emailStatus?.email_queue_count || 0 }} emails</p>
            </div>
          </div>

          <div class="flex items-center p-3 bg-gray-50 rounded border">
            <div class="flex-shrink-0">
              <svg class="h-5 w-5" :class="emailStatus?.invitation_count > 0 ? 'text-purple-500' : 'text-gray-400'" viewBox="0 0 20 20" fill="currentColor">
                <path d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
            <div class="ml-3">
              <p class="text-sm font-medium text-gray-900">Recent Invitations</p>
              <p class="text-xs text-gray-500">{{ emailStatus?.invitation_count || 0 }} invitations</p>
            </div>
          </div>
        </div>
      </div>

      <!-- Custom SMTP Configuration -->
      <div class="bg-white rounded-lg border border-gray-200 p-6">
        <div class="flex items-center justify-between mb-4">
          <h3 class="text-lg font-medium text-gray-900">
            {{ __('Custom SMTP Configuration') }}
          </h3>
          <Button
            :label="__('Validate & Configure')"
            variant="solid"
            @click="configureCustomSMTP"
            :loading="customSmtpResource.loading"
          />
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label class="block text-xs text-ink-gray-5 mb-1.5">
              {{ __('SMTP Server') }}
            </label>
            <input
              v-model="customSmtp.smtp_server"
              type="text"
              class="w-full p-3 border border-gray-300 rounded focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
              placeholder="smtp.gmail.com"
            />
          </div>
          <div>
            <label class="block text-xs text-ink-gray-5 mb-1.5">
              {{ __('SMTP Port') }}
            </label>
            <input
              v-model="customSmtp.smtp_port"
              type="number"
              class="w-full p-3 border border-gray-300 rounded focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
              placeholder="587"
            />
          </div>
          <div>
            <label class="block text-xs text-ink-gray-5 mb-1.5">
              {{ __('Email Address') }}
            </label>
            <input
              v-model="customSmtp.email_id"
              type="email"
              class="w-full p-3 border border-gray-300 rounded focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
              placeholder="your-email@domain.com"
            />
          </div>
          <div>
            <label class="block text-xs text-ink-gray-5 mb-1.5">
              {{ __('Password') }}
            </label>
            <input
              v-model="customSmtp.password"
              type="password"
              class="w-full p-3 border border-gray-300 rounded focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
              placeholder="Your email password"
            />
          </div>
        </div>

        <div class="mt-4 grid grid-cols-1 md:grid-cols-3 gap-4">
          <label class="flex items-center">
            <input
              v-model="customSmtp.use_ssl_for_outgoing"
              type="checkbox"
              class="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
            />
            <span class="ml-2 text-sm text-gray-700">{{ __('Use SSL') }}</span>
          </label>
          <label class="flex items-center">
            <input
              v-model="customSmtp.use_tls"
              type="checkbox"
              class="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
            />
            <span class="ml-2 text-sm text-gray-700">{{ __('Use TLS') }}</span>
          </label>
          <label class="flex items-center">
            <input
              v-model="customSmtp.validate_ssl_certificate"
              type="checkbox"
              class="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
            />
            <span class="ml-2 text-sm text-gray-700">{{ __('Validate SSL Certificate') }}</span>
          </label>
        </div>

        <div class="mt-4">
          <label class="block text-xs text-ink-gray-5 mb-1.5">
            {{ __('Domain (Optional)') }}
          </label>
          <input
            v-model="customSmtp.domain"
            type="text"
            class="w-full p-3 border border-gray-300 rounded focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            placeholder="yourdomain.com"
          />
        </div>
      </div>

      <!-- Quick Configuration Presets -->
      <div class="bg-white rounded-lg border border-gray-200 p-6">
        <h3 class="text-lg font-medium text-gray-900 mb-4">
          {{ __('Quick Configuration Presets') }}
        </h3>
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <button
            @click="applyPreset('gmail')"
            class="p-4 border border-gray-200 rounded-lg hover:border-blue-300 hover:bg-blue-50 transition-colors"
          >
            <div class="flex items-center">
              <img src="/src/images/gmail.png" alt="Gmail" class="w-8 h-8 mr-3" />
              <div>
                <h4 class="font-medium text-gray-900">Gmail</h4>
                <p class="text-xs text-gray-500">smtp.gmail.com:587</p>
              </div>
            </div>
          </button>

          <button
            @click="applyPreset('outlook')"
            class="p-4 border border-gray-200 rounded-lg hover:border-blue-300 hover:bg-blue-50 transition-colors"
          >
            <div class="flex items-center">
              <img src="/src/images/outlook.png" alt="Outlook" class="w-8 h-8 mr-3" />
              <div>
                <h4 class="font-medium text-gray-900">Outlook</h4>
                <p class="text-xs text-gray-500">smtp-mail.outlook.com:587</p>
              </div>
            </div>
          </button>

          <button
            @click="applyPreset('yahoo')"
            class="p-4 border border-gray-200 rounded-lg hover:border-blue-300 hover:bg-blue-50 transition-colors"
          >
            <div class="flex items-center">
              <div class="w-8 h-8 bg-purple-500 rounded mr-3 flex items-center justify-center">
                <span class="text-white text-xs font-bold">Y</span>
              </div>
              <div>
                <h4 class="font-medium text-gray-900">Yahoo</h4>
                <p class="text-xs text-gray-500">smtp.mail.yahoo.com:587</p>
              </div>
            </div>
          </button>
        </div>
      </div>

      <!-- Status Messages -->
      <div v-if="statusMessage" class="mt-4">
        <div 
          :class="[
            'p-4 rounded-lg',
            statusMessage.type === 'success' 
              ? 'bg-green-50 text-green-800 border border-green-200' 
              : 'bg-red-50 text-red-800 border border-red-200'
          ]"
        >
          <div class="flex">
            <div class="flex-shrink-0">
              <svg 
                v-if="statusMessage.type === 'success'"
                class="h-5 w-5 text-green-400" 
                viewBox="0 0 20 20" 
                fill="currentColor"
              >
                <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" />
              </svg>
              <svg 
                v-else
                class="h-5 w-5 text-red-400" 
                viewBox="0 0 20 20" 
                fill="currentColor"
              >
                <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clip-rule="evenodd" />
              </svg>
            </div>
            <div class="ml-3">
              <p class="text-sm font-medium">
                {{ statusMessage.message }}
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { createResource } from 'frappe-ui'
import { Button } from 'frappe-ui'

const statusMessage = ref(null)
const emailStatus = ref(null)

// Custom SMTP configuration
const customSmtp = ref({
  smtp_server: '',
  smtp_port: 587,
  email_id: '',
  password: '',
  use_ssl_for_outgoing: false,
  use_tls: true,
  validate_ssl_certificate: true,
  domain: ''
})

// Load email status
const statusResource = createResource({
  url: 'crm.api.get_email_status',
  onSuccess(data) {
    if (data.success) {
      emailStatus.value = data.email_status
    }
  },
  onError(err) {
    statusMessage.value = {
      type: 'error',
      message: err?.messages?.[0] || 'Failed to load email status'
    }
    setTimeout(() => {
      statusMessage.value = null
    }, 5000)
  }
})

// Configure default email settings
const configureEmailResource = createResource({
  url: 'crm.api.configure_email_settings',
  onSuccess(data) {
    if (data.success) {
      statusMessage.value = {
        type: 'success',
        message: data.message
      }
      loadEmailStatus()
    } else {
      statusMessage.value = {
        type: 'error',
        message: data.message
      }
    }
    setTimeout(() => {
      statusMessage.value = null
    }, 5000)
  },
  onError(err) {
    statusMessage.value = {
      type: 'error',
      message: err?.messages?.[0] || 'Failed to configure email settings'
    }
    setTimeout(() => {
      statusMessage.value = null
    }, 5000)
  }
})

// Test email configuration
const testEmailResource = createResource({
  url: 'crm.api.test_email_configuration',
  onSuccess(data) {
    if (data.success) {
      statusMessage.value = {
        type: 'success',
        message: data.message
      }
    } else {
      statusMessage.value = {
        type: 'error',
        message: data.message
      }
    }
    setTimeout(() => {
      statusMessage.value = null
    }, 5000)
  },
  onError(err) {
    statusMessage.value = {
      type: 'error',
      message: err?.messages?.[0] || 'Failed to send test email'
    }
    setTimeout(() => {
      statusMessage.value = null
    }, 5000)
  }
})

// Test invitation email
const testInvitationResource = createResource({
  url: 'crm.api.test_invitation_email_sending',
  onSuccess(data) {
    if (data.success) {
      statusMessage.value = {
        type: 'success',
        message: data.message
      }
    } else {
      statusMessage.value = {
        type: 'error',
        message: data.message
      }
    }
    setTimeout(() => {
      statusMessage.value = null
    }, 5000)
  },
  onError(err) {
    statusMessage.value = {
      type: 'error',
      message: err?.messages?.[0] || 'Failed to send test invitation email'
    }
    setTimeout(() => {
      statusMessage.value = null
    }, 5000)
  }
})

// Configure custom SMTP
const customSmtpResource = createResource({
  url: 'crm.api.configure_custom_smtp',
  makeParams() {
    return {
      smtp_config: JSON.stringify(customSmtp.value)
    }
  },
  onSuccess(data) {
    if (data.success) {
      statusMessage.value = {
        type: 'success',
        message: data.message
      }
      loadEmailStatus()
    } else {
      statusMessage.value = {
        type: 'error',
        message: data.message
      }
    }
    setTimeout(() => {
      statusMessage.value = null
    }, 5000)
  },
  onError(err) {
    statusMessage.value = {
      type: 'error',
      message: err?.messages?.[0] || 'Failed to configure custom SMTP'
    }
    setTimeout(() => {
      statusMessage.value = null
    }, 5000)
  }
})

const loadEmailStatus = () => {
  statusResource.submit()
}

const configureDefaultEmail = () => {
  configureEmailResource.submit()
}

const testEmail = () => {
  testEmailResource.submit()
}

const testInvitationEmail = () => {
  testInvitationResource.submit()
}

const configureCustomSMTP = () => {
  // Validate required fields
  if (!customSmtp.value.smtp_server || !customSmtp.value.email_id || !customSmtp.value.password) {
    statusMessage.value = {
      type: 'error',
      message: 'Please fill in all required fields (SMTP Server, Email Address, and Password)'
    }
    setTimeout(() => {
      statusMessage.value = null
    }, 5000)
    return
  }
  
  customSmtpResource.submit()
}

const applyPreset = (preset) => {
  const presets = {
    gmail: {
      smtp_server: 'smtp.gmail.com',
      smtp_port: 587,
      use_ssl_for_outgoing: false,
      use_tls: true,
      validate_ssl_certificate: true
    },
    outlook: {
      smtp_server: 'smtp-mail.outlook.com',
      smtp_port: 587,
      use_ssl_for_outgoing: false,
      use_tls: true,
      validate_ssl_certificate: true
    },
    yahoo: {
      smtp_server: 'smtp.mail.yahoo.com',
      smtp_port: 587,
      use_ssl_for_outgoing: false,
      use_tls: true,
      validate_ssl_certificate: true
    }
  }
  
  const selectedPreset = presets[preset]
  if (selectedPreset) {
    customSmtp.value = {
      ...customSmtp.value,
      ...selectedPreset
    }
    
    statusMessage.value = {
      type: 'success',
      message: `${preset.charAt(0).toUpperCase() + preset.slice(1)} preset applied. Please fill in your email and password.`
    }
    setTimeout(() => {
      statusMessage.value = null
    }, 3000)
  }
}

onMounted(() => {
  // Load initial email status
  loadEmailStatus()
})
</script>
