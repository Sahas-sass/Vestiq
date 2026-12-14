"use client";

import Link from "next/link";
import { useState } from "react";

import { useAuth } from "@/components/AuthProvider";
import { Field, FormError, SubmitButton } from "@/components/form";

export function RegisterForm() {
  const { register } = useAuth();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = new FormData(e.currentTarget);
    setBusy(true);
    setError(null);
    try {
      await register({
        company_name: String(form.get("company_name")),
        full_name: String(form.get("full_name")),
        email: String(form.get("email")),
        password: String(form.get("password")),
        city: String(form.get("city") || "") || undefined,
      });
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight">Create your factory account</h1>
        <p className="mt-1 text-muted">You&apos;ll be the owner of this workspace.</p>
      </div>
      <form onSubmit={handleSubmit} className="space-y-4 rounded-2xl border border-line bg-white p-5">
        <Field label="Factory / company name" name="company_name" required minLength={2} />
        <Field label="City" name="city" placeholder="e.g. Katunayake" />
        <Field label="Your name" name="full_name" autoComplete="name" required minLength={2} />
        <Field label="Email" name="email" type="email" autoComplete="email" required />
        <Field
          label="Password (min. 8 characters)"
          name="password"
          type="password"
          autoComplete="new-password"
          required
          minLength={8}
        />
        <FormError message={error} />
        <SubmitButton busy={busy}>{busy ? "Creating account…" : "Create account"}</SubmitButton>
      </form>
      <p className="text-sm text-muted">
        Already registered?{" "}
        <Link href="/login" className="font-medium text-forest underline underline-offset-4">
          Log in
        </Link>
      </p>
    </div>
  );
}
