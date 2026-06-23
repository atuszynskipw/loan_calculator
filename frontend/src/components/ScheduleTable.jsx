const fmt = (n) =>
  n.toLocaleString("pl-PL", { minimumFractionDigits: 2, maximumFractionDigits: 2 });

export default function ScheduleTable({ rows }) {
  return (
    <div className="card" style={{ overflowX: "auto" }}>
      <h2 style={{ fontSize: "1rem", marginBottom: ".75rem", color: "#4a5568" }}>Tabela rat</h2>
      <table>
        <thead>
          <tr>
            <th>Mies.</th>
            <th>Rata</th>
            <th>Kapitał</th>
            <th>Odsetki</th>
            <th>Pozostało</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.month} className={r.is_grace ? "grace" : ""}>
              <td>{r.month}{r.is_grace && <span className="badge">K</span>}</td>
              <td>{fmt(r.payment)}</td>
              <td>{fmt(r.capital)}</td>
              <td>{fmt(r.interest)}</td>
              <td>{fmt(r.balance)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
