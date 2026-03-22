import React, { useEffect, useState } from 'react'

const PARCEL_STEPS = [
  { label: 'Geocoding address...', icon: '📍' },
  { label: 'Fetching eCFR Title 24 version...', icon: '📋' },
  { label: 'Querying FEMA flood zone data...', icon: '🌊' },
  { label: 'Checking HUD Opportunity Zones...', icon: '🏘️' },
  { label: 'Looking up LIHTC properties...', icon: '🏗️' },
  { label: 'Pulling ACS demographics...', icon: '📊' },
  { label: 'Scanning EPA brownfields...', icon: '🔍' },
  { label: 'Checking wetlands & species...', icon: '🌿' },
  { label: 'Querying city zoning GIS...', icon: '🗺️' },
  { label: 'Matching federal programs...', icon: '🏛️' },
  { label: 'Detecting regulatory conflicts...', icon: '⚖️' },
  { label: 'Generating AI feasibility report...', icon: '🤖' },
]

const COMPARISON_STEPS = [
  { label: 'Loading cached zoning constraints...', icon: '🗂️' },
  { label: 'Calculating Regulatory Impact Scores...', icon: '📊' },
  { label: 'Running development feasibility model...', icon: '🏗️' },
  { label: 'Generating AI comparison summary...', icon: '🤖' },
]

export default function LoadingScreen({ address, mode = 'parcel', cities = [] }) {
  const steps = mode === 'comparison' ? COMPARISON_STEPS : PARCEL_STEPS
  const interval_ms = mode === 'comparison' ? 800 : 600
  const [currentStep, setCurrentStep] = useState(0)

  useEffect(() => {
    setCurrentStep(0)
    const interval = setInterval(() => {
      setCurrentStep((s) => Math.min(s + 1, steps.length - 1))
    }, interval_ms)
    return () => clearInterval(interval)
  }, [mode])

  const title = mode === 'comparison' ? 'Comparing Jurisdictions' : 'Analyzing Parcel'
  const subtitle = mode === 'comparison'
    ? (cities.length > 0 ? cities.join(' · ') : 'Analyzing jurisdictions...')
    : 'Fetching data from 9 federal APIs in parallel...'

  return (
    <div className="max-w-2xl mx-auto py-16 text-center">
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-10">
        {/* Spinner */}
        <div className="flex justify-center mb-6">
          <div className="w-16 h-16 border-4 border-brand-light border-t-brand-blue rounded-full animate-spin"></div>
        </div>

        <h2 className="text-xl font-bold text-gray-900 mb-1">{title}</h2>
        {address && mode !== 'comparison' && (
          <p className="text-sm text-gray-500 mb-6 truncate">{address}</p>
        )}

        <div className="text-left space-y-2 mt-6">
          {steps.map((step, i) => (
            <div
              key={i}
              className={`flex items-center gap-3 px-3 py-2 rounded-lg transition-all duration-300 ${
                i < currentStep
                  ? 'opacity-40'
                  : i === currentStep
                  ? 'bg-brand-light border border-blue-200'
                  : 'opacity-20'
              }`}
            >
              <span className="text-base">{step.icon}</span>
              <span className="text-sm text-gray-700">{step.label}</span>
              {i < currentStep && (
                <span className="ml-auto text-green-500 text-xs font-medium">✓</span>
              )}
              {i === currentStep && (
                <span className="ml-auto">
                  <span className="inline-block w-2 h-2 bg-brand-blue rounded-full animate-pulse"></span>
                </span>
              )}
            </div>
          ))}
        </div>

        <p className="mt-6 text-xs text-gray-400">{subtitle}</p>
      </div>
    </div>
  )
}
