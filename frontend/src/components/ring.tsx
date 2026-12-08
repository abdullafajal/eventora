/** The colour ring from the home page, used as quiet decoration. */
export function Ring({ className = "" }: { className?: string }) {
  return (
    <div
      aria-hidden
      className={`pointer-events-none absolute rounded-full [mask:radial-gradient(circle,transparent_34%,#000_35%)] ${className}`}
      style={{ background: "conic-gradient(#7b3cff, #ff4fd8, #d4ff3f, #7b3cff)" }}
    />
  );
}
