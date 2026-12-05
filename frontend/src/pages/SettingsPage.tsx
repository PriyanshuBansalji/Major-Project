import React, { useState, useEffect } from 'react';
import {
  Settings as SettingsIcon,
  Server,
  ShieldCheck,
  CheckCircle2,
  XCircle,
  AlertTriangle,
  Terminal,
  Cpu,
  Key,
  Database,
  Radio,
  RefreshCw
} from 'lucide-react';
import { api } from '../lib/api';

export const SettingsPage: React.FC = () => {
  const [healthData, setHealthData] = useState<any>(null);
  const [sensors, setSensors] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);

  const fetchStatus = async () => {
    try {
      setLoading(true);
      const [h, s] = await Promise.all([api.getHealth(), api.getSensors()]);
      setHealthData(h);
      setSensors(s);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchStatus();
  }, []);

  const subsystems = healthData?.subsystems || {};

  return (
    <div className="flex-1 p-6 space-y-6 overflow-y-auto">
      {/* Banner */}
      <div className="p-5 rounded-xl bg-slate-900/90 border border-slate-800 flex items-center justify-between">
        <div>
          <h2 className="text-base font-bold text-white flex items-center gap-2">
            <SettingsIcon className="w-5 h-5 text-cyan-400" />
            System Configuration & Sensor Diagnostics
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Current operational status, sensor telemetry paths, and Windows / WSL2 sensor setup guides.
          </p>
        </div>
        <button
          onClick={fetchStatus}
          className="p-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700"
        >
          <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
        </button>
      </div>

      {/* Subsystem Health Status Matrix */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Database */}
        <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800">
          <div className="flex items-center justify-between text-xs text-slate-400 mb-2">
            <span>Application Database</span>
            <Database className="w-4 h-4 text-cyan-400" />
          </div>
          <div className="text-sm font-bold text-white font-mono flex items-center gap-1.5">
            <CheckCircle2 className="w-4 h-4 text-emerald-400" />
            {subsystems.database || 'Active'}
          </div>
          <div className="text-[11px] text-slate-400 mt-1">SQLite development fallback</div>
        </div>

        {/* ML Engine */}
        <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800">
          <div className="flex items-center justify-between text-xs text-slate-400 mb-2">
            <span>Machine Learning</span>
            <Cpu className="w-4 h-4 text-purple-400" />
          </div>
          <div className="text-sm font-bold text-white font-mono flex items-center gap-1.5">
            <CheckCircle2 className="w-4 h-4 text-emerald-400" />
            {subsystems.ml_model === 'loaded' ? 'Random Forest (Fitted)' : 'Degraded'}
          </div>
          <div className="text-[11px] text-slate-400 mt-1">UNSW-NB15 Artifacts Ready</div>
        </div>

        {/* Vector DB */}
        <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800">
          <div className="flex items-center justify-between text-xs text-slate-400 mb-2">
            <span>RAG Vector Store</span>
            <Server className="w-4 h-4 text-cyan-400" />
          </div>
          <div className="text-sm font-bold text-white font-mono flex items-center gap-1.5">
            <CheckCircle2 className="w-4 h-4 text-emerald-400" />
            {subsystems.rag_vector_db === 'chromadb_active' ? 'ChromaDB Active' : 'In-Memory Fallback'}
          </div>
          <div className="text-[11px] text-slate-400 mt-1">all-MiniLM-L6-v2 Embeddings</div>
        </div>

        {/* Gemini LLM */}
        <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800">
          <div className="flex items-center justify-between text-xs text-slate-400 mb-2">
            <span>Google Gemini LLM</span>
            <Key className="w-4 h-4 text-amber-400" />
          </div>
          <div className="text-sm font-bold text-white font-mono flex items-center gap-1.5">
            {subsystems.gemini_llm === 'configured' ? (
              <>
                <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                <span>API Connected</span>
              </>
            ) : (
              <>
                <AlertTriangle className="w-4 h-4 text-amber-400" />
                <span className="text-amber-300">Local Mode (No Key)</span>
              </>
            )}
          </div>
          <div className="text-[11px] text-slate-400 mt-1">
            {subsystems.gemini_llm === 'configured' ? 'gemini-2.5-flash ready' : 'Local expert synthesis active'}
          </div>
        </div>
      </div>

      {/* Sensor Ingestion Adapters */}
      <div className="p-5 rounded-xl bg-slate-900/90 border border-slate-800 space-y-4">
        <h3 className="text-sm font-semibold text-white flex items-center gap-2">
          <Radio className="w-4 h-4 text-cyan-400" />
          Configured Sensor Ingestion Adapters
        </h3>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {sensors.map((s) => (
            <div key={s.id} className="p-4 rounded-xl bg-slate-950 border border-slate-800 space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-white">{s.name}</span>
                <span className={`px-2 py-0.5 rounded text-[10px] font-semibold uppercase ${
                  s.file_accessible
                    ? 'bg-emerald-950 text-emerald-400 border border-emerald-800'
                    : 'bg-slate-800 text-slate-400 border border-slate-700'
                }`}>
                  {s.status}
                </span>
              </div>
              <div className="text-xs text-slate-400">
                Format: <span className="font-mono text-cyan-300">{s.format}</span>
              </div>
              <div className="text-[11px] text-slate-400 font-mono truncate bg-black/40 p-2 rounded border border-slate-800/80">
                {s.configured_path}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Sensor Setup Instructions for Windows */}
      <div className="p-5 rounded-xl bg-slate-900/90 border border-slate-800 space-y-4">
        <h3 className="text-sm font-semibold text-white flex items-center gap-2">
          <Terminal className="w-4 h-4 text-cyan-400" />
          Windows, WSL2 & Docker Sensor Setup Instructions
        </h3>
        
        <p className="text-xs text-slate-300 leading-relaxed">
          Because network packet capture engines (Suricata and Zeek) are native to Linux, running live monitoring on Windows is documented using Docker or WSL2 with shared log volumes:
        </p>

        <div className="space-y-3 font-mono text-xs">
          <div className="p-3.5 rounded-lg bg-black/60 border border-slate-800 space-y-1.5">
            <span className="text-[11px] text-cyan-400 font-bold block font-sans">
              Option 1: Run Suricata in Docker with Shared Volume on Windows
            </span>
            <div className="text-slate-300">
              # Mount the local sensor folder into the container to write eve.json directly:<br/>
              docker run -d --name suricata --net=host -v ${"PWD"}\sensor\suricata:/var/log/suricata jasonish/suricata:latest -i eth0
            </div>
          </div>

          <div className="p-3.5 rounded-lg bg-black/60 border border-slate-800 space-y-1.5">
            <span className="text-[11px] text-cyan-400 font-bold block font-sans">
              Option 2: Run Zeek in WSL2 Ubuntu
            </span>
            <div className="text-slate-300">
              # In WSL2 terminal, output JSON logs to the mounted Windows project directory:<br/>
              sudo apt-get install zeek<br/>
              zeek -i eth0 LogAscii::use_json=T -C /mnt/c/Users/ACER/OneDrive/Desktop/NetSphere/sensor/zeek/conn.log
            </div>
          </div>
        </div>

        <div className="p-3 rounded-lg bg-slate-950 border border-slate-800 text-[11px] text-slate-400">
          <strong>Passive Safety Guarantee:</strong> NetSentinel is engineered strictly as a passive security monitor and investigation assistant. It does not automatically modify local firewall rules or block ports.
        </div>
      </div>
    </div>
  );
};

