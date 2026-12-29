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

export default function MovementsChart({ data }) {
  return (
    <div className="chart-card">
      <h3>Entrées / sorties</h3>
      <ResponsiveContainer width="100%" height={280}>
        <LineChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="date" />
          <YAxis allowDecimals={false} />
          <Tooltip />
          <Legend />
          <Line type="monotone" dataKey="entrees" stroke="#0f766e" strokeWidth={2} />
          <Line type="monotone" dataKey="sorties" stroke="#dca565" strokeWidth={2} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
