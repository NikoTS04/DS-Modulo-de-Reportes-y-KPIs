/**
 * AlertsList Component - HU12
 * Dynamic alerts list with countdown timer
 * Auto-refreshes every minute
 */
import React, { useState, useEffect, useMemo } from 'react';
import { useExpiringSoon } from '../../hooks';
import './AlertsList.css';

// Suppress eslint warning for data dependency in useMemo for lastUpdate
/* eslint-disable react-hooks/exhaustive-deps */

/**
 * Format time remaining as countdown
 * @param {string} fechaVencimiento - ISO date string
 * @returns {Object} { text, isUrgent, isExpired }
 */
const getTimeRemaining = (fechaVencimiento) => {
  const now = new Date();
  const vencimiento = new Date(fechaVencimiento);
  const diffMs = vencimiento - now;
  
  if (diffMs <= 0) {
    return { text: 'VENCIDA', isUrgent: true, isExpired: true };
  }

  const hours = Math.floor(diffMs / (1000 * 60 * 60));
  const minutes = Math.floor((diffMs % (1000 * 60 * 60)) / (1000 * 60));

  if (hours < 1) {
    return { text: `${minutes}m`, isUrgent: true, isExpired: false };
  }
  if (hours < 4) {
    return { text: `${hours}h ${minutes}m`, isUrgent: true, isExpired: false };
  }
  if (hours < 24) {
    return { text: `${hours}h`, isUrgent: false, isExpired: false };
  }
  
  const days = Math.floor(hours / 24);
  const remainingHours = hours % 24;
  return { text: `${days}d ${remainingHours}h`, isUrgent: false, isExpired: false };
};

/**
 * Format date for display
 * @param {string} dateStr - ISO date string
 * @returns {string} Formatted date
 */
const formatDate = (dateStr) => {
  const date = new Date(dateStr);
  return date.toLocaleDateString('es-MX', {
    day: '2-digit',
    month: 'short',
    hour: '2-digit',
    minute: '2-digit',
  });
};

/**
 * Priority badge component
 */
const PriorityBadge = ({ priority }) => {
  const colorMap = {
    alta: 'badge-red',
    media: 'badge-yellow',
    baja: 'badge-green',
  };
  return (
    <span className={`priority-badge ${colorMap[priority?.toLowerCase()] || 'badge-gray'}`}>
      {priority || 'N/A'}
    </span>
  );
};

/**
 * Alert item with countdown
 */
const AlertItem = ({ alert }) => {
  // Support both field naming conventions
  const fechaVencimiento = alert.fecha_vencimiento_sla || alert.fecha_limite_sla;
  const solicitudId = alert.solicitud_id || alert.id;
  const tipoTramite = alert.tipo_tramite || alert.tipo_tramite_nombre;
  const areaActual = alert.area_actual || alert.responsable_nombre || '-';
  const fechaIngreso = alert.fecha_ingreso || alert.fecha_creacion;

  const [timeInfo, setTimeInfo] = useState(getTimeRemaining(fechaVencimiento));

  // Update countdown every minute
  useEffect(() => {
    const interval = setInterval(() => {
      setTimeInfo(getTimeRemaining(fechaVencimiento));
    }, 60000);
    return () => clearInterval(interval);
  }, [fechaVencimiento]);

  return (
    <div className={`alert-item ${timeInfo.isUrgent ? 'alert-urgent' : ''} ${timeInfo.isExpired ? 'alert-expired' : ''}`}>
      <div className="alert-header">
        <span className="alert-id">#{solicitudId}</span>
        <PriorityBadge priority={alert.prioridad} />
      </div>
      
      <div className="alert-content">
        <div className="alert-tipo">{tipoTramite}</div>
        <div className="alert-area">{areaActual}</div>
      </div>

      <div className="alert-countdown">
        <span className={`countdown-value ${timeInfo.isUrgent ? 'countdown-urgent' : ''}`}>
          {timeInfo.text}
        </span>
        <span className="countdown-label">para vencer</span>
      </div>

      <div className="alert-meta">
        {fechaIngreso && (
          <span className="alert-date" title="Fecha de ingreso">
            📅 {formatDate(fechaIngreso)}
          </span>
        )}
        <span className="alert-vencimiento" title="Vence">
          ⏰ {formatDate(fechaVencimiento)}
        </span>
      </div>
    </div>
  );
};

const AlertsList = ({ horasUmbral = 24 }) => {
  const { data, loading, error, refetch } = useExpiringSoon(horasUmbral);
  
  // Track last update time based on data changes
  const lastUpdate = useMemo(() => new Date(), [data]);

  // Handle both array and object with 'solicitudes' property
  const alerts = useMemo(() => {
    if (Array.isArray(data)) return data;
    return data?.solicitudes || [];
  }, [data]);

  if (loading && !data) {
    return (
      <div className="alerts-container">
        <h3 className="alerts-title">⚠️ Próximas a Vencer</h3>
        <div className="alerts-loading">Cargando alertas...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="alerts-container">
        <h3 className="alerts-title">⚠️ Próximas a Vencer</h3>
        <div className="alerts-error">
          Error: {error}
          <button onClick={refetch} className="retry-btn">Reintentar</button>
        </div>
      </div>
    );
  }

  return (
    <div className="alerts-container">
      <div className="alerts-header">
        <h3 className="alerts-title">⚠️ Próximas a Vencer</h3>
        <div className="alerts-meta">
          <span className="alerts-count">
            {alerts.length} solicitud{alerts.length !== 1 ? 'es' : ''}
          </span>
          <span className="alerts-update">
            Actualizado: {lastUpdate.toLocaleTimeString('es-MX', { hour: '2-digit', minute: '2-digit' })}
          </span>
          <button onClick={refetch} className="refresh-btn" title="Actualizar">
            🔄
          </button>
        </div>
      </div>

      {data?.resumen && (
        <div className="alerts-summary">
          <div className="summary-stat summary-critical">
            <span className="stat-value">{data.resumen.criticas}</span>
            <span className="stat-label">Críticas (&lt;4h)</span>
          </div>
          <div className="summary-stat summary-warning">
            <span className="stat-value">{data.resumen.por_vencer_pronto}</span>
            <span className="stat-label">Por vencer (&lt;{horasUmbral}h)</span>
          </div>
        </div>
      )}

      <div className="alerts-list">
        {alerts.map((alert) => (
          <AlertItem key={alert.solicitud_id || alert.id} alert={alert} />
        ))}
      </div>

      {alerts.length === 0 && (
        <div className="alerts-empty">
          ✅ No hay solicitudes próximas a vencer
        </div>
      )}
    </div>
  );
};

export default AlertsList;
