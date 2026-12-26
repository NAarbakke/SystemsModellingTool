import type { Tile } from "@/lib/api"
import { useWidth } from "@/lib/useWidth"
import { Help } from "./Help"

/* Use complete rows, including on engines with five or eight metrics. */
export function Tiles({ tiles }: { tiles: Tile[] }) {
  const [ref, width] = useWidth<HTMLDivElement>()
  const cols = width >= tiles.length * 142 ? tiles.length
    : width >= Math.ceil(tiles.length / 2) * 142 ? Math.ceil(tiles.length / 2) : 2
  return (
    <div ref={ref} className="grid gap-px overflow-hidden rounded-xl border border-line bg-line" style={{ gridTemplateColumns: `repeat(${cols},minmax(0,1fr))` }}>
      {tiles.map(t => (
        <div key={t.label} style={{ gridColumn: t.hero && tiles.length % cols ? "span 2" : undefined }}
          className={`flex flex-col justify-between gap-1 bg-surface py-3 ${width / cols < 168 ? "px-2.5" : "px-4"}`}>
          <div className="flex min-h-5 items-center gap-1 text-[13px] text-fg-2">
            {t.label}
            {t.label === "TSFC" && <Help label="What is TSFC?">Thrust-specific fuel consumption, expressed as fuel mass per unit of thrust per second.</Help>}
          </div>
          <div className="flex min-h-9 flex-wrap items-baseline gap-x-1.5">
            {t.status ? (
              <span className={`flex items-center gap-2 self-center text-lg ${t.status === "good" ? "text-good" : "text-bad"}`}>
                <span className="size-2 rounded-full bg-current" />{t.value}
              </span>
            ) : (
              <>
                <span className={`font-medium leading-9 tracking-tight tabular-nums ${t.hero ? "text-[32px]" : "text-[24px]"}`}>{t.value}</span>
                <span className="tabular text-xs text-fg-3">{t.unit}</span>
              </>
            )}
          </div>
        </div>
      ))}
    </div>
  )
}
