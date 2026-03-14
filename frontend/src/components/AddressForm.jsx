import React, { useState } from 'react'
import { PROJECT_TYPE_LABELS } from '../services/api'

export default function AddressForm({ onSubmit, loading, error }) {
  const [address, setAddress] = useState('')
  const [projectType, setProjectType] = useState('affordable_multifamily')
  const [unitCount, setUnitCount] = useState('')
  const [amiTargeting, setAmiTargeting] = useState('60')

  const handleSubmit = (e) => {
    e.preventDefault()
    if (!address.trim()) return
    onSubmit({ address: address.trim(), projectType, unitCount, amiTargeting })
  }

  return (
    <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6">
      <h2 className="text-lg font-bold text-gray-900 mb-1">Parcel Feasibility Analysis</h2>
      <p className="text-sm text-gray-500 mb-5">
        Enter a property address and project parameters to generate a comprehensive
        regulatory and program feasibility report.
      </p>

      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Property Address <span className="text-red-500">*</span>
          </label>
          <input
            type="text"
            value={address}
            onChange={(e) => setAddress(e.target.value)}
            placeholder="e.g. 1200 4th St SW Washington DC 20024"
            className="w-full px-3 py-2.5 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-brand-blue focus:border-transparent outline-none transition"
            required
            disabled={loading}
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Project Type</label>
          <select
            value={projectType}
            onChange={(e) => setProjectType(e.target.value)}
            className="w-full px-3 py-2.5 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-brand-blue focus:border-transparent outline-none bg-white"
            disabled={loading}
          >
            {Object.entries(PROJECT_TYPE_LABELS).map(([value, label]) => (
              <option key={value} value={value}>{label}</option>
            ))}
          </select>
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Unit Count
            </label>
            <input
              type="number"
              value={unitCount}
              onChange={(e) => setUnitCount(e.target.value)}
              placeholder="e.g. 50"
              min="1" max="2000"
              className="w-full px-3 py-2.5 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-brand-blue focus:border-transparent outline-none"
              disabled={loading}
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              AMI Targeting (%)
            </label>
            <input
              type="number"
              value={amiTargeting}
              onChange={(e) => setAmiTargeting(e.target.value)}
              placeholder="60"
              min="20" max="120"
              className="w-full px-3 py-2.5 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-brand-blue focus:border-transparent outline-none"
              disabled={loading}
            />
          </div>
        </div>

        {error && (
          <div className="p-3 bg-red-50 border border-red-200 rounded-lg">
            <p className="text-sm text-red-700">
              <strong>Error:</strong> {typeof error === 'string' ? error : JSON.stringify(error)}
            </p>
          </div>
        )}

        <button
          type="submit"
          disabled={loading || !address.trim()}
          className="w-full py-3 px-6 bg-brand-navy text-white font-semibold rounded-lg hover:bg-blue-900 disabled:opacity-50 disabled:cursor-not-allowed transition-colors text-sm"
        >
          {loading ? 'Analyzing...' : 'Run Feasibility Analysis'}
        </button>
      </form>

      <div className="mt-4 pt-4 border-t border-slate-100">
        <p className="text-xs text-gray-400">
          Covers: Zoning GIS • FEMA Flood Zones • HUD OZ & LIHTC • EPA Brownfields •
          FWS Species/Wetlands • eCFR Title 24 • ACS Demographics
        </p>
      </div>
    </div>
  )
}
