"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

export const NAV = [
  { href: "/", label: "Overview" },
  { href: "/research", label: "Research intelligence" },
  { href: "/topics", label: "Trending topics" },
  { href: "/calendar", label: "Content calendar" },
  { href: "/studio", label: "Production studio" },
  { href: "/queue", label: "Publishing queue" },
  { href: "/published", label: "Published Reels" },
  { href: "/analytics", label: "Analytics" },
  { href: "/costs", label: "Cost tracking" },
  { href: "/settings", label: "Settings" },
  { href: "/integrations", label: "Integrations" },
  { href: "/logs", label: "Automation logs" },
];

function NavLinks() {
  const pathname = usePathname();
  return (
    <ul className="space-y-0.5">
      {NAV.map((item) => {
        const active = item.href === "/" ? pathname === "/" : pathname.startsWith(item.href);
        return (
          <li key={item.href}>
            <Link href={item.href}
              className={`block rounded-md px-3 py-1.5 text-sm transition ${active ? "bg-white/10 font-medium text-white" : "text-slate-300 hover:bg-white/5 hover:text-white"}`}>
              {item.label}
            </Link>
          </li>
        );
      })}
    </ul>
  );
}

/** Fallback rendered during prerendering, before the current path is known. */
export function NavLinksStatic() {
  return (
    <ul className="space-y-0.5">
      {NAV.map((item) => (
        <li key={item.href}>
          <Link href={item.href} className="block rounded-md px-3 py-1.5 text-sm text-slate-300">{item.label}</Link>
        </li>
      ))}
    </ul>
  );
}

export default NavLinks;
