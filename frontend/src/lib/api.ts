'use client';

import { useState, useEffect, useRef, useCallback } from 'react';

export type ApiState<T> = { data?: T; error?: string; loading: boolean };

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
const WS_URL = process.env.NEXT_PUBLIC_WS_URL || API_URL.replace(/^http/, 'ws');

export async function fetchJson<T>(path: string): Promise<ApiState<T>> {
  try {
    const response = await fetch(`${API_URL}${path}`, { cache: 'no-store' });
    if (!response.ok) {
      return { error: `HTTP ${response.status}`, loading: false };
    }
    const json = await response.json();
    return { data: json.data as T, loading: false };
  } catch (e) {
    return { error: e instanceof Error ? e.message : 'Network unavailable', loading: false };
  }
}

/* ─── Types ──────────────────────────────────────────────────────── */

export interface TrainStatus {
  train_number: string;
  train_name: string;
  current_station: string;
  current_station_code: string;
  delay_minutes: number;
  last_updated: string;
  status: string;
  lat: number | null;
  lng: number | null;
  speed_kmph: number | null;
  source_provider: string;
}

export interface StationStop {
  station_code: string;
  station_name: string;
  scheduled_arrival: string | null;
  scheduled_departure: string | null;
  actual_arrival: string | null;
  actual_departure: string | null;
  delay_minutes: number;
  distance_km: number;
  platform: string | null;
  halt_minutes: number;
}

export interface DelayPrediction {
  train_number: string;
  predicted_delay_minutes: number;
  confidence: number;
  risk_level: string;
  factors: string[];
  historical_avg_delay: number;
}

export interface TrainDetail {
  status: TrainStatus;
  route: StationStop[];
  delay_prediction: DelayPrediction | null;
}

export interface SearchResult {
  train_number: string;
  train_name: string;
  from_station: string;
  to_station: string;
  departure: string;
  arrival: string;
  duration: string;
  train_type: string;
}

/* ─── React Hooks ────────────────────────────────────────────────── */

/**
 * Fetch and auto-refresh the popular trains list every 30 seconds.
 */
export function useLiveTrains() {
  const [trains, setTrains] = useState<TrainStatus[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string>();

  const refresh = useCallback(async () => {
    setLoading(true);
    setError(undefined);
    const res = await fetchJson<TrainStatus[]>('/api/v1/trains/popular');
    if (res.data) setTrains(res.data);
    if (res.error) setError(res.error);
    setLoading(false);
  }, []);

  useEffect(() => {
    refresh();
    const interval = setInterval(refresh, 30_000);
    return () => clearInterval(interval);
  }, [refresh]);

  return { trains, loading, error, refresh };
}

/**
 * Fetch the full detail for a single train (status + route + delay prediction).
 * Supports manual refresh and auto-refresh every `refreshInterval` ms.
 */
export function useTrainDetail(trainNumber: string, refreshInterval = 30_000) {
  const [detail, setDetail] = useState<TrainDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string>();

  const fetchDetail = useCallback(async () => {
    if (!trainNumber) return;
    const res = await fetchJson<TrainDetail>(`/api/v1/trains/detail/${trainNumber}`);
    if (res.data) {
      setDetail(res.data);
      setError(undefined);
    }
    if (res.error) setError(res.error);
    setLoading(false);
  }, [trainNumber]);

  useEffect(() => {
    if (!trainNumber) return;
    setLoading(true);
    setDetail(null);
    setError(undefined);
    fetchDetail();
    const interval = setInterval(fetchDetail, refreshInterval);
    return () => clearInterval(interval);
  }, [trainNumber, fetchDetail, refreshInterval]);

  return { detail, loading, error, refresh: fetchDetail };
}

/**
 * Maintain a WebSocket connection for real-time train status.
 * Automatically reconnects on disconnect with exponential backoff.
 */
export function useTrainWebSocket(trainNumber: string, interval = 15) {
  const [status, setStatus] = useState<TrainStatus | null>(null);
  const [connected, setConnected] = useState(false);
  const wsRef = useRef<WebSocket | null>(null);
  const retriesRef = useRef(0);
  const maxRetries = 5;

  useEffect(() => {
    if (!trainNumber) return;

    let cancelled = false;
    let reconnectTimer: ReturnType<typeof setTimeout>;

    function connect() {
      if (cancelled) return;

      try {
        const ws = new WebSocket(`${WS_URL}/ws/train/${trainNumber}?interval=${interval}`);
        wsRef.current = ws;

        ws.onopen = () => {
          setConnected(true);
          retriesRef.current = 0;
        };

        ws.onmessage = (event) => {
          try {
            const data = JSON.parse(event.data);
            if (!data.error) {
              setStatus(data);
            }
          } catch { /* ignore malformed messages */ }
        };

        ws.onclose = () => {
          setConnected(false);
          wsRef.current = null;
          if (!cancelled && retriesRef.current < maxRetries) {
            const delay = Math.min(1000 * Math.pow(2, retriesRef.current), 30_000);
            retriesRef.current++;
            reconnectTimer = setTimeout(connect, delay);
          }
        };

        ws.onerror = () => {
          // onclose will fire after onerror, triggering reconnect
        };
      } catch {
        // WebSocket constructor can throw if URL is invalid
        setConnected(false);
      }
    }

    connect();

    return () => {
      cancelled = true;
      clearTimeout(reconnectTimer);
      if (wsRef.current) {
        wsRef.current.onclose = null; // Prevent reconnect on intentional close
        wsRef.current.close();
        wsRef.current = null;
      }
      setConnected(false);
      setStatus(null);
    };
  }, [trainNumber, interval]);

  return { status, connected };
}

/**
 * Fetch live status for any single train by number (REST polling, not WS).
 * Used for on-demand lookups when user enters a train number.
 */
export function useTrainLiveStatus(trainNumber: string) {
  const [status, setStatus] = useState<TrainStatus | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string>();

  const fetch_ = useCallback(async () => {
    if (!trainNumber) return;
    setLoading(true);
    setError(undefined);
    const res = await fetchJson<TrainStatus>(`/api/v1/trains/live/${trainNumber}`);
    if (res.data) setStatus(res.data);
    if (res.error) setError(res.error);
    setLoading(false);
  }, [trainNumber]);

  useEffect(() => {
    if (!trainNumber) return;
    fetch_();
    const interval = setInterval(fetch_, 30_000);
    return () => clearInterval(interval);
  }, [trainNumber, fetch_]);

  return { status, loading, error, refresh: fetch_ };
}

export function useSearchTrains(from: string, to: string) {
  const [results, setResults] = useState<SearchResult[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string>();

  const search = useCallback(async () => {
    if (!from || !to) return;
    setLoading(true);
    setError(undefined);
    const res = await fetchJson<SearchResult[]>(`/api/v1/trains/search?from_station=${from}&to_station=${to}`);
    if (res.data) setResults(res.data);
    if (res.error) setError(res.error);
    setLoading(false);
  }, [from, to]);

  return { results, loading, error, search };
}
