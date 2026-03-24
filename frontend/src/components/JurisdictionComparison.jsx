import RegulatoryScoreCard from './RegulatoryScoreCard'
import SourcesPanel from './SourcesPanel'

function ComparisonBar({ jurisdictions }) {
  if (!jurisdictions.length) return null
  const max = Math.max(...jurisdictions.map(j => j.impact_score.total_score))
  const COLORS = ['bg-green-400', 'bg-yellow-400', 'bg-red-400']

  return (
    <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-5">
      <p className="text-xs font-bold text-gray-600 uppercase tracking-wide mb-4">
        Regulatory Impact Score Comparison
        <span className="ml-2 font-normal normal-case text-gray-500">(higher = more permissive)</span>
      </p>
      <div className="space-y-3">
        {jurisdictions.map((j, i) => {
          const pct = max > 0 ? Math.round((j.impact_score.total_score / max) * 100) : 0
          return (
            <div key={j.city} className="flex items-center gap-3">
              <span className="text-sm font-semibold text-gray-700 w-16 shrink-0">{j.city}</span>
              <div className="flex-1 bg-gray-100 rounded-full h-4 relative">
                <div
                  className={`${COLORS[i] || 'bg-blue-400'} h-4 rounded-full transition-all`}
                  style={{ width: `${pct}%` }}
                />
              </div>
              <span className="text-sm font-bold text-gray-800 w-10 text-right">
                {j.impact_score.total_score.toFixed(0)}
              </span>
            </div>
          )
        })}
      </div>
      <div className="mt-3 grid grid-cols-5 gap-2 text-center border-t border-gray-100 pt-3">
        {['Density', 'Height', 'Parking', 'FAR', 'By-Right'].map((label, li) => {
          const keys = ['density_score', 'height_score', 'parking_score', 'far_score', 'by_right_score']
          return (
            <div key={label}>
              <p className="text-xs text-gray-500 mb-1">{label}</p>
              {jurisdictions.map((j, i) => (
                <div key={j.city} className="flex items-center justify-center gap-0.5 mb-0.5">
                  <span className={`w-2 h-2 rounded-full ${COLORS[i] || 'bg-blue-400'}`} />
                  <span className="text-xs font-medium text-gray-700">{j.impact_score[keys[li]]}</span>
                </div>
              ))}
            </div>
          )
        })}
      </div>
    </div>
  )
}

export default function JurisdictionComparison({ response, onRefreshComplete }) {
  const { jurisdictions, ranked, ai_summary, sources, generated_at, methodology_note } = response

  const winner = jurisdictions[0]

  return (
    <div className="space-y-5">
      {/* Winner banner */}
      <div className="bg-green-50 border border-green-200 rounded-xl px-5 py-4 flex items-start gap-3">
        <span className="text-2xl shrink-0">🏆</span>
        <div>
          <p className="text-sm font-bold text-green-800">
            Best for your project: {winner?.city} (RIS: {winner?.impact_score.total_score.toFixed(0)}/100)
          </p>
          <p className="text-sm text-green-700 mt-1 leading-relaxed">{ai_summary}</p>
        </div>
      </div>

      {/* Bar chart */}
      <ComparisonBar jurisdictions={jurisdictions} />

      {/* Score cards grid — columns adapt to number of jurisdictions */}
      <div className={`grid grid-cols-1 gap-4 ${
        jurisdictions.length === 2 ? 'md:grid-cols-2' :
        jurisdictions.length === 3 ? 'md:grid-cols-3' :
        jurisdictions.length === 4 ? 'md:grid-cols-2 lg:grid-cols-4' :
        'md:grid-cols-2 lg:grid-cols-3'
      }`}>
        {jurisdictions.map((j, i) => (
          <RegulatoryScoreCard
            key={j.city}
            analysis={j}
            rank={i + 1}
            onRefreshComplete={onRefreshComplete}
          />
        ))}
      </div>

      {/* Methodology note */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg px-4 py-3">
        <p className="text-xs font-semibold text-blue-700 mb-1">📐 Scoring Methodology (v1.0)</p>
        <p className="text-xs text-blue-600 leading-relaxed">
          RIS = sum of five components (Density, Height, Parking, FAR, By-Right), each scored 0–20.
          Breakpoints derived from HUD OHPE Regulatory Burden framework and Harvard JCHS cross-city benchmarks.
          Zoning constraints extracted by Claude claude-sonnet-4-6 from official city zoning codes.
        </p>
        <details className="mt-1">
          <summary className="text-xs text-blue-700 cursor-pointer hover:text-blue-800">Full methodology note ▾</summary>
          <p className="text-xs text-blue-600 mt-1 leading-relaxed">{methodology_note}</p>
        </details>
      </div>

      {/* Sources */}
      <div>
        <details>
          <summary className="text-xs text-gray-500 cursor-pointer hover:text-gray-700 px-1">
            📎 Data Sources & Citations ({sources?.length || 0}) ▾
          </summary>
          <div className="mt-2">
            <SourcesPanel sources={sources} />
          </div>
        </details>
      </div>

      {/* Footer */}
      <div className="bg-gray-50 border border-gray-200 rounded-xl p-4">
        <p className="text-xs text-gray-500 leading-relaxed">
          <strong className="text-gray-700">Legal Disclaimer:</strong>{' '}
          This regulatory comparison is generated by an AI system for research and planning purposes only.
          It does not constitute legal, zoning, or development advice. Zoning constraints are extracted
          from public sources and may not reflect the most current amendments. Users must independently
          verify all regulatory information before making development decisions.
        </p>
        <p className="text-xs text-gray-500 mt-1">
          Generated: {new Date(generated_at).toLocaleString()} | Model: claude-sonnet-4-6 | RIS Methodology v1.0
        </p>
      </div>
    </div>
  )
}
