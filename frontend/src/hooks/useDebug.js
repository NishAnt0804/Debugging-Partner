import { useState, useCallback } from 'react';
import { debugCode } from '../services/api';

/**
 * Custom hook for managing debug submissions.
 */
export function useDebug() {
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const submitDebug = useCallback(async (code, errorMessage, language, analysisMode = 'full') => {
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const data = await debugCode(code, errorMessage, language, analysisMode);
      setResult(data);
      return data;
    } catch (err) {
      const message =
        err.response?.data?.detail ||
        err.message ||
        'An unexpected error occurred';
      setError(message);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  const clearResult = useCallback(() => {
    setResult(null);
    setError(null);
  }, []);

  return { result, loading, error, submitDebug, clearResult };
}
