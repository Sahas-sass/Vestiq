import { Logo } from "@/components/Logo";
import { RedirectIfAuthenticated } from "@/components/RedirectIfAuthenticated";

export default function AuthLayout({ children }: { children: React.ReactNode }) {
  return (
    <RedirectIfAuthenticated>
      <div className="flex flex-1 flex-col bg-mist px-4 py-8">
        <main className="m-auto w-full max-w-sm">
          <Logo />
          <div className="mt-8">{children}</div>
        </main>
      </div>
    </RedirectIfAuthenticated>
  );
}
