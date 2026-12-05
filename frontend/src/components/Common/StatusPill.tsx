import React from 'react';
import { AlertStatus } from '../../types';

interface StatusPillProps {
  status: AlertStatus | string;
}

export const StatusPill: React.FC<StatusPillProps> = ({ status }) => {
  switch (status) {
    case 'New':
      return (
        <span className="px-2 py-0.5 rounded text-xs font-medium bg-cyan-950/60 text-cyan-400 border border-cyan-800">
          New
        </span>
      );
    case 'Investigating':
      return (
        <span className="px-2 py-0.5 rounded text-xs font-medium bg-amber-950/60 text-amber-400 border border-amber-800">
          Investigating
        </span>
      );
    case 'Resolved':
      return (
        <span className="px-2 py-0.5 rounded text-xs font-medium bg-emerald-950/60 text-emerald-400 border border-emerald-800">
          Resolved
        </span>
      );
    case 'False Positive':
      return (
        <span className="px-2 py-0.5 rounded text-xs font-medium bg-slate-800 text-slate-400 border border-slate-700">
          False Positive
        </span>
      );
    default:
      return (
        <span className="px-2 py-0.5 rounded text-xs font-medium bg-slate-800 text-slate-300">
          {status}
        </span>
      );
  }
};

