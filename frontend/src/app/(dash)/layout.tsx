import { Suspense } from "react";

import ControlsBar from "@/components/ControlsBar";
import NavLinks, { NavLinksStatic } from "@/components/Sidebar";
import UserMenu from "@/components/UserMenu";

export default function DashboardLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <div className="flex min-h-screen">
      <aside className="hidden w-60 shrink-0 flex-col bg-slate-900 px-3 py-5 md:flex">
        <div className="mb-6 px-3">
          <div className="text-sm font-semibold text-white">Growth Engine</div>
          <div className="text-xs text-slate-400">Instagram Reels automation</div>
        </div>
        <nav className="flex-1">
          <Suspense fallback={<NavLinksStatic />}>
            <NavLinks />
          </Suspense>
        </nav>
        <UserMenu />
      </aside>
      <div className="flex min-w-0 flex-1 flex-col">
        <ControlsBar />
        <details className="border-b border-slate-200 bg-white px-4 py-2 md:hidden">
          <summary className="cursor-pointer text-sm font-medium">Menu</summary>
          <div className="mt-2 rounded-lg bg-slate-900 p-2">
            <Suspense fallback={<NavLinksStatic />}>
              <NavLinks />
            </Suspense>
          </div>
        </details>
        <main className="mx-auto w-full max-w-7xl flex-1 px-4 py-6 md:px-8">{children}</main>
      </div>
    </div>
  );
}
