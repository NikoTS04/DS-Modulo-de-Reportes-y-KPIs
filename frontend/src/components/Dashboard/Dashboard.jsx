import React, { useState, useEffect } from "react";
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
} from "recharts";

const API_BASE = "http://localhost:8000/api/v1";
const COLORS_PIE = ["#10b981", "#f59e0b", "#3b82f6"];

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
  title: {
    color: "#1e293b",
    marginBottom: "15px",
    fontSize: "16px",
    fontWeight: "600",
  }, // Estilo para títulos visibles
};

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
  const [estadoFilter, setEstadoFilter] = useState("Todos");
  const [fechaInicio, setFechaInicio] = useState("");
  const [fechaFin, setFechaFin] = useState("");
  const [previewData, setPreviewData] = useState(null);
  const [trends, setTrends] = useState([]);
  const [toast, setToast] = useState(null);

  const showToast = (msg, type = "success") => {
    setToast({ msg, type });
    setTimeout(() => setToast(null), 3500);
  };

  useEffect(() => {
    fetch(`${API_BASE}/export/trends`)
      .then((res) => res.json())
      .then((data) => setTrends(data))
      .catch((e) => console.error(e));
  }, []);

  const handleDownload = async (format) => {
    try {
      const params = new URLSearchParams({
        area: areaFilter,
        estado: estadoFilter,
      });
      if (fechaInicio) params.append("fecha_inicio", fechaInicio);
      if (fechaFin) params.append("fecha_fin", fechaFin);
      const res = await fetch(
        `${API_BASE}/export/${format}?${params.toString()}`,
      );
      const blob = await res.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `Reporte_G8.${format === "excel" ? "xlsx" : "csv"}`;
      a.click();
      showToast(`✅ Reporte descargado`);
    } catch (e) {
      console.error(e);
      showToast("❌ Error en servidor", "error");
    }
  };

  const handlePreview = async () => {
    try {
      const params = new URLSearchParams({
        area: areaFilter,
        estado: estadoFilter,
      });
      if (fechaInicio) params.append("fecha_inicio", fechaInicio);
      if (fechaFin) params.append("fecha_fin", fechaFin);
      const res = await fetch(`${API_BASE}/export/data?${params.toString()}`);
      const json = await res.json();
      setPreviewData(json);
      showToast(`📋 Datos actualizados`);
    } catch (e) {
      console.error(e);
      showToast("❌ Error al cargar", "error");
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

      <div
        style={{
          background: "#fee2e2",
          color: "#b91c1c",
          padding: "10px",
          borderRadius: "8px",
          marginBottom: "20px",
          fontSize: "12px",
          fontWeight: "bold",
          border: "1px solid #f87171",
        }}
      >
        ⚠️ ALERTA: Tienes solicitudes críticas con SLA próximo a vencer en 24
        horas.
      </div>

      <div style={S.toolbar}>
        <div
          style={{
            display: "flex",
            gap: "10px",
            flexWrap: "wrap",
            alignItems: "center",
          }}
        >
          <label
            style={{ fontSize: "11px", color: "#64748b", fontWeight: "bold" }}
          >
            DESDE:
          </label>
          <input
            type="date"
            style={S.input}
            value={fechaInicio}
            onChange={(e) => setFechaInicio(e.target.value)}
          />
          <label
            style={{ fontSize: "11px", color: "#64748b", fontWeight: "bold" }}
          >
            HASTA:
          </label>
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
          </select>
          <select
            style={S.input}
            value={estadoFilter}
            onChange={(e) => setEstadoFilter(e.target.value)}
          >
            <option value="Todos">Todos los Estados</option>
            <option value="Pendiente">Pendiente</option>
            <option value="Completado">Completado</option>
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
            style={{ ...S.btnBlue, background: "#10b981" }}
          >
            Excel
          </button>
          <button
            onClick={() => handleDownload("csv")}
            style={{ ...S.btnBlue, background: "#8b5cf6" }}
          >
            CSV
          </button>
        </div>
      </div>

      <div style={S.kpiGrid}>
        <KPICard
          title="Pendientes"
          value="45"
          icon="⏳"
          accent="#f59e0b"
          alert
        />
        <KPICard
          title="Cumplimiento SLA"
          value="82%"
          icon="✅"
          accent="#10b981"
        />
        <KPICard title="TAT Promedio" value="4.2d" icon="⏱" accent="#8b5cf6" />
        <KPICard
          title="Total Solicitudes"
          value="1,245"
          icon="📋"
          accent="#3b82f6"
        />
      </div>

      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(450px, 1fr))",
          gap: "24px",
        }}
      >
        <div style={S.card}>
          <h4 style={S.title}>
            📈 Evolución del Volumen (Recibidas vs Atendidas)
          </h4>
          <ResponsiveContainer width="100%" height={250}>
            <LineChart data={trends}>
              <CartesianGrid
                strokeDasharray="3 3"
                vertical={false}
                stroke="#f1f5f9"
              />
              <XAxis dataKey="mes" tick={{ fill: "#64748b" }} />
              <YAxis tick={{ fill: "#64748b" }} />
              <Tooltip />
              <Legend />
              <Line
                type="monotone"
                dataKey="recibidas"
                stroke="#3b82f6"
                name="Recibidas"
                strokeWidth={3}
              />
              <Line
                type="monotone"
                dataKey="atendidas"
                stroke="#10b981"
                name="Atendidas"
                strokeWidth={3}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>

        <div style={S.card}>
          <h4 style={S.title}>🥧 Distribución de Estados</h4>
          <ResponsiveContainer width="100%" height={250}>
            <PieChart>
              <Pie
                data={[
                  { name: "Completado", value: 800 },
                  { name: "Proceso", value: 300 },
                  { name: "Crítico", value: 150 },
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
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div style={S.card}>
        <h4 style={S.title}>👥 Rendimiento por Colaborador</h4>
        <table style={S.table}>
          <thead>
            <tr>
              <th style={S.th}>Colaborador</th>
              <th style={S.th}>Resueltos</th>
              <th style={S.th}>Eficiencia</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td style={S.td}>Ana Torres</td>
              <td style={S.td}>45</td>
              <td style={S.td}>94%</td>
            </tr>
            <tr>
              <td style={S.td}>Juan Pérez</td>
              <td style={S.td}>38</td>
              <td style={S.td}>88%</td>
            </tr>
          </tbody>
        </table>
      </div>

      {previewData && (
        <div style={S.card}>
          <h4 style={S.title}>🚨 Listado Crítico (Antigüedad)</h4>
          <div style={{ overflowX: "auto" }}>
            <table style={S.table}>
              <thead>
                <tr>
                  {["ID", "Área", "Días", "Estado", "Responsable"].map((h) => (
                    <th key={h} style={S.th}>
                      {h}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {previewData.registros
                  .sort((a, b) => b.Dias - a.Dias)
                  .map((row, i) => (
                    <tr key={i}>
                      <td style={S.td}>
                        <code>{row.ID_Solicitud}</code>
                      </td>
                      <td style={S.td}>{row.Area}</td>
                      <td
                        style={{
                          ...S.td,
                          color: row.Dias > 10 ? "red" : "#334155",
                          fontWeight: row.Dias > 10 ? "bold" : "normal",
                        }}
                      >
                        {row.Dias}d
                      </td>
                      <td style={S.td}>{row.Estado}</td>
                      <td style={S.td}>{row.Responsable}</td>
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
