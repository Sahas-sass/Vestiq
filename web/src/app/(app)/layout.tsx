import { NavBar } from "@/components/NavBar";
import { RequireAuth } from "@/components/RequireAuth";

export default function AppLayout({ children }: LayoutProps<"/">) {
  return (
    <div className="flex flex-1 flex-col bg-mist">
      <NavBar />
      <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-8 sm:px-6 sm:py-10">
        <RequireAuth>{children}</RequireAuth>
      </main>
    </div>
  );
}
