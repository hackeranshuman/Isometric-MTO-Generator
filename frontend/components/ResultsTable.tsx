"use client";

import { useMemo, useState } from "react";
import { LineItem } from "@/lib/api";

interface Props {
  items: LineItem[];
}

const CATEGORIES = ["all", "pipe", "fitting", "valve", "flange", "gasket", "bolt_set", "support", "instrument", "other"];

export default function ResultsTable({ items }: Props) {
  const [filter, setFilter] = useState("all");
  const [sortKey, setSortKey] = useState<keyof LineItem>("item_number");
  const [sortAsc, setSortAsc] = useState(true);
  const [search, setSearch] = useState("");

  const filtered = useMemo(() => {
    let result = [...items];

    if (filter !== "all") {
      result = result.filter((item) => item.category === filter);
    }

    if (search) {
      const q = search.toLowerCase();
      result = result.filter(
        (item) =>
          item.description.toLowerCase().includes(q) ||
          item.category.toLowerCase().includes(q) ||
          (item.size?.toLowerCase().includes(q) ?? false)
      );
    }

    result.sort((a, b) => {
      const aVal = a[sortKey];
      const bVal = b[sortKey];
      if (aVal == null) return 1;
      if (bVal == null) return -1;
      if (aVal < bVal) return sortAsc ? -1 : 1;
      if (aVal > bVal) return sortAsc ? 1 : -1;
      return 0;
    });

    return result;
  }, [items, filter, search, sortKey, sortAsc]);

  const toggleSort = (key: keyof LineItem) => {
    if (sortKey === key) {
      setSortAsc(!sortAsc);
    } else {
      setSortKey(key);
      setSortAsc(true);
    }
  };

  return (
    <div className="results-table fade-in">
      <div className="table-controls">
        <input
          type="text"
          placeholder="Search items..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="search-input"
        />
        <select
          value={filter}
          onChange={(e) => setFilter(e.target.value)}
          className="filter-select"
        >
          {CATEGORIES.map((cat) => (
            <option key={cat} value={cat}>
              {cat === "all" ? "All Categories" : cat.replace("_", " ")}
            </option>
          ))}
        </select>
        <span className="item-count">{filtered.length} items</span>
      </div>

      <div className="table-scroll">
        <table>
          <thead>
            <tr>
              <th onClick={() => toggleSort("item_number")}>#</th>
              <th onClick={() => toggleSort("description")}>Description</th>
              <th onClick={() => toggleSort("category")}>Category</th>
              <th onClick={() => toggleSort("size")}>Size</th>
              <th onClick={() => toggleSort("rating")}>Rating</th>
              <th onClick={() => toggleSort("quantity")}>Qty</th>
              <th>Unit</th>
              <th onClick={() => toggleSort("length_m")}>Length (m)</th>
            </tr>
          </thead>
          <tbody>
            {filtered.map((item) => (
              <tr key={item.item_number}>
                <td className="mono">{item.item_number}</td>
                <td>{item.description}</td>
                <td>
                  <span className={`badge badge-${item.category}`}>
                    {item.category.replace("_", " ")}
                  </span>
                </td>
                <td>{item.size || "—"}</td>
                <td>{item.rating || "—"}</td>
                <td className="mono">{item.quantity}</td>
                <td>{item.unit}</td>
                <td className="mono">{item.length_m ?? "—"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <style jsx>{`
        .results-table {
          width: 100%;
        }
        .table-controls {
          display: flex;
          gap: 0.75rem;
          align-items: center;
          margin-bottom: 1rem;
          flex-wrap: wrap;
        }
        .search-input,
        .filter-select {
          padding: 0.5rem 0.75rem;
          border-radius: var(--radius);
          border: 1px solid var(--color-border);
          background: var(--color-surface-elevated);
          color: var(--color-text);
          font-size: 0.875rem;
        }
        .search-input {
          flex: 1;
          min-width: 200px;
        }
        .item-count {
          font-size: 0.8125rem;
          color: var(--color-text-muted);
          margin-left: auto;
        }
        .table-scroll {
          overflow-x: auto;
          border: 1px solid var(--color-border);
          border-radius: var(--radius);
        }
        table {
          width: 100%;
          border-collapse: collapse;
          font-size: 0.875rem;
        }
        th {
          text-align: left;
          padding: 0.75rem 1rem;
          background: var(--color-surface-elevated);
          color: var(--color-text-muted);
          font-size: 0.75rem;
          text-transform: uppercase;
          letter-spacing: 0.03em;
          cursor: pointer;
          user-select: none;
          white-space: nowrap;
          border-bottom: 1px solid var(--color-border);
        }
        th:hover {
          color: var(--color-text);
        }
        td {
          padding: 0.625rem 1rem;
          border-bottom: 1px solid var(--color-border);
        }
        tr:last-child td {
          border-bottom: none;
        }
        tr:hover td {
          background: var(--color-surface-elevated);
        }
        .mono {
          font-family: var(--font-mono);
          font-size: 0.8125rem;
        }
      `}</style>
    </div>
  );
}
