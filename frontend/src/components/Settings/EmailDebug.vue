<template>
  <div class="flex h-full flex-col gap-6 p-8 text-ink-gray-8">
    <div class="flex justify-between">
      <div class="flex flex-col gap-1 w-9/12">
        <h2 class="flex gap-2 text-xl font-semibold leading-none h-5">
          {{ __('Email Debug & Troubleshooting') }}
        </h2>
        <p class="text-p-base text-ink-gray-6">
          {{ __('Debug email issues, check queue status, and troubleshoot SMTP problems') }}
        </p>
      </div>
    </div>

    <div class="flex-1 flex flex-col gap-8 overflow-y-auto">
      <!-- Debug Actions -->
      <div class="bg-white rounded-lg border border-gray-200 p-6">
        <div class="flex items-center justify-between mb-4">
          <h3 class="text-lg font-medium text-gray-900">
            {{ __('Debug Actions') }}
          </h3>
          <div class="flex gap-2">
            <Button
              :label="__('Force Configuration')"
              variant="solid"
              @click="forceEmailConfiguration"
              :loading="forceConfigResource.loading"
            />
            <Button
              :label="__('Test Connection')"
              variant="outline"
              @click="testEmailConfiguration"
              :loading="testEmailResource.loading"
            />
            <Button
              :label="__('Check Queue')"
              variant="outline"
              @click="checkEmailQueue"
              :loading="checkQueueResource.loading"
            />
            <Button
              :label="__('Resend Failed')"
              variant="outline"
              @click="resendFailedEmails"
              :loading="resendEmailsResource.loading"
            />
          </div>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
          <div>
            <label class="block text-xs text-ink-gray-5 mb-1.5">
              {{ __('Last Debug Run') }}
            </label>
            <div class="p-3 bg-gray-50 rounded border">
              {{ debugResults?.last_run || 'Never' }}
            </div>
          </div>
          <div>
            <label class="block text-xs text-ink-gray-5 mb-1.5">
              {{ __('Configuration Status') }}
            </label>
            <div class="p-3 rounded border" :class="debugResults?.config_success ? 'bg-green-50 border-green-200' : 'bg-red-50 border-red-200'">
              <span :class="debugResults?.config_success ? 'text-green-700' : 'text-red-700'">
                {{ debugResults?.config_success ? 'Success' : 'Failed' }}
              </span>
            </div>
          </div>
        </div>
      </div>

      <!-- Email Status Overview -->
      <div v-if="emailStatus" class="bg-white rounded-lg border border-gray-200 p-6">
        <h3 class="text-lg font-medium text-gray-900 mb-4">
          {{ __('Email System Status') }}
        </h3>
        
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <div class="p-4 bg-gray-50 rounded-lg">
            <div class="flex items-center">
              <div class="flex-shrink-0">
                <svg class="h-6 w-6" :class="emailStatus.smtp_configured ? 'text-green-500' : 'text-red-500'" viewBox="0 0 20 20" fill="currentColor">
                  <path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clip-rule="evenodd" />
                </svg>
              </div>
              <div class="ml-3">
                <p class="text-sm font-medium text-gray-900">SMTP Configuration</p>
                <p class="text-xs text-gray-500">{{ emailStatus.smtp_configured ? 'Active' : 'Inactive' }}</p>
              </div>
            </div>
          </div>

          <div class="p-4 bg-gray-50 rounded-lg">
            <div class="flex items-center">
              <div class="flex-shrink-0">
                <svg class="h-6 w-6" :class="emailStatus.email_template_exists ? 'text-green-500' : 'text-red-500'" viewBox="0 0 20 20" fill="currentColor">
                  <path fill-rule="evenodd" d="M4 4a2 2 0 012-2h4.586A2 2 0 0112 2.586L15.414 6A2 2 0 0116 7.414V16a2 2 0 01-2 2H6a2 2 0 01-2-2V4zm2 6a1 1 0 011-1h6a1 1 0 110 2H7a1 1 0 01-1-1zm1 3a1 1 0 100 2h6a1 1 0 100-2H7z" clip-rule="evenodd" />
                </svg>
              </div>
              <div class="ml-3">
                <p class="text-sm font-medium text-gray-900">Email Template</p>
                <p class="text-xs text-gray-500">{{ emailStatus.email_template_exists ? 'Available' : 'Missing' }}</p>
              </div>
            </div>
          </div>

          <div class="p-4 bg-gray-50 rounded-lg">
            <div class="flex items-center">
              <div class="flex-shrink-0">
                <svg class="h-6 w-6" :class="emailStatus.email_queue_count > 0 ? 'text-blue-500' : 'text-gray-400'" viewBox="0 0 20 20" fill="currentColor">
                  <path d="M2.003 5.884L10 9.882l7.997-3.998A2 2 0 0016 4H4a2 2 0 00-1.997 1.884z" />
                  <path d="M18 8.118l-8 4-8-4V14a2 2 0 002 2h12a2 2 0 002-2V8.118z" />
                </svg>
              </div>
              <div class="ml-3">
                <p class="text-sm font-medium text-gray-900">Email Queue</p>
                <p class="text-xs text-gray-500">{{ emailStatus.email_queue_count || 0 }} emails</p>
              </div>
            </div>
          </div>

          <div class="p-4 bg-gray-50 rounded-lg">
            <div class="flex items-center">
              <div class="flex-shrink-0">
                <svg class="h-6 w-6" :class="emailStatus.invitation_count > 0 ? 'text-purple-500' : 'text-gray-400'" viewBox="0 0 20 20" fill="currentColor">
                  <path d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
              <div class="ml-3">
                <p class="text-sm font-medium text-gray-900">Recent Invitations</p>
                <p class="text-xs text-gray-500">{{ emailStatus.invitation_count || 0 }} invitations</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- SMTP Configuration Details -->
      <div v-if="emailStatus?.smtp_config" class="bg-white rounded-lg border border-gray-200 p-6">
        <h3 class="text-lg font-medium text-gray-900 mb-4">
          {{ __('SMTP Configuration Details') }}
        </h3>
        
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
          <div>
            <label class="block text-xs text-ink-gray-5 mb-1.5">
              {{ __('SMTP Server') }}
            </label>
            <div class="p-3 bg-gray-50 rounded border">
              {{ emailStatus.smtp_config.smtp_server }}
            </div>
          </div>
          <div>
            <label class="block text-xs text-ink-gray-5 mb-1.5">
              {{ __('SMTP Port') }}
            </label>
            <div class="p-3 bg-gray-50 rounded border">
              {{ emailStatus.smtp_config.smtp_port }}
              <span v-if="emailStatus.smtp_config.use_ssl_for_outgoing" class="text-xs text-gray-500 ml-1">(SSL)</span>
              <span v-if="emailStatus.smtp_config.use_tls" class="text-xs text-gray-500 ml-1">(TLS)</span>
            </div>
          </div>
          <div>
            <label class="block text-xs text-ink-gray-5 mb-1.5">
              {{ __('Email Address') }}
            </label>
            <div class="p-3 bg-gray-50 rounded border">
              {{ emailStatus.smtp_config.email_id }}
            </div>
          </div>
          <div>
            <label class="block text-xs text-ink-gray-5 mb-1.5">
              {{ __('Domain') }}
            </label>
            <div class="p-3 bg-gray-50 rounded border">
              {{ emailStatus.smtp_config.domain || 'Not set' }}
            </div>
          </div>
        </div>

        <div class="mt-4 grid grid-cols-1 md:grid-cols-3 gap-4">
          <div class="flex items-center p-3 bg-gray-50 rounded border">
            <div class="flex-shrink-0">
              <svg class="h-5 w-5" :class="emailStatus.smtp_config.use_ssl_for_outgoing ? 'text-green-500' : 'text-gray-400'" viewBox="0 0 20 20" fill="currentColor">
                <path fill-rule="evenodd" d="M5 9V7a5 5 0 0110 0v2a2 2 0 012 2v5a2 2 0 01-2 2H5a2 2 0 01-2-2v-5a2 2 0 012-2zm8-2v2H7V7a3 3 0 016 0z" clip-rule="evenodd" />
              </svg>
            </div>
            <div class="ml-3">
              <p class="text-sm font-medium text-gray-900">SSL</p>
              <p class="text-xs text-gray-500">{{ emailStatus.smtp_config.use_ssl_for_outgoing ? 'Enabled' : 'Disabled' }}</p>
            </div>
          </div>

          <div class="flex items-center p-3 bg-gray-50 rounded border">
            <div class="flex-shrink-0">
              <svg class="h-5 w-5" :class="emailStatus.smtp_config.use_tls ? 'text-green-500' : 'text-gray-400'" viewBox="0 0 20 20" fill="currentColor">
                <path fill-rule="evenodd" d="M5 9V7a5 5 0 0110 0v2a2 2 0 012 2v5a2 2 0 01-2 2H5a2 2 0 01-2-2v-5a2 2 0 012-2zm8-2v2H7V7a3 3 0 016 0z" clip-rule="evenodd" />
              </svg>
            </div>
            <div class="ml-3">
              <p class="text-sm font-medium text-gray-900">TLS</p>
              <p class="text-xs text-gray-500">{{ emailStatus.smtp_config.use_tls ? 'Enabled' : 'Disabled' }}</p>
            </div>
          </div>

          <div class="flex items-center p-3 bg-gray-50 rounded border">
            <div class="flex-shrink-0">
              <svg class="h-5 w-5" :class="emailStatus.smtp_config.default_outgoing ? 'text-green-500' : 'text-gray-400'" viewBox="0 0 20 20" fill="currentColor">
                <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" />
              </svg>
            </div>
            <div class="ml-3">
              <p class="text-sm font-medium text-gray-900">Default Outgoing</p>
              <p class="text-xs text-gray-500">{{ emailStatus.smtp_config.default_outgoing ? 'Yes' : 'No' }}</p>
            </div>
          </div>
        </div>
      </div>

      <!-- Email Queue -->
      <div v-if="emailQueue.length > 0" class="bg-white rounded-lg border border-gray-200 p-6">
        <h3 class="text-lg font-medium text-gray-900 mb-4">
          {{ __('Email Queue') }} ({{ emailQueue.length }})
        </h3>
        
        <div class="overflow-x-auto">
          <table class="min-w-full divide-y divide-gray-200">
            <thead class="bg-gray-50">
              <tr>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  {{ __('Recipient') }}
                </th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  {{ __('Status') }}
                </th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  {{ __('Created') }}
                </th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  {{ __('Error') }}
                </th>
              </tr>
            </thead>
            <tbody class="bg-white divide-y divide-gray-200">
              <tr v-for="email in emailQueue" :key="email.name">
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                  {{ email.recipients }}
                </td>
                <td class="px-6 py-4 whitespace-nowrap">
                  <span 
                    class="inline-flex px-2 py-1 text-xs font-semibold rounded-full"
                    :class="{
                      'bg-green-100 text-green-800': email.status === 'Sent',
                      'bg-yellow-100 text-yellow-800': email.status === 'Not Sent',
                      'bg-red-100 text-red-800': email.status === 'Error'
                    }"
                  >
                    {{ email.status }}
                  </span>
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                  {{ formatDate(email.creation) }}
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                  {{ email.error || '-' }}
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Recent Invitations -->
      <div v-if="recentInvitations.length > 0" class="bg-white rounded-lg border border-gray-200 p-6">
        <h3 class="text-lg font-medium text-gray-900 mb-4">
          {{ __('Recent Invitations') }} ({{ recentInvitations.length }})
        </h3>
        
        <div class="overflow-x-auto">
          <table class="min-w-full divide-y divide-gray-200">
            <thead class="bg-gray-50">
              <tr>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  {{ __('Email') }}
                </th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  {{ __('Role') }}
                </th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  {{ __('Status') }}
                </th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  {{ __('Email Sent') }}
                </th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  {{ __('Created') }}
                </th>
              </tr>
            </thead>
            <tbody class="bg-white divide-y divide-gray-200">
              <tr v-for="invitation in recentInvitations" :key="invitation.name">
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                  {{ invitation.email }}
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                  {{ invitation.role }}
                </td>
                <td class="px-6 py-4 whitespace-nowrap">
                  <span 
                    class="inline-flex px-2 py-1 text-xs font-semibold rounded-full"
                    :class="{
                      'bg-green-100 text-green-800': invitation.status === 'Accepted',
                      'bg-yellow-100 text-yellow-800': invitation.status === 'Pending',
                      'bg-red-100 text-red-800': invitation.status === 'Expired'
                    }"
                  >
                    {{ invitation.status }}
                  </span>
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                  {{ invitation.email_sent_at ? formatDate(invitation.email_sent_at) : 'Not sent' }}
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                  {{ formatDate(invitation.creation) }}
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Debug Results -->
      <div v-if="debugResults" class="bg-white rounded-lg border border-gray-200 p-6">
        <h3 class="text-lg font-medium text-gray-900 mb-4">
          {{ __('Debug Results') }}
        </h3>
        
        <div class="space-y-4">
          <div class="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
            <div>
              <p class="text-sm font-medium text-gray-900">Configuration Test</p>
              <p class="text-xs text-gray-500">{{ debugResults.test_message }}</p>
            </div>
            <div>
              <span 
                class="inline-flex px-2 py-1 text-xs font-semibold rounded-full"
                :class="debugResults.test_success ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'"
              >
                {{ debugResults.test_success ? 'Passed' : 'Failed' }}
              </span>
            </div>
          </div>

          <div class="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
            <div>
              <p class="text-sm font-medium text-gray-900">Failed Emails Reset</p>
              <p class="text-xs text-gray-500">{{ debugResults.failed_emails_reset || 0 }} emails reset for resending</p>
            </div>
            <div>
              <span class="inline-flex px-2 py-1 text-xs font-semibold rounded-full bg-blue-100 text-blue-800">
                {{ debugResults.failed_emails_reset || 0 }}
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Status Messages -->
    <div v-if="statusMessage" class="fixed bottom-4 right-4 p-4 rounded-lg shadow-lg" 
         :class="statusMessage.type === 'success' ? 'bg-green-500 text-white' : 'bg-red-500 text-white'">
      {{ statusMessage.message }}
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { createResource } from 'frappe-ui'
import { Button } from 'frappe-ui'

const statusMessage = ref(null)
const emailStatus = ref({})
const debugResults = ref(null)
const emailQueue = ref([])
const recentInvitations = ref([])

// Resources
const forceConfigResource = createResource({
  url: 'crm.api.force_email_configuration',
  onSuccess(data) {
    statusMessage.value = {
      type: data.success ? 'success' : 'error',
      message: data.message
    }
    setTimeout(() => { statusMessage.value = null }, 5000)
    loadEmailStatus()
  },
  onError(err) {
    statusMessage.value = {
      type: 'error',
      message: err?.messages?.[0] || 'Failed to force email configuration'
    }
    setTimeout(() => { statusMessage.value = null }, 5000)
  }
})

const testEmailResource = createResource({
  url: 'crm.api.test_email_configuration',
  onSuccess(data) {
    statusMessage.value = {
      type: data.success ? 'success' : 'error',
      message: data.message
    }
    setTimeout(() => { statusMessage.value = null }, 5000)
  },
  onError(err) {
    statusMessage.value = {
      type: 'error',
      message: err?.messages?.[0] || 'Failed to test email configuration'
    }
    setTimeout(() => { statusMessage.value = null }, 5000)
  }
})

const checkQueueResource = createResource({
  url: 'crm.api.check_email_queue',
  onSuccess(data) {
    if (data.success) {
      emailQueue.value = data.email_queue || []
    }
  },
  onError(err) {
    statusMessage.value = {
      type: 'error',
      message: err?.messages?.[0] || 'Failed to check email queue'
    }
    setTimeout(() => { statusMessage.value = null }, 5000)
  }
})

const resendEmailsResource = createResource({
  url: 'crm.api.resend_failed_emails',
  onSuccess(data) {
    statusMessage.value = {
      type: data.success ? 'success' : 'error',
      message: data.message
    }
    setTimeout(() => { statusMessage.value = null }, 5000)
    checkEmailQueue()
  },
  onError(err) {
    statusMessage.value = {
      type: 'error',
      message: err?.messages?.[0] || 'Failed to resend failed emails'
    }
    setTimeout(() => { statusMessage.value = null }, 5000)
  }
})

const debugSystemResource = createResource({
  url: 'crm.api.debug_email_system',
  onSuccess(data) {
    debugResults.value = data
    emailQueue.value = data.email_queue || []
    recentInvitations.value = data.email_status?.recent_invitations || []
    emailStatus.value = data.email_status || {}
  },
  onError(err) {
    statusMessage.value = {
      type: 'error',
      message: err?.messages?.[0] || 'Failed to debug email system'
    }
    setTimeout(() => { statusMessage.value = null }, 5000)
  }
})

// Functions
const forceEmailConfiguration = () => {
  forceConfigResource.submit()
}

const testEmailConfiguration = () => {
  testEmailResource.submit()
}

const checkEmailQueue = () => {
  checkQueueResource.submit()
}

const resendFailedEmails = () => {
  resendEmailsResource.submit()
}

const loadEmailStatus = () => {
  debugSystemResource.submit()
}

const formatDate = (dateString) => {
  if (!dateString) return '-'
  const date = new Date(dateString)
  return date.toLocaleString()
}

onMounted(() => {
  // Load initial data
  loadEmailStatus()
})
</script>
