import React, { useState } from 'react'

const SEVERITY_CONFIG = {
  BLOCKING: {
    bg: 'bg-red-50',
    border: 'border-red-400',
    header: 'bg-red-600',
    icon: '🚫',
    badge: 'bg-red-100 text-red-800',
  },
  WARNING: {
    bg: 'bg-orange-50',
    border: 'border-orange-300',
    header: 'bg-orange-500',
    icon: '⚠️',
    badge: 'bg-orange-100 text-orange-800',
  },
}

export default function ConflictBanner({ conflict }) {
  const [expanded, setExpanded] = useState(conflict.severity === 'BLOCKING')
  const cfg = SEVERITY_CONFIG[conflict.severity] || SEVERITY_CONFIG.WARNING

  return (
    <div className={`rounded-xl border-2 overflow-hidden ${cfg.bg} ${cfg.border}`}>
      {/* Header */}
      <div className={`px-4 py-2 flex items-center justify-between ${cfg.header}`}>
        <div className="flex items-center gap-2">
          <span className="text-sm">{cfg.icon}</span>
          <span className="text-xs font-bold text-white uppercase tracking-wide">
            Regulatory Conflict: {conflict.conflict_type?.replace(/_/g, ' ')}
          </span>
          <span className={`text-xs px-2 py-0.5 rounded-full font-semibold ${cfg.badge} bg-white/20 text-white`}>
            {conflict.severity}
          </span>
        </div>
        <button
          onClick={() => setExpanded(!expanded)}
          className="text-white/80 hover:text-white text-xs"
        >
          {expanded ? '▲' : '▼'}
        </button>
      </div>

      {/* Body */}
      <div className="px-4 py-3">
        <p className="text-sm text-gray-800 leading-relaxed">{conflict.description}</p>

        <button
          onClick={() => setExpanded(!expanded)}
          className="mt-2 text-xs text-blue-600 hover:text-blue-800 font-medium"
        >
          {expanded ? '▲ Hide citations' : '▼ View citations'}
        </button>

        {expanded && (
          <div className="mt-3 grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div className="bg-white rounded-lg p-3 border border-gray-200">
              <p className="text-xs font-bold text-gray-700 mb-1">Local Rule</p>
              <p className="text-xs text-gray-600">{conflict.local_rule}</p>
              <p className="text-xs text-blue-600 mt-1 font-medium">{conflict.local_citation}</p>
            </div>
            <div className="bg-white rounded-lg p-3 border border-gray-200">
              <p className="text-xs font-bold text-gray-700 mb-1">Federal Rule</p>
              <p className="text-xs text-gray-600">{conflict.federal_rule}</p>
              <p className="text-xs text-blue-600 mt-1 font-medium">{conflict.federal_citation}</p>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
