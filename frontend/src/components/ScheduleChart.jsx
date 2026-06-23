import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  LineElement,
  PointElement,
  Tooltip,
  Legend,
} from "chart.js";
import { Chart } from "react-chartjs-2";

ChartJS.register(CategoryScale, LinearScale, BarElement, LineElement, PointElement, Tooltip, Legend);

const fmt = (n) => n.toLocaleString("pl-PL", { maximumFractionDigits: 2 });

export default function ScheduleChart({ rows }) {
  const labels = rows.map((r) => `m${r.month}`);

  const data = {
    labels,
    datasets: [
      {
        type: "bar",
        label: "Kapitał",
        data: rows.map((r) => r.capital),
        backgroundColor: rows.map((r) => r.is_grace ? "rgba(246,173,85,.7)" : "rgba(102,126,234,.75)"),
        stack: "payment",
        order: 2,
      },
      {
        type: "bar",
        label: "Odsetki",
        data: rows.map((r) => r.interest),
        backgroundColor: rows.map((r) => r.is_grace ? "rgba(252,211,77,.7)" : "rgba(237,100,166,.7)"),
        stack: "payment",
        order: 2,
      },
      {
        type: "line",
        label: "Pozostały dług",
        data: rows.map((r) => r.balance),
        borderColor: "#48bb78",
        backgroundColor: "transparent",
        borderWidth: 2,
        pointRadius: rows.length > 60 ? 0 : 2,
        yAxisID: "yBalance",
        order: 1,
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    interaction: { mode: "index", intersect: false },
    plugins: {
      legend: { position: "top" },
      tooltip: {
        callbacks: {
          label: (ctx) => `${ctx.dataset.label}: ${fmt(ctx.parsed.y)} PLN`,
        },
      },
    },
    scales: {
      x: {
        stacked: true,
        ticks: { maxTicksLimit: 24, font: { size: 10 } },
      },
      y: {
        stacked: true,
        title: { display: true, text: "Rata (PLN)" },
      },
      yBalance: {
        position: "right",
        title: { display: true, text: "Dług (PLN)" },
        grid: { drawOnChartArea: false },
      },
    },
  };

  return (
    <div className="card">
      <h2 style={{ fontSize: "1rem", marginBottom: ".75rem", color: "#4a5568" }}>
        Harmonogram spłat
        <span className="badge">karencja = żółty</span>
      </h2>
      <div className="chart-wrap">
        <Chart type="bar" data={data} options={options} />
      </div>
    </div>
  );
}
