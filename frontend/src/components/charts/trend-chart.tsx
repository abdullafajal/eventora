"use client";

import { useEffect, useRef, useState } from "react";
import { useTooltip } from "@/components/charts/tooltip";
import { formatDate } from "@/lib/format";

type Point = { day: string; count: number };
const HEIGHT = 240;
const PAD = { left: 34, right: 40, top: 12, bottom: 26 };

/** Daily registrations: one series, so the card title names it and no legend is needed. */
export function TrendChart({ data }: { data: Point[] }) {
  const box = useRef<HTMLDivElement>(null);
  const [width, setWidth] = useState(600);
  const [active, setActive] = useState<number | null>(null);
  const tooltip = useTooltip();

  useEffect(() => {
    const observer = new ResizeObserver(([entry]) => setWidth(Math.max(entry.contentRect.width, 240)));
    observer.observe(box.current!);
    return () => observer.disconnect();
  }, []);

  const max = Math.max(4, Math.ceil(Math.max(...data.map((p) => p.count)) / 4) * 4);
  const x = (i: number) => PAD.left + (i / Math.max(data.length - 1, 1)) * (width - PAD.left - PAD.right);
  const y = (value: number) => PAD.top + (1 - value / max) * (HEIGHT - PAD.top - PAD.bottom);
  const line = data.map((p, i) => `${i ? "L" : "M"}${x(i)},${y(p.count)}`).join("");
  const last = data.length - 1;

  function move(event: React.PointerEvent<SVGSVGElement>) {
    const offset = event.clientX - event.currentTarget.getBoundingClientRect().left;
    const index = Math.round(((offset - PAD.left) / (width - PAD.left - PAD.right)) * last);
    const i = Math.max(0, Math.min(last, index));
    setActive(i);
    tooltip.show(event, `${formatDate(data[i].day)} · ${data[i].count} registrations`);
  }

  return (
    <div ref={box} className="w-full overflow-hidden">
      <svg
        width={width}
        height={HEIGHT}
        role="img"
        aria-label={`Registrations per day for the last ${data.length} days`}
        onPointerMove={move}
        onPointerLeave={() => {
          setActive(null);
          tooltip.hide();
        }}
        className="block fill-muted text-[11px]"
      >
        {[0, 0.5, 1].map((part) => (
          <g key={part}>
            <line x1={PAD.left} x2={width - PAD.right} y1={y(max * part)} y2={y(max * part)} className="stroke-line" />
            <text x={PAD.left - 8} y={y(max * part) + 4} textAnchor="end">{max * part}</text>
          </g>
        ))}
        {[0, Math.floor(last / 2), last].map((i) => (
          <text key={i} x={x(i)} y={HEIGHT - 6} textAnchor={i === 0 ? "start" : "middle"}>{formatDate(data[i].day).replace(/ \d{4}$/, "")}</text>
        ))}
        <path d={`${line}L${x(last)},${y(0)}L${x(0)},${y(0)}Z`} className="fill-chart-1 opacity-15" />
        <path d={line} fill="none" strokeWidth={2} strokeLinejoin="round" className="stroke-chart-1" />
        <circle cx={x(last)} cy={y(data[last].count)} r={4.5} strokeWidth={2} className="fill-chart-1 stroke-surface" />
        <text x={x(last) + 9} y={y(data[last].count) + 4} className="fill-text font-extrabold">{data[last].count}</text>
        {active !== null && (
          <g>
            <line x1={x(active)} x2={x(active)} y1={PAD.top} y2={HEIGHT - PAD.bottom} className="stroke-muted opacity-60" />
            <circle cx={x(active)} cy={y(data[active].count)} r={4.5} strokeWidth={2} className="fill-chart-1 stroke-text" />
          </g>
        )}
      </svg>
      {tooltip.node}
    </div>
  );
}

/** Tiny shape of the same series for a stat card. */
export function Sparkline({ values }: { values: number[] }) {
  const max = Math.max(...values, 1);
  const points = values.map((v, i) => `${(i / Math.max(values.length - 1, 1)) * 200},${32 - (v / max) * 28}`).join(" ");
  return (
    <svg viewBox="0 0 200 36" preserveAspectRatio="none" aria-hidden className="mt-2 h-9 w-full">
      <polyline points={points} fill="none" stroke="currentColor" strokeWidth={2} vectorEffect="non-scaling-stroke" />
    </svg>
  );
}
