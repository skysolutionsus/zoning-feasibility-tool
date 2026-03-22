import React, { useState, useCallback } from 'react'
import AddressForm from './components/AddressForm'
import FeasibilityReport from './components/FeasibilityReport'
import MapView from './components/MapView'
import LoadingScreen from './components/LoadingScreen'
import LoginScreen from './components/LoginScreen'
import Dashboard from './components/Dashboard'
import { runFeasibility } from './services/api'

export default function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(!!localStorage.getItem('token'))
  const [activeTab, setActiveTab] = useState('intelligence')  // 'intelligence' | 'parcel'
  const [report, setReport] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [formParams, setFormParams] = useState(null)

  const handleLogout = () => {
    localStorage.removeItem('token')
    setIsAuthenticated(false)
    setReport(null)
    setError(null)
    setFormParams(null)
  }

  const handleSubmit = useCallback(async (params) => {
    setLoading(true)
    setError(null)
    setReport(null)
    setFormParams(params)
    try {
      const data = await runFeasibility(params)
      setReport(data)
    } catch (err) {
      const msg = err?.response?.data?.detail || err?.message || 'An unexpected error occurred.'
      setError(msg)
    } finally {
      setLoading(false)
    }
  }, [])

  const handleReset = () => {
    setReport(null)
    setError(null)
    setFormParams(null)
  }

  if (!isAuthenticated) {
    return <LoginScreen onLogin={() => setIsAuthenticated(true)} />
  }

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      {/* Header */}
      <header className="bg-brand-navy text-white shadow-lg no-print">
        <div className="max-w-7xl mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center gap-6">
            <img src="/logo-full.webp" alt="Sky Solutions" className="h-10 w-auto mr-2" />
            <div>
              <h1 className="text-xl font-bold leading-tight">Zoning & Federal Program Feasibility Co-Pilot</h1>
              <p className="text-xs text-blue-200">AI-Powered Housing Regulatory Intelligence</p>
            </div>
          </div>
          <div className="flex items-center gap-3">
            {formParams?.demo && (
              <span className="px-2.5 py-1 rounded-full text-xs font-bold bg-amber-400 text-amber-900 uppercase tracking-wide">
                Demo Mode
              </span>
            )}
            <p className="text-xs text-blue-300 hidden sm:block">Federal AI Hackathon — March 2026</p>
            <button
              onClick={handleLogout}
              className="flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-blue-200 hover:text-white border border-blue-400 hover:border-white rounded-lg transition-colors"
            >
              <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1" />
              </svg>
              Sign Out
            </button>
          </div>
        </div>
      </header>

      <main className="flex-1 max-w-7xl mx-auto w-full px-4 py-6">
        {/* Tab navigation */}
        <div className="flex gap-1 mb-6 bg-white border border-slate-200 rounded-xl p-1 w-fit no-print">
          <button
            onClick={() => setActiveTab('intelligence')}
            className={`px-5 py-2 rounded-lg text-sm font-semibold transition-colors ${
              activeTab === 'intelligence'
                ? 'bg-brand-blue text-white shadow-sm'
                : 'text-gray-600 hover:text-gray-900 hover:bg-gray-50'
            }`}
          >
            📊 Regulatory Intelligence
          </button>
          <button
            onClick={() => setActiveTab('parcel')}
            className={`px-5 py-2 rounded-lg text-sm font-semibold transition-colors ${
              activeTab === 'parcel'
                ? 'bg-brand-blue text-white shadow-sm'
                : 'text-gray-600 hover:text-gray-900 hover:bg-gray-50'
            }`}
          >
            📍 Parcel Analysis
          </button>
        </div>

        {/* Regulatory Intelligence tab */}
        {activeTab === 'intelligence' && <Dashboard />}

        {/* Parcel Analysis tab */}
        {activeTab === 'parcel' && !report && !loading && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Left: Form */}
            <div>
              <AddressForm onSubmit={handleSubmit} loading={loading} error={error} />
              {/* Demo scenarios */}
              <div className="mt-4 p-4 bg-brand-light border border-blue-200 rounded-xl">
                <p className="text-xs font-semibold text-brand-navy mb-2 uppercase tracking-wide">
                  Demo Scenarios
                </p>
                <div className="space-y-2">
                  {DEMO_SCENARIOS.map((s) => (
                    <button
                      key={s.address}
                      onClick={() => handleSubmit({ address: s.address, projectType: s.type, unitCount: s.units, amiTargeting: s.ami, demo: true })}
                      className="w-full text-left px-3 py-2 rounded-lg text-xs bg-white border border-blue-100 hover:border-brand-blue hover:bg-blue-50 transition-colors group"
                    >
                      <span className={`inline-block w-2 h-2 rounded-full mr-2 ${s.color}`}></span>
                      <span className="font-medium text-gray-700">{s.label}:</span>{' '}
                      <span className="text-gray-500">{s.address}</span>
                    </button>
                  ))}
                </div>
              </div>
            </div>
            {/* Right: Map placeholder */}
            <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
              <div className="h-96 lg:h-full min-h-80">
                <MapView lat={38.895} lng={-77.037} zoom={11} />
              </div>
            </div>
          </div>
        )}

        {activeTab === 'parcel' && loading && <LoadingScreen address={formParams?.address} />}

        {activeTab === 'parcel' && report && !loading && (
          <div>
            <div className="flex items-center justify-between mb-4 no-print">
              <button
                onClick={handleReset}
                className="flex items-center gap-2 px-4 py-2 text-sm font-medium text-gray-600 bg-white border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors"
              >
                <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 19l-7-7m0 0l7-7m-7 7h18" />
                </svg>
                New Analysis
              </button>
              <button
                onClick={() => window.print()}
                className="flex items-center gap-2 px-4 py-2 text-sm font-medium text-white bg-brand-blue rounded-lg hover:bg-blue-700 transition-colors"
              >
                <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
                </svg>
                Export / Print
              </button>
            </div>
            <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
              <div className="xl:col-span-2">
                <FeasibilityReport report={report} />
              </div>
              <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
                <div className="h-72 xl:h-full min-h-72">
                  <MapView lat={report.lat} lng={report.lng} zoom={15} markerLabel={report.matched_address} />
                </div>
              </div>
            </div>
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="bg-white border-t border-slate-200 py-3 px-4 mt-4">
        <p className="text-center text-xs text-gray-500 max-w-4xl mx-auto">
          <strong>Disclaimer:</strong> This report is generated by an AI system for research assistance only.
          It does not constitute legal advice. Users must independently verify all regulatory citations
          before making development decisions. &mdash; Sky Solutions | Federal AI Hackathon March 2026
        </p>
      </footer>
    </div>
  )
}

const DEMO_SCENARIOS = [
  {
    label: 'Green Light',
    address: '1200 4th St SW Washington DC 20024',
    type: 'affordable_multifamily',
    units: 50,
    ami: 60,
    color: 'bg-green-500',
  },
  {
    label: 'Yellow — Conflict',
    address: '3600 S Michigan Ave Chicago IL 60653',
    type: 'affordable_multifamily',
    units: 80,
    ami: 60,
    color: 'bg-yellow-500',
  },
  {
    label: 'Red Flag',
    address: '1900 19th St SE Washington DC 20020',
    type: 'affordable_multifamily',
    units: 40,
    ami: 60,
    color: 'bg-red-500',
  },
]
