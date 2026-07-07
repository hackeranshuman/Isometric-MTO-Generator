import { ProjectInfo as ProjectInfoType } from "@/lib/api";

interface Props {
  info: ProjectInfoType;
}

const FIELDS: { key: keyof ProjectInfoType; label: string }[] = [
  { key: "project_name", label: "Project" },
  { key: "drawing_number", label: "Drawing #" },
  { key: "line_number", label: "Line #" },
  { key: "revision", label: "Revision" },
  { key: "material_spec", label: "Material Spec" },
  { key: "design_pressure", label: "Design Pressure" },
  { key: "design_temperature", label: "Design Temperature" },
];

export default function ProjectInfo({ info }: Props) {
  const visible = FIELDS.filter((f) => info[f.key]);

  if (visible.length === 0) return null;

  return (
    <div className="card project-info fade-in">
      <h3 className="section-title">Project Information</h3>
      <div className="info-grid">
        {visible.map(({ key, label }) => (
          <div key={key} className="info-item">
            <span className="info-label">{label}</span>
            <span className="info-value">{info[key]}</span>
          </div>
        ))}
      </div>

      <style jsx>{`
        .section-title {
          font-size: 0.875rem;
          font-weight: 600;
          text-transform: uppercase;
          letter-spacing: 0.05em;
          color: var(--color-text-muted);
          margin-bottom: 1rem;
        }
        .info-grid {
          display: grid;
          grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
          gap: 1rem;
        }
        .info-item {
          display: flex;
          flex-direction: column;
          gap: 0.25rem;
        }
        .info-label {
          font-size: 0.75rem;
          color: var(--color-text-muted);
          text-transform: uppercase;
          letter-spacing: 0.03em;
        }
        .info-value {
          font-size: 0.9375rem;
          font-weight: 500;
        }
      `}</style>
    </div>
  );
}
