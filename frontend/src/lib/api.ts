import { SystemOverviewResponse, NetworkEvent, Alert, ModelMetrics, KnowledgeDocument, ChatMessage } from '../types';

const API_BASE = '/api/v1';

export const api = {
  getHealth: async () => {
    const res = await fetch(`${API_BASE}/health`);
    if (!res.ok) throw new Error('Failed to fetch health');
    return res.json();
  },

  getOverview: async (): Promise<SystemOverviewResponse> => {
    const res = await fetch(`${API_BASE}/overview`);
    if (!res.ok) throw new Error('Failed to fetch overview data');
    return res.json();
  },

  getEvents: async (params?: Record<string, any>): Promise<NetworkEvent[]> => {
    const query = new URLSearchParams(params || {}).toString();
    const res = await fetch(`${API_BASE}/events?${query}`);
    if (!res.ok) throw new Error('Failed to fetch events');
    return res.json();
  },

  getAlerts: async (params?: Record<string, any>): Promise<Alert[]> => {
    const query = new URLSearchParams(params || {}).toString();
    const res = await fetch(`${API_BASE}/alerts?${query}`);
    if (!res.ok) throw new Error('Failed to fetch alerts');
    return res.json();
  },

  getAlert: async (alertId: string): Promise<Alert> => {
    const res = await fetch(`${API_BASE}/alerts/${alertId}`);
    if (!res.ok) throw new Error('Failed to fetch alert details');
    return res.json();
  },

  updateAlert: async (alertId: string, data: { status?: string; analyst_notes?: string; assigned_analyst?: string }): Promise<Alert> => {
    const res = await fetch(`${API_BASE}/alerts/${alertId}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    if (!res.ok) throw new Error('Failed to update alert');
    return res.json();
  },

  investigateAlert: async (alertId: string): Promise<Alert> => {
    const res = await fetch(`${API_BASE}/alerts/${alertId}/investigate`, {
      method: 'POST',
    });
    if (!res.ok) throw new Error('Failed to investigate alert');
    return res.json();
  },

  analyzeFlow: async (flowData: Record<string, any>) => {
    const res = await fetch(`${API_BASE}/analysis`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(flowData),
    });
    if (!res.ok) throw new Error('Flow analysis failed');
    return res.json();
  },

  analyzeCSV: async (file: File) => {
    const formData = new FormData();
    formData.append('file', file);
    const res = await fetch(`${API_BASE}/analysis/csv`, {
      method: 'POST',
      body: formData,
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: 'Upload failed' }));
      throw new Error(err.detail || 'CSV analysis failed');
    }
    return res.json();
  },

  getModelMetrics: async (): Promise<ModelMetrics> => {
    const res = await fetch(`${API_BASE}/models/metrics`);
    if (!res.ok) throw new Error('Failed to fetch model metrics');
    return res.json();
  },

  getSensors: async () => {
    const res = await fetch(`${API_BASE}/sensors`);
    if (!res.ok) throw new Error('Failed to fetch sensors');
    return res.json();
  },

  getDocuments: async (): Promise<KnowledgeDocument[]> => {
    const res = await fetch(`${API_BASE}/knowledge/documents`);
    if (!res.ok) throw new Error('Failed to fetch documents');
    return res.json();
  },

  uploadDocument: async (file: File, title: string): Promise<KnowledgeDocument> => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('title', title);
    const res = await fetch(`${API_BASE}/knowledge/documents`, {
      method: 'POST',
      body: formData,
    });
    if (!res.ok) throw new Error('Failed to upload document');
    return res.json();
  },

  deleteDocument: async (docId: string) => {
    const res = await fetch(`${API_BASE}/knowledge/documents/${docId}`, {
      method: 'DELETE',
    });
    if (!res.ok) throw new Error('Failed to delete document');
    return res.json();
  },

  searchKnowledge: async (query: string, topK: number = 4) => {
    const res = await fetch(`${API_BASE}/knowledge/search`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query, top_k: topK }),
    });
    if (!res.ok) throw new Error('Search failed');
    return res.json();
  },

  chatAnalyst: async (query: string, alertId?: string, history?: ChatMessage[]) => {
    const res = await fetch(`${API_BASE}/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query, alert_id: alertId, history }),
    });
    if (!res.ok) throw new Error('Chat request failed');
    return res.json();
  },
};

