import { Popover } from "radix-ui"
import { Info } from "lucide-react"

export function Help({ label, children }: { label: string; children: string }) {
  return (
    <Popover.Root>
      <Popover.Trigger aria-label={label} title={children} className="inline-grid size-5 place-items-center rounded text-fg-3 hover:text-fg">
        <Info size={14} />
      </Popover.Trigger>
      <Popover.Portal>
        <Popover.Content sideOffset={6} collisionPadding={10} className="z-50 max-w-[min(320px,90vw)] rounded-lg border border-line-strong bg-surface-2 p-3 text-[13px] leading-5 text-fg shadow-xl">
          {children}
        </Popover.Content>
      </Popover.Portal>
    </Popover.Root>
  )
}
