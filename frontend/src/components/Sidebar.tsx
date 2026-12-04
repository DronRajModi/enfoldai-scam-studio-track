import {
  FolderKanban,
  Images,
  LayoutDashboard,
  PlusCircle,
  ShieldCheck,
  X,
} from "lucide-react";
import { NavLink } from "react-router-dom";
import { cn } from "../lib/utils";

interface SidebarProps {
  open: boolean;
  onClose: () => void;
}

const navItems = [
  { to: "/", label: "Dashboard", icon: LayoutDashboard },
  { to: "/create", label: "Create Campaign", icon: PlusCircle },
  { to: "/campaigns", label: "My Campaigns", icon: FolderKanban },
  { to: "/samples", label: "Sample Gallery", icon: Images },
  { to: "/safety", label: "About / Safety", icon: ShieldCheck },
];

export function Sidebar({ open, onClose }: SidebarProps) {
  return (
    <>
      {open && (
        <div
          className="fixed inset-0 z-40 bg-black/60 backdrop-blur-sm lg:hidden"
          onClick={onClose}
        />
      )}
      <aside
        className={cn(
          "fixed inset-y-0 left-0 z-50 flex w-64 flex-col border-r border-slate-800/80 bg-[#090E1B] pt-4 transition-transform lg:static lg:translate-x-0",
          open ? "translate-x-0" : "-translate-x-full"
        )}
      >
        <div className="flex items-center justify-between px-4 pb-3 lg:hidden">
          <span className="text-sm font-bold text-white">Navigation</span>
          <button
            onClick={onClose}
            className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-800"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <nav className="flex-1 space-y-1.5 px-3 py-2">
          {navItems.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              end={to === "/"}
              onClick={onClose}
              className={({ isActive }) =>
                cn(
                  "flex items-center gap-3 rounded-xl px-3.5 py-2.5 text-sm font-medium transition",
                  isActive
                    ? "bg-gradient-to-r from-violet-600/20 to-cyan-500/15 text-white border border-violet-500/30 shadow-sm"
                    : "text-slate-400 hover:bg-slate-800/60 hover:text-slate-200"
                )
              }
            >
              <Icon className="h-4 w-4 shrink-0" />
              <span>{label}</span>
            </NavLink>
          ))}
        </nav>

        <div className="m-3 rounded-2xl border border-cyan-500/20 bg-cyan-500/5 p-3.5">
          <div className="text-[11px] font-bold uppercase tracking-wider text-cyan-300">
            Official Help Only
          </div>
          <p className="mt-1.5 text-xs leading-relaxed text-slate-300">
            Helpline: <strong className="text-white">1930</strong>
            <br />
            Portal: <strong className="text-white">cybercrime.gov.in</strong>
            <br />
            Calls/SMS: <strong className="text-white">Chakshu (Sanchar Saathi)</strong>
          </p>
        </div>
      </aside>
    </>
  );
}
