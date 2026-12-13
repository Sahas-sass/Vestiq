import { RequireAuth } from "@/components/RequireAuth";

export default function AppLayout({ children }: LayoutProps<"/">) {
  return <RequireAuth>{children}</RequireAuth>;
}
