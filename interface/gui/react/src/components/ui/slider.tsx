import * as React from "react"
import { Slider as SliderPrimitive } from "radix-ui"

import { cn } from "@/lib/utils"

/* shadcn/ui Slider, restyled: hairline track, the filled range shows how far along the input is */
function Slider({ className, "aria-label": label, ...props }: React.ComponentProps<typeof SliderPrimitive.Root>) {
  const values = props.value ?? props.defaultValue ?? [props.min ?? 0]
  return (
    <SliderPrimitive.Root
      data-slot="slider"
      className={cn(
        "group relative flex w-full touch-none items-center select-none py-2.5 data-[disabled]:opacity-50",
        className,
      )}
      {...props}
    >
      <SliderPrimitive.Track data-slot="slider-track" className="relative h-[3px] w-full grow overflow-hidden rounded-full bg-line-strong">
        <SliderPrimitive.Range data-slot="slider-range" className="absolute h-full bg-fg group-data-[changed=true]:bg-pin" />
      </SliderPrimitive.Track>
      {values.map((_, i) => (
        <SliderPrimitive.Thumb
          data-slot="slider-thumb"
          aria-label={label}
          key={i}
          className="block size-3 rounded-full border border-bg bg-fg shadow-[0_0_0_1px_var(--line-strong)] transition-[box-shadow,transform] hover:scale-110 focus-visible:ring-2 focus-visible:ring-pin"
        />
      ))}
    </SliderPrimitive.Root>
  )
}

export { Slider }
