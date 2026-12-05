import { useState, useEffect, useRef, useCallback } from 'react';
import { NetworkEvent, Alert } from '../types';

export type WSConnectionStatus = 'connected' | 'connecting' | 'disconnected';

interface UseWebSocketOptions {
  onEvent?: (event: NetworkEvent) => void;
  onAlert?: (alert: Alert) => void;
}

export function useWebSocket(options?: UseWebSocketOptions) {
  const [status, setStatus] = useState<WSConnectionStatus>('connecting');
  const [isPaused, setIsPaused] = useState(false);
  const [recentEvents, setRecentEvents] = useState<NetworkEvent[]>([]);
  const [recentAlerts, setRecentAlerts] = useState<Alert[]>([]);
  
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimeoutRef = useRef<any>(null);
  const optionsRef = useRef(options);
  optionsRef.current = options;
  const isPausedRef = useRef(isPaused);
  isPausedRef.current = isPaused;

  const connect = useCallback(() => {
    try {
      const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
      const wsUrl = `${protocol}//${window.location.host}/ws`;
      
      setStatus('connecting');
      const ws = new WebSocket(wsUrl);
      wsRef.current = ws;

      ws.onopen = () => {
        setStatus('connected');
      };

      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          if (data.type === 'new_event') {
            const rawEvt = data.event;
            const newEvt: NetworkEvent = {
              id: Date.now(),
              ...rawEvt,
              created_at: rawEvt.timestamp,
            };

            if (!isPausedRef.current) {
              setRecentEvents((prev) => [newEvt, ...prev].slice(0, 100));
            }
            if (optionsRef.current?.onEvent) {
              optionsRef.current.onEvent(newEvt);
            }

            if (data.alert) {
              const newAlt: Alert = {
                id: Date.now(),
                ...data.alert,
                status: 'New',
                updated_at: data.alert.created_at,
              };
              if (!isPausedRef.current) {
                setRecentAlerts((prev) => [newAlt, ...prev].slice(0, 50));
              }
              if (optionsRef.current?.onAlert) {
                optionsRef.current.onAlert(newAlt);
              }
            }
          }
        } catch (err) {
          console.warn('WS message parse error:', err);
        }
      };

      ws.onclose = () => {
        setStatus('disconnected');
        reconnectTimeoutRef.current = setTimeout(() => {
          connect();
        }, 3000);
      };

      ws.onerror = () => {
        setStatus('disconnected');
        ws.close();
      };
    } catch (e) {
      setStatus('disconnected');
    }
  }, []);

  useEffect(() => {
    connect();
    return () => {
      if (reconnectTimeoutRef.current) clearTimeout(reconnectTimeoutRef.current);
      if (wsRef.current) wsRef.current.close();
    };
  }, [connect]);

  const togglePause = useCallback(() => {
    setIsPaused((p) => !p);
  }, []);

  return {
    status,
    isPaused,
    togglePause,
    recentEvents,
    recentAlerts,
  };
}

