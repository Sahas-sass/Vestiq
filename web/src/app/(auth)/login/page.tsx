import type { Metadata } from "next";

import { LoginForm } from "./LoginForm";

export const metadata: Metadata = { title: "Log in · Vestiq" };

export default function LoginPage() {
  return <LoginForm />;
}
