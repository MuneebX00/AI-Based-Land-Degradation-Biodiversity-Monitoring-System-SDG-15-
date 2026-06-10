'use client';
import { useState, useCallback } from 'react';

interface ApiState<T> {
  data: T | null;
  loading: boolean;
  error: string | null;
}

export function useApi<T>() {
  const [state, setState] = useState<ApiState<T>>({ data: null, loading: false, error: null });

  const execute = useCallback(async (fn: () => Promise<{ data: T; success: boolean; message: string }>) => {
    setState({ data: null, loading: true, error: null });
    try {
      const result = await fn();
      if (result.success) {
        setState({ data: result.data, loading: false, error: null });
        return result.data;
      } else {
        setState({ data: null, loading: false, error: result.message });
        return null;
      }
    } catch (e) {
      const msg = e instanceof Error ? e.message : 'Unknown error';
      setState({ data: null, loading: false, error: msg });
      return null;
    }
  }, []);

  const reset = useCallback(() => setState({ data: null, loading: false, error: null }), []);
  return { ...state, execute, reset };
}
