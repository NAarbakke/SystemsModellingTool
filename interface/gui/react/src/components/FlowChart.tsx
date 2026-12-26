import { useState } from "react"
import { Lock, LockOpen } from "lucide-react"
import type { EngineLayout, PanelDef, Station } from "@/lib/api"
import { linear, panelRange, type Inspection, type Range } from "@/lib/chart"
import { fmt } from "@/lib/format"
import { heatGradient } from "@/lib/heat"
import { useWidth } from "@/lib/useWidth"
import { EngineSection } from "./EngineSection"
import { StationPlot } from "./StationPlot"
import { StationReadout } from "./StationReadout"
import { Help } from "./Help"
import { ToggleGroup, ToggleGroupItem } from "./ui/toggle-group"

interface Props {
  layout: EngineLayout
  stations: Station[]
  streams: Record<string, string[]>
  panels: PanelDef[]
  panelNames: string[]
  onPanels: (names: string[]) => void
}

export function FlowChart({ layout, stations, streams, panels, panelNames, onPanels }: Props) {
  const [ref, width] = useWidth<HTMLDivElement>()
  const [selected, setSelected] = useState("9")
  const [pinned, setPinned] = useState(false)
  const [second, setSecond] = useState<string | null>(null)
  const [locked, setLocked] = useState<Record<string, Range> | null>(null)
  const active = stations.find(s => s.key === selected) ?? stations[0]
  const other = stations.find(s => s.key === second)
  const change = (key: string) => { setSelected(key); setPinned(true) }
  const view: Inspection = {
    active, other, pinned,
    preview: key => { if (!pinned) setSelected(key) },
    pick: key => {
      if (!other) change(key)
      else if (key !== active.key) setSecond(key)
    },
  }
  const compare = () => {
    setPinned(true)
    const partner = stations.find(s => s.key !== active.key && s.x === active.x)
      ?? stations.find(s => s.key !== active.key)
    setSecond(other ? null : partner?.key ?? null)
  }

  const temps = stations.flatMap(s => s.Tt == null ? [] : [s.Tt])
  const range: Range = temps.length ? [Math.min(...temps), Math.max(...temps)] : [0, 1]
  const visible = panels.filter(p => panelNames.includes(p.name))
  const sx = linear(...layout.x_range, width < 500 ? 47 : 56, width - 12)
  const shared = { width, sx, stations, streams, view }
  return (
    <section className="@container mt-5 rounded-xl border border-line bg-surface" aria-label="Flow path">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-line px-4 py-3">
        <h2 className="flex items-center gap-1.5 text-[15px] font-semibold">
          Flow path
          <Help label="About this schematic">Inlet radius, axial compressor, fan, reactor length and nozzle exit areas use model dimensions where available. Other lengths, casing profiles and blade shapes are illustrative. Temperature colours interpolate between stations. Axial positions start at the inlet lip.</Help>
        </h2>
        <div className="flex flex-wrap items-center gap-2 text-xs text-fg-2">
          Total temperature
          <span className="tabular flex items-center gap-1.5 whitespace-nowrap">
            {fmt(range[0], 3)}
            <span className="h-1.5 w-10 rounded-full min-[380px]:w-16 sm:w-24" style={{ background: heatGradient() }} />
            {fmt(range[1])} K
          </span>
        </div>
      </div>
      <div className="flow-grid">
        <div ref={ref} className="min-w-0">
          {width > 0 && <EngineSection {...shared} layout={layout} range={range} />}
        </div>
        <div className="station-rail">
          <StationReadout stations={stations} streams={streams} view={view} change={change}
            onPin={() => setPinned(!pinned)} onCompare={compare} />
        </div>
        <div className="min-w-0">
          <div className="flex flex-wrap items-center justify-between gap-2 border-y border-line px-3 py-2.5">
            <ToggleGroup type="multiple" aria-label="Visible plots" variant="chip" value={panelNames} onValueChange={onPanels}>
              {panels.map(p => <ToggleGroupItem key={p.name} value={p.name}>{p.name}</ToggleGroupItem>)}
            </ToggleGroup>
            <button type="button" className={`action ${locked ? "text-pin" : ""}`} aria-pressed={!!locked}
              title="Keep the current vertical scales when changing inputs"
              onClick={() => setLocked(locked ? null : Object.fromEntries(panels.map(p => [p.name, panelRange(p, stations)])))}>
              {locked ? <Lock size={13} /> : <LockOpen size={13} />}{locked ? "Unlock axes" : "Lock axes"}
            </button>
          </div>
          {visible.length ? (
            <>
              <div className="flex flex-wrap items-center gap-x-4 gap-y-1 px-4 pt-3 text-xs text-fg-2">
                {visible.some(p => p.series.some(s => s.kind)) && <>
                  <span className="flex items-center gap-1.5"><i className="h-0.5 w-4 bg-fg" />Total</span>
                  <span className="flex items-center gap-1.5"><i className="h-0.5 w-4 bg-heat" />Static</span>
                </>}
                {streams.Bypass && <><span>● Core</span><span>▪ – – Bypass</span></>}
                {visible.some(p => p.series.some(s => stations.some(st => st[s.field] == null))) &&
                  <span className="ml-auto text-fg-3">Gaps indicate unavailable values</span>}
              </div>
              {width > 0 && visible.map(p => <StationPlot key={p.name} {...shared} panel={p} last={p === visible.at(-1)}
                range={locked?.[p.name] ?? panelRange(p, stations)} />)}
            </>
          ) : <p className="p-5 text-sm text-fg-2">Select a quantity above to show its plot.</p>}
        </div>
      </div>
    </section>
  )
}
