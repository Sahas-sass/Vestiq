import type { Metadata } from "next";

import { LoginForm } from "./LoginForm";

export const metadata: Metadata = { title: "Sign in · Vestiq" };

export default function LoginPage() {
  return <LoginForm />;
}
