import type { Compressor } from "@/lib/api"
import { bandPath, bladePath, linear, niceTicks } from "@/lib/chart"
import { fmt } from "@/lib/format"
import { useWidth } from "@/lib/useWidth"

export interface StageProps {
  compressor: Compressor
  stage: number | null
  selected: number | null
  onStage: (stage: number | null) => void
  onPick: (stage: number) => void
}

export function CompressorChart({ compressor: c, stage, onStage, onPick }: StageProps) {
  const [ref, width] = useWidth<HTMLDivElement>()
  const maxRadius = Math.max(...c.annulus.hi) + .008
  const ppm = Math.min(Math.max(1,width-76) / c.length, 280 / maxRadius)
  const x0 = (width-c.length*ppm)/2 + 12
  const sx = linear(0, c.length, x0, x0+c.length*ppm)
  const baseline = 72 + maxRadius * ppm
  const sy = (r: number) => baseline-r*ppm
  const hub = { x:c.annulus.x, lo:c.annulus.x.map(() => 0), hi:c.annulus.lo }
  const casing = { x:c.annulus.x, lo:c.annulus.hi, hi:c.annulus.hi.map(r=>r+.008) }
  const current = stage == null ? null : c.stages[stage]
  const span = stage == null ? null : c.spans[stage+1]
  const compact = c.spans.some(s => sx(s.x1) - sx(s.x0) < 28)
  const mid = sx(c.length / 2)
  return (
    <div ref={ref} className="w-full">
      <div className="flex flex-wrap justify-between gap-2 px-1 text-xs text-fg-2">
        <span>Radius (mm)</span>
        <span>Axial length {fmt(c.length*1000)} mm →</span>
      </div>
      {width > 0 && (
        <svg width={width} height={baseline+32} className="block select-none" role="img" aria-label="Compressor half section from inlet to exit"
          onPointerLeave={() => onStage(null)}>
          <path d={bandPath(c.annulus,sx,sy)} fill="var(--annulus)" />
          {c.stators.map((b,i) => <path key={i} d={bladePath(b,sx,sy,false)} fill="var(--stator)" />)}
          {c.rotors.map((b,i) => <path key={i} d={bladePath(b,sx,sy,true)} fill="var(--rotor)" />)}
          <path d={bandPath(hub,sx,sy)} fill="var(--body)" stroke="var(--body-line)" />
          <path d={bandPath(casing,sx,sy)} fill="var(--casing)" stroke="var(--casing-line)" />
          <line x1={x0-6} x2={sx(c.length)+8} y1={baseline} y2={baseline} stroke="var(--casing-line)" strokeDasharray="8 4 2 4" />
          <g className="text-xs" fill="var(--fg-2)" textAnchor="middle">
            <text x={mid} y={baseline+20}>Centreline</text>
            {maxRadius*ppm > 80 && <text x={mid} y={sy(Math.min(...c.annulus.lo)/2)}>Hub</text>}
            <text x={mid} y={64}>Casing</text>
          </g>
          {niceTicks(0,maxRadius*1000,Math.max(1,Math.floor(maxRadius*ppm/42))).map(r => (
            <text key={r} x={x0-9} y={sy(r/1000)} textAnchor="end" dominantBaseline="middle" className="tabular text-xs" fill="var(--fg-3)">{r}</text>
          ))}
          {c.spans.map((s,i) => {
            const n = i-1, isStage = n >= 0 && n < c.stages.length
            const on = isStage && n === stage
            const x = sx(s.x0), w = sx(s.x1)-x
            const label = isStage ? `S${n+1}` : s.name
            return (
              <g key={s.name} className={isStage ? "cursor-pointer" : ""}
                onPointerEnter={e => { if (e.pointerType === "mouse") onStage(isStage ? n : null) }}
                onClick={() => { if (isStage) onPick(n) }}>
                <title>{isStage ? s.name : i ? "Exit guide vane" : "Inlet guide vane"}</title>
                <rect x={x} y={7} width={w} height={baseline-7} fill={on ? "var(--pin)" : "transparent"} fillOpacity=".12" />
                <line x1={x} x2={x} y1={7} y2={baseline} stroke="var(--line-strong)" strokeDasharray="2 4" />
                {(!compact || (isStage && w > 23)) && <text x={x+w/2} y={23} textAnchor="middle" className="tabular text-xs" fill={on ? "var(--pin)" : "var(--fg)"}>{label}</text>}
                {w > 32 && <text x={x+w/2} y={41} textAnchor="middle" className="tabular text-xs" fill="var(--fg-2)">{fmt((s.x1-s.x0)*1000,3)}</text>}
              </g>
            )
          })}
          {current && span && (
            <path pointerEvents="none" stroke="var(--pin)" fill="none" strokeWidth="1.5"
              d={`M${sx(span.x0)} ${sy(current.r_hub)}h-4h8h-4V${sy(current.r_tip)}h-4h8 M${sx(span.x0)} 48H${sx(span.x1)}`} />
          )}
        </svg>
      )}
    </div>
  )
}
