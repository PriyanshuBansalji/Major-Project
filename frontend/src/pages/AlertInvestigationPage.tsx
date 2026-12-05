import React, { useState, useEffect } from 'react';
import {
  AlertTriangle,
  Search,
  Filter,
  Bot,
  CheckCircle2,
  XCircle,
  FileText,
  Clock,
  ArrowRight,
  Shield,
  BookOpen,
  Send,
  RefreshCw,
  X
} from 'lucide-react';
import { api } from '../lib/api';
import { Alert, AlertStatus, Severity } from '../types';
import { SeverityBadge } from '../components/Common/SeverityBadge';
import { StatusPill } from '../components/Common/StatusPill';

export const AlertInvestigationPage: React.FC = () => {
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [selectedAlert, setSelectedAlert] = useState<Alert | null>(null);
  const [loading, setLoading] = useState(false);
  const [investigating, setInvestigating] = useState(false);
  const [statusFilter, setStatusFilter] = useState<string>('ALL');
  const [severityFilter, setSeverityFilter] = useState<string>('ALL');
  
  // Status update dialog state
  const [newStatus, setNewStatus] = useState<AlertStatus>('Investigating');
  const [analystNotes, setAnalystNotes] = useState('');
  const [confirmingStatus, setConfirmingStatus] = useState(false);

  const fetchAlerts = async () => {
    try {
      setLoading(true);
      const res = await api.getAlerts({ limit: 100 });
      setAlerts(res);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAlerts();
  }, []);

  const handleOpenDetail = async (alt: Alert) => {
    setSelectedAlert(alt);
    setNewStatus(alt.status);
    setAnalystNotes(alt.analyst_notes || '');
    setConfirmingStatus(false);
  };

  const handleRunInvestigation = async () => {
    if (!selectedAlert) return;
    setInvestigating(true);
    try {
      const updated = await api.investigateAlert(selectedAlert.alert_id);
      setSelectedAlert(updated);
      setAlerts((prev) => prev.map((a) => (a.alert_id === updated.alert_id ? updated : a)));
    } catch (err) {
      console.error('Failed to run LLM investigation:', err);
    } finally {
      setInvestigating(false);
    }
  };

  const handleUpdateStatus = async () => {
    if (!selectedAlert) return;
    try {
      const updated = await api.updateAlert(selectedAlert.alert_id, {
        status: newStatus,
        analyst_notes: analystNotes,
        assigned_analyst: 'Tier-2 SOC Analyst',
      });
      setSelectedAlert(updated);
      setAlerts((prev) => prev.map((a) => (a.alert_id === updated.alert_id ? updated : a)));
      setConfirmingStatus(false);
    } catch (err) {
      console.error('Failed to update status:', err);
    }
  };

  const filteredAlerts = alerts.filter((a) => {
    if (statusFilter !== 'ALL' && a.status !== statusFilter) return false;
    if (severityFilter !== 'ALL' && a.severity.toLowerCase() !== severityFilter.toLowerCase()) return false;
    return true;
  });

  return (
    <div className="flex-1 flex flex-col p-6 space-y-4 overflow-hidden h-[calc(100vh-4rem)]">
      {/* Filter and Action Bar */}
      <div className="p-4 rounded-xl bg-slate-900/90 border border-slate-800 flex items-center justify-between shrink-0">
        <div className="flex items-center gap-3">
          <AlertTriangle className="w-5 h-5 text-amber-400" />
          <h2 className="text-sm font-bold text-white">Security Alerts & Incident Management</h2>
          <span className="text-xs font-mono px-2 py-0.5 rounded bg-slate-800 text-slate-300">
            {filteredAlerts.length} incidents
          </span>
        </div>

        <div className="flex items-center gap-3">
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="bg-slate-950 border border-slate-700 rounded-lg px-2.5 py-1.5 text-xs text-slate-200"
          >
            <option value="ALL">All Statuses</option>
            <option value="New">New</option>
            <option value="Investigating">Investigating</option>
            <option value="Resolved">Resolved</option>
            <option value="False Positive">False Positive</option>
          </select>

          <select
            value={severityFilter}
            onChange={(e) => setSeverityFilter(e.target.value)}
            className="bg-slate-950 border border-slate-700 rounded-lg px-2.5 py-1.5 text-xs text-slate-200"
          >
            <option value="ALL">All Severities</option>
            <option value="critical">Critical</option>
            <option value="high">High</option>
            <option value="medium">Medium</option>
            <option value="low">Low</option>
          </select>

          <button
            onClick={fetchAlerts}
            className="p-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />
          </button>
        </div>
      </div>

      {/* Alerts Table */}
      <div className="flex-1 rounded-xl bg-slate-900/90 border border-slate-800 overflow-hidden flex flex-col">
        <div className="overflow-y-auto flex-1">
          <table className="w-full text-left text-xs border-collapse">
            <thead className="bg-[#0b1324] sticky top-0 border-b border-slate-800 text-slate-400 uppercase text-[10px] tracking-wider z-10">
              <tr>
                <th className="py-2.5 px-4">Alert ID</th>
                <th className="py-2.5 px-4">Detected Timestamp</th>
                <th className="py-2.5 px-4">Incident Title</th>
                <th className="py-2.5 px-4">Category</th>
                <th className="py-2.5 px-4">Source & Target</th>
                <th className="py-2.5 px-4">Severity</th>
                <th className="py-2.5 px-4">Status</th>
                <th className="py-2.5 px-4 text-right">Investigation</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 font-mono">
              {filteredAlerts.map((alt) => (
                <tr
                  key={alt.alert_id}
                  onClick={() => handleOpenDetail(alt)}
                  className="hover:bg-slate-800/50 cursor-pointer transition-colors"
                >
                  <td className="py-2.5 px-4 text-cyan-400 whitespace-nowrap font-semibold">
                    {alt.alert_id}
                  </td>
                  <td className="py-2.5 px-4 text-slate-400 text-[11px] whitespace-nowrap">
                    {new Date(alt.created_at).toLocaleTimeString()}
                  </td>
                  <td className="py-2.5 px-4 font-sans font-medium text-slate-200 max-w-xs truncate">
                    {alt.title}
                  </td>
                  <td className="py-2.5 px-4 font-sans text-slate-400 whitespace-nowrap">
                    {alt.category}
                  </td>
                  <td className="py-2.5 px-4 whitespace-nowrap text-slate-300">
                    <span className="text-cyan-300">{alt.src_ip}</span> → <span>{alt.dest_ip}</span>
                  </td>
                  <td className="py-2.5 px-4 whitespace-nowrap">
                    <SeverityBadge severity={alt.severity} />
                  </td>
                  <td className="py-2.5 px-4 whitespace-nowrap">
                    <StatusPill status={alt.status} />
                  </td>
                  <td className="py-2.5 px-4 text-right whitespace-nowrap">
                    {alt.llm_summary ? (
                      <span className="inline-flex items-center gap-1 text-[11px] font-sans text-purple-400 bg-purple-950/60 px-2 py-0.5 rounded border border-purple-800">
                        <Bot className="w-3 h-3" /> Investigated
                      </span>
                    ) : (
                      <span className="text-slate-400 font-sans text-[11px]">Unreviewed</span>
                    )}
                  </td>
                </tr>
              ))}
              {filteredAlerts.length === 0 && (
                <tr>
                  <td colSpan={8} className="text-center py-12 text-slate-400 font-sans">
                    No alerts found for the selected filter criteria.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Detailed Alert Investigation Drawer / Modal */}
      {selectedAlert && (
        <div className="fixed inset-0 bg-black/75 backdrop-blur-sm flex items-center justify-end z-50 p-4">
          <div className="w-full max-w-3xl h-full bg-slate-900 border border-slate-700 rounded-2xl shadow-2xl flex flex-col overflow-hidden">
            {/* Modal Header */}
            <div className="p-5 border-b border-slate-800 flex items-center justify-between bg-[#0b1324]">
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <span className="text-xs font-mono text-cyan-400 font-bold">{selectedAlert.alert_id}</span>
                  <SeverityBadge severity={selectedAlert.severity} />
                  <StatusPill status={selectedAlert.status} />
                </div>
                <h3 className="text-base font-bold text-white">{selectedAlert.title}</h3>
              </div>
              <button
                onClick={() => setSelectedAlert(null)}
                className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            {/* Modal Body */}
            <div className="flex-1 overflow-y-auto p-6 space-y-6">
              {/* Telemetry Summary Cards */}
              <div className="grid grid-cols-2 md:grid-cols-4 gap-3 text-xs font-mono">
                <div className="p-3 rounded-lg bg-slate-950 border border-slate-800">
                  <span className="text-[10px] text-slate-400 block font-sans">Source Endpoint</span>
                  <span className="text-cyan-300 font-bold">{selectedAlert.src_ip}</span>
                  {selectedAlert.src_port && <span className="text-slate-400">:{selectedAlert.src_port}</span>}
                </div>
                <div className="p-3 rounded-lg bg-slate-950 border border-slate-800">
                  <span className="text-[10px] text-slate-400 block font-sans">Target Endpoint</span>
                  <span className="text-slate-200 font-bold">{selectedAlert.dest_ip}</span>
                  {selectedAlert.dest_port && <span className="text-slate-400">:{selectedAlert.dest_port}</span>}
                </div>
                <div className="p-3 rounded-lg bg-slate-950 border border-slate-800">
                  <span className="text-[10px] text-slate-400 block font-sans">Protocol</span>
                  <span className="text-slate-200 font-bold">{selectedAlert.protocol || 'TCP'}</span>
                </div>
                <div className="p-3 rounded-lg bg-slate-950 border border-slate-800">
                  <span className="text-[10px] text-slate-400 block font-sans">First Observed</span>
                  <span className="text-slate-400">{new Date(selectedAlert.created_at).toLocaleTimeString()}</span>
                </div>
              </div>

              {/* Evidence Breakdown Accordion / Card */}
              <div className="p-4 rounded-xl bg-slate-950/60 border border-slate-800 space-y-3">
                <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-400 flex items-center gap-1.5">
                  <Shield className="w-3.5 h-3.5 text-cyan-400" />
                  Correlated Detection Evidence
                </h4>
                <div className="space-y-2 text-xs font-mono">
                  {selectedAlert.signature_evidence && (
                    <div className="p-2.5 rounded bg-slate-900 border border-slate-800 text-slate-300">
                      <span className="text-cyan-400 font-bold">Suricata Signature: </span>
                      {selectedAlert.signature_evidence.signature_name} (SID: {selectedAlert.signature_evidence.signature_id})
                    </div>
                  )}
                  {selectedAlert.rule_evidence && (
                    <div className="p-2.5 rounded bg-slate-900 border border-slate-800 text-slate-300">
                      <span className="text-amber-400 font-bold">Rule Engine Match: </span>
                      {selectedAlert.rule_evidence.findings?.map((f: any) => f.rule_name).join(', ')}
                    </div>
                  )}
                  {selectedAlert.ml_evidence && (
                    <div className="p-2.5 rounded bg-slate-900 border border-slate-800 text-slate-300">
                      <span className="text-purple-400 font-bold">ML Random Forest: </span>
                      Verdict {selectedAlert.ml_evidence.prediction} with {(selectedAlert.ml_evidence.confidence * 100).toFixed(1)}% class confidence
                    </div>
                  )}
                </div>
              </div>

              {/* AI & RAG Investigation Block */}
              <div className="p-5 rounded-xl bg-slate-950 border border-slate-800 space-y-4">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <Bot className="w-5 h-5 text-slate-400" />
                    <h4 className="text-sm font-semibold text-white">AI Investigation</h4>
                  </div>
                  <button
                    onClick={handleRunInvestigation}
                    disabled={investigating}
                    className="px-3.5 py-1.5 rounded bg-slate-700 hover:bg-slate-600 text-white text-xs font-medium flex items-center gap-2 transition-colors disabled:opacity-50 border border-slate-600"
                  >
                    {investigating ? <RefreshCw className="w-3.5 h-3.5 animate-spin" /> : <Bot className="w-3.5 h-3.5" />}
                    <span>{selectedAlert.llm_summary ? 'Re-Run AI Investigation' : 'Investigate with Gemini & RAG'}</span>
                  </button>
                </div>

                {selectedAlert.llm_summary ? (
                  <div className="space-y-4 text-xs font-sans text-slate-200">
                    {/* Executive Summary */}
                    <div className="p-3.5 rounded-lg bg-black/40 border border-purple-800/40">
                      <span className="text-purple-300 font-semibold uppercase text-[10px] block mb-1">Executive Summary</span>
                      <p className="leading-relaxed">{selectedAlert.llm_summary}</p>
                    </div>

                    {/* Hypotheses & Verification */}
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                      <div className="p-3 rounded-lg bg-black/40 border border-slate-800">
                        <span className="text-amber-400 font-semibold uppercase text-[10px] block mb-1">Alternative Benign Explanations</span>
                        <p className="text-slate-300 whitespace-pre-line leading-relaxed">{selectedAlert.alternative_explanations || 'N/A'}</p>
                      </div>

                      <div className="p-3 rounded-lg bg-black/40 border border-slate-800">
                        <span className="text-cyan-400 font-semibold uppercase text-[10px] block mb-1">Recommended Verification Steps</span>
                        <p className="text-slate-300 whitespace-pre-line leading-relaxed">{selectedAlert.recommended_verification || 'N/A'}</p>
                      </div>
                    </div>

                    {/* Defensive Actions */}
                    {selectedAlert.defensive_actions && (
                      <div className="p-3 rounded-lg bg-black/40 border border-slate-800">
                        <span className="text-emerald-400 font-semibold uppercase text-[10px] block mb-1">Defensive Containment Guidance</span>
                        <p className="text-slate-300 whitespace-pre-line leading-relaxed">{selectedAlert.defensive_actions}</p>
                      </div>
                    )}

                    {/* RAG References */}
                    {selectedAlert.rag_references && selectedAlert.rag_references.length > 0 && (
                      <div className="space-y-2 pt-2 border-t border-purple-900/40">
                        <span className="text-[10px] uppercase font-semibold text-slate-400 flex items-center gap-1">
                          <BookOpen className="w-3 h-3 text-cyan-400" />
                          Retrieved Threat Intelligence Citations (RAG)
                        </span>
                        <div className="space-y-1.5">
                          {selectedAlert.rag_references.map((r, i) => (
                            <div key={i} className="p-2 rounded bg-slate-900/80 border border-slate-800 text-[11px]">
                              <div className="font-semibold text-cyan-300">{r.title}</div>
                              <div className="text-slate-400 italic line-clamp-2 mt-0.5 font-mono">{r.content}</div>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                ) : (
                  <div className="text-center py-6 text-slate-400 text-xs font-sans">
                    Click "Investigate with Gemini & RAG" to analyze this alert against MITRE ATT&CK guidance.
                  </div>
                )}
              </div>

              {/* Status Transition & Analyst Notes */}
              <div className="p-5 rounded-xl bg-slate-950 border border-slate-800 space-y-4">
                <h4 className="text-xs font-semibold uppercase tracking-wider text-white">
                  Analyst Incident Management & Status Workflow
                </h4>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="text-xs text-slate-300 block mb-1 font-medium">Transition Status</label>
                    <select
                      value={newStatus}
                      onChange={(e) => setNewStatus(e.target.value as AlertStatus)}
                      className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-xs text-slate-200"
                    >
                      <option value="New">New</option>
                      <option value="Investigating">Investigating</option>
                      <option value="Resolved">Resolved</option>
                      <option value="False Positive">False Positive</option>
                    </select>
                  </div>

                  <div>
                    <label className="text-xs text-slate-300 block mb-1 font-medium">Assigned Analyst</label>
                    <input
                      type="text"
                      disabled
                      value={selectedAlert.assigned_analyst || 'Tier-2 SOC Analyst'}
                      className="w-full bg-slate-900 border border-slate-800 rounded-lg px-3 py-2 text-xs text-slate-400"
                    />
                  </div>
                </div>

                <div>
                  <label className="text-xs text-slate-300 block mb-1 font-medium">Analyst Investigation Notes</label>
                  <textarea
                    rows={3}
                    value={analystNotes}
                    onChange={(e) => setAnalystNotes(e.target.value)}
                    placeholder="Enter containment actions taken, external PCAP correlates, or root cause..."
                    className="w-full bg-slate-900 border border-slate-700 rounded-lg p-3 text-xs text-slate-200 placeholder-slate-400 focus:outline-none focus:border-cyan-500"
                  />
                </div>

                {/* Explicit Confirmation for Status Change */}
                {!confirmingStatus ? (
                  <button
                    onClick={() => setConfirmingStatus(true)}
                    className="px-4 py-2 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white font-medium text-xs transition-colors"
                  >
                    Commit Status & Notes
                  </button>
                ) : (
                  <div className="p-3 rounded-lg bg-amber-950/60 border border-amber-800 flex items-center justify-between">
                    <span className="text-xs text-amber-200 font-medium">
                      Confirm transition of {selectedAlert.alert_id} to <strong>{newStatus}</strong>?
                    </span>
                    <div className="flex items-center gap-2">
                      <button
                        onClick={handleUpdateStatus}
                        className="px-3 py-1 bg-amber-600 hover:bg-amber-500 text-white rounded text-xs font-semibold"
                      >
                        Confirm & Save
                      </button>
                      <button
                        onClick={() => setConfirmingStatus(false)}
                        className="px-3 py-1 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded text-xs"
                      >
                        Cancel
                      </button>
                    </div>
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

