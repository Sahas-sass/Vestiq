import type { UserOut } from "@/lib/api";

type Role = UserOut["role"];

/** Which pages each role can open. The API enforces the same rules. The first match is the home page. */
const PAGES: { href: string; label: string; roles: Role[] }[] = [
  { href: "/dashboard", label: "Dashboard", roles: ["owner", "manager", "buyer_viewer"] },
  { href: "/documents", label: "Documents", roles: ["owner", "manager", "supplier"] },
  { href: "/passports", label: "Passports", roles: ["owner", "manager", "buyer_viewer"] },
];

export const pagesFor = (role: Role) => PAGES.filter((page) => page.roles.includes(role));

export const homeFor = (role: Role) => pagesFor(role)[0].href;

export const ROLE_LABEL: Record<Role, string> = {
  owner: "Owner",
  manager: "Manager",
  supplier: "Supplier",
  buyer_viewer: "Buyer",
};
