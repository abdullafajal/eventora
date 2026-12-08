"use client";

import { useEffect, useRef } from "react";

/** Moves sideways only while the page is scrolled; still for reduced-motion users. */
export function ScrollSlide({ children, speed = 0.3, className = "" }: { children: React.ReactNode; speed?: number; className?: string }) {
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const move = () => {
      const node = ref.current!;
      const distance = node.parentElement!.getBoundingClientRect().top - window.innerHeight;
      // Starting half a screen to the left keeps text on screen in both directions.
      node.style.transform = `translateX(${distance * speed - 400}px)`;
    };
    move();
    window.addEventListener("scroll", move, { passive: true });
    return () => window.removeEventListener("scroll", move);
  }, [speed]);

  return (
    <div ref={ref} className={`whitespace-nowrap will-change-transform ${className}`}>
      {children}
    </div>
  );
}
