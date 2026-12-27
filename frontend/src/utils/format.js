export const GOAL_LABELS = {
  friendship: 'Friendship',
  serious_relationship: 'Serious Relationship',
  casual_dating: 'Casual Dating',
  long_term_relationship: 'Long-term Relationship',
}

export const GENDER_LABELS = {
  woman: 'Woman',
  man: 'Man',
  non_binary: 'Non-binary',
  other: 'Other',
}

export function formatGoal(goal) {
  return GOAL_LABELS[goal] || 'Open to Connect'
}

export function formatGender(gender) {
  return GENDER_LABELS[gender] || gender || ''
}

export function initials(name) {
  if (!name) return '?'
  return name
    .trim()
    .split(/\s+/)
    .slice(0, 2)
    .map((p) => p[0]?.toUpperCase() || '')
    .join('')
}

const AVATAR_GRADIENTS = [
  'linear-gradient(135deg, #FF4D8D, #FF8A65)',
  'linear-gradient(135deg, #8057E5, #FF4D8D)',
  'linear-gradient(135deg, #6366F1, #A855F7)',
  'linear-gradient(135deg, #EC4899, #8B5CF6)',
  'linear-gradient(135deg, #F43F5E, #FB7185)',
  'linear-gradient(135deg, #7C3AED, #C084FC)',
]

export function avatarGradient(seed = '') {
  let hash = 0
  const s = String(seed)
  for (let i = 0; i < s.length; i++) {
    hash = s.charCodeAt(i) + ((hash << 5) - hash)
  }
  return AVATAR_GRADIENTS[Math.abs(hash) % AVATAR_GRADIENTS.length]
}

export function formatRelativeTime(isoString) {
  if (!isoString) return ''
  const date = new Date(isoString)
  if (Number.isNaN(date.getTime())) return ''
  const diffSec = Math.floor((Date.now() - date.getTime()) / 1000)
  if (diffSec < 60) return 'Just now'
  if (diffSec < 3600) return `${Math.floor(diffSec / 60)}m ago`
  if (diffSec < 86400) return `${Math.floor(diffSec / 3600)}h ago`
  if (diffSec < 604800) return `${Math.floor(diffSec / 86400)}d ago`
  return date.toLocaleDateString()
}

export function formatMessageTime(isoString) {
  if (!isoString) return ''
  const date = new Date(isoString)
  if (Number.isNaN(date.getTime())) return ''
  return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
}

export function apiError(err, fallback = 'Something went wrong. Please try again.') {
  return err?.response?.data?.error || err?.message || fallback
}
