import type { Band, PanelDef, Station } from "./api"

/* Small chart helpers shared by the flow chart and the compressor drawing. */

export type Scale = (v: number) => number

export const linear = (d0: number, d1: number, r0: number, r1: number): Scale =>
  (v) => r0 + ((v - d0) / (d1 - d0 || 1)) * (r1 - r0)

/* SVG path of a band; sign -1 draws its mirror image below the centreline */
export function bandPath(b: Band, sx: Scale, sy: Scale, sign = 1): string {
  const top = b.x.map((x, i) => `${sx(x).toFixed(1)},${sy(sign * b.hi[i]).toFixed(1)}`)
  const bottom = b.x.map((x, i) => `${sx(x).toFixed(1)},${sy(sign * b.lo[i]).toFixed(1)}`).reverse()
  return `M${top.join("L")}L${bottom.join("L")}Z`
}

/* Line through points, broken wherever a value is missing (never interpolated across a gap) */
export function gappedLine(points: [number, number | null][]): string {
  let d = ""
  let pen = false
  for (const [x, y] of points) {
    if (y == null) { pen = false; continue }
    d += `${pen ? "L" : "M"}${x.toFixed(1)},${y.toFixed(1)}`
    pen = true
  }
  return d
}

/* Round tick values covering [lo, hi] */
export function niceTicks(lo: number, hi: number, count = 3): number[] {
  if (lo === hi) return [lo]
  const raw = (hi - lo) / count
  const mag = 10 ** Math.floor(Math.log10(raw))
  const step = [1, 2, 2.5, 5, 10].map((m) => m * mag).find((s) => s >= raw) ?? raw
  const ticks = []
  for (let t = Math.ceil(lo / step) * step; t <= hi + step * 1e-9; t += step) ticks.push(Number(t.toPrecision(12)))
  return ticks
}

/* Tapered silhouettes inside the model's row envelope. Stators attach at the casing. */
export function bladePath(row: Band, sx: Scale, sy: Scale, rotor: boolean): string {
  const x = sx(row.x[0])
  const w = sx(row.x[1]) - x
  const root = rotor ? row.lo : row.hi
  const tip = rotor ? row.hi : row.lo
  const a = sy(root[0]), b = sy(root[1])
  const c = sy(tip[0]), d = sy(tip[1])
  return `M${x},${a} Q${x + w * .32},${(a + c) / 2} ${x + w * .32},${c * .68 + d * .32}
          L${x + w * .95},${d} Q${x + w * .75},${(b + d) / 2} ${x + w},${b}Z`
}

export type Range = [number, number]
export function panelRange(panel: PanelDef, stations: Station[]): Range {
  const values = panel.series.flatMap(s => stations.map(st => st[s.field]))
    .filter((v): v is number => v != null).map(v => v * panel.scale)
  if (!values.length) return [0, 1]
  const lo = Math.min(...values), hi = Math.max(...values)
  const pad = (hi - lo || Math.abs(hi) || 1) * .12
  return [lo - pad, hi + pad]
}

export interface Inspection {
  active: Station
  other?: Station
  pinned: boolean
  preview: (key: string) => void
  pick: (key: string) => void
}

export function streamName(key: string, streams: Record<string, string[]>) {
  if (!streams.Bypass) return "Core"
  if (streams.Bypass.includes(key) && !streams.Core.includes(key)) return "Bypass"
  return streams.Core.indexOf(key) <= streams.Core.indexOf(streams.Bypass[0]) ? "Shared" : "Core"
}
