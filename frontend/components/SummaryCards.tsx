import { MTOSummary } from "@/lib/api";

interface Props {
  summary: MTOSummary;
}

export default function SummaryCards({ summary }: Props) {
  const cards = [
    { label: "Total Items", value: summary.total_items, unit: "" },
    { label: "Pipe Length", value: summary.total_pipe_length_m.toFixed(1), unit: "m" },
    { label: "Fittings", value: summary.fitting_count, unit: "" },
    { label: "Valves", value: summary.valve_count, unit: "" },
    { label: "Flanges", value: summary.flange_count, unit: "" },
    { label: "Supports", value: summary.support_count, unit: "" },
  ];

  return (
    <div className="summary-grid fade-in">
      {cards.map((card) => (
        <div key={card.label} className="summary-card card">
          <span className="summary-label">{card.label}</span>
          <span className="summary-value">
            {card.value}
            {card.unit && <span className="summary-unit">{card.unit}</span>}
          </span>
        </div>
      ))}

      <style jsx>{`
        .summary-grid {
          display: grid;
          grid-template-columns: repeat(auto-fill, minmax(160px, 1fr));
          gap: 1rem;
        }
        .summary-card {
          display: flex;
          flex-direction: column;
          gap: 0.5rem;
          padding: 1.25rem;
        }
        .summary-label {
          font-size: 0.75rem;
          color: var(--color-text-muted);
          text-transform: uppercase;
          letter-spacing: 0.03em;
        }
        .summary-value {
          font-size: 1.75rem;
          font-weight: 700;
          font-family: var(--font-mono);
          color: var(--color-accent);
        }
        .summary-unit {
          font-size: 0.875rem;
          color: var(--color-text-muted);
          margin-left: 0.25rem;
        }
      `}</style>
    </div>
  );
}
