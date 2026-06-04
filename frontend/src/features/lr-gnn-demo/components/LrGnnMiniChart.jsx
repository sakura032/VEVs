function buildPolylinePoints(points, width, height, padding) {
  if (points.length === 0) {
    return "";
  }
  const values = points.map((point) => Number(point.value));
  const minValue = Math.min(...values);
  const maxValue = Math.max(...values);
  const valueSpan = maxValue - minValue || 1;
  const xSpan = Math.max(points.length - 1, 1);

  return points
    .map((point, index) => {
      const x = padding + ((width - padding * 2) * index) / xSpan;
      const y =
        height -
        padding -
        ((height - padding * 2) * (Number(point.value) - minValue)) / valueSpan;
      return `${x},${y}`;
    })
    .join(" ");
}

export default function LrGnnMiniChart({
  title,
  subtitle,
  points,
  stroke = "var(--accent-blue)",
  valueFormatter = (value) => value.toFixed(3),
}) {
  if (!points.length) {
    return null;
  }

  const width = 320;
  const height = 150;
  const padding = 14;
  const latest = points[points.length - 1];
  const best = points.reduce((currentBest, point) =>
    Number(point.value) > Number(currentBest.value) ? point : currentBest,
  );
  const minValue = Math.min(...points.map((point) => Number(point.value)));

  return (
    <article className="lr-gnn-chart-card">
      <header className="lr-gnn-chart-card__header">
        <div>
          <h3 className="lr-gnn-chart-card__title">{title}</h3>
          {subtitle ? <p className="lr-gnn-chart-card__subtitle">{subtitle}</p> : null}
        </div>
        <div className="lr-gnn-chart-card__summary">
          <span>最新值 {valueFormatter(Number(latest.value))}</span>
          <span>最佳轮次 {best.epoch}</span>
        </div>
      </header>
      <svg
        className="lr-gnn-chart-card__plot"
        viewBox={`0 0 ${width} ${height}`}
        role="img"
        aria-label={`${title} 曲线图`}
      >
        <line
          x1={padding}
          x2={width - padding}
          y1={padding}
          y2={padding}
          className="lr-gnn-chart-card__gridline"
        />
        <line
          x1={padding}
          x2={width - padding}
          y1={height / 2}
          y2={height / 2}
          className="lr-gnn-chart-card__gridline"
        />
        <line
          x1={padding}
          x2={width - padding}
          y1={height - padding}
          y2={height - padding}
          className="lr-gnn-chart-card__axis"
        />
        <polyline
          fill="none"
          stroke={stroke}
          strokeWidth="3"
          strokeLinejoin="round"
          strokeLinecap="round"
          points={buildPolylinePoints(points, width, height, padding)}
        />
        <circle
          cx={padding + ((width - padding * 2) * (points.length - 1)) / Math.max(points.length - 1, 1)}
          cy={
            height -
            padding -
            ((height - padding * 2) * (Number(latest.value) - minValue)) /
              (Math.max(...points.map((point) => Number(point.value))) - minValue || 1)
          }
          r="4.5"
          fill={stroke}
          className="lr-gnn-chart-card__point"
        />
      </svg>
    </article>
  );
}
