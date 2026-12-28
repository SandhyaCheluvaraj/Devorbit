import { useEffect, useRef, useState } from "react";
type Row = Record<string, unknown>;
export default function ForgeChart({
  rows,
  kind,
  columns,
  matrix,
}: {
  rows: Row[];
  kind: string;
  columns: string[];
  matrix?: number[][];
}) {
  const node = useRef<HTMLDivElement>(null);
  const [error, setError] = useState("");
  useEffect(() => {
    let active = true;
    const el = node.current!;
    let clear = () => {};
    setError("");
    import("plotly.js-dist-min")
      .then(async ({ default: plot }) => {
        if (!active) return;
        const values = (k: string) => rows.map((r) => r[k]);
        const [a, b] = columns;
        let traces: object[] = [];
        if (matrix)
          traces = [
            {
              type: "heatmap",
              x: columns,
              y: columns,
              z: matrix,
              zmin: -1,
              zmax: 1,
              colorscale: "RdBu",
            },
          ];
        else if (kind === "control")
          traces = ["value", "center", "lower", "upper"].map((name) => ({
            name,
            x: values("order"),
            y: values(name),
            mode: "lines+markers",
          }));
        else if (kind === "prediction")
          traces = ["actual_yield_pct", "predicted_yield_pct"].map((name) => ({
            name,
            x: values(a),
            y: values(name),
            type: "bar",
          }));
        else if (kind === "histogram" || kind === "box")
          traces = columns.map((k) => ({
            type: kind,
            name: k,
            [kind === "box" ? "y" : "x"]: values(k),
          }));
        else
          traces = [
            {
              x: values(a),
              y: values(b),
              name: b,
              type: kind === "bar" ? "bar" : "scatter",
              mode: kind === "trend" ? "lines+markers" : "markers",
            },
          ];
        clear = () => plot.purge(el);
        await plot.newPlot(
          el,
          traces,
          {
            paper_bgcolor: "transparent",
            plot_bgcolor: "transparent",
            font: { color: "#bdc6d4" },
            colorway: ["#66b5ff", "#e5bd89", "#67d6bb", "#db8095"],
            margin: { t: 38, b: 76, l: 65, r: 20 },
            height: 370,
            xaxis: { gridcolor: "#262d38", automargin: true },
            yaxis: { gridcolor: "#262d38", automargin: true },
            legend: { orientation: "h" },
          },
          { responsive: true, displaylogo: false },
        );
      })
      .catch(() => {
        if (active) setError("Unable to display chart");
      });
    return () => {
      active = false;
      clear();
    };
  }, [rows, kind, columns, matrix]);
  return (
    <div>
      {error}
      <div ref={node} />
    </div>
  );
}
