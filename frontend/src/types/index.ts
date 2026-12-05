export type Severity = 'critical' | 'high' | 'medium' | 'low' | 'info';
export type AlertStatus = 'New' | 'Investigating' | 'Resolved' | 'False Positive';
export type AppMode = 'demo' | 'offline' | 'live';

export interface NetworkEvent {
  id: number;
  event_id: string;
  timestamp: string;
  sensor: 'suricata' | 'zeek' | 'synthetic' | 'live_interface';
  src_ip: string;
  src_port: number | null;
  src_org?: string;
  dest_ip: string;
  dest_port: number | null;
  dest_org?: string;
  protocol: string;
  service: string | null;
  duration: number | null;
  src_bytes: number | null;
  dest_bytes: number | null;
  src_pkts: number | null;
  dest_pkts: number | null;
  conn_state: string | null;
  is_suspicious: number;
  ml_predicted_label: string | null;
  ml_confidence: number | null;
  signature_id: string | null;
  signature_name: string | null;
  severity: Severity;
  raw_payload?: Record<string, any>;
  created_at: string;
}

export interface Alert {
  id: number;
  alert_id: string;
  event_id: string | null;
  title: string;
  category: string;
  severity: Severity;
  status: AlertStatus;
  src_ip: string;
  dest_ip: string;
  src_port: number | null;
  dest_port: number | null;
  protocol: string | null;
  signature_evidence?: Record<string, any>;
  rule_evidence?: Record<string, any>;
  ml_evidence?: Record<string, any>;
  rag_references?: Array<{
    chunk_id: string;
    doc_id: string;
    title: string;
    content: string;
    score: number;
  }>;
  llm_summary?: string;
  alternative_explanations?: string;
  recommended_verification?: string;
  defensive_actions?: string;
  analyst_notes?: string;
  assigned_analyst?: string;
  created_at: string;
  updated_at: string;
  investigation_timestamp?: string;
}

export interface OverviewKPIs {
  total_events: number;
  total_alerts: number;
  critical_alerts: number;
  high_alerts: number;
  normal_predictions: number;
  suspicious_predictions: number;
  active_mode: AppMode;
  model_status: string;
  last_inference_time: string | null;
}

export interface SensorStatus {
  sensor_name: string;
  status: 'active' | 'idle' | 'offline' | 'demo';
  path_configured: string | null;
  last_event_time: string | null;
  events_ingested: number;
  errors_count: number;
}

export interface TimeSeriesPoint {
  timestamp: string;
  event_count: number;
  alert_count: number;
}

export interface TopEntity {
  ip: string;
  count: number;
  alerts_triggered: number;
}

export interface SystemOverviewResponse {
  kpis: OverviewKPIs;
  sensors: SensorStatus[];
  traffic_history: TimeSeriesPoint[];
  category_distribution: Record<string, number>;
  severity_distribution: Record<string, number>;
  top_sources: TopEntity[];
  top_destinations: TopEntity[];
  recent_ingestion_errors: string[];
}

export interface ModelMetrics {
  model_name: string;
  algorithm: string;
  version: string;
  classification_mode?: string;
  training_timestamp: string;
  dataset: string;
  train_split: string;
  test_split: string;
  accuracy: number;
  precision: number;
  recall: number;
  f1_score: number;
  false_positive_rate: number;
  confusion_matrix: {
    tn: number;
    fp: number;
    fn: number;
    tp: number;
  };
  per_class_metrics: Record<string, {
    precision: number;
    recall: number;
    f1_score: number;
    support?: number;
  }>;
  top_features: Array<{
    name: string;
    importance: number;
  }>;
}

export interface KnowledgeDocument {
  id: number;
  doc_id: string;
  title: string;
  filename: string;
  file_type: string;
  file_size: number;
  chunk_count: number;
  status: string;
  error_message?: string;
  created_at: string;
}

export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
  references?: Array<any>;
  telemetry_grounding?: Record<string, any>;
  uncertainty_note?: string;
}

