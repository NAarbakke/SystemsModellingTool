import { useEffect, useRef, useState } from "react"
import { Dialog } from "radix-ui"
import { PanelLeft, Download, LoaderCircle } from "lucide-react"

import { AppearanceMenu } from "@/components/AppearanceMenu"
import { Compressor } from "@/components/Compressor"
import { FlowChart } from "@/components/FlowChart"
import { Sidebar } from "@/components/Sidebar"
import { Tiles } from "@/components/Tiles"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { defaults, downloadReport, evaluate, fetchEngines, type EngineDef, type Snapshot, type Value } from "@/lib/api"
import { applyAppearance, loadAppearance } from "@/lib/appearance"

const DEFAULT_PANELS = ["Temperature", "Pressure", "Mass flow"]
const narrow = window.matchMedia("(max-width: 1159px)")
const CONDITIONS = ["Altitude", "Airspeed", "Ambient temperature", "Ambient pressure", "Mach number"]

type Inputs = Record<string, Value>
interface Result { engine: string; inputs: Inputs; snap: Snapshot; latency: number }

export default function App() {
  const [engines, setEngines] = useState<EngineDef[]>([])
  const [engineId, setEngineId] = useState("conventional")
  const [values, setValues] = useState<Record<string, Inputs>>({})
  const [result, setResult] = useState<Result | null>(null)
  const [apiError, setApiError] = useState<string | null>(null)
  const [reportError, setReportError] = useState<string | null>(null)
  const [exporting, setExporting] = useState(false)
  const [panelNames, setPanelNames] = useState(DEFAULT_PANELS)
  const [appearance, setAppearance] = useState(loadAppearance)
  const [compact, setCompact] = useState(narrow.matches)
  const [drawer, setDrawer] = useState(false)
  const [sidebar, setSidebar] = useState(() => {
    try { return localStorage.getItem("sidebar") !== "closed" } catch { return true }
  })
  const toggleRef = useRef<HTMLButtonElement>(null)
  const mainRef = useRef<HTMLElement>(null)
  const open = compact ? drawer : sidebar
  const toggle = () => compact ? setDrawer(o => !o) : setSidebar(o => !o)

  useEffect(() => {
    try { localStorage.setItem("sidebar", sidebar ? "open" : "closed") } catch { /* private window */ }
  }, [sidebar])

  useEffect(() => {
    const resize = () => { setCompact(narrow.matches); setDrawer(false) }
    const key = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "b") {
        e.preventDefault()
        if (narrow.matches) setDrawer(o => !o)
        else setSidebar(o => !o)
      }
    }
    narrow.addEventListener("change", resize)
    window.addEventListener("keydown", key)
    return () => { narrow.removeEventListener("change", resize); window.removeEventListener("keydown", key) }
  }, [])

  useEffect(() => {
    let ignored = false
    fetchEngines().then(list => {
      if (ignored) return
      setEngines(list)
      setValues(Object.fromEntries(list.map(e => [e.id, defaults(e)])))
    }).catch(() => { if (!ignored) setApiError("Can't reach the model API. Start it from the project root with python -m interface.api.app") })
    return () => { ignored = true }
  }, [])

  const engine = engines.find(e => e.id === engineId)
  const current = values[engineId]
  const snap = result?.engine === engineId ? result.snap : null
  const pending = result?.inputs !== current

  useEffect(() => {
    if (!current) return
    const ctrl = new AbortController()
    const t0 = performance.now()
    evaluate(engineId, current, ctrl.signal)
      .then(snap => {
        if (ctrl.signal.aborted) return
        setApiError(null)
        setResult({ engine: engineId, inputs: current, snap, latency: performance.now() - t0 })
      })
      .catch(e => { if (!ctrl.signal.aborted) setApiError(String(e.message ?? e)) })
    return () => ctrl.abort()
  }, [engineId, current])

  if (!engine || !current) {
    return <p className="grid h-dvh place-items-center text-sm text-fg-2">{apiError ?? "Loading engines…"}</p>
  }

  const updateInputs = (update: (previous: Inputs) => Inputs) => {
    setApiError(null)
    setReportError(null)
    setValues(all => ({ ...all, [engineId]: update(all[engineId]) }))
  }

  const sidebarContent = (
    <Sidebar key={engineId} engine={engine} values={current} onClose={toggle}
      onChange={(key, v) => updateInputs(previous => ({ ...previous, [key]: v }))}
      onReset={() => updateInputs(() => defaults(engine))} />
  )

  const exportReport = async () => {
    setExporting(true)
    setReportError(null)
    try { await downloadReport(engineId, current) }
    catch (e) { setReportError(`Report failed. ${e instanceof Error ? e.message : e}`) }
    finally { setExporting(false) }
  }
  const problem = apiError || snap?.error
  const status = apiError ? "Offline" : pending ? "Updating" : snap?.error ? "Invalid point" : "Live"
  return (
    <div className="flex h-dvh overflow-hidden">
      {compact ? (
        <Dialog.Root open={drawer} onOpenChange={setDrawer}>
          <Dialog.Portal>
            <Dialog.Overlay className="fixed inset-0 z-30 bg-black/60" />
            <Dialog.Content className="fixed inset-y-0 left-0 z-40 w-[min(320px,94vw)]" aria-describedby={undefined}
              onCloseAutoFocus={e => { e.preventDefault(); toggleRef.current?.focus() }}>
              <Dialog.Title className="sr-only">Engine inputs</Dialog.Title>
              {sidebarContent}
            </Dialog.Content>
          </Dialog.Portal>
        </Dialog.Root>
      ) : <div className="w-[284px] shrink-0" hidden={!sidebar}>{sidebarContent}</div>}

      <main ref={mainRef} className="min-w-0 flex-1 overflow-y-auto">
        <header className="sticky top-0 z-20 flex h-14 items-center justify-between gap-2 border-b border-line bg-bg px-3 sm:px-5">
          <div className="flex min-w-0 items-center gap-1">
            <button ref={toggleRef} onClick={toggle} aria-expanded={open} aria-label={open ? "Hide inputs" : "Show inputs"}
              title="Toggle inputs (Ctrl+B)" className="icon-button"><PanelLeft size={17} /></button>
            <h1 className="min-w-0">
              <Select value={engineId} onValueChange={id => {
                setEngineId(id)
                setApiError(null)
                setReportError(null)
                mainRef.current?.scrollTo(0, 0)
              }}>
                <SelectTrigger aria-label="Engine" title={engine.label}
                  className="h-auto min-h-9 gap-1.5 border-transparent px-1 text-[15px] font-semibold tracking-tight hover:bg-surface-2 max-[440px]:text-[13px] max-[440px]:[&>span]:whitespace-normal sm:gap-3 sm:px-2 sm:text-[17px]">
                  <SelectValue>{engine.label.split(" (")[0]}</SelectValue>
                </SelectTrigger>
                <SelectContent className="w-[min(340px,96vw)]">
                  {engines.map(e => <SelectItem key={e.id} value={e.id}>{e.label}</SelectItem>)}
                </SelectContent>
              </Select>
            </h1>
          </div>
          <div className="flex items-center gap-2">
            <span className="mr-2 hidden items-center gap-2 text-xs text-fg-2 sm:flex" title={result ? `Last update took ${Math.round(result.latency)} ms` : status}>
              <span className={`size-1.5 rounded-full ${problem ? "bg-bad" : pending ? "bg-fg-3" : "bg-good"}`} />{status}
            </span>
            <AppearanceMenu value={appearance} onChange={a => { applyAppearance(a); setAppearance(a) }} />
            <button disabled={pending || !!problem || exporting} onClick={exportReport}
              title="Export PDF report for the current inputs" aria-label={exporting ? "Generating report" : "Export PDF report"}
              className="action border-transparent bg-fg text-bg hover:bg-fg/90 hover:text-bg">
              {exporting ? <LoaderCircle size={14} className="animate-spin" /> : <Download size={14} />}
              <span className="hidden sm:inline">{exporting ? "Generating…" : "Export PDF"}</span>
            </button>
          </div>
        </header>
        <div className="mx-auto max-w-[1680px] px-3 pb-12 sm:px-6">
          <div className="flex flex-wrap items-center justify-between gap-x-4 gap-y-1 py-4 text-[13px] text-fg-2">
            <span>{engine.title.replace(/ (turbojet|turbofan)$/, "").replace("Single-spool ", "Single spool · ").replace("-cycle ", " cycle · ")}</span>
            <div className="tabular flex flex-wrap gap-x-4 gap-y-1 text-xs">
              {snap?.subtitle.split(" · ").map((label, i) => <span key={label} title={CONDITIONS[i]}>{label}</span>)}
            </div>
          </div>
          {(problem || reportError) && <div role="alert" className="mb-4 rounded-lg border border-bad/40 bg-bad/5 p-4 text-sm">
            {problem || reportError}{apiError && snap && " Showing the last available results."}
          </div>}
          {!snap && !apiError && <p className="text-sm text-fg-3">Loading results…</p>}
          {snap && !snap.error && snap.layout && snap.stations?.length && snap.streams && snap.kpis && (
            <>
              <Tiles tiles={snap.kpis} />
              <FlowChart key={engineId} layout={snap.layout} stations={snap.stations} streams={snap.streams}
                panels={engine.panels} panelNames={panelNames} onPanels={setPanelNames} />
              {snap.compressor && snap.sizing && <Compressor key={engineId} compressor={snap.compressor} sizing={snap.sizing} />}
            </>
          )}
        </div>
      </main>
    </div>
  )
}
