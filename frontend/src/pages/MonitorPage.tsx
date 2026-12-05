import React, { useState, useEffect } from 'react';
import {
  Activity,
  Filter,
  Search,
  Play,
  Pause,
  RefreshCw,
  Eye,
  X,
  ShieldCheck,
  ShieldAlert
} from 'lucide-react';
import { api } from '../lib/api';
import { NetworkEvent } from '../types';
import { SeverityBadge } from '../components/Common/SeverityBadge';
import { useWebSocket } from '../hooks/useWebSocket';

// Returns a plain-English description of normal traffic
function getTrafficContext(evt: NetworkEvent): string {
  const svc  = (evt.service || '').toLowerCase();
  const dest = evt.dest_port || 0;
  const src  = evt.src_port  || 0;
  const proto = evt.protocol || '';
  const dOrg = evt.dest_org || '';
  const sOrg = evt.src_org  || '';

  if (svc === 'dns'  || dest === 53 || src === 53)  return 'DNS lookup';
  if (svc === 'ssl'  || dest === 443 || src === 443) {
    if (dOrg) return `HTTPS → ${dOrg}`;
    if (sOrg) return `HTTPS ← ${sOrg}`;
    return 'HTTPS traffic';
  }
  if (svc === 'http' || dest === 80  || src === 80)  return 'HTTP request';
  if (svc === 'ssh'  || dest === 22  || src === 22)  return 'SSH connection';
  if (svc === 'smb'  || dest === 445 || src === 445) return 'SMB file share';
  if (svc === 'rdp'  || dest === 3389) return 'RDP remote desktop';
  if (proto === 'ICMP') return 'Ping / ICMP';
  if (proto === 'UDP')  return 'UDP packet';
  if (dOrg) return `TCP → ${dOrg}`;
  if (sOrg) return `TCP ← ${sOrg}`;
  return 'TCP connection';
}

export const MonitorPage: React.FC = () => {
  const [events, setEvents] = useState<NetworkEvent[]>([]);
  const [selectedEvent, setSelectedEvent] = useState<NetworkEvent | null>(null);
  const [protocolFilter, setProtocolFilter] = useState<string>('ALL');
  const [severityFilter, setSeverityFilter] = useState<string>('ALL');
  const [sensorFilter, setSensorFilter] = useState<string>('ALL');
  const [serviceFilter, setServiceFilter] = useState<string>('ALL');
  const [mlFilter, setMlFilter] = useState<string>('ALL');
  const [searchIP, setSearchIP] = useState<string>('');

  // Batch buffer — collect incoming events, flush to state every 1.5 seconds
  const batchRef = React.useRef<NetworkEvent[]>([]);
  const flushTimer = React.useRef<any>(null);

  const flushBatch = React.useCallback(() => {
    if (batchRef.current.length === 0) return;
    const incoming = batchRef.current.splice(0);
    setEvents((prev) => {
      const merged = [...incoming, ...prev];
      // Keep latest 500 in memory but only render 50
      return merged.slice(0, 500);
    });
  }, []);

  const { status, isPaused, togglePause } = useWebSocket({
    onEvent: (newEvent) => {
      batchRef.current.push(newEvent);
      // Flush every 1.5 seconds max — prevents rapid re-renders
      if (!flushTimer.current) {
        flushTimer.current = setTimeout(() => {
          flushBatch();
          flushTimer.current = null;
        }, 1500);
      }
    },
  });

  useEffect(() => {
    api.getEvents({ limit: 50 }).then((initial) => {
      setEvents(initial);
    }).catch((err) => console.error("Could not fetch initial events:", err));
    return () => {
      if (flushTimer.current) clearTimeout(flushTimer.current);
    };
  }, [flushBatch]);

  const filteredEvents = events.filter((evt) => {
    if (protocolFilter !== 'ALL' && evt.protocol !== protocolFilter) return false;
    if (severityFilter !== 'ALL' && evt.severity.toLowerCase() !== severityFilter.toLowerCase()) return false;
    if (sensorFilter !== 'ALL' && evt.sensor.toLowerCase() !== sensorFilter.toLowerCase()) return false;
    if (serviceFilter !== 'ALL') {
      const svc = (evt.service || '').toLowerCase();
      if (serviceFilter === 'dns'   && svc !== 'dns')   return false;
      if (serviceFilter === 'http'  && svc !== 'http')  return false;
      if (serviceFilter === 'ssl'   && svc !== 'ssl')   return false;
      if (serviceFilter === 'ssh'   && svc !== 'ssh')   return false;
      if (serviceFilter === 'smb'   && svc !== 'smb')   return false;
      if (serviceFilter === 'rdp'   && svc !== 'rdp')   return false;
      if (serviceFilter === 'none'  && svc !== '')      return false;
    }
    if (mlFilter !== 'ALL') {
      const lbl = (evt.ml_predicted_label || 'Normal').toLowerCase();
      if (mlFilter === 'normal'  && lbl !== 'normal')  return false;
      if (mlFilter === 'attack'  && lbl === 'normal')  return false;
      if (mlFilter !== 'normal' && mlFilter !== 'attack' && lbl !== mlFilter) return false;
    }
    if (searchIP.trim()) {
      const q = searchIP.toLowerCase();
      if (!evt.src_ip.toLowerCase().includes(q) && !evt.dest_ip.toLowerCase().includes(q)) return false;
    }
    return true;
  });

  return (
    <div className="flex-1 flex flex-col p-6 space-y-4 overflow-hidden h-[calc(100vh-4rem)]">
      {/* Top Filter Bar */}
      <div className="p-4 rounded-xl bg-slate-900/90 border border-slate-800 flex flex-wrap items-center justify-between gap-4 shrink-0">
        <div className="flex items-center gap-3">
          <div className="flex items-center gap-2 text-white font-semibold text-sm">
            <Activity className="w-4 h-4 text-cyan-400" />
            <span>Live Network Telemetry</span>
          </div>
          <span className="text-xs font-mono px-2 py-0.5 rounded bg-slate-800 text-slate-300 border border-slate-700">
            {filteredEvents.length} events
            {filteredEvents.length > 50 && <span className="text-slate-500"> (showing 50)</span>}
          </span>
          {/* Clear filters button — shows when any filter is active */}
          {(protocolFilter !== 'ALL' || severityFilter !== 'ALL' || sensorFilter !== 'ALL' || serviceFilter !== 'ALL' || mlFilter !== 'ALL' || searchIP.trim()) && (
            <button
              onClick={() => {
                setProtocolFilter('ALL');
                setSeverityFilter('ALL');
                setSensorFilter('ALL');
                setServiceFilter('ALL');
                setMlFilter('ALL');
                setSearchIP('');
              }}
              className="text-xs px-2 py-0.5 rounded bg-red-950/60 text-red-400 border border-red-800 hover:bg-red-900/60 transition-colors"
            >
              Clear Filters ✕
            </button>
          )}
        </div>

        {/* Filters */}
        <div className="flex flex-wrap items-center gap-3">
          {/* Search IP */}
          <div className="relative">
            <Search className="w-3.5 h-3.5 absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
            <input
              type="text"
              placeholder="Search IP address..."
              value={searchIP}
              onChange={(e) => setSearchIP(e.target.value)}
              className="bg-slate-950/80 border border-slate-700/80 rounded-lg pl-8 pr-3 py-1.5 text-xs text-slate-200 placeholder-slate-400 focus:outline-none focus:border-cyan-500 w-44"
            />
          </div>

          {/* Protocol */}
          <select
            value={protocolFilter}
            onChange={(e) => setProtocolFilter(e.target.value)}
            className="bg-slate-950/80 border border-slate-700/80 rounded-lg px-2.5 py-1.5 text-xs text-slate-200 focus:outline-none focus:border-cyan-500"
          >
            <option value="ALL">All Protocols</option>
            <option value="TCP">TCP</option>
            <option value="UDP">UDP</option>
            <option value="ICMP">ICMP</option>
          </select>

          {/* Service Filter — NEW */}
          <select
            value={serviceFilter}
            onChange={(e) => setServiceFilter(e.target.value)}
            className="bg-slate-950/80 border border-slate-700/80 rounded-lg px-2.5 py-1.5 text-xs text-slate-200 focus:outline-none focus:border-cyan-500"
          >
            <option value="ALL">All Services</option>
            <option value="dns">DNS (port 53)</option>
            <option value="http">HTTP (port 80)</option>
            <option value="ssl">HTTPS/SSL (port 443)</option>
            <option value="ssh">SSH (port 22)</option>
            <option value="smb">SMB (port 445)</option>
            <option value="rdp">RDP (port 3389)</option>
            <option value="none">No Service</option>
          </select>

          {/* ML Label Filter — NEW */}
          <select
            value={mlFilter}
            onChange={(e) => setMlFilter(e.target.value)}
            className="bg-slate-950/80 border border-slate-700/80 rounded-lg px-2.5 py-1.5 text-xs text-slate-200 focus:outline-none focus:border-cyan-500"
          >
            <option value="ALL">All ML Labels</option>
            <option value="normal">Normal</option>
            <option value="attack">Any Attack</option>
            <option value="dos">DoS</option>
            <option value="exploits">Exploits</option>
            <option value="reconnaissance">Reconnaissance</option>
            <option value="fuzzers">Fuzzers</option>
            <option value="generic">Generic</option>
            <option value="backdoor">Backdoor</option>
            <option value="shellcode">Shellcode</option>
            <option value="worms">Worms</option>
          </select>

          {/* Severity */}
          <select
            value={severityFilter}
            onChange={(e) => setSeverityFilter(e.target.value)}
            className="bg-slate-950/80 border border-slate-700/80 rounded-lg px-2.5 py-1.5 text-xs text-slate-200 focus:outline-none focus:border-cyan-500"
          >
            <option value="ALL">All Severities</option>
            <option value="critical">Critical</option>
            <option value="high">High</option>
            <option value="medium">Medium</option>
            <option value="low">Low</option>
            <option value="info">Info</option>
          </select>

          {/* Sensor Source */}
          <select
            value={sensorFilter}
            onChange={(e) => setSensorFilter(e.target.value)}
            className="bg-slate-950/80 border border-slate-700/80 rounded-lg px-2.5 py-1.5 text-xs text-slate-200 focus:outline-none focus:border-cyan-500"
          >
            <option value="ALL">All Sensors</option>
            <option value="live_interface">Live Interface</option>
            <option value="suricata">Suricata EVE</option>
            <option value="zeek">Zeek</option>
            <option value="synthetic">Demo/Synthetic</option>
          </select>

          {/* Pause / Resume */}
          <button
            onClick={togglePause}
            className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium border transition-colors ${
              isPaused
                ? 'bg-amber-950/80 text-amber-300 border-amber-700'
                : 'bg-cyan-950/60 text-cyan-400 border-cyan-800 hover:bg-cyan-900/60'
            }`}
          >
            {isPaused ? <Play className="w-3.5 h-3.5 fill-current" /> : <Pause className="w-3.5 h-3.5" />}
            <span>{isPaused ? 'Resume Feed' : 'Pause Feed'}</span>
          </button>
        </div>
      </div>

      {/* Live Table */}
      <div className="flex-1 rounded-xl bg-slate-900/90 border border-slate-800 overflow-hidden flex flex-col">
        <div className="overflow-y-auto flex-1">
          <table className="w-full text-left text-xs border-collapse">
            <thead className="bg-[#0b1324] sticky top-0 border-b border-slate-800 text-slate-400 uppercase text-[10px] tracking-wider z-10">
              <tr>
                <th className="py-2.5 px-3">Time</th>
                <th className="py-2.5 px-3">Sensor</th>
                <th className="py-2.5 px-3">Source Endpoint</th>
                <th className="py-2.5 px-3">Destination Endpoint</th>
                <th className="py-2.5 px-3">Proto / Service</th>
                <th className="py-2.5 px-3">Volume / Dur</th>
                <th className="py-2.5 px-3">Severity</th>
                <th className="py-2.5 px-3">Detection / Signature</th>
                <th className="py-2.5 px-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 font-mono">
              {filteredEvents.slice(0, 50).map((evt) => (
                <tr
                  key={evt.event_id}
                  className={`hover:bg-slate-800/40 transition-colors ${
                    evt.is_suspicious ? 'bg-red-950/10' : ''
                  }`}
                >
                  <td className="py-2.5 px-3 text-slate-400 text-[11px] whitespace-nowrap">
                    {new Date(evt.timestamp).toLocaleTimeString()}
                  </td>
                  <td className="py-2.5 px-3 whitespace-nowrap">
                    <span className={`px-1.5 py-0.5 rounded text-[10px] font-sans font-semibold uppercase ${
                      evt.sensor === 'suricata'
                        ? 'bg-blue-950 text-blue-300 border border-blue-800'
                        : evt.sensor === 'zeek'
                        ? 'bg-purple-950 text-purple-300 border border-purple-800'
                        : 'bg-amber-950 text-amber-300 border border-amber-800'
                    }`}>
                      {evt.sensor}
                    </span>
                  </td>
                  <td className="py-2.5 px-3 text-cyan-300 whitespace-nowrap">
                    <div className="font-mono">{evt.src_ip}{evt.src_port ? `:${evt.src_port}` : ''}</div>
                    {evt.src_org && (
                      <div className="text-[10px] text-slate-500 font-sans">{evt.src_org}</div>
                    )}
                  </td>
                  <td className="py-2.5 px-3 text-slate-300 whitespace-nowrap">
                    <div className="font-mono">{evt.dest_ip}{evt.dest_port ? `:${evt.dest_port}` : ''}</div>
                    {evt.dest_org && (
                      <div className="text-[10px] text-slate-500 font-sans">{evt.dest_org}</div>
                    )}
                  </td>
                  <td className="py-2.5 px-3 whitespace-nowrap">
                    <span className="text-slate-200">{evt.protocol}</span>
                    {evt.service && <span className="text-slate-400 text-[10px] ml-1">({evt.service})</span>}
                  </td>
                  <td className="py-2.5 px-3 text-slate-400 text-[11px] whitespace-nowrap">
                    {evt.src_bytes ? `${Math.round(evt.src_bytes / 1024)} KB` : '-'}{' '}
                    {evt.duration ? `(${evt.duration.toFixed(2)}s)` : ''}
                  </td>
                  <td className="py-2.5 px-3 whitespace-nowrap">
                    <SeverityBadge severity={evt.severity} />
                  </td>
                  <td className="py-2.5 px-3 max-w-xs truncate text-[11px] font-sans">
                    {evt.signature_name ? (
                      <span className="text-red-300 font-medium">{evt.signature_name}</span>
                    ) : evt.ml_predicted_label && evt.ml_predicted_label !== 'Normal' && evt.ml_predicted_label !== 'Unavailable' && (evt.ml_confidence || 0) > 0.75 ? (
                      <span className="text-orange-400 font-medium">
                        ML: {evt.ml_predicted_label} ({((evt.ml_confidence || 0) * 100).toFixed(1)}%)
                      </span>
                    ) : (
                      <span className="text-slate-500 text-[10px]">
                        {getTrafficContext(evt)}
                      </span>
                    )}
                  </td>
                  <td className="py-2.5 px-3 text-right whitespace-nowrap">
                    <button
                      onClick={() => setSelectedEvent(evt)}
                      className="p-1 rounded hover:bg-slate-800 text-slate-400 hover:text-cyan-400"
                      title="Inspect Raw Telemetry"
                    >
                      <Eye className="w-3.5 h-3.5" />
                    </button>
                  </td>
                </tr>
              ))}
              {filteredEvents.length === 0 && (
                <tr>
                  <td colSpan={9} className="text-center py-12 text-slate-400 font-sans">
                    No network events match the current filter criteria.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Raw Event Detail Modal */}
      {selectedEvent && (
        <div className="fixed inset-0 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4 z-50">
          <div className="w-full max-w-2xl bg-slate-900 border border-slate-700 rounded-xl p-6 shadow-2xl space-y-4 max-h-[85vh] overflow-y-auto">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <div className="flex items-center gap-2">
                <Activity className="w-5 h-5 text-cyan-400" />
                <h3 className="text-sm font-bold text-white font-mono">Event Payload: {selectedEvent.event_id}</h3>
              </div>
              <button
                onClick={() => setSelectedEvent(null)}
                className="p-1 rounded text-slate-400 hover:text-white hover:bg-slate-800"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <div className="grid grid-cols-2 gap-3 text-xs font-mono">
              <div className="p-2.5 rounded bg-slate-950 border border-slate-800">
                <span className="text-slate-400 block text-[10px]">Source</span>
                <span className="text-cyan-400 font-semibold">{selectedEvent.src_ip}:{selectedEvent.src_port}</span>
                {selectedEvent.src_org && <span className="text-slate-500 text-[10px] block font-sans">{selectedEvent.src_org}</span>}
              </div>
              <div className="p-2.5 rounded bg-slate-950 border border-slate-800">
                <span className="text-slate-400 block text-[10px]">Destination</span>
                <span className="text-slate-200 font-semibold">{selectedEvent.dest_ip}:{selectedEvent.dest_port}</span>
                {selectedEvent.dest_org && <span className="text-slate-500 text-[10px] block font-sans">{selectedEvent.dest_org}</span>}
              </div>
              <div className="p-2.5 rounded bg-slate-950 border border-slate-800">
                <span className="text-slate-400 block text-[10px]">Protocol / Sensor</span>
                <span className="text-slate-200">{selectedEvent.protocol} ({selectedEvent.sensor})</span>
              </div>
              <div className="p-2.5 rounded bg-slate-950 border border-slate-800">
                <span className="text-slate-400 block text-[10px]">Classification</span>
                <SeverityBadge severity={selectedEvent.severity} />
              </div>
            </div>

            {selectedEvent.raw_payload && (
              <div>
                <span className="text-xs text-slate-400 font-medium block mb-1">Raw Sensor Ingestion Payload:</span>
                <pre className="p-3 rounded-lg bg-black/60 border border-slate-800 font-mono text-[11px] text-cyan-300 overflow-x-auto max-h-60">
                  {JSON.stringify(selectedEvent.raw_payload, null, 2)}
                </pre>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

