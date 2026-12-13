import { RedirectIfAuthenticated } from "@/components/RedirectIfAuthenticated";

export default function AuthLayout({ children }: { children: React.ReactNode }) {
  return (
    <RedirectIfAuthenticated>
      <div className="mx-auto max-w-sm pt-6">{children}</div>
    </RedirectIfAuthenticated>
  );
}
