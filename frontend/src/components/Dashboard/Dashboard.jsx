import React, { useState } from "react";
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
} from "recharts";

const API_BASE = "http://localhost:8000/api/v1";
const COLORS_PIE = ["#10b981", "#f59e0b", "#3b82f6"];

/* ── Estilos Completos ── */
const S = {
  toolbar: {
    background: "white",
    borderRadius: "12px",
    padding: "16px 20px",
    boxShadow: "0 1px 4px rgba(0,0,0,0.08)",
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    gap: "12px",
    marginBottom: "24px",
  },
  kpiGrid: {
    display: "grid",
    gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))",
    gap: "16px",
    marginBottom: "24px",
  },
  input: {
    border: "1px solid #e2e8f0",
    borderRadius: "8px",
    padding: "8px 12px",
    fontSize: "13px",
    color: "#374151",
    outline: "none",
    background: "#f8fafc",
    cursor: "pointer",
  },
  btnBlue: {
    background: "#3b82f6",
    color: "white",
    border: "none",
    borderRadius: "8px",
    padding: "9px 18px",
    fontSize: "13px",
    fontWeight: "600",
    cursor: "pointer",
  },
  card: {
    background: "white",
    borderRadius: "12px",
    padding: "24px",
    boxShadow: "0 1px 4px rgba(0,0,0,0.08)",
    marginBottom: "24px",
  },
  table: { width: "100%", borderCollapse: "collapse", fontSize: "13px" },
  th: {
    background: "#f8fafc",
    padding: "12px",
    textAlign: "left",
    fontWeight: "600",
    color: "#64748b",
    textTransform: "uppercase",
    fontSize: "11px",
    borderBottom: "1px solid #e2e8f0",
  },
  td: { padding: "12px", borderBottom: "1px solid #f1f5f9", color: "#334155" },
};

/* ── Componentes de Apoyo ── */
function KPICard({ title, value, icon, accent, alert }) {
  return (
    <div
      style={{
        background: "white",
        borderRadius: "12px",
        padding: "20px",
        boxShadow: "0 1px 4px rgba(0,0,0,0.08)",
        borderLeft: `4px solid ${accent}`,
        display: "flex",
        justifyContent: "space-between",
        alignItems: "center",
      }}
    >
      <div>
        <p
          style={{
            fontSize: "11px",
            fontWeight: "bold",
            color: "#94a3b8",
            textTransform: "uppercase",
            marginBottom: "4px",
          }}
        >
          {title}
        </p>
        <p
          style={{
            fontSize: "24px",
            fontWeight: "700",
            color: alert ? "#ef4444" : "#1e293b",
          }}
        >
          {value}
        </p>
      </div>
      <div style={{ fontSize: "24px" }}>{icon}</div>
    </div>
  );
}

const renderCustomizedLabel = ({
  cx,
  cy,
  midAngle,
  innerRadius,
  outerRadius,
  percent,
}) => {
  const radius = innerRadius + (outerRadius - innerRadius) * 0.5;
  const x = cx + radius * Math.cos(-midAngle * (Math.PI / 180));
  const y = cy + radius * Math.sin(-midAngle * (Math.PI / 180));
  return (
    <text
      x={x}
      y={y}
      fill="white"
      textAnchor="middle"
      dominantBaseline="central"
      fontSize="12"
      fontWeight="bold"
    >
      {`${(percent * 100).toFixed(0)}%`}
    </text>
  );
};

export default function Dashboard() {
  const [areaFilter, setAreaFilter] = useState("Todas");
  const [fechaInicio, setFechaInicio] = useState("");
  const [fechaFin, setFechaFin] = useState("");
  const [loadingXlsx, setLoadingXlsx] = useState(false);
  const [loadingCsv, setLoadingCsv] = useState(false);
  const [previewData, setPreviewData] = useState(null);
  const [toast, setToast] = useState(null);

  const showToast = (msg, type = "success") => {
    setToast({ msg, type });
    setTimeout(() => setToast(null), 3500);
  };

  const handleDownload = async (format) => {
    const isExcel = format === "excel";
    isExcel ? setLoadingXlsx(true) : setLoadingCsv(true);
    try {
      const params = new URLSearchParams({ area: areaFilter });
      if (fechaInicio) params.append("fecha_inicio", fechaInicio);
      if (fechaFin) params.append("fecha_fin", fechaFin);

      const res = await fetch(
        `${API_BASE}/export/${format}?${params.toString()}`,
      );
      if (!res.ok) throw new Error();
      const blob = await res.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `Reporte_G8.${isExcel ? "xlsx" : "csv"}`;
      a.click();
      showToast(`✅ Reporte ${format.toUpperCase()} descargado`);
    } catch (e) {
      console.error("Error detectado en el Módulo G8:", e); // <--- Aquí se usa 'e'
      showToast("❌ Error al conectar con el servidor", "error");
    } finally {
      isExcel ? setLoadingXlsx(false) : setLoadingCsv(false);
    }
  };

  const handlePreview = async () => {
    try {
      const params = new URLSearchParams({ area: areaFilter });
      if (fechaInicio) params.append("fecha_inicio", fechaInicio);
      if (fechaFin) params.append("fecha_fin", fechaFin);

      const res = await fetch(`${API_BASE}/export/data?${params.toString()}`);
      const json = await res.json();
      setPreviewData(json);
      showToast(`📋 ${json.total} registros cargados`);
    } catch (e) {
      console.error("Error detectado en el Módulo G8:", e); // <--- Aquí se usa 'e'
      showToast("❌ Error al conectar con el servidor", "error");
    }
  };

  return (
    <div
      style={{
        padding: "20px",
        backgroundColor: "#f8fafc",
        minHeight: "100vh",
      }}
    >
      {toast && (
        <div
          style={{
            position: "fixed",
            bottom: "24px",
            right: "24px",
            background: toast.type === "error" ? "#ef4444" : "#10b981",
            color: "white",
            padding: "12px 24px",
            borderRadius: "10px",
            zIndex: 1000,
            fontWeight: "600",
          }}
        >
          {toast.msg}
        </div>
      )}

      {/* Toolbar */}
      <div style={S.toolbar}>
        <div style={{ display: "flex", gap: "12px", alignItems: "center" }}>
          <input
            type="date"
            style={S.input}
            value={fechaInicio}
            onChange={(e) => setFechaInicio(e.target.value)}
          />
          <input
            type="date"
            style={S.input}
            value={fechaFin}
            onChange={(e) => setFechaFin(e.target.value)}
          />
          <select
            style={S.input}
            value={areaFilter}
            onChange={(e) => setAreaFilter(e.target.value)}
          >
            <option value="Todas">Todas las Áreas</option>
            <option value="RRHH">RRHH</option>
            <option value="TI">TI</option>
            <option value="Finanzas">Finanzas</option>
            <option value="Operaciones">Operaciones</option>
          </select>
          <button style={S.btnBlue} onClick={handlePreview}>
            Filtrar
          </button>
        </div>
        <div style={{ display: "flex", gap: "8px" }}>
          <button
            onClick={handlePreview}
            style={{ ...S.btnBlue, background: "#6366f1" }}
          >
            👁 Ver Datos
          </button>
          <button
            onClick={() => handleDownload("excel")}
            disabled={loadingXlsx}
            style={{ ...S.btnBlue, background: "#10b981" }}
          >
            {loadingXlsx ? "..." : "Excel"}
          </button>
          <button
            onClick={() => handleDownload("csv")}
            disabled={loadingCsv}
            style={{ ...S.btnBlue, background: "#8b5cf6" }}
          >
            {loadingCsv ? "..." : "CSV"}
          </button>
        </div>
      </div>

      {/* Tarjetas de KPI Restauradas */}
      <div style={S.kpiGrid}>
        <KPICard
          title="Total Solicitudes"
          value="1,245"
          icon="📋"
          accent="#3b82f6"
        />
        <KPICard
          title="Cumplimiento SLA"
          value="82.5%"
          icon="✅"
          accent="#10b981"
        />
        <KPICard
          title="Promedio TAT"
          value="4.2 días"
          icon="⏱"
          accent="#8b5cf6"
        />
        <KPICard
          title="Alertas Críticas"
          value="18"
          icon="⚠️"
          accent="#ef4444"
          alert
        />
      </div>

      {/* Gráficos con Barras Dobles (Azul y Rojo) */}

      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(450px, 1fr))",
          gap: "24px",
        }}
      >
        <div style={S.card}>
          <h4 style={{ marginBottom: "20px" }}>
            📊 Carga por Área: En Tiempo vs Retrasado
          </h4>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart
              data={[
                { name: "RRHH", enTiempo: 400, retrasado: 24 },
                { name: "Finanzas", enTiempo: 300, retrasado: 13 },
                { name: "TI", enTiempo: 200, retrasado: 48 },
                { name: "Operaciones", enTiempo: 278, retrasado: 39 },
              ]}
            >
              <CartesianGrid
                strokeDasharray="3 3"
                vertical={false}
                stroke="#f1f5f9"
              />
              <XAxis dataKey="name" axisLine={false} tickLine={false} />
              <YAxis axisLine={false} tickLine={false} />
              <Tooltip />
              <Legend iconType="circle" />
              <Bar
                dataKey="enTiempo"
                name="En Tiempo"
                fill="#3b82f6"
                radius={[4, 4, 0, 0]}
              />
              <Bar
                dataKey="retrasado"
                name="Retrasado"
                fill="#f87171"
                radius={[4, 4, 0, 0]}
              />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div style={S.card}>
          <h4 style={{ marginBottom: "20px" }}>🥧 Distribución de Estados</h4>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={[
                  { name: "Completado", value: 800 },
                  { name: "En Proceso", value: 300 },
                  { name: "Pendiente", value: 150 },
                ]}
                innerRadius={70}
                outerRadius={100}
                paddingAngle={5}
                dataKey="value"
                stroke="none"
                label={renderCustomizedLabel}
                labelLine={false}
              >
                {COLORS_PIE.map((color, i) => (
                  <Cell key={i} fill={color} />
                ))}
              </Pie>
              <Tooltip />
              <Legend verticalAlign="bottom" />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Tabla de Previsualización */}
      {previewData && (
        <div style={S.card}>
          <div
            style={{
              display: "flex",
              justifyContent: "space-between",
              marginBottom: "20px",
            }}
          >
            <h4 style={{ color: "#1e293b" }}>
              📋 Registros Filtrados ({previewData.total})
            </h4>
            <button
              onClick={() => setPreviewData(null)}
              style={{
                border: "none",
                background: "#f1f5f9",
                color: "#64748b",
                padding: "5px 12px",
                borderRadius: "6px",
                cursor: "pointer",
              }}
            >
              ✕ Cerrar
            </button>
          </div>
          <div style={{ overflowX: "auto" }}>
            <table style={S.table}>
              <thead>
                <tr>
                  {["ID", "Área", "Estado", "SLA", "Días", "Fecha"].map((h) => (
                    <th key={h} style={S.th}>
                      {h}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {previewData.registros.map((row, i) => (
                  <tr key={i}>
                    <td style={S.td}>
                      <code style={{ color: "#6366f1" }}>
                        {row.ID_Solicitud}
                      </code>
                    </td>
                    <td style={S.td}>{row.Area}</td>
                    <td style={S.td}>{row.Estado}</td>
                    <td style={S.td}>
                      <span
                        style={{
                          padding: "4px 10px",
                          borderRadius: "12px",
                          fontSize: "11px",
                          fontWeight: "bold",
                          background:
                            row.SLA === "Cumple" ? "#d1fae5" : "#fee2e2",
                          color: row.SLA === "Cumple" ? "#065f46" : "#991b1b",
                        }}
                      >
                        {row.SLA}
                      </span>
                    </td>
                    <td style={S.td}>{row.Dias}d</td>
                    <td style={S.td}>{row.Fecha}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
