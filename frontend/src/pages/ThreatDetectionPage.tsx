import React, { useState } from 'react';
import {
  ShieldAlert,
  Upload,
  Cpu,
  CheckCircle,
  AlertTriangle,
  Download,
  Play,
  FileText,
  RefreshCw,
  Info
} from 'lucide-react';
import { api } from '../lib/api';

export const ThreatDetectionPage: React.FC = () => {
  // Single Flow Form State
  const [proto, setProto] = useState('tcp');
  const [service, setService] = useState('http');
  const [state, setState] = useState('FIN');
  const [dur, setDur] = useState('0.05');
  const [sbytes, setSbytes] = useState('1450');
  const [dbytes, setDbytes] = useState('4200');
  const [spkts, setSpkts] = useState('12');
  const [dpkts, setDpkts] = useState('18');
  
  const [singleLoading, setSingleLoading] = useState(false);
  const [singleResult, setSingleResult] = useState<any>(null);
  const [singleError, setSingleError] = useState<string | null>(null);

  // Batch CSV State
  const [csvFile, setCsvFile] = useState<File | null>(null);
  const [batchLoading, setBatchLoading] = useState(false);
  const [batchResult, setBatchResult] = useState<any>(null);
  const [batchError, setBatchError] = useState<string | null>(null);

  const handleSinglePredict = async (e: React.FormEvent) => {
    e.preventDefault();
    setSingleLoading(true);
    setSingleError(null);
    try {
      const res = await api.analyzeFlow({
        proto,
        service,
        state,
        dur: parseFloat(dur) || 0.0,
        sbytes: parseInt(sbytes, 10) || 0,
        dbytes: parseInt(dbytes, 10) || 0,
        spkts: parseInt(spkts, 10) || 1,
        dpkts: parseInt(dpkts, 10) || 0,
      });
      setSingleResult(res);
    } catch (err: any) {
      setSingleError(err.message || 'Flow inference failed');
    } finally {
      setSingleLoading(false);
    }
  };

  const handleCSVUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!csvFile) return;
    setBatchLoading(true);
    setBatchError(null);
    try {
      const res = await api.analyzeCSV(csvFile);
      setBatchResult(res);
    } catch (err: any) {
      setBatchError(err.message || 'CSV batch analysis failed');
    } finally {
      setBatchLoading(false);
    }
  };

  return (
    <div className="flex-1 p-6 space-y-6 overflow-y-auto">
      {/* Page Title & ML Overview Banner */}
      <div className="p-5 rounded-xl bg-slate-900/90 border border-slate-800 flex items-center justify-between">
        <div>
          <h2 className="text-base font-bold text-white flex items-center gap-2">
            <ShieldAlert className="w-5 h-5 text-cyan-400" />
            Machine Learning Intrusion Detection Engine
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Supervised Random Forest classification pipeline calibrated on UNSW-NB15 flow characteristics.
          </p>
        </div>
        <div className="flex items-center gap-2">
          <span className="px-3 py-1 rounded-md text-xs font-mono bg-cyan-950 text-cyan-400 border border-cyan-800">
            Random Forest (100 Trees)
          </span>
          <span className="px-3 py-1 rounded-md text-xs font-mono bg-emerald-950 text-emerald-400 border border-emerald-800">
            Ready
          </span>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Left: Single Flow Record Analyzer */}
        <div className="p-5 rounded-xl bg-slate-900/90 border border-slate-800 space-y-4">
          <div>
            <h3 className="text-sm font-semibold text-white flex items-center gap-2">
              <Cpu className="w-4 h-4 text-cyan-400" />
              Interactive Flow Telemetry Analyzer
            </h3>
            <p className="text-xs text-slate-400">
              Test telemetry parameters against the Random Forest classifier in real time.
            </p>
          </div>

          <form onSubmit={handleSinglePredict} className="space-y-4">
            <div className="grid grid-cols-3 gap-3">
              <div>
                <label className="text-[11px] text-slate-300 font-medium block mb-1">Protocol</label>
                <select
                  value={proto}
                  onChange={(e) => setProto(e.target.value)}
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg px-2.5 py-1.5 text-xs text-slate-200"
                >
                  <option value="tcp">TCP</option>
                  <option value="udp">UDP</option>
                  <option value="icmp">ICMP</option>
                </select>
              </div>

              <div>
                <label className="text-[11px] text-slate-300 font-medium block mb-1">Service</label>
                <select
                  value={service}
                  onChange={(e) => setService(e.target.value)}
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg px-2.5 py-1.5 text-xs text-slate-200"
                >
                  <option value="http">HTTP</option>
                  <option value="ssl">SSL / TLS</option>
                  <option value="dns">DNS</option>
                  <option value="ssh">SSH</option>
                  <option value="smb">SMB</option>
                  <option value="-">None (-)</option>
                </select>
              </div>

              <div>
                <label className="text-[11px] text-slate-300 font-medium block mb-1">Connection State</label>
                <select
                  value={state}
                  onChange={(e) => setState(e.target.value)}
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg px-2.5 py-1.5 text-xs text-slate-200"
                >
                  <option value="FIN">FIN (Finished)</option>
                  <option value="CON">CON (Connected)</option>
                  <option value="INT">INT (Interrupted)</option>
                  <option value="REQ">REQ (Request)</option>
                  <option value="RST">RST (Reset)</option>
                </select>
              </div>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="text-[11px] text-slate-300 font-medium block mb-1">Duration (seconds)</label>
                <input
                  type="number"
                  step="0.001"
                  value={dur}
                  onChange={(e) => setDur(e.target.value)}
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg px-2.5 py-1.5 text-xs text-slate-200 font-mono"
                />
              </div>
              <div>
                <label className="text-[11px] text-slate-300 font-medium block mb-1">Source Packets</label>
                <input
                  type="number"
                  value={spkts}
                  onChange={(e) => setSpkts(e.target.value)}
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg px-2.5 py-1.5 text-xs text-slate-200 font-mono"
                />
              </div>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="text-[11px] text-slate-300 font-medium block mb-1">Source Bytes (Outbound)</label>
                <input
                  type="number"
                  value={sbytes}
                  onChange={(e) => setSbytes(e.target.value)}
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg px-2.5 py-1.5 text-xs text-slate-200 font-mono"
                />
              </div>
              <div>
                <label className="text-[11px] text-slate-300 font-medium block mb-1">Destination Bytes (Inbound)</label>
                <input
                  type="number"
                  value={dbytes}
                  onChange={(e) => setDbytes(e.target.value)}
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg px-2.5 py-1.5 text-xs text-slate-200 font-mono"
                />
              </div>
            </div>

            <button
              type="submit"
              disabled={singleLoading}
              className="w-full py-2 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white font-medium text-xs flex items-center justify-center gap-2 transition-colors"
            >
              {singleLoading ? <RefreshCw className="w-3.5 h-3.5 animate-spin" /> : <Play className="w-3.5 h-3.5 fill-current" />}
              <span>Execute Model Inference</span>
            </button>
          </form>

          {/* Single Prediction Outcome */}
          {singleResult && (
            <div className={`p-4 rounded-xl border space-y-3 ${
              singleResult.is_attack
                ? 'bg-red-950/40 border-red-800 text-red-200'
                : 'bg-emerald-950/40 border-emerald-800 text-emerald-200'
            }`}>
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  {singleResult.is_attack ? (
                    <AlertTriangle className="w-5 h-5 text-red-400" />
                  ) : (
                    <CheckCircle className="w-5 h-5 text-emerald-400" />
                  )}
                  <span className="font-bold text-sm tracking-wide">
                    Verdict: {singleResult.prediction}
                  </span>
                </div>
                <span className="text-xs font-mono font-semibold">
                  Score: {(singleResult.confidence * 100).toFixed(1)}%
                </span>
              </div>

              {/* Progress bar */}
              <div className="w-full bg-slate-950 h-2 rounded-full overflow-hidden">
                <div
                  className={`h-full ${singleResult.is_attack ? 'bg-red-500' : 'bg-emerald-500'}`}
                  style={{ width: `${singleResult.confidence * 100}%` }}
                ></div>
              </div>

              {singleResult.feature_contributions && (
                <div>
                  <span className="text-[11px] font-semibold block mb-1">Key Feature Importances:</span>
                  <div className="flex flex-wrap gap-1.5">
                    {Object.entries(singleResult.feature_contributions).map(([f, val]: any) => (
                      <span key={f} className="text-[10px] font-mono px-2 py-0.5 rounded bg-black/40 border border-white/10">
                        {f}: {(val * 100).toFixed(1)}%
                      </span>
                    ))}
                  </div>
                </div>
              )}

              <div className="text-[10px] text-slate-400 flex items-center gap-1.5 pt-1 border-t border-white/10">
                <Info className="w-3 h-3 text-cyan-400 shrink-0" />
                <span>Notice: Classification confidence reflects feature correlation and is not a guaranteed mathematical probability.</span>
              </div>
            </div>
          )}
        </div>

        {/* Right: Batch CSV Flow Prediction */}
        <div className="p-5 rounded-xl bg-slate-900/90 border border-slate-800 space-y-4 flex flex-col justify-between">
          <div className="space-y-4">
            <div>
              <h3 className="text-sm font-semibold text-white flex items-center gap-2">
                <Upload className="w-4 h-4 text-cyan-400" />
                Offline Batch CSV Prediction
              </h3>
              <p className="text-xs text-slate-400">
                Upload supported network-flow records (UNSW-NB15 format or NetFlow CSV) for batch classification.
              </p>
            </div>

            <form onSubmit={handleCSVUpload} className="space-y-3">
              <div className="border-2 border-dashed border-slate-700 hover:border-cyan-500 rounded-xl p-6 text-center cursor-pointer transition-colors bg-slate-950/40">
                <input
                  type="file"
                  accept=".csv"
                  onChange={(e) => setCsvFile(e.target.files?.[0] || null)}
                  className="hidden"
                  id="csv-file-input"
                />
                <label htmlFor="csv-file-input" className="cursor-pointer space-y-2 block">
                  <FileText className="w-8 h-8 text-cyan-400 mx-auto" />
                  <div className="text-xs text-slate-200 font-medium">
                    {csvFile ? csvFile.name : 'Click to select network flow CSV'}
                  </div>
                  <div className="text-[11px] text-slate-400">
                    Maximum file size: 25MB • Ground truth columns automatically dropped
                  </div>
                </label>
              </div>

              <button
                type="submit"
                disabled={!csvFile || batchLoading}
                className="w-full py-2 rounded-lg bg-slate-800 hover:bg-slate-700 disabled:opacity-50 text-white font-medium text-xs flex items-center justify-center gap-2 transition-colors border border-slate-700"
              >
                {batchLoading ? <RefreshCw className="w-3.5 h-3.5 animate-spin" /> : <Upload className="w-3.5 h-3.5" />}
                <span>Process Batch Prediction</span>
              </button>
            </form>

            {batchError && (
              <div className="p-3 rounded-lg bg-red-950/50 border border-red-800 text-xs text-red-300">
                {batchError}
              </div>
            )}
          </div>

          {/* Batch Result Preview & Download */}
          {batchResult && (
            <div className="p-4 rounded-xl bg-slate-950 border border-slate-800 space-y-3">
              <div className="flex items-center justify-between text-xs font-semibold text-white">
                <span>Batch Evaluation Completed</span>
                <span className="text-[11px] font-mono text-cyan-400">{batchResult.processing_time_ms} ms</span>
              </div>

              <div className="grid grid-cols-3 gap-2 text-center text-xs font-mono">
                <div className="p-2 rounded bg-slate-900 border border-slate-800">
                  <span className="text-[10px] text-slate-400 block font-sans">Total Records</span>
                  <span className="font-bold text-white">{batchResult.total_records}</span>
                </div>
                <div className="p-2 rounded bg-red-950/50 border border-red-900">
                  <span className="text-[10px] text-red-300 block font-sans">Attack Flows</span>
                  <span className="font-bold text-red-400">{batchResult.attack_count}</span>
                </div>
                <div className="p-2 rounded bg-emerald-950/50 border border-emerald-900">
                  <span className="text-[10px] text-emerald-300 block font-sans">Normal Flows</span>
                  <span className="font-bold text-emerald-400">{batchResult.normal_count}</span>
                </div>
              </div>

              <a
                href={`/api/v1/analysis/export/${batchResult.csv_download_token}`}
                className="w-full py-2 rounded-lg bg-cyan-950 hover:bg-cyan-900 text-cyan-300 border border-cyan-800 font-medium text-xs flex items-center justify-center gap-2 transition-colors"
                download
              >
                <Download className="w-3.5 h-3.5" />
                <span>Download Enriched Predictions CSV</span>
              </a>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

