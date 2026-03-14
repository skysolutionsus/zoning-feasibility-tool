import axios from 'axios'

const API_BASE = '/api'

export const PROJECT_TYPE_LABELS = {
  affordable_multifamily: 'Affordable Multifamily',
  market_rate_multifamily: 'Market-Rate Multifamily',
  mixed_use: 'Mixed Use',
  mixed_income: 'Mixed Income',
  single_family: 'Single Family',
  rehab: 'Rehabilitation',
}

export async function runFeasibility(params) {
  const { data } = await axios.post(`${API_BASE}/feasibility`, {
    address: params.address,
    project_type: params.projectType,
    unit_count: params.unitCount ? parseInt(params.unitCount) : null,
    ami_targeting: params.amiTargeting ? parseInt(params.amiTargeting) : null,
    notes: params.notes || null,
  })
  return data
}

export async function checkHealth() {
  const { data } = await axios.get(`${API_BASE}/feasibility/health`)
  return data
}
