import type { Tile } from "@/lib/api"
import type { StageProps } from "./CompressorChart"
import { fmt } from "@/lib/format"

export function StageTable({ sizing, compressor, stage, selected, onStage, onPick }: StageProps & { sizing: Tile[] }) {
  return (
    <div className="px-4 py-2">
      <dl className="divide-y divide-line">
        {sizing.map(t => (
          <div key={t.label} className="flex items-baseline justify-between py-2 text-[13px]">
            <dt className="text-fg-2">{t.label}</dt>
            <dd className="tabular">{t.value} <span className="text-xs text-fg-3">{t.unit}</span></dd>
          </div>
        ))}
      </dl>
      <table className="mt-2 w-full text-right text-xs" onPointerLeave={() => onStage(null)}>
        <thead className="text-fg-2">
          <tr>{["Stage","Length (mm)","Hub radius (mm)","Span (mm)"].map(title => <th key={title} className="py-2 pl-2 font-medium first:pl-0 first:text-left">{title}</th>)}</tr>
        </thead>
        <tbody className="tabular">
          {compressor.stages.map((s,i) => (
            <tr key={s.n} onPointerEnter={e => { if (e.pointerType === "mouse") onStage(i) }}
              onClick={() => onPick(i)} className={`cursor-pointer border-t border-line ${i === stage ? "bg-pin/10 text-pin" : "text-fg-2"}`}>
              <td className="text-left"><button className="px-1 py-2.5" aria-pressed={i === selected} aria-label={`Select stage ${s.n}`}
                onFocus={() => onStage(i)} onBlur={() => onStage(null)}>S{s.n}</button></td>
              <td>{fmt(s.length*1000)}</td>
              <td>{fmt(s.r_hub*1000)}</td>
              <td>{fmt((s.r_tip-s.r_hub)*1000)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
