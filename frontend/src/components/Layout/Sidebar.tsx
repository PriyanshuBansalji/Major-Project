import React from 'react';
import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard,
  Activity,
  ShieldAlert,
  AlertTriangle,
  MessageSquare,
  Database,
  BarChart3,
  Settings,
  Shield
} from 'lucide-react';

const NAV_ITEMS = [
  { path: '/',           label: 'Overview',         icon: LayoutDashboard },
  { path: '/monitor',    label: 'Live Monitor',      icon: Activity        },
  { path: '/threats',    label: 'Threat Detection',  icon: ShieldAlert     },
  { path: '/alerts',     label: 'Alerts',            icon: AlertTriangle   },
  { path: '/analyst',    label: 'Ask a Question',    icon: MessageSquare   },
  { path: '/knowledge',  label: 'Knowledge Base',    icon: Database        },
  { path: '/evaluation', label: 'Model Results',     icon: BarChart3       },
  { path: '/settings',   label: 'Settings',          icon: Settings        },
];

export const Sidebar: React.FC = () => {
  return (
    <aside className="w-56 bg-[#0a0f1d] border-r border-slate-800 flex flex-col shrink-0 min-h-screen">

      {/* Brand */}
      <div className="h-14 flex items-center gap-2.5 px-4 border-b border-slate-800">
        <div className="w-7 h-7 rounded bg-slate-800 border border-slate-700 flex items-center justify-center text-cyan-400">
          <Shield className="w-4 h-4" />
        </div>
        <span className="text-sm font-semibold text-white tracking-tight">NetSentinel</span>
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-2 py-3 space-y-0.5">
        {NAV_ITEMS.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.path}
              to={item.path}
              className={({ isActive }) =>
                `flex items-center gap-2.5 px-3 py-2 rounded text-sm transition-colors ${
                  isActive
                    ? 'bg-slate-800 text-white'
                    : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/50'
                }`
              }
            >
              <Icon className="w-4 h-4 shrink-0" />
              <span>{item.label}</span>
            </NavLink>
          );
        })}
      </nav>

      {/* Status */}
      <div className="px-4 py-3 border-t border-slate-800">
        <div className="flex items-center justify-between text-xs text-slate-500">
          <span>Status</span>
          <span className="text-emerald-500">Running</span>
        </div>
      </div>
    </aside>
  );
};
