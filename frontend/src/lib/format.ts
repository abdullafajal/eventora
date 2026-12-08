const dateFormat = new Intl.DateTimeFormat("en-IN", { dateStyle: "medium", timeZone: "UTC" });
const dateTimeFormat = new Intl.DateTimeFormat("en-IN", {
  dateStyle: "medium",
  timeStyle: "short",
  timeZone: "Asia/Kolkata",
});

export const formatDate = (value: string) => dateFormat.format(new Date(`${value}T00:00:00Z`));
export const formatDateTime = (value: string) => dateTimeFormat.format(new Date(value));
export const formatTime = (value: string) => value.slice(0, 5);

/** ISO timestamp to the value of <input type="datetime-local"> in the viewer's time zone. */
export function toLocalInput(iso: string | null): string {
  if (!iso) return "";
  const date = new Date(iso);
  return new Date(date.getTime() - date.getTimezoneOffset() * 60_000).toISOString().slice(0, 16);
}
