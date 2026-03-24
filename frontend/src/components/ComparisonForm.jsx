import { useState, useRef } from 'react'
import { PROJECT_TYPE_LABELS } from '../services/api'

const LOT_SIZE_PRESETS = [
  { label: '1/2 acre', value: 21780 },
  { label: '1 acre', value: 43560 },
  { label: '2 acres', value: 87120 },
  { label: '5 acres', value: 217800 },
]

const SEARCHABLE_CITY_OPTIONS = [
  'Atlanta, GA',
  'Austin, TX',
  'Baltimore, MD',
  'Boston, MA',
  'Charlotte, NC',
  'Chicago, IL',
  'Cleveland, OH',
  'Columbus, OH',
  'Dallas, TX',
  'Denver, CO',
  'Detroit, MI',
  'El Paso, TX',
  'Fort Worth, TX',
  'Fresno, CA',
  'Houston, TX',
  'Indianapolis, IN',
  'Jacksonville, FL',
  'Kansas City, MO',
  'Las Vegas, NV',
  'Los Angeles, CA',
  'Louisville, KY',
  'Memphis, TN',
  'Mesa, AZ',
  'Miami, FL',
  'Milwaukee, WI',
  'Minneapolis, MN',
  'Nashville, TN',
  'New Orleans, LA',
  'New York, NY',
  'Oakland, CA',
  'Oklahoma City, OK',
  'Omaha, NE',
  'Orlando, FL',
  'Philadelphia, PA',
  'Phoenix, AZ',
  'Pittsburgh, PA',
  'Portland, OR',
  'Raleigh, NC',
  'Richmond, VA',
  'Sacramento, CA',
  'Salt Lake City, UT',
  'San Antonio, TX',
  'San Diego, CA',
  'San Francisco, CA',
  'San Jose, CA',
  'Seattle, WA',
  'St. Louis, MO',
  'Tampa, FL',
  'Tucson, AZ',
  'Washington, DC',
]

const PRESEEDED_CITIES = [
  { id: 'NYC', label: 'New York', state: 'NY', searchValue: 'New York, NY' },
  { id: 'LA', label: 'Los Angeles', state: 'CA', searchValue: 'Los Angeles, CA' },
  { id: 'Chicago', label: 'Chicago', state: 'IL', searchValue: 'Chicago, IL' },
  { id: 'Houston', label: 'Houston', state: 'TX', searchValue: 'Houston, TX' },
  { id: 'Phoenix', label: 'Phoenix', state: 'AZ', searchValue: 'Phoenix, AZ' },
  { id: 'Philadelphia', label: 'Philadelphia', state: 'PA', searchValue: 'Philadelphia, PA' },
  { id: 'San Antonio', label: 'San Antonio', state: 'TX', searchValue: 'San Antonio, TX' },
  { id: 'Dallas', label: 'Dallas', state: 'TX', searchValue: 'Dallas, TX' },
  { id: 'Denver', label: 'Denver', state: 'CO', searchValue: 'Denver, CO' },
  { id: 'DC', label: 'Washington', state: 'DC', searchValue: 'Washington, DC' },
]

const DEFAULT_SELECTED = ['DC', 'Chicago', 'Denver']
const MAX_CITIES = 5

function normalizeCityValue(value) {
  const trimmed = value.trim().replace(/\s+/g, ' ')
  if (!trimmed) return ''

  const lower = trimmed.toLowerCase()
  const exactMatch = SEARCHABLE_CITY_OPTIONS.find((option) => option.toLowerCase() === lower)
  if (exactMatch) return exactMatch

  const preseededMatch = PRESEEDED_CITIES.find((city) =>
    city.label.toLowerCase() === lower ||
    city.searchValue.toLowerCase() === lower ||
    city.id.toLowerCase() === lower,
  )

  if (preseededMatch) return preseededMatch.searchValue
  return trimmed
}

function cityComparisonKey(value) {
  return normalizeCityValue(value).toLowerCase()
}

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
      setSelectedCities((prev) => prev.filter((c) => c !== cityId))
    } else if (selectedCities.length < MAX_CITIES) {
      setSelectedCities((prev) => [...prev, cityId])
      setCityError('')
    } else {
      setCityError(`Maximum ${MAX_CITIES} cities.`)
    }
  }

  function addCustomCity() {
    const normalized = normalizeCityValue(customInput)
    if (!normalized) return
    if (selectedCities.length >= MAX_CITIES) {
      setCityError(`Maximum ${MAX_CITIES} cities.`)
      return
    }

    const selectedKeys = selectedCities.map(cityComparisonKey)
    if (selectedKeys.includes(cityComparisonKey(normalized))) {
      setCityError('Already selected.')
      return
    }

    setSelectedCities((prev) => [...prev, normalized])
    setCustomInput('')
    setCityError('')
    inputRef.current?.focus()
  }

  function removeCity(city) {
    setSelectedCities((prev) => prev.filter((c) => c !== city))
    setCityError('')
  }

  function handleKeyDown(e) {
    if (e.key === 'Enter') {
      e.preventDefault()
      addCustomCity()
    } else if (e.key === 'Backspace' && customInput === '' && selectedCities.length > 0) {
      const last = selectedCities[selectedCities.length - 1]
      if (!PRESEEDED_CITIES.find((p) => p.id === last)) removeCity(last)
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

  const preseededIds = new Set(PRESEEDED_CITIES.map((p) => p.id))
  const customCities = selectedCities.filter((c) => !preseededIds.has(c))

  return (
    <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6">
      <div className="mb-5">
        <h2 className="text-base font-bold text-gray-900">Cross-Jurisdiction Comparison</h2>
        <p className="text-xs text-gray-500 mt-1">
          Select up to {MAX_CITIES} cities to compare regulatory environments and housing feasibility.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-4">
        <fieldset>
          <div className="flex items-center justify-between mb-2">
            <legend className="block text-xs font-semibold text-gray-600">
              Cities
              <span className="font-normal text-gray-500 ml-1">({selectedCities.length}/{MAX_CITIES} selected)</span>
            </legend>
            {selectedCities.length > 0 && (
              <button
                type="button"
                onClick={() => {
                  setSelectedCities([])
                  setCityError('')
                }}
                className="text-xs text-gray-500 hover:text-gray-700"
              >
                Clear all
              </button>
            )}
          </div>

          <div className="grid grid-cols-5 gap-1.5 mb-3" role="group" aria-label="Select cities to compare">
            {PRESEEDED_CITIES.map((city) => {
              const selected = selectedCities.includes(city.id)
              const disabled = !selected && selectedCities.length >= MAX_CITIES
              return (
                <button
                  key={city.id}
                  type="button"
                  onClick={() => togglePreseeded(city.id)}
                  disabled={loading || disabled}
                  aria-pressed={selected}
                  aria-label={`${city.label}, ${city.state}${selected ? ', selected' : ''}`}
                  className={`flex flex-col items-center py-1.5 px-1 rounded-lg border text-center transition-colors text-xs ${
                    selected
                      ? 'bg-brand-blue text-white border-blue-800 font-semibold shadow-sm'
                      : disabled
                        ? 'bg-slate-100 text-gray-500 border-slate-300 cursor-not-allowed'
                        : 'bg-slate-50 text-gray-700 border-slate-400 hover:border-brand-blue hover:bg-white hover:text-brand-blue'
                  }`}
                >
                  <span className="font-semibold leading-tight">{city.label}</span>
                  <span className={`text-xs leading-tight ${selected ? 'text-blue-50' : 'text-gray-500'}`}>{city.state}</span>
                </button>
              )
            })}
          </div>

          <label htmlFor="comparison-custom-city" className="block text-xs font-semibold text-gray-600 mb-1">
            Search US Cities
          </label>
          <div className="flex gap-2">
            <input
              id="comparison-custom-city"
              name="city"
              ref={inputRef}
              type="text"
              autoComplete="address-level2"
              list="comparison-city-options"
              value={customInput}
              onChange={(e) => {
                setCustomInput(e.target.value)
                setCityError('')
              }}
              onKeyDown={handleKeyDown}
              disabled={loading || selectedCities.length >= MAX_CITIES}
              aria-describedby="comparison-custom-city-help"
              placeholder="Search or choose a US city"
              className="form-control-compact flex-1 py-1.5"
            />
            <datalist id="comparison-city-options">
              {SEARCHABLE_CITY_OPTIONS.map((city) => (
                <option key={city} value={city} />
              ))}
            </datalist>
            <button
              type="button"
              onClick={addCustomCity}
              disabled={loading || !customInput.trim() || selectedCities.length >= MAX_CITIES}
              className={`px-3 py-1.5 text-sm rounded-lg shadow-sm transition-colors ${
                customInput.trim()
                  ? 'bg-brand-blue border border-blue-800 text-white hover:bg-blue-700'
                  : 'bg-slate-100 border border-slate-400 text-gray-700 hover:bg-white hover:border-slate-500 disabled:opacity-50 disabled:border-slate-300'
              }`}
            >
              Add
            </button>
          </div>

          <p id="comparison-custom-city-help" className="sr-only">
            Search for a US city from suggestions or type your own and use Add to include it in the comparison.
          </p>

          {customCities.length > 0 && (
            <div className="flex flex-wrap gap-1.5 mt-2">
              {customCities.map((city) => (
                <span
                  key={city}
                  className="inline-flex items-center gap-1 px-2 py-0.5 bg-purple-100 text-purple-800 text-xs font-semibold rounded-full"
                >
                  {city}
                  <button
                    type="button"
                    onClick={() => removeCity(city)}
                    disabled={loading}
                    aria-label={`Remove ${city}`}
                    className="text-purple-500 hover:text-purple-800"
                  >x</button>
                </span>
              ))}
            </div>
          )}

          {cityError && <p className="text-xs text-red-700 mt-1">{cityError}</p>}
          {selectedCities.length < 2 && !cityError && (
            <p className="text-xs text-gray-500 mt-1">Select at least 2 cities to compare.</p>
          )}
        </fieldset>

        <div>
          <label htmlFor="comparison-project-type" className="block text-xs font-semibold text-gray-600 mb-1">Project Type</label>
          <select
            id="comparison-project-type"
            name="project-type"
            value={projectType}
            onChange={(e) => setProjectType(e.target.value)}
            disabled={loading}
            className="form-control-compact w-full"
          >
            {Object.entries(PROJECT_TYPE_LABELS).map(([val, label]) => (
              <option key={val} value={val}>{label}</option>
            ))}
          </select>
        </div>

        <div className="grid grid-cols-2 gap-3">
          <div>
            <label htmlFor="comparison-target-units" className="block text-xs font-semibold text-gray-600 mb-1">Target Units</label>
            <input
              id="comparison-target-units"
              name="target-units"
              type="number"
              inputMode="numeric"
              min="1"
              max="2000"
              required
              value={unitCount}
              onChange={(e) => setUnitCount(e.target.value)}
              disabled={loading}
              className="form-control-compact w-full"
              placeholder="50"
            />
          </div>
          <div>
            <label htmlFor="comparison-ami-targeting" className="block text-xs font-semibold text-gray-600 mb-1">AMI Targeting (%)</label>
            <input
              id="comparison-ami-targeting"
              name="ami-targeting"
              type="number"
              inputMode="numeric"
              min="20"
              max="120"
              required
              value={amiTargeting}
              onChange={(e) => setAmiTargeting(e.target.value)}
              disabled={loading}
              className="form-control-compact w-full"
              placeholder="60"
            />
          </div>
        </div>

        <fieldset>
          <legend className="block text-xs font-semibold text-gray-600 mb-1">Site Size (sq ft)</legend>
          <div className="flex gap-2 mb-2" role="group" aria-label="Site size presets">
            {LOT_SIZE_PRESETS.map((p) => (
              <button
                key={p.value}
                type="button"
                onClick={() => setLotSizeSqft(String(p.value))}
                aria-pressed={lotSizeSqft === String(p.value)}
                aria-label={`Set site size to ${p.label}`}
                className={`px-3 py-1 text-xs rounded-lg border shadow-sm transition-colors ${
                  lotSizeSqft === String(p.value)
                    ? 'bg-blue-100 border-blue-600 text-blue-800 font-semibold'
                    : 'bg-slate-50 border-slate-400 text-gray-700 hover:border-blue-500 hover:bg-white'
                }`}
              >
                {p.label}
              </button>
            ))}
          </div>
          <div className="relative">
            <input
              id="comparison-site-size"
              name="site-size"
              type="number"
              inputMode="numeric"
              min="1000"
              value={lotSizeSqft}
              onChange={(e) => setLotSizeSqft(e.target.value)}
              disabled={loading}
              className="form-control-compact w-full pr-16"
              placeholder="43560"
            />
            <span className="pointer-events-none absolute inset-y-0 right-3 flex items-center text-xs font-medium text-gray-500">
              sq ft
            </span>
          </div>
          <p className="text-xs text-gray-500 mt-1">
            {lotSizeSqft ? `${(parseFloat(lotSizeSqft) / 43560).toFixed(2)} acres` : ''}
          </p>
        </fieldset>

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
                ? `Compare ${selectedCities.join(' | ')} ->`
                : `Compare ${selectedCities.length} Cities ->`}
        </button>
      </form>

      <div className="mt-4 pt-4 border-t border-gray-100">
        <p className="text-xs text-gray-500 text-center">
          10 major cities pre-seeded | Additional cities extracted live by Claude AI | RIS Methodology v1.0
        </p>
      </div>
    </div>
  )
}
