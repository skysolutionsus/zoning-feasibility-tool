import React from 'react'

const TYPE_CONFIG = {
  zoning_code: { label: 'Zoning Code', color: 'bg-purple-100 text-purple-700', icon: '🗺️' },
  federal_regulation: { label: 'Federal Regulation', color: 'bg-blue-100 text-blue-700', icon: '📋' },
  spatial_data: { label: 'Spatial Data', color: 'bg-green-100 text-green-700', icon: '📍' },
  demographic_data: { label: 'Demographics', color: 'bg-yellow-100 text-yellow-700', icon: '📊' },
  geocoding: { label: 'Geocoding', color: 'bg-gray-100 text-gray-700', icon: '🌐' },
  unknown: { label: 'Source', color: 'bg-gray-100 text-gray-600', icon: '📄' },
}

export default function SourcesPanel({ sources }) {
  if (!sources || sources.length === 0) {
    return (
      <div className="mt-2 p-4 bg-white border border-slate-200 rounded-xl">
        <p className="text-xs text-gray-500">No source citations available.</p>
      </div>
    )
  }

  return (
    <div className="mt-2 bg-white border border-slate-200 rounded-xl overflow-hidden">
      <div className="px-4 py-3 bg-slate-50 border-b border-slate-200">
        <p className="text-xs font-bold text-gray-700 uppercase tracking-wide">
          Regulatory Sources & Data Citations
        </p>
        <p className="text-xs text-gray-500 mt-0.5">
          All sources retrieved at report generation time. Versions and dates logged for audit.
        </p>
      </div>
      <div className="divide-y divide-slate-100">
        {sources.map((src, i) => {
          const cfg = TYPE_CONFIG[src.type] || TYPE_CONFIG.unknown
          return (
            <div key={i} className="px-4 py-3 flex items-start gap-3">
              <span className="text-base mt-0.5 shrink-0">{cfg.icon}</span>
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 flex-wrap mb-1">
                  <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${cfg.color}`}>
                    {cfg.label}
                  </span>
                  {src.jurisdiction && (
                    <span className="text-xs text-gray-500">{src.jurisdiction}</span>
                  )}
                </div>
                <p className="text-xs font-medium text-gray-800 truncate">
                  {src.source || src.citation || 'Unknown source'}
                </p>
                <div className="flex items-center gap-3 mt-0.5 flex-wrap">
                  {src.citation && src.citation !== src.source && (
                    <p className="text-xs text-gray-500">{src.citation}</p>
                  )}
                  {src.version && (
                    <p className="text-xs text-gray-500">Version: {src.version}</p>
                  )}
                  {src.retrieved && (
                    <p className="text-xs text-gray-500">Retrieved: {src.retrieved}</p>
                  )}
                </div>
                {src.url && (
                  <a
                    href={src.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-xs text-blue-700 hover:text-blue-800 hover:underline mt-0.5 inline-block truncate max-w-full"
                  >
                    {src.url}
                  </a>
                )}
              </div>
            </div>
          )
        })}
      </div>
      <div className="px-4 py-2 bg-slate-50 border-t border-slate-200">
        <p className="text-xs text-gray-500">
          {sources.length} sources cited | All data retrieval timestamps logged in audit log
        </p>
      </div>
    </div>
  )
}
