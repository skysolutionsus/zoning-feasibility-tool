import React, { useState } from 'react'

const STATUS_COLORS = {
  green: 'border-green-200 bg-green-50',
  yellow: 'border-yellow-200 bg-yellow-50',
  red: 'border-red-200 bg-red-50',
}

const STATUS_DOTS = {
  green: 'bg-green-500',
  yellow: 'bg-yellow-500',
  red: 'bg-red-500',
}

export default function FindingCard({ title, icon, status, summary, detail, detailLink, citation, source, analysis }) {
  const [expanded, setExpanded] = useState(false)

  return (
    <div className={`rounded-xl border p-4 ${STATUS_COLORS[status] || STATUS_COLORS.yellow}`}>
      <div className="flex items-start justify-between gap-2 mb-2">
        <div className="flex items-center gap-2">
          <span className="text-base">{icon}</span>
          <h4 className="text-xs font-bold text-gray-700 uppercase tracking-wide">{title}</h4>
        </div>
        <span className={`w-2.5 h-2.5 rounded-full shrink-0 mt-0.5 ${STATUS_DOTS[status] || STATUS_DOTS.yellow}`}></span>
      </div>

      <p className="text-sm font-semibold text-gray-800 leading-snug">{summary}</p>

      <button
        onClick={() => setExpanded(!expanded)}
        className="mt-2 text-xs text-blue-600 hover:text-blue-800 font-medium flex items-center gap-1 transition-colors"
      >
        {expanded ? '▲ Hide details' : '▼ Why? View sources'}
      </button>

      {expanded && (
        <div className="mt-3 pt-3 border-t border-white/60 space-y-2">
          {detail && (
            <div className="text-xs text-gray-700 leading-relaxed whitespace-pre-line bg-white/60 rounded-lg p-3">
              {detail}
              {detailLink && (
                <a
                  href={detailLink.url}
                  target="_blank"
                  rel="noreferrer"
                  className="mt-2 flex items-center gap-1 text-blue-600 hover:text-blue-800 font-medium underline"
                >
                  {detailLink.label} ↗
                </a>
              )}
            </div>
          )}
          {analysis && (
            <div className="text-xs text-gray-600 leading-relaxed bg-white/40 rounded-lg p-3">
              <p className="font-semibold text-gray-700 mb-1">AI Analysis:</p>
              {analysis}
            </div>
          )}
          {citation && (
            <div className="text-xs text-gray-600 bg-white/60 rounded p-2">
              <span className="font-medium">Citation: </span>{citation}
            </div>
          )}
          {source && (
            <p className="text-xs text-gray-500">
              <span className="font-medium">Data Source: </span>{source}
            </p>
          )}
        </div>
      )}
    </div>
  )
}
