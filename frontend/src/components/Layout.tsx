import { NavLink, Outlet } from "react-router-dom";
import {
  Bot,
  ClipboardList,
  LayoutDashboard,
  LogOut,
  MessageSquare,
  BookOpen,
  BarChart3,
} from "lucide-react";
import { useAuth } from "../hooks/useAuth";

const linkClass = ({ isActive }: { isActive: boolean }) =>
  `flex items-center gap-2 rounded-md px-3 py-2 text-sm font-medium transition ${
    isActive ? "bg-brand-600 text-white" : "text-slate-600 hover:bg-brand-50 hover:text-brand-700"
  }`;

export default function Layout() {
  const { user, logout } = useAuth();
  const isStaff = user?.role === "admin" || user?.role === "support_agent";

  return (
    <div className="min-h-screen bg-[radial-gradient(circle_at_top_left,#dbeafe_0%,#f8fafc_42%,#f1f5f9_100%)]">
      <div className="mx-auto flex min-h-screen max-w-7xl gap-6 px-4 py-6 md:px-6">
        <aside className="hidden w-64 shrink-0 flex-col rounded-2xl border border-slate-200 bg-white/90 p-4 md:flex">
          <div className="mb-8 flex items-center gap-3 px-2">
            <div className="rounded-xl bg-brand-600 p-2 text-white">
              <Bot size={20} />
            </div>
            <div>
              <p className="text-sm font-semibold text-slate-900">Support Agent</p>
              <p className="text-xs text-slate-500">AI Resolution Platform</p>
            </div>
          </div>
          <nav className="flex flex-1 flex-col gap-1">
            <NavLink to="/chat" className={linkClass}>
              <MessageSquare size={16} /> Chat
            </NavLink>
            {isStaff && (
              <>
                <NavLink to="/dashboard" className={linkClass}>
                  <LayoutDashboard size={16} /> Dashboard
                </NavLink>
                <NavLink to="/tickets" className={linkClass}>
                  <ClipboardList size={16} /> Tickets
                </NavLink>
                <NavLink to="/knowledge" className={linkClass}>
                  <BookOpen size={16} /> Knowledge
                </NavLink>
              </>
            )}
            {user?.role === "admin" && (
              <NavLink to="/evaluation" className={linkClass}>
                <BarChart3 size={16} /> Evaluation
              </NavLink>
            )}
          </nav>
          <div className="mt-4 border-t border-slate-100 pt-4">
            <p className="px-2 text-sm font-medium text-slate-800">{user?.name}</p>
            <p className="px-2 text-xs capitalize text-slate-500">{user?.role?.replace("_", " ")}</p>
            <button
              onClick={logout}
              className="mt-3 flex w-full items-center gap-2 rounded-md px-3 py-2 text-sm text-slate-600 hover:bg-slate-100"
            >
              <LogOut size={16} /> Sign out
            </button>
          </div>
        </aside>
        <main className="flex-1 overflow-hidden rounded-2xl border border-slate-200 bg-white/95 shadow-sm">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
