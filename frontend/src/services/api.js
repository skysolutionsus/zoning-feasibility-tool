import axios from 'axios'

const API_BASE = '/api'

// Attach JWT token to every request
axios.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

// On 401, clear token and reload to show login screen
axios.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err?.response?.status === 401) {
      localStorage.removeItem('token')
      window.location.reload()
    }
    return Promise.reject(err)
  }
)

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
    demo: params.demo === true,
  })
  return data
}

export async function checkHealth() {
  const { data } = await axios.get(`${API_BASE}/feasibility/health`)
  return data
}

export async function runComparison(params) {
  const { data } = await axios.post(`${API_BASE}/compare`, {
    project_type: params.projectType || 'affordable_multifamily',
    unit_count: params.unitCount ? parseInt(params.unitCount) : 50,
    ami_targeting: params.amiTargeting ? parseInt(params.amiTargeting) : 60,
    lot_size_sqft: params.lotSizeSqft ? parseFloat(params.lotSizeSqft) : 43560,
    jurisdictions: params.jurisdictions || ['DC', 'Chicago', 'Denver'],
  })
  return data
}

export async function runSimulation(params) {
  const { data } = await axios.post(`${API_BASE}/simulate`, {
    jurisdiction: params.jurisdiction,
    what_if: params.whatIf,
    lot_size_sqft: params.lotSizeSqft ? parseFloat(params.lotSizeSqft) : 43560,
  })
  return data
}

export async function refreshJurisdiction(city) {
  const { data } = await axios.post(`${API_BASE}/jurisdictions/${city}/refresh`)
  return data
}

export async function fetchCities() {
  const { data } = await axios.get(`${API_BASE}/cities`)
  return data.cities
}
