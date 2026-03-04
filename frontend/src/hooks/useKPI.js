/**
 * Custom hooks for KPI data fetching and caching
 * Supports filtering and auto-refresh via FilterContext
 */
import { useState, useEffect, useCallback, useRef } from 'react';
import { kpiService } from '../services';
import { useFilters } from '../context';

/* eslint-disable react-hooks/exhaustive-deps */

/**
 * Generic fetch hook with loading, error, and refetch support
 * Uses useRef to avoid stale closure issues with filters
 */
const useFetch = (fetchFn, deps = [], autoRefresh = true) => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const { refreshTrigger } = useFilters();
  const fetchFnRef = useRef(fetchFn);
  
  // Keep fetchFn ref up to date
  useEffect(() => {
    fetchFnRef.current = fetchFn;
  }, [fetchFn]);

  const fetch = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const result = await fetchFnRef.current();
      setData(result);
    } catch (err) {
      setError(err.message || 'Error fetching data');
      console.error('Fetch error:', err);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetch();
  }, [...deps, ...(autoRefresh ? [refreshTrigger] : []), fetch]);

  return { data, loading, error, refetch: fetch };
};

// =========================================================================
// HU5 - Dashboard Summary
// =========================================================================

/**
 * Hook for fetching KPI summary data
 * @param {Object} filters - { area_id, fecha_inicio, fecha_fin }
 */
export const useKPISummary = (filters = {}) => {
  const { area_id, fecha_inicio, fecha_fin } = filters;
  const fetchFn = useCallback(
    () => kpiService.getSummary({ area_id, fecha_inicio, fecha_fin }),
    [area_id, fecha_inicio, fecha_fin]
  );
  return useFetch(fetchFn, [area_id, fecha_inicio, fecha_fin]);
};

// =========================================================================
// HU2 - SLA Stats
// =========================================================================

/**
 * Hook for fetching SLA statistics
 * @param {Object} filters - { fecha_inicio, fecha_fin, area_id }
 */
export const useSLAStats = (filters = {}) => {
  const { area_id, fecha_inicio, fecha_fin } = filters;
  const fetchFn = useCallback(
    () => kpiService.getSlaStats({ area_id, fecha_inicio, fecha_fin }),
    [area_id, fecha_inicio, fecha_fin]
  );
  return useFetch(fetchFn, [area_id, fecha_inicio, fecha_fin]);
};

// =========================================================================
// HU1 - TAT Stats
// =========================================================================

/**
 * Hook for fetching TAT statistics by type
 * @param {Object} filters - { fecha_inicio, fecha_fin }
 */
export const useTATStats = (filters = {}) => {
  const { fecha_inicio, fecha_fin } = filters;
  const fetchFn = useCallback(
    () => kpiService.getTatStats({ fecha_inicio, fecha_fin }),
    [fecha_inicio, fecha_fin]
  );
  return useFetch(fetchFn, [fecha_inicio, fecha_fin]);
};

// =========================================================================
// HU4 - Bottleneck Stats
// =========================================================================

/**
 * Hook for fetching bottleneck statistics
 * @param {number} diasAtras - Days to look back
 */
export const useBottleneckStats = (diasAtras = 30) => {
  const fetchFn = useCallback(
    () => kpiService.getBottleneckStats(diasAtras),
    [diasAtras]
  );
  return useFetch(fetchFn, [diasAtras]);
};

// =========================================================================
// HU6 - Health by Type
// =========================================================================

/**
 * Hook for fetching health status by type
 * @param {number} areaId - Optional area filter
 */
export const useHealthByTipo = (areaId = null) => {
  const fetchFn = useCallback(
    () => kpiService.getHealthByTipo(areaId),
    [areaId]
  );
  return useFetch(fetchFn, [areaId]);
};

// =========================================================================
// HU7 - Critical Requests
// =========================================================================

/**
 * Hook for fetching critical requests
 * @param {number} limit - Max results
 */
export const useCriticalRequests = (limit = 10) => {
  const fetchFn = useCallback(
    () => kpiService.getCriticalRequests(limit),
    [limit]
  );
  return useFetch(fetchFn, [limit]);
};

// =========================================================================
// HU8 - Trends
// =========================================================================

/**
 * Hook for fetching trends data
 * @param {string} periodo - '30d' or '6m'
 * @param {number} areaId - Optional area filter
 */
export const useTrends = (periodo = '6m', areaId = null) => {
  const fetchFn = useCallback(
    () => kpiService.getTrends(periodo, areaId),
    [periodo, areaId]
  );
  return useFetch(fetchFn, [periodo, areaId]);
};

// =========================================================================
// HU9 - Staff Performance
// =========================================================================

/**
 * Hook for fetching staff performance data
 * @param {Object} filters - { area_id, fecha_inicio, fecha_fin }
 */
export const useStaffPerformance = (filters = {}) => {
  const { area_id, fecha_inicio, fecha_fin } = filters;
  const fetchFn = useCallback(
    () => kpiService.getStaffPerformance({ area_id, fecha_inicio, fecha_fin }),
    [area_id, fecha_inicio, fecha_fin]
  );
  return useFetch(fetchFn, [area_id, fecha_inicio, fecha_fin]);
};

// =========================================================================
// HU12 - Expiring Soon
// =========================================================================

/**
 * Hook for fetching expiring requests with auto-refresh
 * @param {number} horas - Hours threshold
 * @param {number} refreshInterval - Auto-refresh interval in ms (default 60s)
 */
export const useExpiringSoon = (horas = 24, refreshInterval = 60000) => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetch = useCallback(async () => {
    try {
      setError(null);
      const result = await kpiService.getExpiringSoon(horas);
      setData(result);
    } catch (err) {
      setError(err.message || 'Error fetching data');
      console.error('Fetch error:', err);
    } finally {
      setLoading(false);
    }
  }, [horas]);

  useEffect(() => {
    fetch();
    const interval = setInterval(fetch, refreshInterval);
    return () => clearInterval(interval);
  }, [fetch, refreshInterval]);

  return { data, loading, error, refetch: fetch };
};

// =========================================================================
// HU10 - Catalog Data (Areas, Estados, Tipos)
// =========================================================================

/**
 * Hook for fetching areas dropdown data
 */
export const useAreas = () => {
  const fetchFn = useCallback(() => kpiService.getAreas(), []);
  return useFetch(fetchFn, [], false);
};

/**
 * Hook for fetching estados dropdown data
 */
export const useEstados = () => {
  const fetchFn = useCallback(() => kpiService.getEstados(), []);
  return useFetch(fetchFn, [], false);
};

/**
 * Hook for fetching tipos tramite dropdown data
 */
export const useTiposTramite = () => {
  const fetchFn = useCallback(() => kpiService.getTiposTramite(), []);
  return useFetch(fetchFn, [], false);
};

/**
 * Hook for fetching categorias dropdown data
 */
export const useCategorias = () => {
  const fetchFn = useCallback(() => kpiService.getCategorias(), []);
  return useFetch(fetchFn, [], false);
};

export default {
  useKPISummary,
  useSLAStats,
  useTATStats,
  useBottleneckStats,
  useHealthByTipo,
  useCriticalRequests,
  useTrends,
  useStaffPerformance,
  useExpiringSoon,
  useAreas,
  useEstados,
  useTiposTramite,
  useCategorias,
};
