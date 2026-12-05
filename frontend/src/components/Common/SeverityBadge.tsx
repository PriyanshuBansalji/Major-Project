import React from 'react';
import { Severity } from '../../types';

interface SeverityBadgeProps {
  severity: Severity | string;
}

export const SeverityBadge: React.FC<SeverityBadgeProps> = ({ severity }) => {
  const sev = (severity || 'info').toLowerCase();
  
  switch (sev) {
    case 'critical':
      return (
        <span className="px-2 py-0.5 rounded text-xs font-semibold uppercase tracking-wider bg-red-950/80 text-red-400 border border-red-800">
          Critical
        </span>
      );
    case 'high':
      return (
        <span className="px-2 py-0.5 rounded text-xs font-semibold uppercase tracking-wider bg-orange-950/80 text-orange-400 border border-orange-800">
          High
        </span>
      );
    case 'medium':
      return (
        <span className="px-2 py-0.5 rounded text-xs font-semibold uppercase tracking-wider bg-amber-950/80 text-amber-400 border border-amber-800">
          Medium
        </span>
      );
    case 'low':
      return (
        <span className="px-2 py-0.5 rounded text-xs font-semibold uppercase tracking-wider bg-blue-950/80 text-blue-400 border border-blue-800">
          Low
        </span>
      );
    default:
      return (
        <span className="px-2 py-0.5 rounded text-xs font-semibold uppercase tracking-wider bg-slate-800 text-slate-300 border border-slate-700">
          Info
        </span>
      );
  }
};

