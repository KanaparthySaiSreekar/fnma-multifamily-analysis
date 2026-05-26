/* FNMA Multifamily dashboard — 5 Recharts views fed by ../data/view{1..5}.json
   Serve this directory over HTTP (browser blocks fetch() from file://):
       python -m http.server 8000     # from project root
       open http://localhost:8000/out/dashboard/
*/
const {
  LineChart, BarChart, Line, Bar, XAxis, YAxis, CartesianGrid,
  Tooltip, Legend, ResponsiveContainer, ReferenceLine, Cell,
} = Recharts;

const PALETTE = {
  Overall: "#4b5563",
  Atlanta: "#2563eb",
  Miami: "#dc2626",
  Indianapolis: "#059669",
  "Salt Lake City": "#d97706",
};
const MSAS = ["Overall", "Atlanta", "Miami", "Indianapolis", "Salt Lake City"];
const FOCUS = MSAS.slice(1);

function useFetch(url) {
  const [state, setState] = React.useState({ data: null, err: null });
  React.useEffect(() => {
    let cancelled = false;
    fetch(url)
      .then((r) => { if (!r.ok) throw new Error(`HTTP ${r.status}`); return r.json(); })
      .then((d) => { if (!cancelled) setState({ data: d, err: null }); })
      .catch((e) => { if (!cancelled) setState({ data: null, err: e.message }); });
    return () => { cancelled = true; };
  }, [url]);
  return state;
}

function Card({ title, question, children, commentary }) {
  return (
    <div className="card">
      <h2>{title}</h2>
      {question && <p className="q">{question}</p>}
      {children}
      {commentary && <div className="commentary" style={{ marginTop: 14 }}>{commentary}</div>}
    </div>
  );
}

function Loading() { return <div className="loading">Loading…</div>; }
function Err({ msg }) { return <div className="err">Failed to load: {msg}. Did you serve over HTTP and run the notebook to generate the JSONs?</div>; }

/* ---------- View 1: Loan Growth ---------- */
function View1() {
  const { data, err } = useFetch("../data/view1.json");
  if (err) return <Err msg={err} />;
  if (!data) return <Loading />;

  // Flatten annual_upb_billions to one row per year with one col per scope
  const allYears = Array.from(new Set(
    Object.values(data.annual_upb_billions).flat().map(r => r.year)
  )).sort();
  const series = allYears.map(y => {
    const row = { year: y };
    for (const scope of Object.keys(data.annual_upb_billions)) {
      const p = data.annual_upb_billions[scope].find(r => r.year === y);
      row[scope] = p ? p.upb_b : 0;
    }
    return row;
  });
  const cagrRows = data.cagr_table;

  return (
    <Card
      title="View 1 — Loan Growth (Origination UPB CAGR)"
      question="Has post-pandemic origination growth kept up with the pre-COVID baseline in our focus markets?"
      commentary={
        <span>Pre-pandemic CAGR (2017→19) is the benchmark for normal expansion. Markets running materially below it are decelerating — compete harder for fewer loans. Markets running above pre-COVID need a sharper look at View 4 (DSCR) to check whether growth is being driven by softer underwriting.</span>
      }
    >
      <ResponsiveContainer width="100%" height={320}>
        <LineChart data={series} margin={{ top: 10, right: 20, left: 0, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
          <XAxis dataKey="year" />
          <YAxis label={{ value: "Origination UPB ($B)", angle: -90, position: "insideLeft" }} />
          <Tooltip formatter={(v) => `$${v.toFixed(2)}B`} />
          <Legend />
          {MSAS.filter(s => s in data.annual_upb_billions).map(s => (
            <Line key={s} type="monotone" dataKey={s} stroke={PALETTE[s]}
                  strokeWidth={s === "Overall" ? 2.5 : 1.8}
                  strokeDasharray={s === "Overall" ? "5 3" : "0"}
                  dot={{ r: 3 }} />
          ))}
        </LineChart>
      </ResponsiveContainer>

      <table>
        <thead>
          <tr>
            <th>Scope</th><th>2017 UPB</th><th>2019 UPB</th><th>2024 UPB</th><th>2025 UPB</th>
            <th>Pre-pandemic CAGR</th><th>Last-2yr CAGR</th><th>Delta</th>
          </tr>
        </thead>
        <tbody>
          {cagrRows.map(r => (
            <tr key={r.Scope}>
              <td>{r.Scope}</td>
              <td>${(r["2017 UPB"] || 0).toFixed(2)}B</td>
              <td>${(r["2019 UPB"] || 0).toFixed(2)}B</td>
              <td>${(r["2024 UPB"] || 0).toFixed(2)}B</td>
              <td>${(r["2025 UPB"] || 0).toFixed(2)}B</td>
              <td>{r["Pre-pandemic CAGR (2017→19)"] == null ? "—" : (r["Pre-pandemic CAGR (2017→19)"]*100).toFixed(1)+"%"}</td>
              <td>{r["Last-2yr CAGR (2024→25)"] == null ? "—" : (r["Last-2yr CAGR (2024→25)"]*100).toFixed(1)+"%"}</td>
              <td>{r["Delta (pts)"] == null ? "—" : ((r["Delta (pts)"]*100).toFixed(1))+" pts"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </Card>
  );
}

/* ---------- View 2: Delinquency ---------- */
function View2() {
  const { data, err } = useFetch("../data/view2.json");
  if (err) return <Err msg={err} />;
  if (!data) return <Loading />;

  // Build merged date series for each DQ bucket
  const buildSeries = (key) => {
    const dates = Array.from(new Set(
      Object.values(data.monthly).flat().map(r => r.date)
    )).sort();
    return dates.map(d => {
      const row = { date: d };
      for (const scope of Object.keys(data.monthly)) {
        const p = data.monthly[scope].find(r => r.date === d);
        row[scope] = p ? p[key] : null;
      }
      return row;
    });
  };
  const s60 = buildSeries("dq60_pct");
  const s90 = buildSeries("dq90_pct");
  const peaks = data.peaks;

  const Chart = ({ data, title }) => (
    <div style={{ marginBottom: 8 }}>
      <h3 style={{ margin: "8px 0", fontSize: 13 }}>{title}</h3>
      <ResponsiveContainer width="100%" height={260}>
        <LineChart data={data}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
          <XAxis dataKey="date" tick={{ fontSize: 10 }} />
          <YAxis label={{ value: "% of UPB", angle: -90, position: "insideLeft" }}
                 tickFormatter={(v) => `${v.toFixed(2)}%`} />
          <Tooltip formatter={(v) => v == null ? "—" : `${Number(v).toFixed(3)}%`} />
          <Legend />
          {MSAS.map(s => (
            <Line key={s} type="monotone" dataKey={s} stroke={PALETTE[s]}
                  strokeWidth={s === "Overall" ? 2.5 : 1.8}
                  strokeDasharray={s === "Overall" ? "5 3" : "0"}
                  dot={false} connectNulls />
          ))}
        </LineChart>
      </ResponsiveContainer>
    </div>
  );

  return (
    <Card
      title="View 2 — Peak Delinquency (last 24 months)"
      question="Which markets are stressed right now?"
      commentary={
        <span>The 60+ peak is your surveillance-staffing signal; the 90+ peak is the more severe credit signal — those loans rarely cure without a workout. A peak month within ~3 months of today means the cycle hasn't bottomed.</span>
      }
    >
      <Chart data={s60} title="60+ Days Delinquent (UPB share)" />
      <Chart data={s90} title="90+ Days Delinquent (UPB share)" />
      <table>
        <thead>
          <tr><th>Scope</th><th>Peak 60+</th><th>Peak 60+ month</th><th>Peak 90+</th><th>Peak 90+ month</th><th>Current 60+</th></tr>
        </thead>
        <tbody>
          {peaks.map(r => (
            <tr key={r.Scope}>
              <td>{r.Scope}</td>
              <td>{r["Peak 60+ rate"] == null ? "—" : (r["Peak 60+ rate"]*100).toFixed(3)+"%"}</td>
              <td>{r["Peak 60+ month"]}</td>
              <td>{r["Peak 90+ rate"] == null ? "—" : (r["Peak 90+ rate"]*100).toFixed(3)+"%"}</td>
              <td>{r["Peak 90+ month"]}</td>
              <td>{r["Current 60+ rate"] == null ? "—" : (r["Current 60+ rate"]*100).toFixed(3)+"%"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </Card>
  );
}

/* ---------- View 3: GFC loss ---------- */
function View3() {
  const { data, err } = useFetch("../data/view3.json");
  if (err) return <Err msg={err} />;
  if (!data) return <Loading />;

  const years = Array.from(new Set(
    Object.values(data.annual_loss_rate_bps).flat().map(r => r.year)
  )).sort();
  const series = years.map(y => {
    const row = { year: y };
    for (const scope of Object.keys(data.annual_loss_rate_bps)) {
      const p = data.annual_loss_rate_bps[scope].find(r => r.year === y);
      row[scope] = p ? p.bps : null;
    }
    return row;
  });

  return (
    <Card
      title="View 3 — Peak GFC Loss Rate (2008–2013)"
      question="Which markets historically bled the most through the worst multifamily downturn on record?"
      commentary={
        <span>Tail-risk calibration: a market that lost 100+ bps in a single GFC year will likely do so again in the next severe downturn. Pricing and capital should reflect that. Pre-2008 loss-sharing blanks (per CLAUDE.md) mean the absolute level for the earliest years is a floor.</span>
      }
    >
      <ResponsiveContainer width="100%" height={320}>
        <LineChart data={series}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
          <XAxis dataKey="year" />
          <YAxis label={{ value: "Loss rate (bps)", angle: -90, position: "insideLeft" }} />
          <Tooltip formatter={(v) => v == null ? "—" : `${Number(v).toFixed(0)} bps`} />
          <Legend />
          {MSAS.filter(s => s in data.annual_loss_rate_bps).map(s => (
            <Line key={s} type="monotone" dataKey={s} stroke={PALETTE[s]}
                  strokeWidth={s === "Overall" ? 2.5 : 1.8}
                  strokeDasharray={s === "Overall" ? "5 3" : "0"}
                  dot={{ r: 3 }} connectNulls />
          ))}
        </LineChart>
      </ResponsiveContainer>
      <table>
        <thead>
          <tr><th>Scope</th><th>Peak year</th><th>Peak loss (bps)</th><th>6-yr cumulative loss</th><th># credit events</th></tr>
        </thead>
        <tbody>
          {data.peaks.map(r => (
            <tr key={r.Scope}>
              <td>{r.Scope}</td>
              <td>{r["Peak year"]}</td>
              <td>{r["Peak loss rate (bps)"] == null ? "—" : Number(r["Peak loss rate (bps)"]).toFixed(0)}</td>
              <td>${(r["6-yr cumulative loss"] || 0).toLocaleString(undefined, { maximumFractionDigits: 0 })}</td>
              <td>{r["# credit events 2008–13"]}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </Card>
  );
}

/* ---------- View 4: Thin DSCR ---------- */
function View4() {
  const { data, err } = useFetch("../data/view4.json");
  if (err) return <Err msg={err} />;
  if (!data) return <Loading />;

  const years = Array.from(new Set(
    Object.values(data.by_year).flat().map(r => r.year)
  )).sort();
  const series = years.map(y => {
    const row = { year: y };
    for (const scope of Object.keys(data.by_year)) {
      const p = data.by_year[scope].find(r => r.year === y);
      row[scope] = p ? p.upb_pct : null;
    }
    return row;
  });

  return (
    <Card
      title="View 4 — % of Loans with Underwritten DSCR < 1.2 (last 10 vintages)"
      question="Are recent loans being underwritten with thinner debt-service coverage than historical norms?"
      commentary={
        <span>DSCR &lt; 1.2 means less than a 20% cushion over debt service — the standard "thin coverage" threshold. A rising share across recent vintages is a leading indicator of the next cohort to deteriorate. Pair with View 5 to see if realized distress is following the credit-drift signal.</span>
      }
    >
      <ResponsiveContainer width="100%" height={320}>
        <LineChart data={series}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
          <XAxis dataKey="year" />
          <YAxis label={{ value: "% of origination UPB", angle: -90, position: "insideLeft" }}
                 tickFormatter={(v) => `${v.toFixed(0)}%`} />
          <Tooltip formatter={(v) => v == null ? "—" : `${Number(v).toFixed(1)}%`} />
          <Legend />
          <ReferenceLine y={data.overall_10yr_avg_pct} stroke="#000" strokeDasharray="2 2"
                          label={{ value: `10-yr avg ${data.overall_10yr_avg_pct.toFixed(1)}%`, position: "right", fontSize: 10 }} />
          {MSAS.filter(s => s in data.by_year).map(s => (
            <Line key={s} type="monotone" dataKey={s} stroke={PALETTE[s]}
                  strokeWidth={s === "Overall" ? 2.5 : 1.8}
                  strokeDasharray={s === "Overall" ? "5 3" : "0"}
                  dot={{ r: 3 }} connectNulls />
          ))}
        </LineChart>
      </ResponsiveContainer>
      <table>
        <thead>
          <tr>
            <th>Origination Year</th>
            {MSAS.filter(s => s in data.by_year).map(s => <th key={s}>{s}</th>)}
          </tr>
        </thead>
        <tbody>
          {years.map(y => (
            <tr key={y}>
              <td>{y}</td>
              {MSAS.filter(s => s in data.by_year).map(s => {
                const p = data.by_year[s].find(r => r.year === y);
                return <td key={s}>{p ? `${p.upb_pct.toFixed(1)}%` : "—"}</td>;
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </Card>
  );
}

/* ---------- View 5: Distress ---------- */
function View5() {
  const { data, err } = useFetch("../data/view5.json");
  if (err) return <Err msg={err} />;
  if (!data) return <Loading />;

  const years = Array.from(new Set(
    Object.values(data.by_cohort).flat().map(r => r.year)
  )).sort();
  const series = years.map(y => {
    const row = { year: y };
    for (const scope of Object.keys(data.by_cohort)) {
      const p = data.by_cohort[scope].find(r => r.year === y);
      row[scope] = p ? p.upb_pct : 0;
    }
    return row;
  });

  const eventYears = Array.from(new Set(
    Object.values(data.events_by_year || {}).flat().map(r => r.year)
  )).sort();
  const eventSeries = eventYears.map(y => {
    const row = { year: y };
    for (const scope of Object.keys(data.events_by_year || {})) {
      const p = data.events_by_year[scope].find(r => r.year === y);
      row[scope] = p ? p.n : 0;
    }
    return row;
  });

  return (
    <Card
      title="View 5 — Distressed Loans % (last 10 vintages)"
      question="Which origination cohorts actually broke?"
      commentary={
        <span>Distress = Foreclosure / Deed-in-Lieu / Discounted Payoff / 3rd-party sale / REO. <code>Other Liquidation</code> excluded (FAQ Q32 — ARM-to-fixed conversions, not real distress). 2023–2025 cohorts are right-censored and will under-report; treat them as a floor.</span>
      }
    >
      <h3 style={{ margin: "4px 0", fontSize: 13 }}>Distressed UPB % by Origination Cohort</h3>
      <ResponsiveContainer width="100%" height={300}>
        <BarChart data={series}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
          <XAxis dataKey="year" />
          <YAxis label={{ value: "% of cohort UPB", angle: -90, position: "insideLeft" }}
                 tickFormatter={(v) => `${v.toFixed(2)}%`} />
          <Tooltip formatter={(v) => `${Number(v).toFixed(3)}%`} />
          <Legend />
          {MSAS.filter(s => s in data.by_cohort).map(s => (
            <Bar key={s} dataKey={s} fill={PALETTE[s]} />
          ))}
        </BarChart>
      </ResponsiveContainer>

      {eventYears.length > 0 && (
        <>
          <h3 style={{ margin: "16px 0 4px", fontSize: 13 }}>Loss-event count by year (when distress hit)</h3>
          <ResponsiveContainer width="100%" height={260}>
            <LineChart data={eventSeries}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
              <XAxis dataKey="year" />
              <YAxis label={{ value: "# loss events", angle: -90, position: "insideLeft" }} />
              <Tooltip />
              <Legend />
              {FOCUS.filter(s => s in (data.events_by_year || {})).map(s => (
                <Line key={s} type="monotone" dataKey={s} stroke={PALETTE[s]}
                      strokeWidth={1.8} dot={{ r: 2 }} connectNulls />
              ))}
            </LineChart>
          </ResponsiveContainer>
        </>
      )}

      <table>
        <thead>
          <tr><th>Scope</th><th>10-yr distress % (UPB)</th></tr>
        </thead>
        <tbody>
          {MSAS.map(s => (
            <tr key={s}>
              <td>{s}</td>
              <td>{data.totals_10yr_pct[s] == null ? "—" : `${data.totals_10yr_pct[s].toFixed(3)}%`}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </Card>
  );
}

/* ---------- Scorecard ---------- */
function Scorecard() {
  const { data, err } = useFetch("../data/scorecard.json");
  if (err) return <Err msg={err} />;
  if (!data) return <Loading />;

  const rows = data.rows;
  const cols = ["Last-2yr growth (%)", "Peak 60+ DQ (%)", "GFC peak loss (bps)", "Recent thin DSCR (%)", "10-yr distress (%)"];

  // Compute min/max per col for relative shading
  const stats = {};
  for (const c of cols) {
    const vs = rows.map(r => r[c]).filter(v => v != null);
    stats[c] = { min: Math.min(...vs), max: Math.max(...vs) };
  }
  const shade = (v, c) => {
    if (v == null) return "transparent";
    const { min, max } = stats[c];
    if (max === min) return "#f1f5f9";
    const t = (v - min) / (max - min);
    // RdYlGn reversed: 0 = green, 1 = red
    const r = Math.round(34 + t * (220 - 34));
    const g = Math.round(197 - t * (197 - 38));
    const b = Math.round(94 - t * (94 - 38));
    return `rgb(${r},${g},${b})`;
  };

  return (
    <Card
      title="Senior-management scorecard"
      question="One glanceable read — markets × metrics, color-coded relative-risk within each column."
      commentary={
        <span>
          <strong>Lean in</strong> where growth ≥ pre-COVID AND thin-DSCR share is stable/falling AND GFC tail was moderate.<br />
          <strong>Hold &amp; surveil</strong> where growth is healthy but thin-DSCR share has risen in the last 2–3 vintages — tighten policy, do not pull volume.<br />
          <strong>Pull back</strong> where peak 60+ DQ is materially above Overall AND GFC tail was severe AND recent vintages already show distress.
        </span>
      }
    >
      <table>
        <thead>
          <tr><th>Scope</th>{cols.map(c => <th key={c}>{c}</th>)}</tr>
        </thead>
        <tbody>
          {rows.map(r => (
            <tr key={r.Scope}>
              <td>{r.Scope}</td>
              {cols.map(c => (
                <td key={c} style={{ background: shade(r[c], c),
                                      color: r[c] != null && ((r[c] - stats[c].min) / Math.max(stats[c].max - stats[c].min, 1e-9)) > 0.55 ? "white" : "inherit" }}>
                  {r[c] == null ? "—" : Number(r[c]).toFixed(1)}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </Card>
  );
}

/* ---------- App shell ---------- */
const TABS = [
  { id: "scorecard", label: "Scorecard", Component: Scorecard },
  { id: "v1", label: "1 · Loan Growth", Component: View1 },
  { id: "v2", label: "2 · Delinquency", Component: View2 },
  { id: "v3", label: "3 · GFC Loss", Component: View3 },
  { id: "v4", label: "4 · Thin DSCR", Component: View4 },
  { id: "v5", label: "5 · Distress", Component: View5 },
];

function App() {
  const [tab, setTab] = React.useState("scorecard");
  const Active = TABS.find(t => t.id === tab).Component;
  return (
    <>
      <div className="tabs">
        {TABS.map(t => (
          <button key={t.id}
                  className={"tab" + (tab === t.id ? " active" : "")}
                  onClick={() => setTab(t.id)}>{t.label}</button>
        ))}
      </div>
      <Active />
    </>
  );
}

ReactDOM.createRoot(document.getElementById("root")).render(<App />);
