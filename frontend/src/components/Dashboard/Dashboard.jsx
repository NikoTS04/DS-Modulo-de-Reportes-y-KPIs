/**
 * Dashboard Component - Main KPI Dashboard
 * Implements HU1-HU12 (except HU11 - Drilldown)
 */
import React, { useState, useMemo } from 'react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  Legend,
  LineChart,
  Line,
} from 'recharts';
import {
  useReactTable,
  getCoreRowModel,
  getSortedRowModel,
  flexRender,
} from '@tanstack/react-table';

import { FilterProvider, useFilters } from '../../context';
import {
  useKPISummary,
  useSLAStats,
  useBottleneckStats,
  useCriticalRequests,
  useTrends,
  useStaffPerformance,
  useAreas,
} from '../../hooks';
import { TATChart } from '../TATChart';
import { HealthTable } from '../HealthTable';
import { AlertsList } from '../AlertsList';
import './Dashboard.css';

const API_BASE = 'http://localhost:8000/api/v1';
const COLORS_PIE = ['#10b981', '#ef4444', '#f59e0b'];

// =========================================================================
// Sub-components
// =========================================================================

/**
 * KPI Card with color coding for HU5
 */
function KPICard({ title, value, icon, accent, alert, subtitle }) {
  const getCardStyle = () => {
    let backgroundColor = 'white';
    if (alert === 'critical') backgroundColor = '#fff5f5';
    else if (alert === 'warning') backgroundColor = '#fffaf0';
    
    return {
      background: backgroundColor,
      borderRadius: '12px',
      padding: '20px',
      boxShadow: '0 1px 4px rgba(0,0,0,0.08)',
      borderLeft: `4px solid ${accent}`,
      display: 'flex',
      justifyContent: 'space-between',
      alignItems: 'center',
    };
  };

  return (
    <div style={getCardStyle()}>
      <div>
        <p className="kpi-title">{title}</p>
        <p className={`kpi-value ${alert === 'critical' ? 'text-danger' : ''}`}>
          {value}
        </p>
        {subtitle && <p className="kpi-subtitle">{subtitle}</p>}
      </div>
      <div className="kpi-icon">{icon}</div>
    </div>
  );
}

/**
 * Get pendientes color based on thresholds (HU5)
 */
const getPendientesAlert = (count) => {
  if (count >= 50) return 'critical';
  if (count >= 30) return 'warning';
  return null;
};

/**
 * Format hours to readable string
 */
const formatHours = (hours) => {
  if (!hours) return 'N/A';
  if (hours < 24) return `${hours.toFixed(1)}h`;
  const days = (hours / 24).toFixed(1);
  return `${days}d`;
};

/**
 * Custom label for pie chart
 */
const renderCustomizedLabel = ({ cx, cy, midAngle, innerRadius, outerRadius, percent }) => {
  const radius = innerRadius + (outerRadius - innerRadius) * 0.5;
  const x = cx + radius * Math.cos(-midAngle * (Math.PI / 180));
  const y = cy + radius * Math.sin(-midAngle * (Math.PI / 180));
  return (
    <text x={x} y={y} fill="white" textAnchor="middle" dominantBaseline="central" fontSize="11" fontWeight="bold">
      {`${(percent * 100).toFixed(0)}%`}
    </text>
  );
};

// =========================================================================
// Staff Performance Table with Sorting (HU9)
// =========================================================================

function StaffPerformanceTable() {
  const { filters } = useFilters();
  const { data, loading, error } = useStaffPerformance({
    area_id: filters.area_id,
    fecha_inicio: filters.fecha_inicio,
    fecha_fin: filters.fecha_fin,
  });

  const columns = useMemo(
    () => [
      { 
        accessorKey: 'nombre', 
        header: 'Nombre',
        accessorFn: (row) => row.nombre || row.responsable_nombre,
      },
      { 
        accessorKey: 'total_asignadas', 
        header: 'Asignadas',
        accessorFn: (row) => row.total_asignadas ?? row.asignadas ?? 0,
      },
      { 
        accessorKey: 'total_completadas', 
        header: 'Cerradas',
        accessorFn: (row) => row.total_completadas ?? row.cerradas ?? 0,
      },
      {
        accessorKey: 'tat_promedio_horas',
        header: 'TAT Promedio',
        accessorFn: (row) => row.tat_promedio_horas ?? (row.promedio_dias_cierre ? row.promedio_dias_cierre * 24 : 0),
        cell: (info) => formatHours(info.getValue()),
      },
      {
        accessorKey: 'porcentaje_sla',
        header: '% SLA',
        accessorFn: (row) => {
          // Calculate SLA if not provided
          if (row.porcentaje_sla !== undefined) return row.porcentaje_sla;
          const cerradas = row.total_completadas ?? row.cerradas ?? 0;
          const asignadas = row.total_asignadas ?? row.asignadas ?? 1;
          return asignadas > 0 ? (cerradas / asignadas) * 100 : 0;
        },
        cell: (info) => {
          const value = info.getValue() || 0;
          const colorClass = value >= 90 ? 'text-success' : value >= 70 ? 'text-warning' : 'text-danger';
          return <span className={colorClass}>{value.toFixed(1)}%</span>;
        },
      },
    ],
    []
  );

  // Handle both array and object with 'personal' property
  const tableData = useMemo(() => {
    if (Array.isArray(data)) return data;
    return data?.personal || [];
  }, [data]);

  const table = useReactTable({
    data: tableData,
    columns,
    getCoreRowModel: getCoreRowModel(),
    getSortedRowModel: getSortedRowModel(),
    initialState: {
      sorting: [{ id: 'total_completadas', desc: true }],
    },
  });

  if (loading) return <div className="table-loading">Cargando...</div>;
  if (error) return <div className="table-error">Error: {error}</div>;

  return (
    <div className="staff-table-wrapper">
      <table className="data-table">
        <thead>
          {table.getHeaderGroups().map((headerGroup) => (
            <tr key={headerGroup.id}>
              {headerGroup.headers.map((header) => (
                <th
                  key={header.id}
                  onClick={header.column.getToggleSortingHandler()}
                  className={header.column.getCanSort() ? 'sortable' : ''}
                >
                  {flexRender(header.column.columnDef.header, header.getContext())}
                  {header.column.getIsSorted() && (
                    <span className="sort-indicator">
                      {header.column.getIsSorted() === 'asc' ? ' ▲' : ' ▼'}
                    </span>
                  )}
                </th>
              ))}
            </tr>
          ))}
        </thead>
        <tbody>
          {table.getRowModel().rows.map((row) => (
            <tr key={row.id}>
              {row.getVisibleCells().map((cell) => (
                <td key={cell.id}>{flexRender(cell.column.columnDef.cell, cell.getContext())}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

// =========================================================================
// Critical Requests Table (HU7) - Limited to 10
// =========================================================================

function CriticalRequestsTable() {
  const { data, loading, error } = useCriticalRequests(10);

  if (loading) return <div className="table-loading">Cargando...</div>;
  if (error) return <div className="table-error">Error: {error}</div>;

  // Handle both array and object with 'solicitudes' property
  const requests = Array.isArray(data) ? data : (data?.solicitudes || []);

  return (
    <div className="critical-table-wrapper">
      <table className="data-table">
        <thead>
          <tr>
            <th>ID</th>
            <th>Tipo</th>
            <th>Días</th>
            <th>Estado</th>
            <th>Responsable</th>
          </tr>
        </thead>
        <tbody>
          {requests.map((row) => {
            const id = row.solicitud_id || row.id;
            const tipo = row.tipo_tramite || row.tipo_tramite_nombre;
            const dias = row.dias_transcurridos ?? row.dias_antiguedad ?? 0;
            return (
              <tr key={id}>
                <td><code>#{id}</code></td>
                <td>{tipo}</td>
                <td className={dias > 15 ? 'text-danger font-bold' : ''}>
                  {dias}d
                </td>
                <td>{row.estado}</td>
                <td>{row.area_actual || row.responsable_nombre || '-'}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
      {requests.length === 0 && <div className="table-empty">No hay solicitudes críticas</div>}
    </div>
  );
}

// =========================================================================
// Main Dashboard Content
// =========================================================================

function DashboardContent() {
  const { filters, updateFilter, clearFilters, triggerRefresh } = useFilters();
  const [periodo, setPeriodo] = useState('6m'); // HU8
  const [toast, setToast] = useState(null);

  // Data hooks
  const { data: summaryData, loading: summaryLoading } = useKPISummary({
    area_id: filters.area_id,
    fecha_inicio: filters.fecha_inicio,
    fecha_fin: filters.fecha_fin,
  });
  const { data: slaData } = useSLAStats({
    fecha_inicio: filters.fecha_inicio,
    fecha_fin: filters.fecha_fin,
    area_id: filters.area_id,
  });
  const { data: trendsData } = useTrends(periodo, filters.area_id);
  const { data: bottleneckData } = useBottleneckStats(30);
  const { data: areasData } = useAreas();

  // Toast helper
  const showToast = (msg, type = 'success') => {
    setToast({ msg, type });
    setTimeout(() => setToast(null), 3500);
  };

  // Export handler with date in filename (HU3)
  const handleDownload = async (format) => {
    const params = new URLSearchParams();
    if (filters.area_id) params.append('area', filters.area_id);
    if (filters.fecha_inicio) params.append('inicio', filters.fecha_inicio);
    if (filters.fecha_fin) params.append('fin', filters.fecha_fin);
    
    const dateStr = new Date().toISOString().split('T')[0];
    window.location.href = `${API_BASE}/export/${format}?${params.toString()}&filename=reporte_${dateStr}`;
    showToast(`✅ Descargando reporte ${format.toUpperCase()}`);
  };

  // Prepare SLA pie data - Aggregate from list of SLA stats by type
  const slaPieData = useMemo(() => {
    if (!slaData || !Array.isArray(slaData)) return [];
    
    // Aggregate totals from all types
    const totals = slaData.reduce((acc, tipo) => {
      acc.en_sla += tipo.en_sla || 0;
      acc.vencidas += tipo.vencidas || 0;
      acc.pendientes += tipo.pendientes || 0;
      return acc;
    }, { en_sla: 0, vencidas: 0, pendientes: 0 });
    
    return [
      { name: 'En Tiempo', value: totals.en_sla },
      { name: 'Vencido', value: totals.vencidas },
      { name: 'Pendientes', value: totals.pendientes },
    ];
  }, [slaData]);

  // Prepare trends chart data - Use 'data' array from response
  const trendsChartData = useMemo(() => {
    const items = trendsData?.data || trendsData?.tendencias || [];
    if (!items.length) return [];
    return items.map((t) => ({
      periodo: t.periodo_label || t.periodo,
      recibidas: t.recibidas,
      atendidas: t.atendidas || t.completadas,
    }));
  }, [trendsData]);

  // Prepare bottleneck data - Handle both array and object with 'etapas' property
  const bottleneckChartData = useMemo(() => {
    const items = Array.isArray(bottleneckData) ? bottleneckData : bottleneckData?.etapas || [];
    if (!items.length) return [];
    return items.map((e) => ({
      name: e.etapa,
      dias: e.promedio_dias,
      count: e.total_solicitudes,
    }));
  }, [bottleneckData]);

  // Check if any filter is active (HU10)
  const hasActiveFilters = filters.area_id || filters.fecha_inicio || filters.fecha_fin;

  return (
    <div className="dashboard-container">
      {/* Toast */}
      {toast && (
        <div className={`toast ${toast.type === 'error' ? 'toast-error' : 'toast-success'}`}>
          {toast.msg}
        </div>
      )}

      {/* Alert Banner - HU12 */}
      <AlertsList horasUmbral={24} />

      {/* Toolbar with Filters - HU10 */}
      <div className="toolbar">
        <div className="filters-row">
          <label className="filter-label">DESDE:</label>
          <input
            type="date"
            className="filter-input"
            value={filters.fecha_inicio || ''}
            onChange={(e) => updateFilter('fecha_inicio', e.target.value)}
          />
          <label className="filter-label">HASTA:</label>
          <input
            type="date"
            className="filter-input"
            value={filters.fecha_fin || ''}
            onChange={(e) => updateFilter('fecha_fin', e.target.value)}
          />
          <select
            className="filter-input"
            value={filters.area_id || ''}
            onChange={(e) => updateFilter('area_id', e.target.value || null)}
          >
            <option value="">Todas las Áreas</option>
            {(Array.isArray(areasData) ? areasData : areasData?.areas || []).map((area) => (
              <option key={area.id} value={area.id}>
                {area.nombre}
              </option>
            ))}
          </select>

          {/* HU8: Period Selector */}
          <select
            className="filter-input"
            value={periodo}
            onChange={(e) => setPeriodo(e.target.value)}
          >
            <option value="30d">Últimos 30 días</option>
            <option value="6m">Últimos 6 meses</option>
          </select>

          <button className="btn-primary" onClick={triggerRefresh}>
            Aplicar Filtros
          </button>

          {/* HU10: Clear Filters Button */}
          {hasActiveFilters && (
            <button className="btn-secondary" onClick={clearFilters}>
              Limpiar Filtros
            </button>
          )}
        </div>

        {/* Export Buttons - HU3 */}
        <div className="export-row">
          <button onClick={() => handleDownload('excel')} className="btn-export btn-excel">
            📊 Excel
          </button>
          <button onClick={() => handleDownload('csv')} className="btn-export btn-csv">
            📄 CSV
          </button>
          <button onClick={() => handleDownload('pdf')} className="btn-export btn-pdf">
            📑 PDF
          </button>
        </div>
      </div>

      {/* KPI Cards - HU5 with color coding */}
      <div className="kpi-grid">
        <KPICard
          title="PENDIENTES"
          value={summaryLoading ? '...' : summaryData?.total_pendientes || 0}
          icon="📋"
          accent={getPendientesAlert(summaryData?.total_pendientes) === 'critical' ? '#ef4444' : '#f59e0b'}
          alert={getPendientesAlert(summaryData?.total_pendientes)}
          subtitle="Solicitudes activas"
        />
        <KPICard
          title="SLA CUMPLIDO"
          value={summaryLoading ? '...' : `${(summaryData?.porcentaje_sla || 0).toFixed(1)}%`}
          icon="✅"
          accent="#10b981"
        />
        <KPICard
          title="TAT PROMEDIO"
          value={summaryLoading ? '...' : formatHours(summaryData?.tat_promedio_horas)}
          icon="⏱"
          accent="#8b5cf6"
        />
        <KPICard
          title="TOTAL MES"
          value={summaryLoading ? '...' : summaryData?.total_mes || 0}
          icon="📊"
          accent="#3b82f6"
        />
      </div>

      {/* Charts Grid */}
      <div className="charts-grid">
        {/* HU8: Trends Chart */}
        <div className="card">
          <h4 className="card-title">📈 Evolución del Servicio ({periodo === '30d' ? '30 días' : '6 meses'})</h4>
          <ResponsiveContainer width="100%" height={250}>
            <LineChart data={trendsChartData}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
              <XAxis dataKey="periodo" tick={{ fontSize: 11 }} />
              <YAxis />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="recibidas" stroke="#3b82f6" strokeWidth={2} name="Recibidas" dot={false} />
              <Line type="monotone" dataKey="atendidas" stroke="#10b981" strokeWidth={2} name="Atendidas" dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>

        {/* HU2: SLA Analysis */}
        <div className="card">
          <h4 className="card-title">🥧 Análisis de SLA</h4>
          <ResponsiveContainer width="100%" height={250}>
            <PieChart>
              <Pie
                data={slaPieData}
                innerRadius={70}
                outerRadius={95}
                paddingAngle={5}
                dataKey="value"
                stroke="none"
                label={renderCustomizedLabel}
                labelLine={false}
              >
                {slaPieData.map((entry, i) => (
                  <Cell key={i} fill={COLORS_PIE[i % COLORS_PIE.length]} />
                ))}
              </Pie>
              <Tooltip />
              <Legend verticalAlign="bottom" />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* HU1: TAT Chart */}
      <TATChart />

      {/* HU4: Bottleneck Analysis */}
      <div className="card">
        <h4 className="card-title">⏱ Cuellos de Botella por Etapa</h4>
        <ResponsiveContainer width="100%" height={250}>
          <BarChart layout="vertical" data={bottleneckChartData}>
            <CartesianGrid strokeDasharray="3 3" horizontal={true} vertical={false} />
            <XAxis type="number" label={{ value: 'Días promedio', position: 'insideBottom', offset: -5 }} />
            <YAxis dataKey="name" type="category" width={100} tick={{ fontSize: 11 }} />
            <Tooltip formatter={(value) => [`${value.toFixed(1)} días`, 'Promedio']} />
            <Bar dataKey="dias" radius={[0, 4, 4, 0]}>
              {bottleneckChartData.map((entry, index) => (
                <Cell key={index} fill={entry.dias > 5 ? '#ef4444' : entry.dias > 3 ? '#f59e0b' : '#10b981'} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>

      {/* HU6: Health by Type */}
      <HealthTable />

      {/* HU9: Staff Performance */}
      <div className="card">
        <h4 className="card-title">👥 Rendimiento del Personal</h4>
        <StaffPerformanceTable />
      </div>

      {/* HU7: Critical Requests - Top 10 */}
      <div className="card">
        <h4 className="card-title">🚨 Top 10 Trámites Críticos</h4>
        <CriticalRequestsTable />
      </div>
    </div>
  );
}

// =========================================================================
// Dashboard with Provider
// =========================================================================

export default function Dashboard() {
  return (
    <FilterProvider>
      <DashboardContent />
    </FilterProvider>
  );
}
