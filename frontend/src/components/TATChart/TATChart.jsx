/**
 * TATChart Component - HU1
 * Horizontal bar chart showing TAT by procedure type
 * Sorted by average TAT
 */
import React, { useMemo } from 'react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Cell,
  Legend,
} from 'recharts';
import { useTATStats } from '../../hooks';
import { useFilters } from '../../context';
import './TATChart.css';

/**
 * Get bar color based on TAT value
 * @param {number} tat - Average TAT in hours
 * @returns {string} Hex color code
 */
const getBarColor = (tat) => {
  // Color based on TAT hours (72h = 3 days is "normal" threshold)
  if (tat <= 48) return '#28a745'; // Green - fast
  if (tat <= 72) return '#ffc107'; // Yellow - moderate
  if (tat <= 120) return '#fd7e14'; // Orange - slow
  return '#dc3545'; // Red - very slow
};

/**
 * Format hours to readable string
 * @param {number} hours - Hours value
 * @returns {string} Formatted string
 */
const formatHours = (hours) => {
  if (hours < 1) return `${Math.round(hours * 60)}m`;
  if (hours < 24) return `${hours.toFixed(1)}h`;
  const days = Math.floor(hours / 24);
  const remainingHours = hours % 24;
  return `${days}d ${Math.round(remainingHours)}h`;
};

/**
 * Custom tooltip for TAT chart
 */
const CustomTooltip = ({ active, payload, label }) => {
  if (!active || !payload || !payload.length) return null;

  const data = payload[0].payload;
  return (
    <div className="tat-tooltip">
      <h4>{label}</h4>
      <div className="tat-tooltip-row">
        <span>TAT Promedio:</span>
        <strong>{formatHours(data.tat_promedio_horas)}</strong>
      </div>
      <div className="tat-tooltip-row">
        <span>En Días:</span>
        <strong>{data.tat_promedio_dias?.toFixed(1)} días</strong>
      </div>
      <div className="tat-tooltip-row">
        <span>Total Cerradas:</span>
        <strong>{data.total_cerradas}</strong>
      </div>
    </div>
  );
};

const TATChart = () => {
  const { filters } = useFilters();
  const { data, loading, error } = useTATStats({
    fecha_inicio: filters.fecha_inicio,
    fecha_fin: filters.fecha_fin,
  });

  // Sort data by TAT descending - handle both array and object with 'tipos' property
  const chartData = useMemo(() => {
    const items = Array.isArray(data) ? data : (data?.tipos || []);
    if (!items.length) return [];
    return [...items].sort((a, b) => (b.tat_promedio_horas || 0) - (a.tat_promedio_horas || 0));
  }, [data]);

  if (loading) {
    return (
      <div className="tat-chart-container">
        <h3 className="tat-chart-title">📊 TAT por Tipo de Trámite</h3>
        <div className="tat-chart-loading">Cargando...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="tat-chart-container">
        <h3 className="tat-chart-title">📊 TAT por Tipo de Trámite</h3>
        <div className="tat-chart-error">Error: {error}</div>
      </div>
    );
  }

  return (
    <div className="tat-chart-container">
      <h3 className="tat-chart-title">📊 TAT por Tipo de Trámite</h3>
      
      {data?.resumen && (
        <div className="tat-summary">
          <span className="summary-item">
            <strong>TAT Global:</strong> {formatHours(data.resumen.tat_global_horas)}
          </span>
          <span className="summary-item">
            <strong>Total Procesados:</strong> {data.resumen.total_procesados}
          </span>
        </div>
      )}

      <div className="tat-chart-wrapper">
        <ResponsiveContainer width="100%" height={Math.max(300, chartData.length * 50)}>
          <BarChart
            data={chartData}
            layout="vertical"
            margin={{ top: 20, right: 30, left: 120, bottom: 5 }}
          >
            <CartesianGrid strokeDasharray="3 3" horizontal={true} vertical={false} />
            <XAxis
              type="number"
              tickFormatter={(value) => formatHours(value)}
              label={{ value: 'Horas', position: 'insideBottom', offset: -5 }}
            />
            <YAxis
              type="category"
              dataKey="tipo_tramite_nombre"
              width={110}
              tick={{ fontSize: 12 }}
            />
            <Tooltip content={<CustomTooltip />} />
            <Legend
              payload={[
                { value: '≤48h', type: 'square', color: '#28a745' },
                { value: '48-72h', type: 'square', color: '#ffc107' },
                { value: '72-120h', type: 'square', color: '#fd7e14' },
                { value: '>120h', type: 'square', color: '#dc3545' },
              ]}
            />
            <Bar dataKey="tat_promedio_horas" name="TAT Promedio" radius={[0, 4, 4, 0]}>
              {chartData.map((entry, index) => (
                <Cell
                  key={`cell-${index}`}
                  fill={getBarColor(entry.tat_promedio_horas)}
                />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>

      {chartData.length === 0 && (
        <div className="tat-chart-empty">No hay datos disponibles</div>
      )}
    </div>
  );
};

export default TATChart;
