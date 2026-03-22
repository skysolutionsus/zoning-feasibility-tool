import { useState } from 'react'
import { refreshJurisdiction } from '../services/api'

const CONFIDENCE_COLORS = {
  high: 'text-green-600',
  medium: 'text-yellow-600',
  low: 'text-red-500',
}

const CONFIDENCE_LABELS = { high: 'High ✓', medium: 'Medium ~', low: 'Low ⚠' }

function ScoreCircle({ score }) {
  const color = score >= 70 ? 'text-green-600' : score >= 40 ? 'text-yellow-600' : 'text-red-500'
  const ringColor = score >= 70 ? 'border-green-400' : score >= 40 ? 'border-yellow-400' : 'border-red-400'
  return (
    <div className={`w-20 h-20 rounded-full border-4 ${ringColor} flex flex-col items-center justify-center shrink-0`}>
      <span className={`text-2xl font-black leading-none ${color}`}>{Math.round(score)}</span>
      <span className="text-xs text-gray-400 leading-none">/ 100</span>
    </div>
  )
}

function ScoreBar({ label, score, max = 20 }) {
  const pct = Math.round((score / max) * 100)
  const color = pct >= 70 ? 'bg-green-400' : pct >= 40 ? 'bg-yellow-400' : 'bg-red-400'
  return (
    <div className="flex items-center gap-2">
      <span className="text-xs text-gray-500 w-16 shrink-0">{label}</span>
      <div className="flex-1 bg-gray-100 rounded-full h-2">
        <div className={`${color} h-2 rounded-full transition-all`} style={{ width: `${pct}%` }} />
      </div>
      <span className="text-xs font-medium text-gray-600 w-8 text-right">{score}/{max}</span>
    </div>
  )
}

function ConstraintRow({ label, value, unit = '', confidence }) {
  const c = (confidence || 'medium').toLowerCase()
  return (
    <div className="flex items-center justify-between py-1 border-b border-gray-50 last:border-0">
      <span className="text-xs text-gray-500">{label}</span>
      <div className="flex items-center gap-2">
        <span className="text-xs font-semibold text-gray-800">
          {value != null ? `${value}${unit}` : 'N/A'}
        </span>
        <span className={`text-xs ${CONFIDENCE_COLORS[c]}`} title={`AI extraction confidence: ${c}`}>
          {CONFIDENCE_LABELS[c]}
        </span>
      </div>
    </div>
  )
}

export default function RegulatoryScoreCard({ analysis, rank, onRefreshComplete }) {
  const [showDetails, setShowDetails] = useState(false)
  const [refreshing, setRefreshing] = useState(false)
  const [refreshMsg, setRefreshMsg] = useState(null)

  const { city, state, representative_zone, constraints, impact_score, feasibility, extracted_at, is_stale } = analysis
  const conf = constraints.confidence || {}

  async function handleRefresh() {
    setRefreshing(true)
    setRefreshMsg(null)
    try {
      await refreshJurisdiction(city)
      setRefreshMsg('Refreshed')
      setTimeout(() => setRefreshMsg(null), 3000)
      if (onRefreshComplete) onRefreshComplete(city)
    } catch {
      setRefreshMsg('Refresh failed')
      setTimeout(() => setRefreshMsg(null), 4000)
    } finally {
      setRefreshing(false)
    }
  }

  const rankLabel = rank === 1
    ? { text: 'Most Permissive', bg: 'bg-green-100 text-green-800 border-green-200' }
    : rank === 2
    ? { text: 'Middle', bg: 'bg-yellow-100 text-yellow-800 border-yellow-200' }
    : { text: 'Most Restrictive', bg: 'bg-red-100 text-red-800 border-red-200' }

  return (
    <div className={`bg-white rounded-xl border-2 shadow-sm p-5 flex flex-col gap-4 ${
      rank === 1 ? 'border-green-300' : rank === 2 ? 'border-yellow-300' : 'border-red-300'
    }`}>
      {/* Header */}
      <div className="flex items-start justify-between gap-3">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <h3 className="text-lg font-bold text-gray-900">{city}</h3>
            <span className="text-xs text-gray-400">{state}</span>
          </div>
          <p className="text-xs text-gray-500">Zone: <strong>{representative_zone}</strong></p>
          <span className={`inline-block mt-1 px-2 py-0.5 rounded-full text-xs font-bold border ${rankLabel.bg}`}>
            #{rank} {rankLabel.text}
          </span>
        </div>
        <ScoreCircle score={impact_score.total_score} />
      </div>

      {/* Sub-score bars */}
      <div className="space-y-1.5">
        <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-1">Score Breakdown</p>
        <ScoreBar label="Density" score={impact_score.density_score} />
        <ScoreBar label="Height" score={impact_score.height_score} />
        <ScoreBar label="Parking" score={impact_score.parking_score} />
        <ScoreBar label="FAR" score={impact_score.far_score} />
        <ScoreBar label="By-Right" score={impact_score.by_right_score} />
      </div>

      {/* Feasibility snapshot */}
      <div className="bg-slate-50 rounded-lg p-3 grid grid-cols-2 gap-2">
        <div>
          <p className="text-xs text-gray-400">Max Units (1 ac)</p>
          <p className="text-base font-bold text-gray-900">{feasibility.max_units}</p>
        </div>
        <div>
          <p className="text-xs text-gray-400">Cost / Unit</p>
          <p className="text-base font-bold text-gray-900">${Math.round(feasibility.cost_per_unit / 1000)}k</p>
        </div>
        <div>
          <p className="text-xs text-gray-400">Parking Footprint</p>
          <p className="text-sm font-semibold text-gray-700">{feasibility.parking_footprint_pct}%</p>
        </div>
        <div>
          <p className="text-xs text-gray-400">Buildable Area</p>
          <p className="text-sm font-semibold text-gray-700">{Math.round(feasibility.buildable_area_sqft).toLocaleString()} sq ft</p>
        </div>
      </div>

      {/* AI Extraction Details — collapsible */}
      <div>
        <button
          onClick={() => setShowDetails(!showDetails)}
          className="w-full text-left text-xs text-gray-400 hover:text-gray-600 flex items-center gap-1"
        >
          <span>🤖 AI Extraction Details</span>
          <span>{showDetails ? '▲' : '▼'}</span>
        </button>

        {showDetails && (
          <div className="mt-2 space-y-0">
            <ConstraintRow label="Density (u/ac)" value={constraints.max_density_units_per_acre} confidence={conf.max_density_units_per_acre} />
            <ConstraintRow label="Height (ft)" value={constraints.max_height_ft} confidence={conf.max_height_ft} />
            <ConstraintRow label="Parking (min)" value={constraints.parking_min_spaces_per_unit} unit=" spaces/unit" confidence={conf.parking_min_spaces_per_unit} />
            <ConstraintRow label="FAR" value={constraints.max_far} confidence={conf.max_far} />
            <ConstraintRow label="Min Lot (sqft)" value={constraints.min_lot_size_sqft} confidence={conf.min_lot_size_sqft} />
            <ConstraintRow label="Setback (ft)" value={constraints.setback_ft} confidence={conf.setback_ft} />
            <ConstraintRow label="By-Right MF" value={constraints.by_right_multifamily} confidence={conf.by_right_multifamily} />
            <p className="text-xs text-gray-400 mt-2 leading-relaxed">{constraints.source}</p>
          </div>
        )}
      </div>

      {/* Extraction date + refresh */}
      <div className="flex items-center justify-between text-xs text-gray-400 border-t border-gray-100 pt-2">
        <span className={is_stale ? 'text-amber-600' : ''}>
          {is_stale ? '⚠ ' : ''}Extracted: {extracted_at || 'unknown'}
          {is_stale ? ' (stale)' : ''}
        </span>
        <button
          onClick={handleRefresh}
          disabled={refreshing}
          className="text-blue-500 hover:text-blue-700 disabled:text-gray-300 flex items-center gap-1"
        >
          {refreshing ? '...' : '↻ Refresh'}
        </button>
        {refreshMsg && <span className="text-green-600 ml-2">{refreshMsg}</span>}
      </div>
    </div>
  )
}
