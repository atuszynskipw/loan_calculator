import { useState, useEffect, useCallback, useRef } from "react";
import LoanForm from "./components/LoanForm";
import ScheduleChart from "./components/ScheduleChart";
import ScheduleTable from "./components/ScheduleTable";

const fmt = (n) => n.toLocaleString("pl-PL", { minimumFractionDigits: 2, maximumFractionDigits: 2 });

const DEFAULTS = {
  principal: 300_000,
  annual_rate: 0.075,
  months: 240,
  grace_months: 0,
  grace_type: "interest_only",
  installment_type: "annuity",
};

async function fetchSchedule(params) {
  const body = { ...params };
  if (body.grace_months === 0) body.grace_type = "none";
  const res = await fetch("/schedule", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail ?? "Błąd serwera");
  }
  return res.json();
}

export default function App() {
  const [params, setParams] = useState(DEFAULTS);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const debounceRef = useRef(null);

  const load = useCallback((p) => {
    clearTimeout(debounceRef.current);
    debounceRef.current = setTimeout(async () => {
      setLoading(true);
      setError(null);
      try {
        const data = await fetchSchedule(p);
        setResult(data);
      } catch (e) {
        setError(e.message);
      } finally {
        setLoading(false);
      }
    }, 220);
  }, []);

  useEffect(() => { load(params); }, [params, load]);

  return (
    <>
      <h1>Kalkulator rat kredytu</h1>

      <LoanForm params={params} onChange={(p) => { setParams(p); }} />

      {error && <div className="error">{error}</div>}

      {result && (
        <>
          <div className="card">
            <div className="summary">
              <div className="summary-item">
                <div className="val">{fmt(result.total_payment)} PLN</div>
                <div className="lbl">Łączna suma spłat</div>
              </div>
              <div className="summary-item">
                <div className="val">{fmt(result.total_capital)} PLN</div>
                <div className="lbl">Spłacony kapitał</div>
              </div>
              <div className="summary-item">
                <div className="val">{fmt(result.total_interest)} PLN</div>
                <div className="lbl">Łączne odsetki</div>
              </div>
            </div>
          </div>

          <ScheduleChart rows={result.rows} />
          <ScheduleTable rows={result.rows} />
        </>
      )}

      {loading && !result && <div className="spinner">Ładowanie…</div>}
    </>
  );
}
