import { useState } from "react"
import type { Compressor as Geometry, Tile } from "@/lib/api"
import { fmt } from "@/lib/format"
import { CompressorChart } from "./CompressorChart"
import { StageTable } from "./StageTable"
import { Help } from "./Help"

export function Compressor({ compressor, sizing }: { compressor: Geometry; sizing: Tile[] }) {
  const [selected, setSelected] = useState<number | null>(null)
  const [hover, setHover] = useState<number | null>(null)
  const index = hover ?? selected
  const stage = index == null ? null : compressor.stages[index]
  const link = { compressor, stage: stage ? index : null, onStage: setHover,
    onPick: (i: number) => setSelected(i === selected ? null : i), selected }
  return (
    <section className="@container mt-5 rounded-xl border border-line bg-surface">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-line px-4 py-3">
        <h2 className="flex items-center gap-1.5 text-[15px] font-semibold">
          Axial compressor
          <Help label="About this section">The upper half of the compressor is shown to scale. IGV means inlet guide vane. EGV means exit guide vane. The annulus is the flow passage between the hub and casing. Select a stage to retain its dimensions.</Help>
        </h2>
        <div className="flex flex-wrap items-center gap-4 text-xs text-fg-2">
          <span className="flex items-center gap-2"><i className="size-3 rounded-sm border border-line-strong bg-(--annulus)" />Annulus</span>
          <span className="flex items-center gap-2"><i className="h-3 w-2 -skew-x-12 bg-(--rotor)" />Rotor</span>
          <span className="flex items-center gap-2"><i className="h-3 w-2 skew-x-12 bg-(--stator)" />Stator</span>
        </div>
      </div>
      <div className="grid @min-[895px]:grid-cols-[minmax(0,1fr)_340px]">
        <div className="min-w-0 px-3 py-4">
          <CompressorChart {...link} />
          <div className="flex min-h-8 flex-wrap items-center justify-center gap-x-4 text-xs text-fg-2">
            {stage ? <>
              <strong className="text-pin">S{stage.n}</strong>
              <span>Length {fmt(stage.length*1000)} mm</span><span>Hub radius {fmt(stage.r_hub*1000)} mm</span>
              <span>Span {fmt((stage.r_tip-stage.r_hub)*1000)} mm</span>
            </> : <span>Select a stage to inspect its dimensions.</span>}
          </div>
        </div>
        <div className="border-t border-line @min-[895px]:border-t-0 @min-[895px]:border-l"><StageTable {...link} sizing={sizing} /></div>
      </div>
    </section>
  )
}
