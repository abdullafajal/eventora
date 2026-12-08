import type { Theme } from "@/lib/types";

export const FONTS: Record<Theme["font"], string> = {
  sans: "ui-sans-serif, system-ui, sans-serif",
  serif: "Georgia, 'Times New Roman', serif",
  mono: "ui-monospace, Menlo, monospace",
  display: "'Avenir Next', 'Trebuchet MS', system-ui, sans-serif",
};

/** Ready-made looks offered in the builder. */
export const PRESETS: { name: string; theme: Theme }[] = [
  {
    name: "Electric",
    theme: { primary_color: "#D4FF3F", secondary_color: "#7B3CFF", tertiary_color: "#FF4FD8", background_color: "#12072B", text_color: "#F4F0FF", font: "display" },
  },
  {
    name: "Sunburst",
    theme: { primary_color: "#E97108", secondary_color: "#5B310B", tertiary_color: "#FBDB5B", background_color: "#0B0B0F", text_color: "#FFF8EF", font: "sans" },
  },
  {
    name: "Editorial",
    theme: { primary_color: "#2B4CFF", secondary_color: "#C9F24B", tertiary_color: "#FF5A1F", background_color: "#F3EFE6", text_color: "#111014", font: "sans" },
  },
  {
    name: "Mono",
    theme: { primary_color: "#111111", secondary_color: "#555555", tertiary_color: "#DDDDDD", background_color: "#FFFFFF", text_color: "#111111", font: "mono" },
  },
];

/** Black or white, whichever is readable on the given colour. */
export function readableOn(hex: string): string {
  const [r, g, b] = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16));
  return r * 0.299 + g * 0.587 + b * 0.114 > 140 ? "#0b0b0f" : "#ffffff";
}

/** CSS variables that every block reads its colours from. */
export function themeStyle(theme: Theme): React.CSSProperties {
  const secondary = theme.secondary_color ?? theme.primary_color;
  const tertiary = theme.tertiary_color ?? theme.primary_color;
  return {
    "--event-primary": theme.primary_color,
    "--event-on-primary": readableOn(theme.primary_color),
    "--event-secondary": secondary,
    "--event-on-secondary": readableOn(secondary),
    "--event-tertiary": tertiary,
    "--event-on-tertiary": readableOn(tertiary),
    "--event-bg": theme.background_color,
    "--event-ink": theme.text_color,
    background: theme.background_color,
    color: theme.text_color,
    fontFamily: FONTS[theme.font],
  } as React.CSSProperties;
}
