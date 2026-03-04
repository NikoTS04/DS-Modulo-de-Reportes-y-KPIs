import React, { useState, useEffect, useCallback } from "react";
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
  Cell as ReCell,
} from "recharts";

const API_BASE = "http://localhost:8000/api/v1";
const COLORS_PIE = ["#10b981", "#f59e0b", "#ef4444", "#3b82f6"];

const S = {
  container: {
    padding: "20px",
    backgroundColor: "#f1f5f9",
    minHeight: "100vh",
  },
  toolbar: {
    background: "white",
    borderRadius: "12px",
    padding: "20px",
    boxShadow: "0 2px 8px rgba(0,0,0,0.05)",
    display: "flex",
    justifyContent: "space-between",
    flexWrap: "wrap",
    gap: "15px",
    marginBottom: "25px",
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
    boxShadow: "0 1px 3px rgba(0,0,0,0.1)",
    marginBottom: "25px",
  },
  table: { width: "100%", borderCollapse: "collapse", fontSize: "13px" },
  th: {
    background: "#f8fafc",
    padding: "12px",
    textAlign: "left",
    color: "#64748b",
    textTransform: "uppercase",
    fontSize: "11px",
    borderBottom: "1px solid #e2e8f0",
  },
  td: { padding: "12px", borderBottom: "1px solid #f1f5f9", color: "#1e293b" },
  title: {
    color: "#1e293b",
    marginBottom: "15px",
    fontSize: "16px",
    fontWeight: "700",
  },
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

// FIX: Se quita el export para cumplir con react-refresh/only-export-components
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
      fontSize="11"
      fontWeight="bold"
    >
      {`${(percent * 100).toFixed(0)}%`}
    </text>
  );
};

export default function Dashboard() {
  const [area, setArea] = useState("Todas");
  const [estado, setEstado] = useState("Todos");
  const [inicio, setInicio] = useState("");
  const [fin, setFin] = useState("");
  const [previewData, setPreviewData] = useState(null);
  const [trends, setTrends] = useState([]);
  const [toast, setToast] = useState(null);

  const showToast = useCallback((msg, type = "success") => {
    setToast({ msg, type });
    setTimeout(() => setToast(null), 3500);
  }, []);

  // 1. fetchDashboardData envuelto en useCallback para estabilidad
  const fetchDashboardData = useCallback(async () => {
    try {
      const p = new URLSearchParams({ area, estado, inicio, fin });
      const [resData, resTrends] = await Promise.all([
        fetch(`${API_BASE}/export/data?${p.toString()}`),
        fetch(`${API_BASE}/export/trends`),
      ]);

      const dataJson = await resData.json();
      const trendsJson = await resTrends.json();

      setPreviewData(dataJson);
      setTrends(trendsJson);
    } catch (err) {
      console.error("Error en Dashboard:", err);
      showToast("❌ Error al conectar con el servidor", "error");
    }
  }, [area, estado, inicio, fin, showToast]);

  // 2. FIX Definitivo: useEffect asíncrono para evitar cascading renders (Linter Error)
  useEffect(() => {
    const initFetch = async () => {
      await fetchDashboardData();
    };
    initFetch();
  }, [fetchDashboardData]);

  const handleDownload = async (format) => {
    const p = new URLSearchParams({ area, estado, inicio, fin });
    window.location.href = `${API_BASE}/export/${format}?${p.toString()}`;
    showToast(`✅ Descargando reporte ${format.toUpperCase()}`);
  };

  return (
    <div style={S.container}>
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
          padding: "12px",
          borderRadius: "10px",
          marginBottom: "20px",
          fontSize: "13px",
          fontWeight: "bold",
          border: "1px solid #f87171",
        }}
      >
        ⚠️ ALERTA SLA: 4 solicitudes críticas próximas a vencer en menos de 24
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
            value={inicio}
            onChange={(e) => setInicio(e.target.value)}
          />
          <label
            style={{ fontSize: "11px", color: "#64748b", fontWeight: "bold" }}
          >
            HASTA:
          </label>
          <input
            type="date"
            style={S.input}
            value={fin}
            onChange={(e) => setFin(e.target.value)}
          />
          <select
            style={S.input}
            value={area}
            onChange={(e) => setArea(e.target.value)}
          >
            <option value="Todas">Todas las Áreas</option>
            <option value="Académico">Académico</option>
            <option value="Certificados">Certificados</option>
          </select>
          <select
            style={S.input}
            value={estado}
            onChange={(e) => setEstado(e.target.value)}
          >
            <option value="Todos">Todos los Estados</option>
            <option value="Pendiente">Pendiente</option>
            <option value="Completado">Completado</option>
          </select>
          <button style={S.btnBlue} onClick={fetchDashboardData}>
            Filtrar
          </button>
        </div>
        <div style={{ display: "flex", gap: "8px" }}>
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
        <div
          style={{
            background: "white",
            borderRadius: "12px",
            padding: "20px",
            borderTop: "5px solid #f59e0b",
          }}
        >
          <p style={{ fontSize: "11px", fontWeight: "bold", color: "#94a3b8" }}>
            PENDIENTES (HU5)
          </p>
          <p style={{ fontSize: "28px", fontWeight: "800", color: "#f59e0b" }}>
            48
          </p>
        </div>
        <KPICard title="SLA CUMPLIDO" value="82%" icon="✅" accent="#10b981" />
        <KPICard title="TAT PROMEDIO" value="4.2d" icon="⏱" accent="#8b5cf6" />
        <KPICard title="TOTAL MES" value="245" icon="📋" accent="#3b82f6" />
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
            📈 Evolución del Servicio (Recibidas vs Atendidas)
          </h4>
          <ResponsiveContainer width="100%" height={250}>
            <LineChart data={trends}>
              <CartesianGrid
                strokeDasharray="3 3"
                vertical={false}
                stroke="#f1f5f9"
              />
              <XAxis dataKey="mes" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Line
                type="monotone"
                dataKey="recibidas"
                stroke="#3b82f6"
                strokeWidth={3}
                name="Recibidas"
              />
              <Line
                type="monotone"
                dataKey="atendidas"
                stroke="#10b981"
                strokeWidth={3}
                name="Atendidas"
              />
            </LineChart>
          </ResponsiveContainer>
        </div>

        {/* HU2: Análisis de SLA (Gráfico Circular) */}
        <div style={S.card}>
          <h4 style={S.title}>🥧 Análisis de SLA (A tiempo vs Vencido)</h4>
          <ResponsiveContainer width="100%" height={250}>
            <PieChart>
              <Pie
                data={[
                  { name: "A tiempo", value: 82 },
                  { name: "Vencido", value: 18 },
                ]}
                innerRadius={70}
                outerRadius={95}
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

      {/* HU4: Cuellos de Botella */}
      <div style={S.card}>
        <h4 style={S.title}>⏱ Cuellos de Botella por Etapa (Promedio Días)</h4>
        <ResponsiveContainer width="100%" height={250}>
          <BarChart
            layout="vertical"
            data={[
              { n: "Validación", t: 8.5 },
              { n: "Firma", t: 4.2 },
              { n: "Cierre", t: 1.2 },
            ]}
          >
            <XAxis type="number" />
            <YAxis dataKey="n" type="category" width={80} />
            <Tooltip />
            <Bar dataKey="t" radius={[0, 4, 4, 0]}>
              {[{ t: 8.5 }, { t: 4.2 }, { t: 1.2 }].map((entry, index) => (
                <ReCell
                  key={index}
                  fill={entry.t > 6 ? "#ef4444" : "#3b82f6"}
                />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>

      <div style={S.card}>
        <h4 style={S.title}>
          👥 Rendimiento del Personal Administrativo (HU9)
        </h4>
        <table style={S.table}>
          <thead>
            <tr>
              <th style={S.th}>Nombre</th>
              <th style={S.th}>Asignadas</th>
              <th style={S.th}>Cerradas</th>
              <th style={S.th}>Promedio TAT</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td style={S.td}>Torres, Ana</td>
              <td style={S.td}>45</td>
              <td style={S.td}>40</td>
              <td style={S.td}>2.4d</td>
            </tr>
            <tr>
              <td style={S.td}>Pérez, Juan</td>
              <td style={S.td}>32</td>
              <td style={S.td}>28</td>
              <td style={S.td}>3.1d</td>
            </tr>
          </tbody>
        </table>
      </div>

      {previewData && (
        <div style={S.card}>
          <h4 style={S.title}>🚨 Top 10 Trámites Críticos (HU7)</h4>
          <div style={{ overflowX: "auto" }}>
            <table style={S.table}>
              <thead>
                <tr>
                  {["ID", "Tipo", "Días", "Estado", "Alumno"].map((h) => (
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
                        <code>{row.ID}</code>
                      </td>
                      <td style={S.td}>{row.Tipo}</td>
                      <td
                        style={{
                          ...S.td,
                          color: row.Dias > 15 ? "red" : "#1e293b",
                          fontWeight: row.Dias > 15 ? "bold" : "normal",
                        }}
                      >
                        {row.Dias}d
                      </td>
                      <td style={S.td}>{row.Estado}</td>
                      <td style={S.td}>{row.Alumno}</td>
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
