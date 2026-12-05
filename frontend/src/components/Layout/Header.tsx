import React from 'react';
import { WifiOff, Play, Pause } from 'lucide-react';
import { AppMode } from '../../types';
import { WSConnectionStatus } from '../../hooks/useWebSocket';

interface HeaderProps {
  mode?: AppMode;
  wsStatus: WSConnectionStatus;
  isPaused: boolean;
  onTogglePause: () => void;
}

export const Header: React.FC<HeaderProps> = ({
  mode = 'demo',
  wsStatus,
  isPaused,
  onTogglePause,
}) => {
  return (
    <header className="h-14 bg-[#0a0f1d] border-b border-slate-800 px-5 flex items-center justify-between shrink-0">

      {/* Mode indicator */}
      <div className="flex items-center gap-2">
        <span className="text-xs text-slate-500">Mode:</span>
        {mode === 'live' && (
          <span className="text-xs font-medium text-emerald-400 flex items-center gap-1.5">
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-500"></span>
            Live
          </span>
        )}
        {mode === 'demo' && (
          <span className="text-xs font-medium text-amber-400 flex items-center gap-1.5">
            <span className="w-1.5 h-1.5 rounded-full bg-amber-500"></span>
            Demo
          </span>
        )}
        {mode === 'offline' && (
          <span className="text-xs font-medium text-slate-400 flex items-center gap-1.5">
            <span className="w-1.5 h-1.5 rounded-full bg-slate-500"></span>
            Offline
          </span>
        )}
      </div>

      {/* Right side */}
      <div className="flex items-center gap-3">

        {/* Pause / Resume */}
        <button
          onClick={onTogglePause}
          className="flex items-center gap-1.5 px-2.5 py-1.5 rounded text-xs text-slate-400 border border-slate-700 hover:text-slate-200 hover:border-slate-600 transition-colors"
        >
          {isPaused
            ? <><Play className="w-3 h-3 fill-current" /> Resume</>
            : <><Pause className="w-3 h-3" /> Pause</>
          }
        </button>

        {/* WebSocket status */}
        <div className="flex items-center gap-1.5 text-xs">
          {wsStatus === 'connected' && (
            <span className="text-slate-400 flex items-center gap-1.5">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-500"></span>
              Connected
            </span>
          )}
          {wsStatus === 'connecting' && (
            <span className="text-slate-400 flex items-center gap-1.5">
              <span className="w-1.5 h-1.5 rounded-full bg-amber-500"></span>
              Connecting
            </span>
          )}
          {wsStatus === 'disconnected' && (
            <span className="text-red-400 flex items-center gap-1.5">
              <WifiOff className="w-3.5 h-3.5" />
              Disconnected
            </span>
          )}
        </div>

      </div>
    </header>
  );
};
