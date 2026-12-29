import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

export default function ForecastChart({ data }) {
  return (
    <div className="chart-card">
      <h3>Historique vs prévision</h3>
      <ResponsiveContainer width="100%" height={280}>
        <LineChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="label" />
          <YAxis allowDecimals={false} />
          <Tooltip />
          <Legend />
          <Line type="monotone" dataKey="historique" stroke="#0f766e" strokeWidth={2} />
          <Line type="monotone" dataKey="prevision" stroke="#dca565" strokeWidth={2} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
