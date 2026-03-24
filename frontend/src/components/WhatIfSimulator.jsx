import { useState } from 'react'
import { runSimulation } from '../services/api'

const FIELD_LABELS = {
  parking_min_spaces_per_unit: 'Parking Minimum',
  max_height_ft: 'Height Limit',
  max_density_units_per_acre: 'Density Cap',
  max_far: 'Floor Area Ratio',
  setback_ft: 'Setback',
}

const SLIDERS = [
  {
    key: 'parking_min_spaces_per_unit',
    label: 'Parking Minimum',
    unit: 'spaces/unit',
    min: 0,
    max: 3,
    step: 0.25,
  },
  {
    key: 'max_height_ft',
    label: 'Height Limit',
    unit: 'ft',
    min: 35,
    max: 250,
    step: 5,
  },
  {
    key: 'max_density_units_per_acre',
    label: 'Density Cap',
    unit: 'units/acre',
    min: 10,
    max: 200,
    step: 5,
  },
  {
    key: 'max_far',
    label: 'Floor Area Ratio',
    unit: 'FAR',
    min: 0.5,
    max: 10,
    step: 0.5,
  },
]

function DeltaBadge({ value, prefix = '', suffix = '' }) {
  if (value === 0) return <span className="text-gray-500 text-sm font-semibold">No change</span>
  const pos = value > 0
  return (
    <span className={`text-sm font-bold ${pos ? 'text-green-700' : 'text-red-700'}`}>
      {pos ? '+' : ''}{prefix}{typeof value === 'number' && Math.abs(value) >= 1000 ? Math.round(value).toLocaleString() : value}{suffix}
    </span>
  )
}

// Build base values from a JurisdictionAnalysis constraints object
function buildBaseValues(constraints) {
  const result = {}
  for (const s of SLIDERS) {
    const val = constraints?.[s.key]
    result[s.key] = val != null ? val : s.min
  }
  return result
}

export default function WhatIfSimulator({ jurisdictions = [], defaultLotSqft = 43560 }) {
  const cityNames = jurisdictions.map(j => j.city)
  const [cityIndex, setCityIndex] = useState(0)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)

  const selectedJurisdiction = jurisdictions[cityIndex] || null
  const baseValues = selectedJurisdiction
    ? buildBaseValues(selectedJurisdiction.constraints)
    : null

  const [sliderValues, setSliderValues] = useState(() =>
    baseValues || Object.fromEntries(SLIDERS.map(s => [s.key, s.min]))
  )

  function handleCityChange(idx) {
    setCityIndex(idx)
    const jur = jurisdictions[idx]
    if (jur) {
      setSliderValues(buildBaseValues(jur.constraints))
    }
    setResult(null)
    setError(null)
  }

  function handleSlider(key, value) {
    setSliderValues(prev => ({ ...prev, [key]: parseFloat(value) }))
    setResult(null)
  }

  function handleReset() {
    if (baseValues) setSliderValues({ ...baseValues })
    setResult(null)
    setError(null)
  }

  async function handleSimulate() {
    if (!selectedJurisdiction) return
    setLoading(true)
    setError(null)
    setResult(null)
    try {
      const whatIf = {}
      for (const s of SLIDERS) {
        if (sliderValues[s.key] !== baseValues[s.key]) {
          whatIf[s.key] = sliderValues[s.key]
        }
      }
      if (Object.keys(whatIf).length === 0) {
        setError('No changes detected. Adjust at least one slider before running simulation.')
        setLoading(false)
        return
      }
      const data = await runSimulation({
        jurisdiction: selectedJurisdiction.city,
        whatIf,
        lotSizeSqft: defaultLotSqft,
      })
      setResult(data)
    } catch (err) {
      setError(err?.response?.data?.detail || err?.message || 'Simulation failed')
    } finally {
      setLoading(false)
    }
  }

  if (jurisdictions.length === 0) return null

  return (
    <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-5 space-y-5">
      <div className="flex items-center justify-between">
        <div>
          <h3 className="text-sm font-bold text-gray-800 uppercase tracking-wide">What-If Policy Simulator</h3>
          <p className="text-xs text-gray-500 mt-0.5">Adjust regulatory variables and model the impact on unit yield and cost</p>
        </div>
        <span className="text-xl">🔧</span>
      </div>

      {/* City selector */}
      <div className="flex flex-wrap gap-2">
        {cityNames.map((c, i) => (
          <button
            key={c}
            onClick={() => handleCityChange(i)}
            className={`px-4 py-1.5 rounded-lg text-sm font-medium border transition-colors ${
              i === cityIndex
                ? 'bg-brand-blue text-white border-blue-800 shadow-sm'
                : 'bg-slate-50 text-gray-700 border-slate-400 hover:border-brand-blue hover:bg-white'
            }`}
          >
            {c}
          </button>
        ))}
      </div>

      {/* Sliders */}
      <div className="space-y-4">
        {SLIDERS.map(s => {
          const isChanged = sliderValues[s.key] !== (baseValues?.[s.key])
          return (
            <div key={s.key}>
              <div className="flex items-center justify-between mb-1">
                <label className="text-xs font-semibold text-gray-700">{s.label}</label>
                <div className="flex items-center gap-2">
                  {isChanged && (
                    <span className="text-xs text-gray-500 line-through">
                      {baseValues?.[s.key]} {s.unit}
                    </span>
                  )}
                  <span className={`text-sm font-bold ${isChanged ? 'text-blue-600' : 'text-gray-700'}`}>
                    {sliderValues[s.key]} {s.unit}
                  </span>
                </div>
              </div>
              <input
                type="range"
                min={s.min}
                max={s.max}
                step={s.step}
                value={sliderValues[s.key]}
                onChange={e => handleSlider(s.key, e.target.value)}
                className="range-control"
              />
              <div className="flex justify-between text-xs text-gray-500 mt-0.5">
                <span>{s.min} {s.unit}</span>
                <span>{s.max} {s.unit}</span>
              </div>
            </div>
          )
        })}
      </div>

      {/* Action buttons */}
      <div className="flex gap-3">
        <button
          onClick={handleSimulate}
          disabled={loading}
          className="flex-1 px-4 py-2 bg-brand-blue text-white text-sm font-semibold rounded-lg hover:bg-blue-700 disabled:bg-gray-300 transition-colors"
        >
          {loading ? 'Simulating...' : 'Run Simulation'}
        </button>
        <button
          onClick={handleReset}
          className="px-4 py-2 bg-slate-50 border border-slate-400 text-sm font-medium text-gray-700 rounded-lg shadow-sm hover:bg-white hover:border-slate-500 transition-colors"
        >
          Reset
        </button>
      </div>

      {error && (
        <p className="text-xs text-red-600 bg-red-50 border border-red-200 rounded px-3 py-2">{error}</p>
      )}

      {/* Results */}
      {result && (
        <div className="border-t border-gray-100 pt-4 space-y-4">
          <p className="text-xs font-bold text-gray-600 uppercase tracking-wide">Simulation Results — {selectedJurisdiction?.city}</p>

          {/* Changes applied */}
          <div className="bg-blue-50 border border-blue-200 rounded-lg px-3 py-2">
            <p className="text-xs font-semibold text-blue-700 mb-1">Changes Applied:</p>
            {Object.entries(result.changes_applied).map(([field, change]) => (
              <p key={field} className="text-xs text-blue-600">
                {FIELD_LABELS[field] || field.replace(/_/g, ' ')}: {change.from} → <strong>{change.to}</strong>
              </p>
            ))}
          </div>

          {/* Delta cards */}
          <div className="grid grid-cols-2 gap-3">
            <div className="bg-slate-50 rounded-lg p-3">
              <p className="text-xs text-gray-500">Unit Yield (1 acre)</p>
              <div className="flex items-baseline gap-2 mt-1">
                <span className="text-lg font-bold text-gray-900">{result.simulated.max_units}</span>
                <span className="text-xs text-gray-500">units</span>
              </div>
              <DeltaBadge value={result.unit_delta} suffix=" units" />
              {result.unit_delta_pct !== 0 && (
                <span className={`text-xs ${result.unit_delta_pct > 0 ? 'text-green-700' : 'text-red-700'}`}>
                  {' '}({result.unit_delta_pct > 0 ? '+' : ''}{result.unit_delta_pct}%)
                </span>
              )}
            </div>

            <div className="bg-slate-50 rounded-lg p-3">
              <p className="text-xs text-gray-500">Cost / Unit</p>
              <div className="flex items-baseline gap-2 mt-1">
                <span className="text-lg font-bold text-gray-900">${Math.round(result.simulated.cost_per_unit / 1000)}k</span>
              </div>
              <DeltaBadge value={Math.round(result.cost_delta_per_unit)} prefix="$" suffix="/unit" />
            </div>

            <div className="bg-slate-50 rounded-lg p-3">
              <p className="text-xs text-gray-500">Parking Footprint</p>
              <p className="text-lg font-bold text-gray-900">{result.simulated.parking_footprint_pct}%</p>
              <DeltaBadge value={result.simulated.parking_footprint_pct - result.base.parking_footprint_pct} suffix="%" />
            </div>

            <div className="bg-slate-50 rounded-lg p-3">
              <p className="text-xs text-gray-500">RIS Score Delta</p>
              <p className={`text-lg font-bold ${result.ris_delta > 0 ? 'text-green-700' : 'text-red-700'}`}>
                {result.ris_delta > 0 ? '+' : ''}{result.ris_delta}
              </p>
              <p className="text-xs text-gray-500">regulatory permissiveness</p>
            </div>
          </div>

          {/* Methodology */}
          <p className="text-xs text-gray-500 leading-relaxed">{result.methodology_note}</p>
        </div>
      )}
    </div>
  )
}
