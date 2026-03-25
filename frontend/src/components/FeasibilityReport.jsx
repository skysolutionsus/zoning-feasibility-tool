import { useState } from 'react'
import FindingCard from './FindingCard'
import ConflictBanner from './ConflictBanner'
import SourcesPanel from './SourcesPanel'

const STATUS_CONFIG = {
  green: {
    bg: 'bg-green-50',
    border: 'border-green-300',
    badge: 'bg-green-100 text-green-800 border-green-200',
    icon: '✅',
    label: 'FEASIBLE',
    dot: 'bg-green-500',
  },
  yellow: {
    bg: 'bg-yellow-50',
    border: 'border-yellow-300',
    badge: 'bg-yellow-100 text-yellow-800 border-yellow-200',
    icon: '⚠️',
    label: 'CONDITIONAL',
    dot: 'bg-yellow-500',
  },
  red: {
    bg: 'bg-red-50',
    border: 'border-red-300',
    badge: 'bg-red-100 text-red-800 border-red-200',
    icon: '🚫',
    label: 'BARRIERS DETECTED',
    dot: 'bg-red-500',
  },
}

function StatusBadge({ status }) {
  const cfg = STATUS_CONFIG[status] || STATUS_CONFIG.yellow
  return (
    <span className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold border ${cfg.badge}`}>
      <span className={`w-2 h-2 rounded-full ${cfg.dot}`}></span>
      {cfg.label}
    </span>
  )
}

function SectionHeader({ title, icon }) {
  return (
    <div className="flex items-center gap-2 mb-3">
      <span className="text-lg">{icon}</span>
      <h3 className="text-sm font-bold text-gray-800 uppercase tracking-wide">{title}</h3>
    </div>
  )
}


function ProgramPill({ program }) {
  return (
    <div className={`p-3 rounded-lg border ${program.eligible
      ? 'bg-green-50 border-green-200'
      : 'bg-gray-50 border-gray-200 opacity-60'
    }`}>
      <div className="flex items-start justify-between gap-2">
        <div>
          <p className={`text-xs font-semibold ${program.eligible ? 'text-green-800' : 'text-gray-500'}`}>
            {program.eligible ? '✓' : '✗'} {program.name}
          </p>
          <p className="text-xs text-gray-500 mt-0.5">{program.type}</p>
        </div>
        <span className="text-xs text-gray-500 whitespace-nowrap">{program.cfr_citation}</span>
      </div>
      <p className="text-xs text-gray-600 mt-1.5 leading-relaxed">{program.eligibility_notes}</p>
    </div>
  )
}

export default function FeasibilityReport({ report }) {
  const [showSources, setShowSources] = useState(false)
  const cfg = STATUS_CONFIG[report.overall_status] || STATUS_CONFIG.yellow

  const eligiblePrograms = report.hud_programs?.filter(p => p.eligible) || []
  const ineligiblePrograms = report.hud_programs?.filter(p => !p.eligible) || []
  const blockingConflicts = report.conflicts?.filter(c => c.severity === 'BLOCKING') || []
  const warningConflicts = report.conflicts?.filter(c => c.severity === 'WARNING') || []

  return (
    <div className="space-y-4">
      {/* Report Header */}
      <div className={`rounded-xl border-2 p-5 ${cfg.bg} ${cfg.border}`}>
        <div className="flex items-start justify-between gap-4 mb-3">
          <div>
            <div className="flex items-center gap-2 mb-1">
              <span className="text-2xl">{cfg.icon}</span>
              <StatusBadge status={report.overall_status} />
            </div>
            <h2 className="text-base font-bold text-gray-900 mt-2 leading-snug">
              {report.matched_address}
            </h2>
            <p className="text-xs text-gray-500 mt-1">
              {report.project_type?.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())}
              {report.unit_count ? ` · ${report.unit_count} units` : ''}
              {report.ami_targeting ? ` · ${report.ami_targeting}% AMI` : ''}
            </p>
          </div>
          <div className="text-right text-xs text-gray-500 shrink-0">
            <p>Generated</p>
            <p>{new Date(report.report_generated_at).toLocaleString()}</p>
          </div>
        </div>
        <p className="text-sm text-gray-700 leading-relaxed">{report.executive_summary}</p>

        {/* Human Review Banner */}
        {report.human_review_recommended && (
          <div className="mt-3 p-3 bg-orange-50 border border-orange-200 rounded-lg flex items-start gap-2">
            <span className="text-orange-500 text-base shrink-0">👁</span>
            <div>
              <p className="text-xs font-bold text-orange-800">Human Review Recommended</p>
              <p className="text-xs text-orange-700 mt-0.5">
                {report.human_review_reason || 'Regulatory ambiguity detected — consult a licensed professional before proceeding.'}
              </p>
            </div>
          </div>
        )}

        {/* Staleness Warnings */}
        {report.staleness_warnings?.length > 0 && (
          <div className="mt-3 space-y-1">
            {report.staleness_warnings.map((w, i) => (
              <p key={i} className="text-xs text-amber-700 bg-amber-50 border border-amber-200 rounded px-2 py-1">{w}</p>
            ))}
          </div>
        )}

        <div className="mt-3 flex items-center gap-4 text-xs text-gray-500">
          <span>📍 {report.lat?.toFixed(5)}, {report.lng?.toFixed(5)}</span>
          {report.tract_geoid && <span>Census Tract: {report.tract_geoid}</span>}
          {report.county_fips && <span>County FIPS: {report.county_fips}</span>}
        </div>
      </div>

      {/* Conflicts */}
      {blockingConflicts.length > 0 && (
        <div>
          {blockingConflicts.map((c, i) => <ConflictBanner key={i} conflict={c} />)}
        </div>
      )}

      {/* Key Findings Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        {/* Flood Zone */}
        <FindingCard
          title="Flood Zone"
          icon="🌊"
          status={report.flood_zone?.sfha ? 'red' : report.flood_zone?.risk_level === 'MINIMAL' ? 'green' : 'yellow'}
          summary={`Zone ${report.flood_zone?.fld_zone || 'Unknown'} — ${report.flood_zone?.risk_level || 'Unknown'} Risk`}
          detail={
            `SFHA: ${report.flood_zone?.sfha ? 'YES — Special Flood Hazard Area' : 'No'}\n` +
            `FIRM Panel: ${report.flood_zone?.firm_panel || 'N/A'}\n` +
            `Effective: ${report.flood_zone?.effective_date || 'N/A'}\n` +
            (report.flood_zone?.sfha ? 'Flood insurance mandatory under 42 USC 4012a. HUD environmental review required per 24 CFR Part 58.' : 'Standard flood risk — verify with FIRM panel for specific parcel.')
          }
          citation={`FEMA NFHL Layer 28 | FIRM Panel ${report.flood_zone?.firm_panel || 'N/A'}, eff. ${report.flood_zone?.effective_date || 'N/A'}`}
          source={report.flood_zone?.source}
        />

        {/* Opportunity Zone */}
        <FindingCard
          title="Opportunity Zone"
          icon="🏘️"
          status={report.opportunity_zone?.in_oz ? 'green' : 'yellow'}
          summary={report.opportunity_zone?.in_oz ? 'YES — In Opportunity Zone' : 'NOT in Opportunity Zone'}
          detail={
            report.opportunity_zone?.in_oz
              ? `Census Tract GEOID: ${report.opportunity_zone?.geoid || report.tract_geoid || 'N/A'}\nQualifies for OZ tax deferral / capital gains exclusion (IRC § 1400Z-2). Enables LIHTC + OZ stacking strategy.`
              : 'This parcel is not designated as a Qualified Opportunity Zone under IRC § 1400Z-1. OZ tax incentives not available for this site.'
          }
          citation={`HUD Opportunity Zones Dataset | GEOID: ${report.opportunity_zone?.geoid || 'N/A'}`}
          source={report.opportunity_zone?.source}
        />

        {/* Zoning */}
        <FindingCard
          title="Zoning"
          icon="🗺️"
          status={report.zoning?.zone_code ? 'green' : 'yellow'}
          summary={report.zoning?.zone_code ? `${report.zoning.zone_code}${report.zoning.city ? ` (${report.zoning.city})` : ''}` : 'Zoning data not available for this city'}
          detail={
            report.zoning?.zone_code
              ? `Zone: ${report.zoning.zone_code}\nDescription: ${report.zoning.zone_description || 'See zoning code'}\nCity: ${report.zoning.city || 'N/A'}\nData Date: ${report.zoning.zoning_code_date || 'N/A'}`
              : report.zoning?.code_url
                ? `Live zoning GIS available for DC, Chicago, Denver, and Fairfax County VA only.\n\nVerify zoning at official code: ${report.zoning.code_url}`
                : 'Live zoning GIS available for DC, Chicago, Denver, and Fairfax County VA only. Consult the local planning department for this city.'
          }
          detailLink={!report.zoning?.zone_code && report.zoning?.code_url ? { label: 'Open official zoning code', url: report.zoning.code_url } : null}
          citation={report.zoning?.source || 'N/A'}
          source={report.zoning?.source}
          analysis={report.zoning_analysis}
        />

        {/* Environmental */}
        <FindingCard
          title="Environmental Flags"
          icon="🌿"
          status={
            (report.brownfields?.count > 0 || report.wetlands?.present || report.species?.present)
              ? 'yellow' : 'green'
          }
          summary={[
            report.brownfields?.count > 0 ? `${report.brownfields.count} brownfield(s) within 500ft` : null,
            report.wetlands?.present ? `Wetlands: ${report.wetlands.types.join(', ')}` : null,
            report.species?.present ? `${report.species.species_count} species of concern` : null,
            (!report.brownfields?.count && !report.wetlands?.present && !report.species?.present) ? 'No major environmental flags' : null,
          ].filter(Boolean).join(' · ')}
          detail={
            `Brownfields (500ft): ${report.brownfields?.count || 0}\n` +
            `Wetlands: ${report.wetlands?.present ? report.wetlands.types.join(', ') : 'None detected'}\n` +
            `Species of Concern: ${report.species?.present ? report.species.species_count : 0}\n` +
            `${report.brownfields?.count > 0 ? 'EPA Phase I/II assessment recommended before site acquisition.' : ''}` +
            `${report.wetlands?.present ? '\nWetlands present — Section 404 CWA permit may be required.' : ''}`
          }
          citation={`EPA ACRES MapServer/0 | FWS NWI | FWS IPaC`}
          source="EPA ACRES, FWS NWI, FWS IPaC"
          analysis={report.environmental_analysis}
        />
      </div>

      {/* Demographics */}
      {report.acs_data && (
        <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-5">
          <SectionHeader title="Area Demographics (ACS 5-Year 2022)" icon="📊" />
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
            {[
              { label: 'Median Income', value: report.acs_data.median_income ? `$${report.acs_data.median_income.toLocaleString()}` : null },
              { label: 'Median Rent', value: report.acs_data.median_rent ? `$${report.acs_data.median_rent.toLocaleString()}/mo` : null },
              { label: 'Cost-Burdened Renters', value: report.acs_data.cost_burden_pct ? `${report.acs_data.cost_burden_pct}%` : null, highlight: report.acs_data.cost_burden_pct > 30 },
              { label: 'Total Population', value: report.acs_data.total_population?.toLocaleString() },
            ].filter(d => d.value).map((d, i) => (
              <div key={i} className={`p-3 rounded-lg ${d.highlight ? 'bg-orange-50 border border-orange-200' : 'bg-slate-50 border border-slate-100'}`}>
                <p className="text-xs text-gray-500">{d.label}</p>
                <p className={`text-lg font-bold ${d.highlight ? 'text-orange-700' : 'text-gray-900'}`}>{d.value}</p>
              </div>
            ))}
          </div>
          <p className="text-xs text-gray-500 mt-2">Source: {report.acs_data.source}</p>
        </div>
      )}

      {/* EJScreen / Justice40 */}
      {report.ejscreen && (
        <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-5">
          <SectionHeader title="Environmental Justice (EJScreen 2023)" icon="⚖️" />
          <div className="flex items-center gap-2 mb-3">
            {report.ejscreen.justice40_designated ? (
              <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-bold bg-purple-100 text-purple-800 border border-purple-200">
                ✓ Justice40 Designated Community
              </span>
            ) : (
              <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-medium bg-gray-100 text-gray-600 border border-gray-200">
                Not Justice40 Designated
              </span>
            )}
          </div>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
            {[
              {
                label: 'Lead Paint Risk',
                value: report.ejscreen.lead_paint_percentile != null ? `${report.ejscreen.lead_paint_percentile}th pctile` : null,
                highlight: report.ejscreen.lead_paint_percentile > 75,
              },
              {
                label: 'Diesel Particulate',
                value: report.ejscreen.diesel_percentile != null ? `${report.ejscreen.diesel_percentile}th pctile` : null,
                highlight: report.ejscreen.diesel_percentile > 75,
              },
              {
                label: 'Cancer Risk',
                value: report.ejscreen.cancer_percentile != null ? `${report.ejscreen.cancer_percentile}th pctile` : null,
                highlight: report.ejscreen.cancer_percentile > 75,
              },
              {
                label: 'Low-Income Pop.',
                value: report.ejscreen.low_income_pct != null ? `${(report.ejscreen.low_income_pct * 100).toFixed(0)}%` : null,
                highlight: report.ejscreen.low_income_pct > 0.6,
              },
            ].filter(d => d.value).map((d, i) => (
              <div key={i} className={`p-3 rounded-lg ${d.highlight ? 'bg-orange-50 border border-orange-200' : 'bg-slate-50 border border-slate-100'}`}>
                <p className="text-xs text-gray-500">{d.label}</p>
                <p className={`text-base font-bold ${d.highlight ? 'text-orange-700' : 'text-gray-900'}`}>{d.value}</p>
                <p className="text-xs text-gray-500">national</p>
              </div>
            ))}
          </div>
          <p className="text-xs text-gray-500 mt-2">
            Source: {report.ejscreen.version} — Percentiles are national. Values above 75th percentile flagged.{' '}
            <a href="https://gaftp.epa.gov/EJScreen/" target="_blank" rel="noopener noreferrer" className="underline hover:text-gray-600">EPA EJScreen data</a>
          </p>
        </div>
      )}

      {/* Federal Programs */}
      <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-5">
        <SectionHeader title="Federal Program Eligibility" icon="🏛️" />
        {report.program_analysis && (
          <p className="text-sm text-gray-600 mb-3 leading-relaxed">{report.program_analysis}</p>
        )}
        {eligiblePrograms.length > 0 && (
          <div>
            <p className="text-xs font-semibold text-green-700 mb-2 uppercase tracking-wide">
              Potentially Eligible ({eligiblePrograms.length})
            </p>
            <div className="space-y-2 mb-4">
              {eligiblePrograms.map((p, i) => <ProgramPill key={i} program={p} />)}
            </div>
          </div>
        )}
        {ineligiblePrograms.length > 0 && (
          <details className="group">
            <summary className="text-xs text-gray-500 cursor-pointer hover:text-gray-700 select-none">
              Show {ineligiblePrograms.length} ineligible programs ▾
            </summary>
            <div className="mt-2 space-y-2">
              {ineligiblePrograms.map((p, i) => <ProgramPill key={i} program={p} />)}
            </div>
          </details>
        )}
      </div>

      {/* Warning Conflicts */}
      {warningConflicts.length > 0 && (
        <div className="space-y-3">
          <h3 className="text-sm font-bold text-gray-700 flex items-center gap-2">
            <span>⚠️</span> Regulatory Warnings ({warningConflicts.length})
          </h3>
          {warningConflicts.map((c, i) => <ConflictBanner key={i} conflict={c} />)}
        </div>
      )}

      {/* Recommended Next Steps */}
      {report.recommended_next_steps && (
        <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-5">
          <SectionHeader title="Recommended Next Steps" icon="📋" />
          <div className="text-sm text-gray-700 leading-relaxed whitespace-pre-line">
            {report.recommended_next_steps}
          </div>
        </div>
      )}

      {/* eCFR Version */}
      {report.ecfr_last_amended && (
        <div className="bg-blue-50 border border-blue-200 rounded-lg px-4 py-2 flex items-center gap-2">
          <span className="text-blue-400 text-sm">📋</span>
          <p className="text-xs text-blue-700">
            <strong>eCFR Title 24 (HUD Regulations)</strong> — Current as of{' '}
            <strong>{report.ecfr_last_amended}</strong>. Retrieved fresh at report generation time.
          </p>
        </div>
      )}

      {/* Sources */}
      <div>
        <button
          onClick={() => setShowSources(!showSources)}
          className="w-full flex items-center justify-between px-4 py-3 bg-white border border-slate-200 rounded-xl text-sm font-medium text-gray-600 hover:bg-slate-50 transition-colors"
        >
          <span className="flex items-center gap-2">
            <span>📎</span>
            <span>Data Sources & Citations ({report.sources?.length || 0})</span>
          </span>
          <span className="text-gray-500">{showSources ? '▲' : '▼'}</span>
        </button>
        {showSources && <SourcesPanel sources={report.sources} />}
      </div>

      {/* Legal Disclaimer */}
      <div className="bg-gray-50 border border-gray-200 rounded-xl p-4">
        <p className="text-xs text-gray-500 leading-relaxed">
          <strong className="text-gray-700">Legal Disclaimer:</strong>{' '}
          {report.disclaimer || 'This report is generated by an AI system for research assistance only. It does not constitute legal advice. Users must independently verify all regulatory citations before making development decisions.'}
        </p>
        <p className="text-xs text-gray-500 mt-1">
          Report ID: {report.report_generated_at} | eCFR: {report.ecfr_last_amended || 'N/A'}
        </p>
      </div>
    </div>
  )
}
