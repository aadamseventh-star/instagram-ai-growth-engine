"use client";

import { useRouter } from "next/navigation";

import { apiSend, useApi } from "@/lib/api";

export default function UserMenu() {
  const { data } = useApi<{ email: string; role: string }>("/api/auth/me");
  const router = useRouter();
  return (
    <div className="border-t border-white/10 px-3 pt-4 text-xs text-slate-400">
      <div className="truncate">{data?.email ?? " "}</div>
      <button className="mt-1 text-slate-300 underline-offset-2 hover:underline"
        onClick={async () => { await apiSend("POST", "/api/auth/logout"); router.replace("/login"); }}>
        Sign out
      </button>
    </div>
  );
}
