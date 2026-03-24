import { useState, useCallback } from 'react'
import ComparisonForm from './ComparisonForm'
import JurisdictionComparison from './JurisdictionComparison'
import WhatIfSimulator from './WhatIfSimulator'
import LoadingScreen from './LoadingScreen'
import { runComparison } from '../services/api'

export default function Dashboard() {
  const [comparisonResult, setComparisonResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [lotSizeSqft, setLotSizeSqft] = useState(43560)
  const [pendingCities, setPendingCities] = useState([])

  const handleCompare = useCallback(async (params) => {
    setLoading(true)
    setError(null)
    setComparisonResult(null)
    setLotSizeSqft(parseFloat(params.lotSizeSqft) || 43560)
    setPendingCities(params.jurisdictions || [])
    try {
      const data = await runComparison(params)
      setComparisonResult(data)
    } catch (err) {
      const msg = err?.response?.data?.detail || err?.message || 'Comparison failed.'
      setError(msg)
    } finally {
      setLoading(false)
    }
  }, [])

  const handleReset = () => {
    setComparisonResult(null)
    setError(null)
  }

  const handleRefreshComplete = useCallback(() => {
    // Re-run comparison with same params to reflect refreshed data
    // For now just clear results so user reruns — avoids re-fetching params
    setComparisonResult(null)
  }, [])

  return (
    <div className="space-y-6">
      {!comparisonResult && !loading && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Left: form */}
          <div className="space-y-4">
            <ComparisonForm onSubmit={handleCompare} loading={loading} />
            {error && (
              <div className="bg-red-50 border border-red-200 rounded-lg px-4 py-3 text-sm text-red-700">
                {error}
              </div>
            )}
          </div>

          {/* Right: explainer */}
          <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6 space-y-4">
            <h3 className="text-sm font-bold text-gray-800 uppercase tracking-wide">
              What This Dashboard Does
            </h3>
            <div className="space-y-3">
              {[
                {
                  icon: '📊',
                  title: 'Regulatory Impact Score (RIS)',
                  desc: 'A 0–100 score rating how permissive each city\'s zoning is for multifamily housing. Higher = more permissive. Composed of density, height, parking, FAR, and by-right approval scores.',
                },
                {
                  icon: '🤖',
                  title: 'AI Constraint Extraction',
                  desc: 'Claude AI extracts structured development constraints from official zoning codes for each city\'s representative multifamily zone. Each field includes a confidence level.',
                },
                {
                  icon: '🔧',
                  title: 'What-If Policy Simulation',
                  desc: 'Adjust regulatory variables (parking minimums, height limits, density caps, FAR) and instantly see the projected impact on unit yield and cost per unit.',
                },
                {
                  icon: '⚖️',
                  title: 'Responsible AI Disclosure',
                  desc: 'Every finding includes source citations, extraction confidence scores, and modeling assumptions. AI acts as a research tool, not a legal authority.',
                },
              ].map(item => (
                <div key={item.title} className="flex gap-3">
                  <span className="text-xl shrink-0">{item.icon}</span>
                  <div>
                    <p className="text-xs font-semibold text-gray-700">{item.title}</p>
                    <p className="text-xs text-gray-500 leading-relaxed">{item.desc}</p>
                  </div>
                </div>
              ))}
            </div>
            <div className="border-t border-gray-100 pt-3">
              <p className="text-xs text-gray-500">
                Works for any US city — DC, Chicago, and Denver are pre-seeded for instant results.
                Other cities are extracted live by Claude AI on first use.
              </p>
              <p className="text-xs text-gray-500 mt-1">
                Data: City zoning codes, RSMeans cost data, HUD OHPE benchmarks
              </p>
            </div>
          </div>
        </div>
      )}

      {loading && <LoadingScreen mode="comparison" cities={pendingCities} />}

      {comparisonResult && !loading && (
        <div className="space-y-6">
          {/* Back button */}
          <div className="flex items-center justify-between no-print">
            <button
              onClick={handleReset}
              className="flex items-center gap-2 px-4 py-2 text-sm font-medium text-gray-600 bg-white border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors"
            >
              <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 19l-7-7m0 0l7-7m-7 7h18" />
              </svg>
              New Comparison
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

          {/* Comparison results */}
          <JurisdictionComparison
            response={comparisonResult}
            onRefreshComplete={handleRefreshComplete}
          />

          {/* What-If Simulator */}
          <WhatIfSimulator
            jurisdictions={comparisonResult.jurisdictions}
            defaultLotSqft={lotSizeSqft}
          />
        </div>
      )}
    </div>
  )
}
