"use client";

import { useState } from "react";

/** One small tooltip that follows the pointer. */
export function useTooltip() {
  const [tip, setTip] = useState<{ x: number; y: number; text: string } | null>(null);
  const show = (event: React.PointerEvent, text: string) =>
    setTip({ x: Math.min(event.clientX + 14, window.innerWidth - 220), y: event.clientY - 44, text });
  const hide = () => setTip(null);
  const node = tip && (
    <div className="pointer-events-none fixed z-30 rounded-xl bg-text px-3 py-2 text-sm font-bold whitespace-nowrap text-background" style={{ left: tip.x, top: tip.y }}>
      {tip.text}
    </div>
  );
  return { show, hide, node };
}
