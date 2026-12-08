/** Shared button styling; usable in server and client components. */
export type Variant = "primary" | "secondary" | "ghost" | "danger";

const VARIANTS: Record<Variant, string> = {
  primary: "bg-primary text-background hover:bg-primary-hover",
  secondary: "border-2 border-line hover:bg-surface-raised",
  ghost: "hover:bg-surface",
  danger: "border-2 border-danger/50 text-danger hover:bg-danger/10",
};

export function buttonClass(variant: Variant = "primary", small = false): string {
  const size = small ? "px-3.5 py-1.5 text-sm" : "px-6 py-3";
  return `inline-flex items-center justify-center gap-2 rounded-full font-extrabold transition duration-150 active:scale-[0.97] disabled:pointer-events-none disabled:opacity-50 ${size} ${VARIANTS[variant]}`;
}
