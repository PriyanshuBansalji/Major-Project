import React, { useState, useEffect } from 'react';
import {
  BarChart3,
  CheckCircle,
  AlertCircle,
  Database,
  Cpu,
  RefreshCw
} from 'lucide-react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Cell
} from 'recharts';
import { api } from '../lib/api';
import { ModelMetrics } from '../types';

export const ModelEvaluationPage: React.FC = () => {
  const [metrics, setMetrics] = useState<ModelMetrics | null>(null);
  const [loading, setLoading] = useState(true);

  const fetchMetrics = async () => {
    try {
      setLoading(true);
      const res = await api.getModelMetrics();
      setMetrics(res);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchMetrics();
  }, []);

  if (loading && !metrics) {
    return (
      <div className="flex-1 flex items-center justify-center p-8">
        <RefreshCw className="w-8 h-8 text-cyan-400 animate-spin" />
      </div>
    );
  }

  const cm = metrics?.confusion_matrix || { tn: 0, fp: 0, fn: 0, tp: 0 };
  const isMulticlass = metrics?.classification_mode === 'multiclass';
  const topFeatures = metrics?.top_features || [];

  return (
    <div className="flex-1 p-6 space-y-6 overflow-y-auto">
      {/* Banner */}
      <div className="p-5 rounded-xl bg-slate-900/90 border border-slate-800 flex items-center justify-between">
        <div>
          <h2 className="text-base font-bold text-white flex items-center gap-2">
            <BarChart3 className="w-5 h-5 text-cyan-400" />
            Model Evaluation & Offline Benchmark Report
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Supervised Random Forest performance evaluated on official held-out UNSW-NB15 test partition.
          </p>
        </div>
        <button
          onClick={fetchMetrics}
          className="p-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700"
        >
          <RefreshCw className="w-4 h-4" />
        </button>
      </div>

      {/* Distinction Notice Alert */}
      <div className="p-3 rounded bg-slate-900 border border-slate-700 text-xs text-slate-400">
        These numbers are from offline evaluation on held-out test data. Performance on live traffic may differ.
      </div>

      {/* Model Metadata Card */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3 text-xs font-mono">
        <div className="p-3 rounded-xl bg-slate-900 border border-slate-800">
          <span className="text-[10px] text-slate-400 block font-sans">Model Architecture</span>
          <span className="text-cyan-400 font-bold">{metrics?.model_name}</span>
        </div>
        <div className="p-3 rounded-xl bg-slate-900 border border-slate-800">
          <span className="text-[10px] text-slate-400 block font-sans">Classification Mode</span>
          <span className={`font-bold ${metrics?.classification_mode === 'multiclass' ? 'text-purple-400' : 'text-emerald-400'}`}>
            {metrics?.classification_mode === 'multiclass' ? 'Multiclass (10 Categories)' : 'Binary (Normal vs Attack)'}
          </span>
        </div>
        <div className="p-3 rounded-xl bg-slate-900 border border-slate-800">
          <span className="text-[10px] text-slate-400 block font-sans">Benchmark Dataset</span>
          <span className="text-white font-bold">{metrics?.dataset}</span>
        </div>
        <div className="p-3 rounded-xl bg-slate-900 border border-slate-800">
          <span className="text-[10px] text-slate-400 block font-sans">Trained Timestamp</span>
          <span className="text-slate-400">{new Date(metrics?.training_timestamp || Date.now()).toLocaleDateString()}</span>
        </div>
      </div>

      {/* Core Score KPI Cards */}
      <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
        <div className="p-4 rounded-xl bg-slate-900 border border-slate-800 text-center">
          <span className="text-xs text-slate-400 block mb-1">Accuracy</span>
          <span className="text-2xl font-bold font-mono text-cyan-400">
            {((metrics?.accuracy || 0) * 100).toFixed(2)}%
          </span>
        </div>
        <div className="p-4 rounded-xl bg-slate-900 border border-slate-800 text-center">
          <span className="text-xs text-slate-400 block mb-1">Precision</span>
          <span className="text-2xl font-bold font-mono text-emerald-400">
            {((metrics?.precision || 0) * 100).toFixed(2)}%
          </span>
        </div>
        <div className="p-4 rounded-xl bg-slate-900 border border-slate-800 text-center">
          <span className="text-xs text-slate-400 block mb-1">Recall</span>
          <span className="text-2xl font-bold font-mono text-blue-400">
            {((metrics?.recall || 0) * 100).toFixed(2)}%
          </span>
        </div>
        <div className="p-4 rounded-xl bg-slate-900 border border-slate-800 text-center">
          <span className="text-xs text-slate-400 block mb-1">F1-Score</span>
          <span className="text-2xl font-bold font-mono text-purple-400">
            {((metrics?.f1_score || 0) * 100).toFixed(2)}%
          </span>
        </div>
        <div className="p-4 rounded-xl bg-slate-900 border border-slate-800 text-center">
          <span className="text-xs text-slate-400 block mb-1">False Positive Rate</span>
          <span className="text-2xl font-bold font-mono text-amber-400">
            {((metrics?.false_positive_rate || 0) * 100).toFixed(2)}%
          </span>
        </div>
      </div>

      {/* Confusion Matrix & Feature Importances */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Confusion Matrix — Binary only */}
        <div className="p-5 rounded-xl bg-slate-900/90 border border-slate-800 space-y-4">
          <h3 className="text-sm font-semibold text-white">Held-Out Test Confusion Matrix</h3>
          {isMulticlass ? (
            <div className="p-4 rounded-lg bg-slate-950 border border-slate-700 text-center space-y-2">
              <span className="text-xs text-slate-400 block">
                Multiclass model (10 categories) — 2×2 confusion matrix not applicable.
              </span>
              <span className="text-xs text-slate-500 block">
                Per-class metrics are shown in the table below.
              </span>
              <div className="grid grid-cols-2 gap-2 mt-3 text-xs font-mono">
                <div className="p-2 rounded bg-slate-900 border border-slate-800">
                  <span className="text-slate-400 block text-[10px]">Accuracy</span>
                  <span className="text-cyan-400 font-bold">{((metrics?.accuracy || 0) * 100).toFixed(2)}%</span>
                </div>
                <div className="p-2 rounded bg-slate-900 border border-slate-800">
                  <span className="text-slate-400 block text-[10px]">Macro F1</span>
                  <span className="text-purple-400 font-bold">{((metrics?.f1_score || 0) * 100).toFixed(2)}%</span>
                </div>
                <div className="p-2 rounded bg-slate-900 border border-slate-800">
                  <span className="text-slate-400 block text-[10px]">Macro Precision</span>
                  <span className="text-emerald-400 font-bold">{((metrics?.precision || 0) * 100).toFixed(2)}%</span>
                </div>
                <div className="p-2 rounded bg-slate-900 border border-slate-800">
                  <span className="text-slate-400 block text-[10px]">Macro Recall</span>
                  <span className="text-blue-400 font-bold">{((metrics?.recall || 0) * 100).toFixed(2)}%</span>
                </div>
              </div>
            </div>
          ) : (
          <div className="grid grid-cols-2 gap-3 text-center">
            {/* True Negative */}
            <div className="p-4 rounded-xl bg-emerald-950/40 border border-emerald-800/80">
              <span className="text-[11px] text-emerald-300 font-semibold uppercase block">True Negative (TN)</span>
              <span className="text-xl font-bold font-mono text-emerald-400 mt-1 block">
                {(cm.tn || 0).toLocaleString()}
              </span>
              <span className="text-[10px] text-slate-400 mt-1 block">Actual Normal → Predicted Normal</span>
            </div>

            {/* False Positive */}
            <div className="p-4 rounded-xl bg-amber-950/40 border border-amber-800/80">
              <span className="text-[11px] text-amber-300 font-semibold uppercase block">False Positive (FP)</span>
              <span className="text-xl font-bold font-mono text-amber-400 mt-1 block">
                {(cm.fp || 0).toLocaleString()}
              </span>
              <span className="text-[10px] text-slate-400 mt-1 block">Actual Normal → Flagged Attack</span>
            </div>

            {/* False Negative */}
            <div className="p-4 rounded-xl bg-red-950/40 border border-red-800/80">
              <span className="text-[11px] text-red-300 font-semibold uppercase block">False Negative (FN)</span>
              <span className="text-xl font-bold font-mono text-red-400 mt-1 block">
                {(cm.fn || 0).toLocaleString()}
              </span>
              <span className="text-[10px] text-slate-400 mt-1 block">Actual Attack → Missed as Normal</span>
            </div>

            {/* True Positive */}
            <div className="p-4 rounded-xl bg-cyan-950/40 border border-cyan-800/80">
              <span className="text-[11px] text-cyan-300 font-semibold uppercase block">True Positive (TP)</span>
              <span className="text-xl font-bold font-mono text-cyan-400 mt-1 block">
                {(cm.tp || 0).toLocaleString()}
              </span>
              <span className="text-[10px] text-slate-400 mt-1 block">Actual Attack → Successfully Detected</span>
            </div>
          </div>
          )}
        </div>

        {/* Feature Importances Chart */}
        <div className="p-5 rounded-xl bg-slate-900/90 border border-slate-800 space-y-2 flex flex-col">
          <h3 className="text-sm font-semibold text-white">Top 5 Gini Feature Importances</h3>
          <p className="text-xs text-slate-400 mb-2">Most influential flow attributes determined by tree splits</p>
          <div className="h-56 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={topFeatures} layout="vertical">
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis type="number" stroke="#64748b" fontSize={11} domain={[0, 'dataMax + 0.05']} />
                <YAxis dataKey="name" type="category" stroke="#94a3b8" fontSize={11} width={80} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px', fontSize: '12px' }}
                />
                <Bar dataKey="importance" fill="#06b6d4" radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Per-Class Metrics Table */}
      <div className="p-5 rounded-xl bg-slate-900/90 border border-slate-800 space-y-3">
        <h3 className="text-sm font-semibold text-white">Detailed Per-Class Performance</h3>
        <table className="w-full text-left text-xs border-collapse">
          <thead className="bg-[#0b1324] border-b border-slate-800 text-slate-400 uppercase text-[10px]">
            <tr>
              <th className="p-3">Class Name</th>
              <th className="p-3">Precision</th>
              <th className="p-3">Recall</th>
              <th className="p-3">F1-Score</th>
              <th className="p-3">Test Support Records</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800 font-mono">
            {Object.entries(metrics?.per_class_metrics || {}).map(([cName, cStats]) => (
              <tr key={cName} className="hover:bg-slate-800/40">
                <td className="p-3 font-sans font-bold text-white">{cName}</td>
                <td className="p-3 text-cyan-300">{(cStats.precision * 100).toFixed(2)}%</td>
                <td className="p-3 text-emerald-300">{(cStats.recall * 100).toFixed(2)}%</td>
                <td className="p-3 text-purple-300">{(cStats.f1_score * 100).toFixed(2)}%</td>
                <td className="p-3 text-slate-400">{(cStats.support || 0).toLocaleString()}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

