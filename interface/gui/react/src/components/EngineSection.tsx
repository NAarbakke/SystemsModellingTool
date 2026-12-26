import type { Band, EngineLayout, Station } from "@/lib/api"
import { bandPath, bladePath, streamName, type Inspection, type Range, type Scale } from "@/lib/chart"
import { heat } from "@/lib/heat"

interface Props {
  width: number
  sx: Scale
  stations: Station[]
  streams: Record<string, string[]>
  view: Inspection
  layout: EngineLayout
  range: Range
}

function radii(b: Band, x: number) {
  const end = b.x.findIndex(v => v >= x)
  if (end < 0) return [b.lo.at(-1)!, b.hi.at(-1)!]
  if (!end) return [b.lo[0], b.hi[0]]
  const t = (x - b.x[end-1]) / (b.x[end] - b.x[end-1])
  return [b.lo, b.hi].map(r => r[end-1] + t * (r[end] - r[end-1]))
}

/* Preserve the axial positions of every pin and every plot marker. The two
   streams have separate rows even where their axial positions coincide. */
export function EngineSection({ width, sx, stations, streams, view, layout, range }: Props) {
  const { active, other, pick, preview } = view
  const { gas_paths: gas, solids, labels, rods, liner } = layout
  const ppm = sx(1) - sx(0)
  const fan = !!streams.Bypass
  const bypass = (s: Station) => streamName(s.key, streams) === "Bypass"
  const core = stations.filter(s => !bypass(s))
  const outer = stations.filter(bypass)
  const top = 26
  const cy = top + 32 + layout.r_max * ppm
  const bottom = cy * 2 - top
  const sy = (r: number) => cy - r * ppm
  const colour = (t: number) => heat((t - range[0]) / (range[1] - range[0] || 1))
  const tagY = (s: Station) => fan && !bypass(s) ? bottom : top
  const pathFor = (s: Station) => gas.find(p => s.x >= p.x[0] && s.x <= p.x.at(-1)! && (bypass(s) ? p === gas.at(-1) : p !== gas.at(-1) || !fan)) ?? gas[0]
  const targetY = (s: Station) => {
    const [lo, hi] = radii(pathFor(s), s.x)
    return sy((tagY(s) === top ? 1 : -1) * (lo + hi) / 2)
  }
  const compact = width < 470 || [core, outer].some(row => row.some((s, i) => i && sx(s.x) - sx(row[i-1].x) < 34))
  const parts = labels.filter(l => l.r == null)
  const tightLabels = parts.some((p, i) => i && sx(p.x) - sx(parts[i-1].x) < (p.text.length + parts[i-1].text.length) * 3.8 + 10)
  const labelY = bottom + (fan ? 39 : 4)
  const height = compact ? bottom + 24 : labelY + (tightLabels ? 42 : 22)
  const shaftStart = sx(layout.rotors[0].x[0])
  const shaftEnd = sx(layout.rotors.at(-1)!.x[1])
  const outlets = gas.filter(p => !gas.some(q => q.x[0] === p.x.at(-1)))
  const buttons = new Map<string, HTMLButtonElement>()

  const nearest = (e: React.MouseEvent<SVGSVGElement>) => {
    const box = e.currentTarget.getBoundingClientRect()
    const x = e.clientX - box.left, y = e.clientY - box.top
    let row = core
    if (fan && x >= sx(outer[0].x) - 12 && x <= sx(outer.at(-1)!.x) + 10) {
      const [lo, hi] = radii(gas.at(-1)!, (x - sx(0)) / ppm)
      const r = Math.abs(y - cy) / ppm
      if ((r >= lo && r <= hi) || (r > hi && y < cy)) row = outer
    }
    return row.reduce((a,b) => Math.abs(sx(a.x)-x) <= Math.abs(sx(b.x)-x) ? a : b)
  }
  const tag = (s: Station) => {
    const chosen = s.key === active.key || s.key === other?.key
    return (
      <button key={s.key} ref={node => { if (node) buttons.set(s.key, node) }}
        type="button" aria-label={`${streamName(s.key, streams)} station ${s.key}, ${s.name}`}
        aria-pressed={chosen && view.pinned} title={`${s.key} · ${s.name}`}
        style={compact ? undefined : { left:sx(s.x), top:tagY(s) }}
        className={`tabular rounded-md border text-xs font-medium ${compact ? "h-10 min-w-8" : "absolute h-7 min-w-7 -translate-x-1/2 -translate-y-1/2 px-1"}
          ${s.key === active.key ? "border-pin bg-pin/15 text-pin" : s.key === other?.key ? "border-compare bg-compare/15 text-compare" : "border-line-strong bg-surface text-fg-2 hover:border-fg-3 hover:text-fg"}`}
        onPointerEnter={e => { if (e.pointerType === "mouse") preview(s.key) }}
        onClick={() => pick(s.key)}
        onKeyDown={e => {
          const row = bypass(s) ? outer : core
          const index = row.indexOf(s)
          let next: Station | undefined
          if (e.key === "ArrowRight") next = row[index+1]
          if (e.key === "ArrowLeft") next = row[index-1]
          if (fan && (e.key === "ArrowUp" || e.key === "ArrowDown")) {
            next = (e.key === "ArrowUp" ? outer : core).reduce((a,b) => Math.abs(a.x-s.x) < Math.abs(b.x-s.x) ? a : b)
          }
          if (next) { e.preventDefault(); pick(next.key); buttons.get(next.key)?.focus() }
        }}>
        {s.key}
      </button>
    )
  }
  return (
    <div className="relative">
      <svg width={width} height={height} role="img" aria-label={`Engine section, left to right. ${parts.map(p => p.text).join(", ")}`}
        className="block cursor-crosshair select-none"
        onPointerMove={e => { if (!view.pinned && e.pointerType === "mouse") preview(nearest(e).key) }}
        onClick={e => pick(nearest(e).key)}>
        <defs>
          <pattern id="dots" width="14" height="14" patternUnits="userSpaceOnUse">
            <circle cx="1" cy="1" r=".75" fill="var(--dots)" />
          </pattern>
          {gas.map((p, i) => {
            const start = p.stops[0].x, end = p.stops.at(-1)!.x
            return (
              <linearGradient key={i} id={`gas-${i}`} gradientUnits="userSpaceOnUse" x1={sx(start)} x2={sx(end)} y1="0" y2="0">
                {p.stops.map((s, k) => <stop key={k} offset={(s.x - start) / (end - start || 1)} stopColor={colour(s.Tt)} />)}
              </linearGradient>
            )
          })}
        </defs>
        <rect x={12} y={top+14} width={width-24} height={bottom-top-28} fill="url(#dots)" />
        {stations.map(s => <line key={s.key} x1={sx(s.x)} x2={sx(s.x)} y1={top+12} y2={bottom-12} stroke="var(--line)" />)}
        {[1, -1].map(sign => {
          const y = (r: number) => sy(r * sign)
          return (
            <g key={sign}>
              {gas.map((p, i) => <path key={i} d={bandPath(p, sx, y)} fill={`url(#gas-${i})`} />)}
              {rods?.r.map(r => <line key={r} x1={sx(rods.x0)} x2={sx(rods.x1)} y1={y(r)} y2={y(r)} stroke="var(--liner)" />)}
              {liner && <path transform={`translate(${sx(liner.x[0])},${y(liner.lo[0])}) scale(${sx(liner.x[1])-sx(liner.x[0])},${y(liner.hi[0])-y(liner.lo[0])})`}
                d="M1 .32 Q.78 0 .28 0 C-.06 0 -.06 1 .28 1 H1" vectorEffect="non-scaling-stroke"
                fill="none" stroke="var(--liner)" strokeWidth="1.5" />}
              {layout.stators.map((b, i) => <path key={i} d={bladePath(b, sx, y, false)} fill="var(--stator)" stroke="var(--body-line)" strokeWidth=".6" />)}
              {layout.rotors.map((b, i) => <path key={i} d={bladePath(b, sx, y, true)} fill="var(--rotor)" stroke="var(--body-line)" strokeWidth=".6" />)}
              {solids.map((b, i) => <path key={i} d={bandPath(b, sx, y)} fill={`var(--${b.kind})`} stroke={`var(--${b.kind}-line)`} strokeWidth=".9" />)}
              {/* Simplified discs and shaft connect the rotating rows inside the hub. */}
              {layout.rotors.map((b, i) => {
                const a = sx(b.x[0]), w = sx(b.x[1]) - a
                const hub = y(Math.min(...b.lo))
                return <path key={i} d={`M${a} ${hub} h${w} L${a+w*.68} ${cy} H${a+w*.32}Z`} fill="var(--casing)" />
              })}
              <line x1={shaftStart} x2={shaftEnd} y1={y(.018)} y2={y(.018)} stroke="var(--casing-line)" />
              {[gas[0], ...outlets].map((p, i) => {
                const end = i === 0 ? 0 : p.x.length-1
                const r = (p.lo[end] + p.hi[end]) / 2
                const length = Math.min(.17*ppm, 52)
                const x = sx(p.x[end]) + (i ? 7 : -length-7)
                return <path key={i} d={`M${x} ${y(r)}h${length}m-5 -3.5l5 3.5-5 3.5`} fill="none" stroke="var(--fg-3)" strokeWidth={1.3} />
              })}
            </g>
          )
        })}
        <line x1={16} x2={width-16} y1={cy} y2={cy} stroke="var(--casing-line)" strokeDasharray="9 4 2 4" />
        {fan && !compact && <>
          <text x={14} y={top+4} className="text-xs" fill="var(--fg-2)">Bypass</text>
          <text x={14} y={bottom+4} className="text-xs" fill="var(--fg-2)">Core</text>
        </>}
        {!compact && parts.map((p, i) => {
          const y = labelY + (tightLabels && i % 2 ? 19 : 0)
          return <text key={p.text} x={sx(p.x)} y={y} textAnchor="middle" fill="var(--fg-2)" className="text-xs">{p.text}</text>
        })}
        {[active,other].map((s, i) => {
          if (!s) return null
          const x = sx(s.x), y = targetY(s), color = i ? "var(--compare)" : "var(--pin)"
          return (
            <g key={s.key} stroke={color}>
              <line x1={x} x2={x} y1={top+14} y2={bottom-14} strokeDasharray="3 4" opacity=".8" />
              <line x1={x} x2={x} y1={tagY(s) === top ? top+14 : bottom-14} y2={y} strokeWidth={2} />
              {bypass(s) ? <rect x={x-4} y={y-4} width={8} height={8} fill={color} stroke="var(--bg)" strokeWidth={1.5} />
                : <circle cx={x} cy={y} r={4.5} fill={color} stroke="var(--bg)" strokeWidth={1.5} />}
              {compact && <text x={x} y={tagY(s) + (tagY(s) === top ? -6 : 16)} fill={color} stroke="none" textAnchor="middle" className="tabular text-xs">{s.key}</text>}
            </g>
          )
        })}
      </svg>
      {compact ? <div className="space-y-2 px-3 pb-3 text-xs text-fg-2">
        <p>{parts.map(l => l.text).join(" → ")}</p>
        {fan && <div className="flex flex-wrap items-center gap-1">Bypass {outer.map(tag)}</div>}
        <div className="flex flex-wrap items-center gap-1">{fan ? "Core" : "Stations"} {core.map(tag)}</div>
      </div> : <>{outer.map(tag)}{core.map(tag)}</>}
    </div>
  )
}
