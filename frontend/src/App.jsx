import React, { useState, useCallback } from 'react'
import AddressForm from './components/AddressForm'
import FeasibilityReport from './components/FeasibilityReport'
import MapView from './components/MapView'
import LoadingScreen from './components/LoadingScreen'
import { runFeasibility } from './services/api'

export default function App() {
  const [report, setReport] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [formParams, setFormParams] = useState(null)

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

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      {/* Header */}
      <header className="bg-brand-navy text-white shadow-lg no-print">
        <div className="max-w-7xl mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="bg-brand-sky rounded-lg p-2">
              <svg className="w-6 h-6 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                  d="M19 21V5a2 2 0 00-2-2H7a2 2 0 00-2 2v16m14 0h2m-2 0h-5m-9 0H3m2 0h5M9 7h1m-1 4h1m4-4h1m-1 4h1m-2 10v-5a1 1 0 011-1h2a1 1 0 011 1v5m-4 0h4" />
              </svg>
            </div>
            <div>
              <h1 className="text-xl font-bold leading-tight">Zoning & Federal Program Feasibility Co-Pilot</h1>
              <p className="text-xs text-blue-200">AI-Powered Housing Regulatory Intelligence</p>
            </div>
          </div>
          <div className="text-right hidden sm:block">
            <p className="text-xs text-blue-200">Sky Solutions</p>
            <p className="text-xs text-blue-300">Federal AI Hackathon — March 2026</p>
          </div>
        </div>
      </header>

      <main className="flex-1 max-w-7xl mx-auto w-full px-4 py-6">
        {!report && !loading && (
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
                      onClick={() => handleSubmit({ address: s.address, projectType: s.type, unitCount: s.units, amiTargeting: s.ami })}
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

        {loading && <LoadingScreen address={formParams?.address} />}

        {report && !loading && (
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
