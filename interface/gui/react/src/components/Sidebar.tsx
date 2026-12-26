import { useState } from "react"
import { ChevronDown, RotateCcw, SlidersHorizontal, X } from "lucide-react"
import type { EngineDef, InputDef, Value } from "@/lib/api"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Slider } from "@/components/ui/slider"

interface Props {
  engine: EngineDef
  values: Record<string, Value>
  onChange: (key: string, value: Value) => void
  onReset: () => void
  onClose: () => void
}

export function Sidebar({ engine, values, onChange, onReset, onClose }: Props) {
  const changed = (i: InputDef) => values[i.key] !== i.default
  const nChanged = engine.inputs.flatMap(g => g.items).filter(changed).length
  return (
    <aside aria-label="Engine inputs" className="flex h-full flex-col border-r border-line bg-surface">
      <div className="flex h-14 shrink-0 items-center gap-2.5 border-b border-line px-5">
        <SlidersHorizontal size={16} />
        <h2 className="text-sm font-semibold">Inputs</h2>
        <button className="icon-button ml-auto" aria-label="Close inputs" title="Close inputs (Ctrl+B)" onClick={onClose}><X size={16} /></button>
      </div>
      <div className="min-h-0 flex-1 overflow-y-auto">
        {engine.inputs.map(({ group, items }) => {
          const count = items.filter(changed).length
          return (
            <details key={group} open className="group/section border-b border-line last:border-b-0">
              <summary className="flex list-none items-center gap-2 px-5 py-3 text-[13px] font-semibold hover:bg-surface-2">
                {group}
                {!!count && <span className="text-xs font-normal text-pin">{count} changed</span>}
                <ChevronDown size={14} className="ml-auto -rotate-90 text-fg-3 group-open/section:rotate-0" />
              </summary>
              <div className="space-y-2 px-5 pb-3">
                {items.map(i => <Control key={i.key} group={group} input={i} value={values[i.key]} onChange={v => onChange(i.key, v)} />)}
              </div>
            </details>
          )
        })}
      </div>
      <div className="flex items-center justify-between border-t border-line px-5 py-3 text-xs">
        <span className="text-fg-2">{nChanged ? `${nChanged} changed${nChanged === 1 ? " input" : " inputs"}` : "SKYF defaults"}</span>
        <button onClick={onReset} disabled={!nChanged} className="action disabled:opacity-40"><RotateCcw size={13} />Reset all</button>
      </div>
    </aside>
  )
}

function Control({ group, input, value, onChange }: {
  group: string; input: InputDef; value: Value; onChange: (v: Value) => void
}) {
  const [draft, setDraft] = useState<string | null>(null)
  const { key, label, options, lo, hi, step } = input
  const name = `${group} · ${label}`
  const id = `input-${key}`
  const spec = options?.find(o => o.value === input.default)?.label ?? input.default
  const invalid = draft != null && (!draft.trim() || !Number.isFinite(Number(draft)) || Number(draft) < lo || Number(draft) > hi)
  return (
    <div>
      <div className="flex items-center justify-between gap-2">
        <label htmlFor={id} className="text-[12.5px] leading-4 text-fg-2">{label.replace(" [", "\u00a0[")}</label>
        {!options && <input
          id={id} aria-label={name} type="number" step="any" min={lo} max={hi}
          className="input-number tabular h-6.5 w-[70px] shrink-0 rounded-md border border-line bg-bg px-1.5 text-right text-xs hover:border-line-strong focus:border-pin aria-invalid:border-bad"
          value={draft ?? value} aria-invalid={invalid} aria-describedby={invalid ? id + "-error" : undefined}
          title={`${lo} – ${hi} · Default ${spec}`}
          onChange={e => {
            const { value: text, valueAsNumber: n } = e.target
            setDraft(text)
            if (n >= lo && n <= hi && n !== value) onChange(n)
          }}
          onBlur={() => setDraft(null)}
          onKeyDown={e => { if (e.key === "Enter") e.currentTarget.blur() }}
        />}
      </div>
      {options ? (
        <Select value={String(value)} onValueChange={onChange}>
          <SelectTrigger id={id} aria-label={name} className="mt-1.5"><SelectValue /></SelectTrigger>
          <SelectContent>{options.map(o => <SelectItem key={o.value} value={o.value}>{o.label}</SelectItem>)}</SelectContent>
        </Select>
      ) : (
        <Slider aria-label={name} data-changed={value !== input.default} min={lo} max={hi} step={step}
          value={[Number(value)]} onValueChange={([v]) => { setDraft(null); onChange(v) }} />
      )}
      {invalid && <div id={id + "-error"} role="alert" className="text-xs text-bad">Enter a value from {lo} to {hi}.</div>}
      {value !== input.default && (
        <button type="button" className="flex items-center gap-1.5 py-1 text-xs text-pin hover:underline"
          aria-label={`Reset ${name} to ${spec}`} onClick={() => { setDraft(null); onChange(input.default) }}>
          <RotateCcw size={12} /> Restore {spec}
        </button>
      )}
    </div>
  )
}
