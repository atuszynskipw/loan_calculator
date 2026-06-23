export default function LoanForm({ params, onChange }) {
  const set = (key) => (e) => onChange({ ...params, [key]: Number(e.target.value) });
  const setStr = (key) => (e) => onChange({ ...params, [key]: e.target.value });

  const graceLocked = params.grace_months === 0;

  return (
    <div className="card">
      <div className="grid-2">
        {/* Kwota kredytu */}
        <div>
          <label>Kwota kredytu (PLN)</label>
          <input type="number" min="1000" max="10000000" step="1000"
            value={params.principal} onChange={set("principal")} />
        </div>

        {/* Liczba miesięcy */}
        <div>
          <label>Okres spłaty — {params.months} mies.</label>
          <input type="range" min="6" max="360" step="6"
            value={params.months} onChange={set("months")} />
          <div className="range-row"><span>6</span><span>360</span></div>
        </div>

        {/* Oprocentowanie */}
        <div>
          <label>Oprocentowanie roczne — {(params.annual_rate * 100).toFixed(2)}%</label>
          <input type="range" min="0" max="0.25" step="0.0025"
            value={params.annual_rate} onChange={set("annual_rate")} />
          <div className="range-row"><span>0%</span><span>25%</span></div>
        </div>

        {/* Karencja — długość */}
        <div>
          <label>Karencja — {params.grace_months} mies.</label>
          <input type="range" min="0" max="36" step="1"
            value={params.grace_months} onChange={set("grace_months")} />
          <div className="range-row"><span>0</span><span>36</span></div>
        </div>
      </div>

      {/* Typ rat + typ karencji */}
      <div className="grid-2" style={{ marginTop: "1rem" }}>
        <div>
          <label>Typ rat</label>
          <div className="toggle-group">
            {[["annuity", "Równe"], ["decreasing", "Malejące"]].map(([v, l]) => (
              <button key={v}
                className={`toggle-btn ${params.installment_type === v ? "active" : ""}`}
                onClick={() => onChange({ ...params, installment_type: v })}>
                {l}
              </button>
            ))}
          </div>
        </div>

        <div>
          <label>Typ karencji</label>
          <select value={params.grace_type} onChange={setStr("grace_type")}
            disabled={graceLocked}>
            <option value="interest_only">Odsetkowa (płacisz odsetki)</option>
            <option value="capitalization">Kapitalizacyjna (brak płatności)</option>
          </select>
          {graceLocked && (
            <div style={{ fontSize: ".75rem", color: "#718096", marginTop: ".2rem" }}>
              Ustaw karencję &gt; 0 aby wybrać typ
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
