import { useId, useState } from "react"
import { Maximize2, Minimize2 } from "lucide-react"
import type { PanelDef, Station } from "@/lib/api"
import { gappedLine, linear, niceTicks, type Inspection, type Scale, type Range } from "@/lib/chart"
import { fmt } from "@/lib/format"

interface Props {
  width: number
  sx: Scale
  stations: Station[]
  streams: Record<string, string[]>
  view: Inspection
  panel: PanelDef
  range: Range
  last: boolean
}

export function StationPlot({ width, sx, stations, streams, view, panel, range, last }: Props) {
  const [expanded, setExpanded] = useState(false)
  const clip = useId()
  const { active, other } = view
  const height = expanded ? 312 : 132
  const bottom = height - 12
  const left = width < 500 ? 47 : 56
  const y = linear(...range, bottom, 12)
  const byKey = Object.fromEntries(stations.map(s => [s.key, s]))
  const rows = Object.entries(streams).map(([name, keys]) => ({
    name,
    keys: keys.filter(k => name === "Core" || !streams.Core.includes(k)),
  }))
  const showAxis = (last || expanded) && rows.every(({ keys }) =>
    keys.every((k, i) => !i || sx(byKey[k].x) - sx(byKey[keys[i-1]].x) > 18))
  const unit = panel.unit === "-" ? "" : panel.unit
  const traces = Object.entries(streams).flatMap(([stream, keys]) => panel.series.map(s => ({
    stream, field: s.field, color: s.kind === "static" ? "var(--heat)" : "var(--fg)",
    points: keys.map(key => {
      const value = byKey[key][s.field]
      return { key, x: sx(byKey[key].x), y: value == null ? null : y(value * panel.scale) }
    }),
  })))
  const points = traces.flatMap(t => t.points).filter(p => p.y != null)
  const clipped = points.some(p => p.y! < 12 || p.y! > bottom)
  // Plot hits consider both axes so overlapping core and bypass stations stay independent.
  const nearest = (e: React.MouseEvent<SVGSVGElement>) => {
    const rect = e.currentTarget.getBoundingClientRect()
    const x = e.clientX - rect.left, py = e.clientY - rect.top
    const distance = (p: typeof points[number]) => Math.hypot(p.x - x, p.y! - py)
    const hit = points.reduce((a, b) => distance(a) < distance(b) ? a : b)
    if (distance(hit) < 14) return hit.key
    return stations.reduce((a, b) => {
      const da = Math.abs(sx(a.x) - x), db = Math.abs(sx(b.x) - x)
      if (da === db) {
        const dy = (s: Station) => Math.min(...points.filter(p => p.key === s.key).map(p => Math.abs(p.y! - py)))
        return dy(a) <= dy(b) ? a : b
      }
      return da < db ? a : b
    }).key
  }

  return (
    <section aria-label={panel.name} className="border-b border-line py-2 last:border-b-0">
      <div className="flex flex-wrap items-center gap-x-3 gap-y-1 px-4 text-[13px]">
        <h3 className="font-medium">{panel.name} <span className="text-xs text-fg-3">{unit && `(${unit})`}</span></h3>
        <div className="ml-auto flex flex-wrap gap-x-4 gap-y-1">
          {[active, other].map((s, i) => s && (
            <div className="tabular flex items-center gap-2 text-xs" key={s.key}>
              <span className={i ? "text-compare" : "text-pin"}>#{s.key}</span>
              {panel.series.map(({ field, kind }) => <span key={field} className={kind === "static" ? "text-heat" : ""} title={kind ?? panel.name}>
                {fmt(s[field] == null ? null : s[field] * panel.scale)}
              </span>)}
            </div>
          ))}
        </div>
        <button className="icon-button" aria-label={`${expanded ? "Collapse" : "Expand"} ${panel.name} plot`}
          aria-expanded={expanded} onClick={() => setExpanded(!expanded)}>
          {expanded ? <Minimize2 size={14} /> : <Maximize2 size={14} />}
        </button>
      </div>
      {clipped && <p className="px-4 text-xs text-heat">Some values exceed the locked range. Unlock axes to see them.</p>}
      {points.length ? (
        <svg width={width} height={height + (showAxis ? rows.length * 21 : 0)} role="img" aria-label={`${panel.name} ${unit} along the engine`} className="block cursor-crosshair select-none"
          onPointerMove={e => { if (e.pointerType === "mouse" && !view.pinned) view.preview(nearest(e)) }}
          onClick={e => view.pick(nearest(e))}>
          <clipPath id={clip}><rect x={left} y={7} width={width - left} height={height - 14} /></clipPath>
          {niceTicks(...range, expanded ? 6 : 3).map(v => (
            <g key={v}>
              <line x1={left} x2={width - 12} y1={y(v)} y2={y(v)} stroke="var(--line)" />
              <text className="tabular text-xs" fill="var(--fg-3)" x={left - 7} y={y(v)} textAnchor="end" dominantBaseline="middle">{fmt(v, 3)}</text>
            </g>
          ))}
          {stations.map(s => <line key={s.key} x1={sx(s.x)} x2={sx(s.x)} y1={8} y2={bottom} stroke="var(--line)" />)}
          {[active, other].map((s, i) => s && <line key={s.key} x1={sx(s.x)} x2={sx(s.x)} y1={5} y2={bottom}
            stroke={i ? "var(--compare)" : "var(--pin)"} strokeDasharray={i ? "2 4" : "5 3"} />)}
          <g clipPath={`url(#${clip})`}>
            {traces.map(({ stream, field, points, color }) => (
              <g key={stream + field} fill="none" stroke={color} strokeWidth={1.6}>
                <path d={gappedLine(points.map(p => [p.x, p.y]))} strokeDasharray={stream === "Bypass" ? "5 4" : undefined} />
                {points.map(({ x, y, key }) => {
                  if (y == null) return null
                  const highlight = key === active.key ? "var(--pin)" : key === other?.key ? "var(--compare)" : null
                  const r = highlight ? 4.5 : 3
                  return (
                    <g key={key} fill={highlight ?? "var(--surface)"} stroke={highlight ? "var(--surface)" : color}>
                      {stream === "Bypass" ? <rect x={x-r} y={y-r} width={2*r} height={2*r} /> : <circle cx={x} cy={y} r={r} />}
                    </g>
                  )
                })}
              </g>
            ))}
          </g>
          {showAxis && rows.map(({name, keys}, i) => (
            <g key={name} transform={`translate(0,${height + 9 + i*21})`} className="text-xs" fill="var(--fg-3)">
              <text x={10}>{rows.length === 1 ? "Stn" : name}</text>
              {keys.map(k => (
                <text key={k} x={sx(byKey[k].x)} textAnchor="middle" className="tabular"
                  fill={k === active.key ? "var(--pin)" : k === other?.key ? "var(--compare)" : "var(--fg-2)"}
                  onPointerMove={e => { e.stopPropagation(); if (e.pointerType === "mouse") view.preview(k) }}
                  onClick={e => { e.stopPropagation(); view.pick(k) }}>{k}</text>
              ))}
            </g>
          ))}
        </svg>
      ) : <p className="px-4 py-5 text-sm text-fg-2">No values available for this quantity.</p>}
    </section>
  )
}
