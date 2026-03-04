/**
 * HealthTable Component - HU6
 * Shows procedural health by type with color indicators
 * Sortable using React Table
 */
import React, { useMemo } from 'react';
import {
  useReactTable,
  getCoreRowModel,
  getSortedRowModel,
  flexRender,
} from '@tanstack/react-table';
import { useHealthByTipo } from '../../hooks';
import { useFilters } from '../../context';
import './HealthTable.css';

/**
 * Get color class based on SLA percentage
 * @param {number} slaPct - SLA percentage
 * @returns {string} CSS class name
 */
const getHealthColor = (slaPct) => {
  if (slaPct >= 90) return 'health-green';
  if (slaPct >= 70) return 'health-yellow';
  return 'health-red';
};

/**
 * Format percentage with 1 decimal
 * @param {number} value - Percentage value
 * @returns {string} Formatted percentage
 */
const formatPercent = (value) => `${(value || 0).toFixed(1)}%`;

const HealthTable = () => {
  const { filters } = useFilters();
  const { data, loading, error } = useHealthByTipo(filters.area_id);

  const columns = useMemo(
    () => [
      {
        accessorKey: 'tipo_tramite',
        header: 'Tipo de Trámite',
        cell: (info) => info.getValue(),
      },
      {
        accessorKey: 'total_pendientes',
        header: 'Pendientes',
        cell: (info) => info.getValue() || 0,
      },
      {
        accessorKey: 'porcentaje_sla',
        header: '% SLA',
        cell: (info) => {
          const value = info.getValue() || 0;
          return (
            <span className={getHealthColor(value)}>
              {formatPercent(value)}
            </span>
          );
        },
      },
      {
        id: 'status',
        header: 'Estado',
        accessorFn: (row) => row.indicador_color,
        cell: (info) => {
          const color = info.getValue() || 'rojo';
          const colorClass = color === 'verde' ? 'health-green' : color === 'amarillo' ? 'health-yellow' : 'health-red';
          const label = color === 'verde' ? 'Saludable' : color === 'amarillo' ? 'Alerta' : 'Crítico';
          return (
            <div className="health-indicator-container">
              <span className={`health-indicator ${colorClass}`}></span>
              <span className="health-label">{label}</span>
            </div>
          );
        },
      },
    ],
    []
  );

  // Handle both array and object with 'tipos' property
  const tableData = useMemo(() => {
    if (Array.isArray(data)) return data;
    return data?.tipos || [];
  }, [data]);

  const table = useReactTable({
    data: tableData,
    columns,
    getCoreRowModel: getCoreRowModel(),
    getSortedRowModel: getSortedRowModel(),
    initialState: {
      sorting: [{ id: 'porcentaje_sla', desc: false }],
    },
  });

  if (loading) {
    return (
      <div className="health-table-container">
        <h3 className="health-table-title">🏥 Salud por Tipo de Trámite</h3>
        <div className="health-table-loading">Cargando...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="health-table-container">
        <h3 className="health-table-title">🏥 Salud por Tipo de Trámite</h3>
        <div className="health-table-error">Error: {error}</div>
      </div>
    );
  }

  return (
    <div className="health-table-container">
      <h3 className="health-table-title">🏥 Salud por Tipo de Trámite</h3>
      
      {data?.resumen && (
        <div className="health-summary">
          <span className="summary-item">
            <strong>Total:</strong> {data.resumen.total_tipos} tipos
          </span>
          <span className="summary-item health-green">
            <strong>Saludables:</strong> {data.resumen.saludables}
          </span>
          <span className="summary-item health-yellow">
            <strong>En Alerta:</strong> {data.resumen.en_alerta}
          </span>
          <span className="summary-item health-red">
            <strong>Críticos:</strong> {data.resumen.criticos}
          </span>
        </div>
      )}

      <div className="health-table-wrapper">
        <table className="health-table">
          <thead>
            {table.getHeaderGroups().map((headerGroup) => (
              <tr key={headerGroup.id}>
                {headerGroup.headers.map((header) => (
                  <th
                    key={header.id}
                    onClick={header.column.getToggleSortingHandler()}
                    className={header.column.getCanSort() ? 'sortable' : ''}
                  >
                    <div className="header-content">
                      {flexRender(
                        header.column.columnDef.header,
                        header.getContext()
                      )}
                      {header.column.getIsSorted() && (
                        <span className="sort-indicator">
                          {header.column.getIsSorted() === 'asc' ? ' ▲' : ' ▼'}
                        </span>
                      )}
                    </div>
                  </th>
                ))}
              </tr>
            ))}
          </thead>
          <tbody>
            {table.getRowModel().rows.map((row) => (
              <tr key={row.id}>
                {row.getVisibleCells().map((cell) => (
                  <td key={cell.id}>
                    {flexRender(cell.column.columnDef.cell, cell.getContext())}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {tableData.length === 0 && (
        <div className="health-table-empty">No hay datos disponibles</div>
      )}
    </div>
  );
};

export default HealthTable;
