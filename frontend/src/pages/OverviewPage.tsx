import React, { useEffect, useState } from 'react';
import {
  ShieldAlert,
  Activity,
  AlertTriangle,
  Server,
  Cpu,
  ArrowUpRight,
  RefreshCw,
  CheckCircle2,
  TrendingUp,
  Database
} from 'lucide-react';
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell
} from 'recharts';
import { api } from '../lib/api';
import { SystemOverviewResponse } from '../types';

const COLORS = ['#ef4444', '#f97316', '#eab308', '#06b6d4', '#8b5cf6', '#10b981'];

export const OverviewPage: React.FC = () => {
  const [data, setData] = useState<SystemOverviewResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchOverview = async () => {
    try {
      setLoading(true);
      const res = await api.getOverview();
      setData(res);
      setError(null);
    } catch (err: any) {
      setError(err.message || 'Failed to load SOC overview');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchOverview();
    const interval = setInterval(fetchOverview, 8000);
    return () => clearInterval(interval);
  }, []);

  if (loading && !data) {
    return (
      <div className="flex-1 flex items-center justify-center p-8">
        <div className="flex flex-col items-center gap-3">
          <RefreshCw className="w-8 h-8 text-cyan-400 animate-spin" />
          <span className="text-sm font-mono text-slate-400">Loading NetSentinel Telemetry...</span>
        </div>
      </div>
    );
  }

  if (error && !data) {
    return (
      <div className="flex-1 p-8">
        <div className="p-4 rounded-lg bg-red-950/50 border border-red-800 text-red-300 flex items-center justify-between">
          <span>Failed to connect to backend: {error}</span>
          <button onClick={fetchOverview} className="px-3 py-1 bg-red-900/60 rounded text-xs hover:bg-red-800">
            Retry
          </button>
        </div>
      </div>
    );
  }

  const kpis = data?.kpis;
  const pieData = Object.entries(data?.category_distribution || {}).map(([name, value]) => ({
    name,
    value,
  }));

  return (
    <div className="flex-1 p-6 space-y-6 overflow-y-auto">
      {/* Top Banner Notice for Demo / Live Mode */}
      {kpis?.active_mode === 'demo' && (
        <div className="p-3 rounded bg-amber-950/30 border border-amber-800/50 flex items-center justify-between">
          <span className="text-xs text-amber-300">
            Demo mode — data is synthetic, not from a real network.
          </span>
          <span className="text-xs font-mono text-amber-400 bg-amber-950 px-2 py-0.5 rounded border border-amber-800">
            DEMO
          </span>
        </div>
      )}

      {kpis?.active_mode === 'live' && (
        <div className="p-3 rounded bg-emerald-950/30 border border-emerald-800/50 flex items-center justify-between">
          <span className="text-xs text-emerald-300">
            Live mode — monitoring real network traffic.
          </span>
          <span className="text-xs font-mono text-emerald-400 bg-emerald-950 px-2 py-0.5 rounded border border-emerald-800">
            LIVE
          </span>
        </div>
      )}

      {/* KPI Cards Row */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Total Events */}
        <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800 hover:border-slate-700 transition-colors">
          <div className="flex items-center justify-between text-slate-400 text-xs mb-2">
            <span>Total Events Observed</span>
            <Activity className="w-4 h-4 text-cyan-400" />
          </div>
          <div className="text-2xl font-bold font-mono text-white tracking-tight">
            {kpis?.total_events.toLocaleString()}
          </div>
          <div className="text-[11px] text-slate-400 mt-2 flex items-center gap-1">
            <span className="text-emerald-400 flex items-center font-medium">
              <ArrowUpRight className="w-3 h-3" /> Live
            </span>
            <span>Suricata EVE & Zeek Feed</span>
          </div>
        </div>

        {/* Total Alerts */}
        <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800 hover:border-slate-700 transition-colors">
          <div className="flex items-center justify-between text-slate-400 text-xs mb-2">
            <span>Triggered Alerts</span>
            <ShieldAlert className="w-4 h-4 text-amber-400" />
          </div>
          <div className="text-2xl font-bold font-mono text-amber-400 tracking-tight">
            {kpis?.total_alerts.toLocaleString()}
          </div>
          <div className="text-[11px] text-slate-400 mt-2 flex items-center gap-2">
            <span className="text-red-400 font-semibold">{kpis?.critical_alerts} Critical</span>
            <span>•</span>
            <span className="text-orange-400 font-semibold">{kpis?.high_alerts} High</span>
          </div>
        </div>

        {/* ML Inference Normal vs Suspicious */}
        <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800 hover:border-slate-700 transition-colors">
          <div className="flex items-center justify-between text-slate-400 text-xs mb-2">
            <span>ML Anomaly Ratio</span>
            <Cpu className="w-4 h-4 text-purple-400" />
          </div>
          <div className="text-2xl font-bold font-mono text-white tracking-tight">
            {kpis?.suspicious_predictions.toLocaleString()}{' '}
            <span className="text-xs text-slate-400 font-normal">/ {kpis?.total_events} flows</span>
          </div>
          <div className="text-[11px] text-slate-400 mt-2 flex items-center justify-between">
            <span className="text-emerald-400 font-mono">
              {kpis?.total_events ? Math.round((kpis.normal_predictions / kpis.total_events) * 100) : 100}% Normal
            </span>
            <span className="text-red-400 font-mono">
              {kpis?.total_events ? Math.round((kpis.suspicious_predictions / kpis.total_events) * 100) : 0}% Suspicious
            </span>
          </div>
        </div>

        {/* Model Health */}
        <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800 hover:border-slate-700 transition-colors">
          <div className="flex items-center justify-between text-slate-400 text-xs mb-2">
            <span>Model Health & Engine</span>
            <Server className="w-4 h-4 text-emerald-400" />
          </div>
          <div className="text-base font-bold font-mono text-emerald-400 tracking-tight flex items-center gap-2">
            <CheckCircle2 className="w-5 h-5 text-emerald-400" />
            Random Forest (UNSW-NB15)
          </div>
          <div className="text-[11px] text-slate-400 mt-2 truncate">
            Last inference: {kpis?.last_inference_time ? new Date(kpis.last_inference_time).toLocaleTimeString() : 'Active'}
          </div>
        </div>
      </div>

      {/* Main Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Traffic Volume & Alert History (2 Cols) */}
        <div className="lg:col-span-2 p-5 rounded-xl bg-slate-900/80 border border-slate-800 flex flex-col">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="text-sm font-semibold text-white flex items-center gap-2">
                <TrendingUp className="w-4 h-4 text-cyan-400" />
                Network Traffic Volume & Alerts Over Time
              </h3>
              <p className="text-xs text-slate-400">Time-series correlation between observed flows and correlated alerts</p>
            </div>
            <button onClick={fetchOverview} className="p-1.5 rounded hover:bg-slate-800 text-slate-400">
              <RefreshCw className="w-3.5 h-3.5" />
            </button>
          </div>
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={data?.traffic_history || []}>
                <defs>
                  <linearGradient id="colorEvents" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#06b6d4" stopOpacity={0.4} />
                    <stop offset="95%" stopColor="#06b6d4" stopOpacity={0} />
                  </linearGradient>
                  <linearGradient id="colorAlerts" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#ef4444" stopOpacity={0.6} />
                    <stop offset="95%" stopColor="#ef4444" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="timestamp" stroke="#64748b" fontSize={11} />
                <YAxis stroke="#64748b" fontSize={11} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px', fontSize: '12px' }}
                />
                <Area type="monotone" dataKey="event_count" name="Observed Flows" stroke="#06b6d4" strokeWidth={2} fillOpacity={1} fill="url(#colorEvents)" />
                <Area type="monotone" dataKey="alert_count" name="Alerts" stroke="#ef4444" strokeWidth={2} fillOpacity={1} fill="url(#colorAlerts)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Alert Category Distribution */}
        <div className="p-5 rounded-xl bg-slate-900/80 border border-slate-800 flex flex-col">
          <h3 className="text-sm font-semibold text-white mb-1">Alert Category Distribution</h3>
          <p className="text-xs text-slate-400 mb-4">Classification by threat type</p>
          <div className="h-52 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={pieData}
                  cx="50%"
                  cy="50%"
                  innerRadius={50}
                  outerRadius={75}
                  paddingAngle={5}
                  dataKey="value"
                >
                  {pieData.map((_, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px', fontSize: '12px' }}
                />
              </PieChart>
            </ResponsiveContainer>
          </div>
          <div className="mt-2 space-y-1.5 overflow-y-auto max-h-24">
            {pieData.map((entry, idx) => (
              <div key={entry.name} className="flex items-center justify-between text-xs">
                <span className="flex items-center gap-2 text-slate-300 truncate">
                  <span className="w-2 h-2 rounded-full" style={{ backgroundColor: COLORS[idx % COLORS.length] }}></span>
                  {entry.name}
                </span>
                <span className="font-mono text-slate-400">{entry.value}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Bottom Row: Sensor Health & Top Entities */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Sensor Health Status */}
        <div className="p-5 rounded-xl bg-slate-900/80 border border-slate-800">
          <h3 className="text-sm font-semibold text-white mb-3 flex items-center gap-2">
            <Server className="w-4 h-4 text-cyan-400" />
            Sensor Ingestion Health
          </h3>
          <div className="space-y-3">
            {data?.sensors.map((sensor) => (
              <div key={sensor.sensor_name} className="p-3 rounded-lg bg-slate-950/60 border border-slate-800/80 flex items-center justify-between">
                <div>
                  <div className="text-xs font-semibold text-slate-200">{sensor.sensor_name}</div>
                  <div className="text-[11px] text-slate-400 font-mono truncate max-w-[200px]">
                    {sensor.path_configured || 'Virtual Pipeline'}
                  </div>
                </div>
                <div className="text-right">
                  <span className={`inline-flex px-2 py-0.5 rounded text-[11px] font-semibold uppercase ${
                    sensor.status === 'active'
                      ? 'bg-emerald-950 text-emerald-400 border border-emerald-800'
                      : 'bg-amber-950 text-amber-400 border border-amber-800'
                  }`}>
                    {sensor.status}
                  </span>
                  <div className="text-[11px] text-slate-400 font-mono mt-1">
                    {sensor.events_ingested} ingested
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Top Attacking / Source IPs */}
        <div className="p-5 rounded-xl bg-slate-900/80 border border-slate-800">
          <h3 className="text-sm font-semibold text-white mb-3">Top Observed Source IPs</h3>
          <div className="space-y-2">
            {data?.top_sources.map((item, idx) => (
              <div key={item.ip} className="flex items-center justify-between p-2 rounded bg-slate-950/40 text-xs border border-slate-800/60">
                <div className="flex items-center gap-2">
                  <span className="font-mono text-slate-400 w-4">{idx + 1}.</span>
                  <span className="font-mono text-cyan-300 font-semibold">{item.ip}</span>
                </div>
                <div className="flex items-center gap-3">
                  <span className="text-slate-400">{item.count} flows</span>
                  {item.alerts_triggered > 0 && (
                    <span className="px-1.5 py-0.2 rounded bg-red-950 text-red-400 border border-red-800 font-mono text-[10px]">
                      {item.alerts_triggered} alerts
                    </span>
                  )}
                </div>
              </div>
            ))}
            {(!data?.top_sources || data.top_sources.length === 0) && (
              <div className="text-xs text-slate-400 py-4 text-center">No source telemetry recorded yet</div>
            )}
          </div>
        </div>

        {/* Top Destination Targets */}
        <div className="p-5 rounded-xl bg-slate-900/80 border border-slate-800">
          <h3 className="text-sm font-semibold text-white mb-3">Top Targeted Destination IPs</h3>
          <div className="space-y-2">
            {data?.top_destinations.map((item, idx) => (
              <div key={item.ip} className="flex items-center justify-between p-2 rounded bg-slate-950/40 text-xs border border-slate-800/60">
                <div className="flex items-center gap-2">
                  <span className="font-mono text-slate-400 w-4">{idx + 1}.</span>
                  <span className="font-mono text-slate-200">{item.ip}</span>
                </div>
                <div className="flex items-center gap-3">
                  <span className="text-slate-400">{item.count} hits</span>
                  {item.alerts_triggered > 0 && (
                    <span className="px-1.5 py-0.2 rounded bg-amber-950 text-amber-400 border border-amber-800 font-mono text-[10px]">
                      {item.alerts_triggered} flagged
                    </span>
                  )}
                </div>
              </div>
            ))}
            {(!data?.top_destinations || data.top_destinations.length === 0) && (
              <div className="text-xs text-slate-400 py-4 text-center">No destination telemetry recorded yet</div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

