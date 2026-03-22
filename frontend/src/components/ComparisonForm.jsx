import { useState, useRef } from 'react'
import { PROJECT_TYPE_LABELS } from '../services/api'

const LOT_SIZE_PRESETS = [
  { label: '½ acre', value: 21780 },
  { label: '1 acre', value: 43560 },
  { label: '2 acres', value: 87120 },
  { label: '5 acres', value: 217800 },
]

// 10 largest US cities (pre-seeded with high-confidence data)
const PRESEEDED_CITIES = [
  { id: 'NYC',          label: 'New York',     state: 'NY' },
  { id: 'LA',           label: 'Los Angeles',  state: 'CA' },
  { id: 'Chicago',      label: 'Chicago',      state: 'IL' },
  { id: 'Houston',      label: 'Houston',      state: 'TX' },
  { id: 'Phoenix',      label: 'Phoenix',      state: 'AZ' },
  { id: 'Philadelphia', label: 'Philadelphia', state: 'PA' },
  { id: 'San Antonio',  label: 'San Antonio',  state: 'TX' },
  { id: 'Dallas',       label: 'Dallas',       state: 'TX' },
  { id: 'Denver',       label: 'Denver',       state: 'CO' },
  { id: 'DC',           label: 'Washington',   state: 'DC' },
]

const DEFAULT_SELECTED = ['DC', 'Chicago', 'Denver']
const MAX_CITIES = 5

export default function ComparisonForm({ onSubmit, loading }) {
  const [projectType, setProjectType] = useState('affordable_multifamily')
  const [unitCount, setUnitCount] = useState('50')
  const [amiTargeting, setAmiTargeting] = useState('60')
  const [lotSizeSqft, setLotSizeSqft] = useState('43560')
  const [selectedCities, setSelectedCities] = useState([...DEFAULT_SELECTED])
  const [customInput, setCustomInput] = useState('')
  const [cityError, setCityError] = useState('')
  const inputRef = useRef(null)

  function togglePreseeded(cityId) {
    if (selectedCities.includes(cityId)) {
      setSelectedCities(prev => prev.filter(c => c !== cityId))
    } else if (selectedCities.length < MAX_CITIES) {
      setSelectedCities(prev => [...prev, cityId])
      setCityError('')
    } else {
      setCityError(`Maximum ${MAX_CITIES} cities.`)
    }
  }

  function addCustomCity() {
    const val = customInput.trim()
    if (!val) return
    if (selectedCities.length >= MAX_CITIES) {
      setCityError(`Maximum ${MAX_CITIES} cities.`)
      return
    }
    if (selectedCities.map(c => c.toLowerCase()).includes(val.toLowerCase())) {
      setCityError('Already selected.')
      return
    }
    setSelectedCities(prev => [...prev, val])
    setCustomInput('')
    setCityError('')
  }

  function removeCity(city) {
    setSelectedCities(prev => prev.filter(c => c !== city))
    setCityError('')
  }

  function handleKeyDown(e) {
    if (e.key === 'Enter') { e.preventDefault(); addCustomCity() }
    else if (e.key === 'Backspace' && customInput === '' && selectedCities.length > 0) {
      // only remove if it's a custom city (not a preseeded chip click)
      const last = selectedCities[selectedCities.length - 1]
      if (!PRESEEDED_CITIES.find(p => p.id === last)) removeCity(last)
    }
  }

  function handleSubmit(e) {
    e.preventDefault()
    if (selectedCities.length < 2) {
      setCityError('Select at least 2 cities.')
      return
    }
    onSubmit({ projectType, unitCount, amiTargeting, lotSizeSqft, jurisdictions: selectedCities })
  }

  const preseededIds = new Set(PRESEEDED_CITIES.map(p => p.id))
  const customCities = selectedCities.filter(c => !preseededIds.has(c))

  return (
    <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6">
      <div className="mb-5">
        <h2 className="text-base font-bold text-gray-900">Cross-Jurisdiction Comparison</h2>
        <p className="text-xs text-gray-500 mt-1">
          Select up to {MAX_CITIES} cities to compare regulatory environments and housing feasibility.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-4">
        {/* City selection */}
        <div>
          <div className="flex items-center justify-between mb-2">
            <label className="block text-xs font-semibold text-gray-600">
              Cities
              <span className="font-normal text-gray-400 ml-1">({selectedCities.length}/{MAX_CITIES} selected)</span>
            </label>
            {selectedCities.length > 0 && (
              <button
                type="button"
                onClick={() => { setSelectedCities([]); setCityError('') }}
                className="text-xs text-gray-400 hover:text-gray-600"
              >
                Clear all
              </button>
            )}
          </div>

          {/* 10 pre-seeded city chips */}
          <div className="grid grid-cols-5 gap-1.5 mb-3">
            {PRESEEDED_CITIES.map(city => {
              const selected = selectedCities.includes(city.id)
              const disabled = !selected && selectedCities.length >= MAX_CITIES
              return (
                <button
                  key={city.id}
                  type="button"
                  onClick={() => togglePreseeded(city.id)}
                  disabled={loading || disabled}
                  className={`flex flex-col items-center py-1.5 px-1 rounded-lg border text-center transition-colors text-xs ${
                    selected
                      ? 'bg-brand-blue text-white border-brand-blue font-semibold'
                      : disabled
                      ? 'bg-gray-50 text-gray-300 border-gray-200 cursor-not-allowed'
                      : 'bg-white text-gray-600 border-gray-300 hover:border-brand-blue hover:text-brand-blue'
                  }`}
                >
                  <span className="font-semibold leading-tight">{city.label}</span>
                  <span className={`text-xs leading-tight ${selected ? 'text-blue-200' : 'text-gray-400'}`}>{city.state}</span>
                </button>
              )
            })}
          </div>

          {/* Custom city input */}
          <div className="flex gap-2">
            <input
              ref={inputRef}
              type="text"
              value={customInput}
              onChange={e => { setCustomInput(e.target.value); setCityError('') }}
              onKeyDown={handleKeyDown}
              disabled={loading || selectedCities.length >= MAX_CITIES}
              placeholder="Add any other US city..."
              className="flex-1 border border-gray-300 rounded-lg px-3 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-50 disabled:text-gray-400"
            />
            <button
              type="button"
              onClick={addCustomCity}
              disabled={loading || !customInput.trim() || selectedCities.length >= MAX_CITIES}
              className="px-3 py-1.5 bg-gray-100 border border-gray-300 text-sm text-gray-600 rounded-lg hover:bg-gray-200 disabled:opacity-40 transition-colors"
            >
              Add
            </button>
          </div>

          {/* Custom city tags */}
          {customCities.length > 0 && (
            <div className="flex flex-wrap gap-1.5 mt-2">
              {customCities.map(city => (
                <span
                  key={city}
                  className="inline-flex items-center gap-1 px-2 py-0.5 bg-purple-100 text-purple-800 text-xs font-semibold rounded-full"
                >
                  {city}
                  <button
                    type="button"
                    onClick={() => removeCity(city)}
                    disabled={loading}
                    className="text-purple-500 hover:text-purple-800"
                  >×</button>
                </span>
              ))}
            </div>
          )}

          {cityError && <p className="text-xs text-red-500 mt-1">{cityError}</p>}
          {selectedCities.length < 2 && !cityError && (
            <p className="text-xs text-gray-400 mt-1">Select at least 2 cities to compare.</p>
          )}
        </div>

        {/* Project type */}
        <div>
          <label className="block text-xs font-semibold text-gray-600 mb-1">Project Type</label>
          <select
            value={projectType}
            onChange={e => setProjectType(e.target.value)}
            disabled={loading}
            className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            {Object.entries(PROJECT_TYPE_LABELS).map(([val, label]) => (
              <option key={val} value={val}>{label}</option>
            ))}
          </select>
        </div>

        {/* Unit count + AMI */}
        <div className="grid grid-cols-2 gap-3">
          <div>
            <label className="block text-xs font-semibold text-gray-600 mb-1">Target Units</label>
            <input
              type="number" min="1" max="2000" required
              value={unitCount}
              onChange={e => setUnitCount(e.target.value)}
              disabled={loading}
              className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="50"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-gray-600 mb-1">AMI Targeting (%)</label>
            <input
              type="number" min="20" max="120" required
              value={amiTargeting}
              onChange={e => setAmiTargeting(e.target.value)}
              disabled={loading}
              className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="60"
            />
          </div>
        </div>

        {/* Lot size */}
        <div>
          <label className="block text-xs font-semibold text-gray-600 mb-1">Site Size (sq ft)</label>
          <div className="flex gap-2 mb-2">
            {LOT_SIZE_PRESETS.map(p => (
              <button
                key={p.value}
                type="button"
                onClick={() => setLotSizeSqft(String(p.value))}
                className={`px-3 py-1 text-xs rounded-lg border transition-colors ${
                  lotSizeSqft === String(p.value)
                    ? 'bg-blue-100 border-blue-400 text-blue-700 font-semibold'
                    : 'border-gray-300 text-gray-500 hover:border-blue-300'
                }`}
              >
                {p.label}
              </button>
            ))}
          </div>
          <input
            type="number" min="1000"
            value={lotSizeSqft}
            onChange={e => setLotSizeSqft(e.target.value)}
            disabled={loading}
            className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            placeholder="43560"
          />
          <p className="text-xs text-gray-400 mt-1">
            {lotSizeSqft ? `${(parseFloat(lotSizeSqft) / 43560).toFixed(2)} acres` : ''}
          </p>
        </div>

        <button
          type="submit"
          disabled={loading || selectedCities.length < 2}
          className="w-full py-2.5 bg-brand-blue text-white text-sm font-bold rounded-lg hover:bg-blue-700 disabled:bg-gray-300 transition-colors"
        >
          {loading
            ? 'Analyzing...'
            : selectedCities.length < 2
            ? 'Select at least 2 cities to compare'
            : selectedCities.length <= 3
            ? `Compare ${selectedCities.join(' · ')} →`
            : `Compare ${selectedCities.length} Cities →`}
        </button>
      </form>

      <div className="mt-4 pt-4 border-t border-gray-100">
        <p className="text-xs text-gray-400 text-center">
          10 major cities pre-seeded · Additional cities extracted live by Claude AI ·
          RIS Methodology v1.0
        </p>
      </div>
    </div>
  )
}
