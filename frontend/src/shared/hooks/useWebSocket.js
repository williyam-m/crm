/**
 * WebSocket hook — real-time notifications.
 */
import { useEffect, useRef, useCallback } from 'react';
import { getTokens } from '@/core/api/client';
import { APP_CONFIG } from '@/core/config';

export function useWebSocket({ path, onMessage, onOpen, onClose, reconnect = true }) {
  const wsRef = useRef(null);
  const reconnectTimer = useRef();

  const connect = useCallback(() => {
    const tokens = getTokens();
    const token = tokens?.access || '';
    const url = `${APP_CONFIG.WS_BASE_URL}${path}?token=${token}`;

    const ws = new WebSocket(url);
    wsRef.current = ws;

    ws.onopen = () => {
      onOpen?.();
    };

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        onMessage?.(data);
      } catch {
        onMessage?.(event.data);
      }
    };

    ws.onclose = () => {
      onClose?.();
      if (reconnect) {
        reconnectTimer.current = setTimeout(connect, 3000);
      }
    };

    ws.onerror = () => {
      ws.close();
    };
  }, [path, onMessage, onOpen, onClose, reconnect]);

  useEffect(() => {
    connect();
    return () => {
      clearTimeout(reconnectTimer.current);
      wsRef.current?.close();
    };
  }, [connect]);

  const send = useCallback((data) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify(data));
    }
  }, []);

  return { send };
}
