import { useEffect, useRef } from 'react';
import { BarController, BarElement, CategoryScale, Chart, Legend, LinearScale, Tooltip } from 'chart.js';

// Load only the parts of Chart.js that a bar chart needs.
Chart.register(BarController, BarElement, CategoryScale, Legend, LinearScale, Tooltip);
Chart.defaults.font.family = 'system-ui, "Segoe UI", Ubuntu, Roboto, sans-serif';

const TEXT = '#1b2a20';
const MUTED = '#55645a';
const GRID = '#e3e8e1';

// A small Chart.js plugin that writes each value at the end of its bar.
const valueLabels = {
  id: 'valueLabels',
  afterDatasetsDraw(chart) {
    const { ctx } = chart;
    ctx.save();
    ctx.fillStyle = TEXT;
    ctx.font = `600 13px ${Chart.defaults.font.family}`;
    ctx.textBaseline = 'middle';
    chart.data.datasets.forEach((dataset, index) => {
      if (!chart.isDatasetVisible(index)) return;
      chart.getDatasetMeta(index).data.forEach((bar, position) => {
        ctx.fillText(dataset.data[position], bar.x + 6, bar.y);
      });
    });
    ctx.restore();
  },
};

// series: [{ label, color, values }]. summary describes the chart in words
// for people who cannot see it.
export default function BarChart({ labels, series, summary }) {
  const canvasRef = useRef(null);

  useEffect(() => {
    const chart = new Chart(canvasRef.current, {
      type: 'bar',
      data: {
        labels,
        datasets: series.map(({ label, color, values }) => ({
          label,
          data: values,
          backgroundColor: color,
          borderRadius: 4,
          maxBarThickness: 22,
        })),
      },
      options: {
        indexAxis: 'y', // horizontal bars leave room for long disease names
        maintainAspectRatio: false,
        animation: false,
        layout: { padding: { right: 28 } },
        scales: {
          x: { beginAtZero: true, ticks: { precision: 0, color: MUTED }, grid: { color: GRID }, border: { display: false } },
          y: { ticks: { color: TEXT }, grid: { display: false } },
        },
        plugins: {
          legend: { display: series.length > 1, align: 'start', labels: { color: TEXT, boxWidth: 14, boxHeight: 14 } },
        },
      },
      plugins: [valueLabels],
    });
    return () => chart.destroy(); // Chart.js must release the canvas
  }, [labels, series]);

  // The height grows with the number of bars.
  const size = labels.length * series.length > 4 ? 'chart chart-tall' : 'chart';
  return (
    <div className={size}>
      <canvas ref={canvasRef} role="img" aria-label={summary} />
    </div>
  );
}
