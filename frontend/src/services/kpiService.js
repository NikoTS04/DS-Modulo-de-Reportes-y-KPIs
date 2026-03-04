/**
 * KPI Service - API calls for KPI endpoints
 * Updated with all endpoints for HU1-HU12
 */
import apiClient from './api';

/**
 * Build query string from filters object
 * @param {Object} filters - Filter parameters
 * @returns {string} Query string
 */
const buildQuery = (filters = {}) => {
  const params = new URLSearchParams();
  Object.entries(filters).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== '') {
      params.append(key, value);
    }
  });
  return params.toString();
};

export const kpiService = {
  // =========================================================================
  // HU5 - Dashboard Summary
  // =========================================================================
  
  /**
   * Get KPI summary data with optional filters
   * @param {Object} filters - { area_id, fecha_inicio, fecha_fin }
   * @returns {Promise} KPI summary response
   */
  getSummary: async (filters = {}) => {
    const query = buildQuery(filters);
    const url = query ? `/kpi/summary?${query}` : '/kpi/summary';
    const response = await apiClient.get(url);
    return response.data;
  },

  // =========================================================================
  // HU2 - SLA Analysis
  // =========================================================================
  
  /**
   * Get SLA chart statistics with optional filters
   * @param {Object} filters - { fecha_inicio, fecha_fin, area_id }
   * @returns {Promise} SLA chart data response
   */
  getSlaStats: async (filters = {}) => {
    const query = buildQuery(filters);
    const url = query ? `/kpi/charts/sla-stats?${query}` : '/kpi/charts/sla-stats';
    const response = await apiClient.get(url);
    return response.data;
  },

  // =========================================================================
  // HU1 - TAT by Type
  // =========================================================================
  
  /**
   * Get TAT statistics by type of procedure
   * @param {Object} filters - { fecha_inicio, fecha_fin }
   * @returns {Promise} TAT stats data
   */
  getTatStats: async (filters = {}) => {
    const query = buildQuery(filters);
    const url = query ? `/kpi/charts/tat-stats?${query}` : '/kpi/charts/tat-stats';
    const response = await apiClient.get(url);
    return response.data;
  },

  // =========================================================================
  // HU4 - Bottleneck Analysis
  // =========================================================================
  
  /**
   * Get bottleneck statistics by stage
   * @param {number} diasAtras - Days to look back (default 30)
   * @returns {Promise} Bottleneck stats data
   */
  getBottleneckStats: async (diasAtras = 30) => {
    const response = await apiClient.get(`/kpi/charts/bottleneck-stats?dias_atras=${diasAtras}`);
    return response.data;
  },

  // =========================================================================
  // HU6 - Health Table by Type
  // =========================================================================
  
  /**
   * Get health status by procedure type
   * @param {number} areaId - Optional area filter
   * @returns {Promise} Health by type data
   */
  getHealthByTipo: async (areaId = null) => {
    const url = areaId ? `/kpi/health-by-tipo?area_id=${areaId}` : '/kpi/health-by-tipo';
    const response = await apiClient.get(url);
    return response.data;
  },

  // =========================================================================
  // HU7 - Critical Requests
  // =========================================================================
  
  /**
   * Get oldest active requests (top 10)
   * @param {number} limit - Max results (default 10)
   * @returns {Promise} Critical requests data
   */
  getCriticalRequests: async (limit = 10) => {
    const response = await apiClient.get(`/kpi/critical?limit=${limit}`);
    return response.data;
  },

  // =========================================================================
  // HU8 - Trends
  // =========================================================================
  
  /**
   * Get historical trends
   * @param {string} periodo - '30d' or '6m'
   * @param {number} areaId - Optional area filter
   * @returns {Promise} Trends data
   */
  getTrends: async (periodo = '6m', areaId = null) => {
    const params = new URLSearchParams({ periodo });
    if (areaId) params.append('area_id', areaId);
    const response = await apiClient.get(`/kpi/trends?${params.toString()}`);
    return response.data;
  },

  // =========================================================================
  // HU9 - Staff Performance
  // =========================================================================
  
  /**
   * Get staff performance metrics
   * @param {Object} filters - { area_id, fecha_inicio, fecha_fin }
   * @returns {Promise} Staff performance data
   */
  getStaffPerformance: async (filters = {}) => {
    const query = buildQuery(filters);
    const url = query ? `/kpi/staff-performance?${query}` : '/kpi/staff-performance';
    const response = await apiClient.get(url);
    return response.data;
  },

  // =========================================================================
  // HU12 - Expiring Soon Alerts
  // =========================================================================
  
  /**
   * Get requests expiring soon
   * @param {number} horas - Hours threshold (default 24)
   * @returns {Promise} Expiring requests data
   */
  getExpiringSoon: async (horas = 24) => {
    const response = await apiClient.get(`/kpi/expiring-soon?horas=${horas}`);
    return response.data;
  },

  // =========================================================================
  // Catalog Data (HU10 - Filters)
  // =========================================================================
  
  /**
   * Get areas for filter dropdown
   * @returns {Promise} Areas data
   */
  getAreas: async () => {
    const response = await apiClient.get('/kpi/filters/areas');
    return response.data;
  },

  /**
   * Get estados for filter dropdown
   * @returns {Promise} Estados data
   */
  getEstados: async () => {
    const response = await apiClient.get('/kpi/filters/estados');
    return response.data;
  },

  /**
   * Get tipos de tramite for filter dropdown
   * @returns {Promise} Tipos tramite data
   */
  getTiposTramite: async () => {
    const response = await apiClient.get('/kpi/filters/tipos-tramite');
    return response.data;
  },

  /**
   * Get categorias for filter dropdown
   * @returns {Promise} Categorias data
   */
  getCategorias: async () => {
    const response = await apiClient.get('/kpi/filters/categorias');
    return response.data;
  },
};

export default kpiService;
