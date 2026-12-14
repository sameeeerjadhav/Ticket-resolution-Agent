import { useState } from "react";
import { NavLink, Outlet } from "react-router-dom";
import {
  BarChart3,
  BookOpen,
  Bot,
  ClipboardList,
  LayoutDashboard,
  LogOut,
  Menu,
  MessageSquare,
  X,
} from "lucide-react";
import { useAuth } from "../hooks/useAuth";

const linkClass = ({ isActive }: { isActive: boolean }) =>
  `nav-link ${isActive ? "nav-link-active" : "nav-link-idle"}`;

export default function Layout() {
  const { user, logout } = useAuth();
  const [mobileOpen, setMobileOpen] = useState(false);
  const isStaff = user?.role === "admin" || user?.role === "support_agent";

  const nav = (
    <>
      <div className="mb-8 flex items-center gap-3 px-2">
        <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-brand-600 text-white shadow-lift">
          <Bot size={20} />
        </div>
        <div>
          <p className="font-display text-sm font-semibold text-ink-900">Resolva</p>
          <p className="text-xs text-ink-500">Sanjivani University IT</p>
        </div>
      </div>

      <p className="mb-2 px-3 text-[11px] font-semibold uppercase tracking-[0.16em] text-ink-500">
        Workspace
      </p>
      <nav className="flex flex-1 flex-col gap-1">
        <NavLink to="/chat" className={linkClass} onClick={() => setMobileOpen(false)}>
          <MessageSquare size={16} /> Helpdesk Chat
        </NavLink>
        <NavLink to="/tickets" className={linkClass} onClick={() => setMobileOpen(false)}>
          <ClipboardList size={16} /> {isStaff ? "Tickets" : "My Tickets"}
        </NavLink>
        {isStaff && (
          <>
            <NavLink to="/dashboard" className={linkClass} onClick={() => setMobileOpen(false)}>
              <LayoutDashboard size={16} /> Dashboard
            </NavLink>
            <NavLink to="/knowledge" className={linkClass} onClick={() => setMobileOpen(false)}>
              <BookOpen size={16} /> Knowledge Base
            </NavLink>
          </>
        )}
        {user?.role === "admin" && (
          <NavLink to="/evaluation" className={linkClass} onClick={() => setMobileOpen(false)}>
            <BarChart3 size={16} /> Evaluation
          </NavLink>
        )}
      </nav>

      <div className="mt-4 rounded-2xl border border-ink-100 bg-ink-50/80 p-3">
        <div className="flex items-center gap-3">
          <div className="flex h-9 w-9 items-center justify-center rounded-full bg-brand-100 font-display text-sm font-semibold text-brand-700">
            {user?.name?.charAt(0) || "U"}
          </div>
          <div className="min-w-0">
            <p className="truncate text-sm font-semibold text-ink-900">{user?.name}</p>
            <p className="truncate text-xs capitalize text-ink-500">
              {user?.role?.replace("_", " ")}
            </p>
          </div>
        </div>
        <button
          onClick={logout}
          className="mt-3 flex w-full items-center justify-center gap-2 rounded-xl border border-ink-100 bg-white px-3 py-2 text-sm font-medium text-ink-700 transition hover:border-brand-200 hover:text-brand-700"
        >
          <LogOut size={15} /> Sign out
        </button>
      </div>
    </>
  );

  return (
    <div className="app-shell">
      <div className="mx-auto flex min-h-screen max-w-[1440px] gap-5 px-3 py-3 md:px-5 md:py-5">
        <aside className="panel hidden w-[270px] shrink-0 flex-col rounded-[28px] p-4 md:flex">
          {nav}
        </aside>

        <div className="flex min-w-0 flex-1 flex-col">
          <div className="mb-3 flex items-center justify-between rounded-2xl border border-ink-100 bg-white/80 px-4 py-3 md:hidden">
            <div className="flex items-center gap-2">
              <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-brand-600 text-white">
                <Bot size={16} />
              </div>
              <span className="font-display text-sm font-semibold">Resolva</span>
            </div>
            <button
              className="rounded-xl border border-ink-100 p-2 text-ink-700"
              onClick={() => setMobileOpen((v) => !v)}
              aria-label="Toggle menu"
            >
              {mobileOpen ? <X size={18} /> : <Menu size={18} />}
            </button>
          </div>

          {mobileOpen && (
            <div className="panel mb-3 rounded-[24px] p-4 md:hidden animate-fade-up">{nav}</div>
          )}

          <main className="panel flex min-h-[calc(100vh-2.5rem)] flex-1 flex-col overflow-hidden rounded-[28px]">
            <Outlet />
          </main>
        </div>
      </div>
    </div>
  );
}
