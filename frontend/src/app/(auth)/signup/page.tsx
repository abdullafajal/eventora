"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { Alert, Button, Card, Input, Textarea } from "@/components/ui";
import { api, ApiError, errorText, type FieldErrors, messageOf } from "@/lib/api";

export default function SignupPage() {
  const router = useRouter();
  const [error, setError] = useState("");
  const [errors, setErrors] = useState<FieldErrors>({});
  const [busy, setBusy] = useState(false);

  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const data = new FormData(event.currentTarget);
    if (!(data.get("logo") as File).size) data.delete("logo");
    setBusy(true);
    setError("");
    setErrors({});
    try {
      await api.post("/auth/register/", data);
      router.push("/dashboard");
    } catch (reason) {
      setError(messageOf(reason));
      if (reason instanceof ApiError) setErrors(reason.errors);
      setBusy(false);
    }
  }

  const field = (name: string) => ({ name, error: errorText(errors[name]) });

  return (
    <Card>
      <h1 className="mb-5 text-3xl font-extrabold uppercase">Create your organization</h1>
      <form onSubmit={submit} className="space-y-4">
        <Alert>{error}</Alert>
        <Input label="Organization name" {...field("name")} maxLength={150} required />
        <Input label="Email" {...field("email")} type="email" autoComplete="email" required />
        <Input label="Phone" {...field("phone")} type="tel" pattern="\+?[0-9][0-9 \-]{6,17}" required />
        <Input label="Password" {...field("password")} type="password" autoComplete="new-password" minLength={8} hint="At least 8 characters, not a common password." required />
        <Input label="Logo" {...field("logo")} type="file" accept="image/png,image/jpeg,image/webp" hint="Optional. Up to 5 MB." />
        <Textarea label="Description" {...field("description")} maxLength={2000} />
        <Button type="submit" busy={busy} className="w-full">
          Create account
        </Button>
      </form>
      <p className="mt-4 text-sm text-muted">
        Already registered?{" "}
        <Link href="/login" className="text-accent underline">
          Log in
        </Link>
      </p>
    </Card>
  );
}
