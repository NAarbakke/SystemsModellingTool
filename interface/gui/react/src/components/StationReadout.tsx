import { ArrowLeftRight, Pin, PinOff, X } from "lucide-react"
import type { Station, StationState } from "@/lib/api"
import { type Inspection, streamName } from "@/lib/chart"
import { fmt } from "@/lib/format"
import { Help } from "./Help"

const properties: [string, string, keyof StationState, keyof StationState, number][] = [
  ["Temperature", "K", "Tt", "T", 1],
  ["Pressure", "kPa", "Pt", "P", .001],
  ["Density", "kg/m³", "rho_t", "rho", 1],
]
const quantities: [string, string, keyof StationState][] = [
  ["Velocity", "m/s", "V"], ["Mach", "", "M"], ["Mass flow", "kg/s", "m_dot"],
]

interface Props {
  stations: Station[]
  streams: Record<string, string[]>
  view: Inspection
  change: (key: string) => void
  onPin: () => void
  onCompare: () => void
}

export function StationReadout({ stations, streams, view, change, onPin, onCompare }: Props) {
  const { active, other, pinned, pick } = view
  const selected = other ? [active, other] : [active]
  return (
    <aside aria-label="Station readings" className="station-readout px-4 py-4">
      <div className="flex items-center justify-between gap-2">
        <h3 className="flex items-center gap-1 text-[14px] font-semibold">
          {other ? "Compare stations" : "Station"}
          <Help label="Station selection">{other
            ? "The first station stays fixed. Choose another number or plotted point to change the second station."
            : "Hover to inspect. Click a station or a plot point to pin it. Use the arrow keys on a station button to move along the engine or switch streams."}</Help>
        </h3>
        {other ? <button className="icon-button" aria-label="End comparison" onClick={onCompare}><X size={15} /></button>
          : <button className={`action ${pinned ? "text-pin" : ""}`} onClick={onPin} aria-pressed={pinned}>
            {pinned ? <PinOff size={13} /> : <Pin size={13} />}{pinned ? "Unpin" : "Pin"}
          </button>}
      </div>
      <div className="mt-3 space-y-2">
        {selected.map((station, i) => (
          <div key={i} className="flex items-center gap-2">
            <span className={`tabular grid h-8 w-9 shrink-0 place-items-center rounded-md border text-[13px] ${i ? "border-compare/60 bg-compare/10 text-compare" : "border-pin/60 bg-pin/10 text-pin"}`}>{station.key}</span>
            <select className="h-8 min-w-0 flex-1 truncate rounded-md border border-line bg-surface px-1.5 text-[13px] font-medium"
              aria-label={i ? "Comparison station" : "Selected station"} value={station.key}
              onChange={e => i ? pick(e.target.value) : change(e.target.value)}>
              {stations.map(s => <option key={s.key} value={s.key} disabled={s.key === selected[1-i]?.key}>
                {s.key === station.key ? s.name : `${s.key} · ${s.name}`}
              </option>)}
            </select>
          </div>
        ))}
      </div>
      <div className="mt-2 text-xs text-fg-3" aria-live={pinned ? "polite" : "off"}>
        {selected.map(s => `${streamName(s.key, streams)} · x = ${fmt(s.x)} m`).join(" / ")}
      </div>
      <table className="mt-3 w-full text-right text-[12px]">
        <thead className="text-fg-3">
          <tr><th className="text-left font-normal">Quantity</th>
            {other ? selected.map((s, i) => <th key={s.key} className={i ? "text-compare" : "text-pin"}>Stn {s.key}</th>)
              : <><th className="font-normal">Total</th><th className="font-normal">Static</th></>}
          </tr>
        </thead>
        <tbody className="tabular text-[13px]">
          {properties.flatMap(([label, unit, total, stat, scale]) => (other ? [total, stat] : [total]).map(field => (
            <tr key={field}>
              <th>{other && (field === total ? "Total " : "Static ")}{other ? label.toLowerCase() : label} <span>({unit})</span></th>
              {(other ? selected.map(s => s[field]) : [active[total], active[stat]]).map((v, i) =>
                <td key={i} className={v == null ? "text-fg-3" : ""}>{fmt(v == null ? null : v * scale)}</td>)}
            </tr>
          )))}
          {quantities.map(([label, unit, field]) => (
            <tr key={field}>
              <th>{label} <span>{unit && `(${unit})`}</span></th>
              {selected.map(s => <td key={s.key} colSpan={other ? 1 : 2}>{fmt(s[field])}</td>)}
            </tr>
          ))}
        </tbody>
      </table>
      {selected.some(s => Object.values(s).some(v => v == null)) && <p className="mt-2 text-xs text-fg-3">— Unavailable at this station</p>}
      {!other && <button className="action mt-4 w-full" onClick={onCompare}><ArrowLeftRight size={14} />Compare stations</button>}
    </aside>
  )
}
