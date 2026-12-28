import React, { useMemo, useState } from 'react';
import dataset from './data/properties.json';
import CashflowChart from './components/CashflowChart.jsx';
import {
  DEFAULT_HORIZON,
  KEY_YEARS,
  MAX_COMPARE_PLANS,
  MIN_COMPARE_PLANS,
  buildCsv,
  computeSeries,
  computeYearRow,
  findBreakEvenYear,
  formatMoney,
  paramsFromProperty,
  rankPlans,
} from './lib/calc.mjs';

const DEFAULT_COMPARE_IDS = ['H01', 'H02', 'H03'];

function initialFormFor(prop) {
  return {
    downRatioPct: Math.round(prop.default_down_ratio * 100),
    annualRatePct: +(prop.annual_rate * 100).toFixed(2),
    loanYears: prop.loan_years,
    monthlyPropertyFee: prop.monthly_property_fee,
    monthlyRent: prop.monthly_rent,
  };
}

function numOr(value, fallback) {
  const n = Number(value);
  return Number.isFinite(n) ? n : fallback;
}

export default function App() {
  const [selectedId, setSelectedId] = useState(dataset.properties[0].id);
  const selectedProp = useMemo(
    () => dataset.properties.find((p) => p.id === selectedId) || dataset.properties[0],
    [selectedId],
  );
  const [form, setForm] = useState(() => initialFormFor(dataset.properties[0]));
  const [horizon, setHorizon] = useState(DEFAULT_HORIZON);
  const [showAllYears, setShowAllYears] = useState(false);
  const [chartMode, setChartMode] = useState('line');
  const [compareIds, setCompareIds] = useState(DEFAULT_COMPARE_IDS);
  const [planHint, setPlanHint] = useState('');

  const currentParams = useMemo(
    () =>
      paramsFromProperty(selectedProp, {
        downRatio: Math.min(0.7, Math.max(0, numOr(form.downRatioPct, selectedProp.default_down_ratio * 100) / 100)),
        annualRate: Math.min(0.1, Math.max(0, numOr(form.annualRatePct, 3.6) / 100)),
        loanYears: Math.min(30, Math.max(5, numOr(form.loanYears, selectedProp.loan_years))),
        monthlyPropertyFee: Math.max(0, numOr(form.monthlyPropertyFee, 0)),
        monthlyRent: Math.max(0, numOr(form.monthlyRent, selectedProp.monthly_rent)),
      }),
    [form, selectedProp],
  );

  const series = useMemo(() => computeSeries(currentParams, 30), [currentParams]);
  const currentRow = useMemo(() => computeYearRow(currentParams, horizon), [currentParams, horizon]);
  const breakEvenYear = useMemo(() => findBreakEvenYear(currentParams, 30), [currentParams]);

  // 方案排序池：当前正在编辑的主方案使用面板实时参数，其他方案用各自默认参数（共享全局利率假设）
  const rankedPlans = useMemo(() => {
    const plans = compareIds
      .map((id) => dataset.properties.find((p) => p.id === id))
      .filter(Boolean)
      .map((prop) => {
        const isActive = prop.id === selectedId;
        const p = isActive
          ? currentParams
          : paramsFromProperty(prop, { annualRate: currentParams.annualRate });
        return { id: prop.id, name: `${prop.name}（${prop.layout}）`, params: p };
      });
    return rankPlans(plans, horizon);
  }, [compareIds, horizon, currentParams, selectedId]);

  const tableRows = showAllYears ? series : series.filter((r) => KEY_YEARS.includes(r.year));

  function selectProperty(id) {
    const prop = dataset.properties.find((p) => p.id === id) || dataset.properties[0];
    setSelectedId(prop.id);
    setForm(initialFormFor(prop));
    setPlanHint('');
  }

  function resetAll() {
    setForm(initialFormFor(selectedProp));
    setHorizon(DEFAULT_HORIZON);
    setShowAllYears(false);
    setPlanHint('');
  }

  function toggleCompare(id) {
    setPlanHint('');
    setCompareIds((prev) => {
      if (prev.includes(id)) {
        if (prev.length <= MIN_COMPARE_PLANS) {
          setPlanHint(`至少保留 ${MIN_COMPARE_PLANS} 个候选方案才能对比。`);
          return prev;
        }
        return prev.filter((x) => x !== id);
      }
      if (prev.length >= MAX_COMPARE_PLANS) {
        setPlanHint(`最多同时对比 ${MAX_COMPARE_PLANS} 个方案，请先取消一个已选方案。`);
        return prev;
      }
      return [...prev, id];
    });
  }

  function exportCsv() {
    const csv = buildCsv(series.filter((r) => KEY_YEARS.includes(r.year)));
    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `rent-buy-cashflow-${selectedProp.id}-y${horizon}.csv`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  const diffPositive = currentRow.diff > 0;
  const diffNegative = currentRow.diff < 0;

  return (
    <div className="app-shell">
      <header className="hero">
        <div className="hero-inner">
          <div>
            <div className="eyebrow">置业决策工作台 · 房产中介顾问版（合成脱敏数据）</div>
            <h1 data-testid="app-title">租金全周期台：首付与年成本对比</h1>
            <p className="subtitle">
              首付一次性计入 · 月供按期数展开 · 同表呈现每年「租 − 买」现金流差额与回本年份
            </p>
          </div>
          <div className="hero-badges">
            <span className="badge">主口径：累计现金流支出</span>
            <span className="badge badge-amber">当前第 {horizon} 年</span>
          </div>
        </div>
      </header>

      <main className="page-grid">
        {/* 左侧参数面板 */}
        <aside className="card control-panel" aria-label="房源选择与参数面板">
          <div className="card-head">
            <h2>房源与参数面板</h2>
            <button type="button" className="btn btn-ghost" data-testid="reset-btn" onClick={resetAll}>重置参数</button>
          </div>

          <label className="field">
            <span>选择合成房源</span>
            <select data-testid="property-select" id="property-select" value={selectedId} onChange={(e) => selectProperty(e.target.value)}>
              {dataset.properties.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.id} · {p.name} · {p.layout} · {formatMoney(p.total_price)}元
                </option>
              ))}
            </select>
          </label>

          <div className="prop-summary">
            <div><span>总价</span><strong>{formatMoney(selectedProp.total_price)} 元</strong></div>
            <div><span>建筑面积</span><strong>{selectedProp.area_sqm} ㎡</strong></div>
            <div><span>示意板块</span><strong>{selectedProp.district_label}</strong></div>
          </div>

          <div className="field">
            <span>首付比例档位（当前 {form.downRatioPct}%）</span>
            <div className="tier-row">
              {selectedProp.down_payment_options.map((opt) => {
                const pct = Math.round(opt * 100);
                return (
                  <button
                    key={pct}
                    type="button"
                    data-testid="tier-btn"
                    data-value={pct}
                    className={Number(form.downRatioPct) === pct ? 'chip active' : 'chip'}
                    onClick={() => setForm((f) => ({ ...f, downRatioPct: pct }))}
                  >{pct}%</button>
                );
              })}
            </div>
          </div>

          <label className="field">
            <span>自定义首付比例（%）<em>{currentRow.downPayment ? formatMoney(currentRow.downPayment) : '0.00'} 元</em></span>
            <input
              data-testid="down-ratio-input"
              type="number" min="0" max="70" step="5"
              value={form.downRatioPct}
              onChange={(e) => setForm((f) => ({ ...f, downRatioPct: e.target.value }))}
            />
          </label>

          <div className="two-col">
            <label className="field">
              <span>贷款年利率（%）</span>
              <input
                data-testid="rate-input"
                type="number" min="0" max="10" step="0.05"
                value={form.annualRatePct}
                onChange={(e) => setForm((f) => ({ ...f, annualRatePct: e.target.value }))}
              />
            </label>
            <label className="field">
              <span>贷款年限（年）</span>
              <input
                data-testid="loan-years-input"
                type="number" min="5" max="30" step="1"
                value={form.loanYears}
                onChange={(e) => setForm((f) => ({ ...f, loanYears: e.target.value }))}
              />
            </label>
          </div>

          <div className="two-col">
            <label className="field">
              <span>月物业费（元）</span>
              <input
                data-testid="property-fee-input"
                type="number" min="0" max="3000" step="10"
                value={form.monthlyPropertyFee}
                onChange={(e) => setForm((f) => ({ ...f, monthlyPropertyFee: e.target.value }))}
              />
            </label>
            <label className="field">
              <span>参考月租金（元）</span>
              <input
                data-testid="rent-input"
                type="number" min="500" max="50000" step="50"
                value={form.monthlyRent}
                onChange={(e) => setForm((f) => ({ ...f, monthlyRent: e.target.value }))}
              />
            </label>
          </div>

          <div className="derived-box">
            <div>贷款本金 P：<strong>{formatMoney(currentRow.principal)} 元</strong></div>
            <div>等额本息月供 M：<strong data-testid="monthly-payment-value">{formatMoney(currentRow.monthlyPayment)} 元</strong></div>
            <div>买房中介佣金（2% 一次性）：<strong>{formatMoney(currentRow.commission)} 元</strong></div>
          </div>

          <div className="field horizon-field">
            <span>持有 / 租期滑块（1–30 年）</span>
            <div className="slider-value-row">
              <strong data-testid="horizon-value">第 {horizon} 年</strong>
              <span>拖动滑块全表/曲线/排序联动</span>
            </div>
            <input
              data-testid="horizon-slider"
              id="horizon-slider"
              type="range" min="1" max="30" step="1"
              value={horizon}
              onChange={(e) => setHorizon(Number(e.target.value))}
            />
            <div className="year-chips">
              {KEY_YEARS.map((y) => (
                <button
                  key={y}
                  type="button"
                  data-testid="year-chip"
                  data-year={y}
                  className={horizon === y ? 'chip small active' : 'chip small'}
                  onClick={() => setHorizon(y)}
                >{y}年</button>
              ))}
            </div>
          </div>
        </aside>

        {/* 右侧主工作区 */}
        <div className="main-col">
          {/* 结论指标卡 */}
          <section className="kpi-grid" aria-label="当前年份核心指标">
            <div className="card kpi">
              <div className="kpi-label">累计买房总支出（第 {horizon} 年）</div>
              <div className="kpi-value" data-testid="card-buy-total">{formatMoney(currentRow.totalBuy)}</div>
              <div className="kpi-sub">首付+佣金 {formatMoney(currentRow.upfront)} + 月供 {formatMoney(currentRow.cumMortgage)} + 物业 {formatMoney(currentRow.cumPropertyFee)}</div>
            </div>
            <div className="card kpi">
              <div className="kpi-label">累计租金总支出（第 {horizon} 年）</div>
              <div className="kpi-value rent-color" data-testid="card-rent-total">{formatMoney(currentRow.totalRent)}</div>
              <div className="kpi-sub">月租 {formatMoney(currentParams.monthlyRent)} × {horizon * 12} 个月（押金不计入）</div>
            </div>
            <div className={`card kpi ${diffPositive ? 'kpi-pos' : diffNegative ? 'kpi-neg' : ''}`}>
              <div className="kpi-label">累计现金流差额（租 − 买）</div>
              <div className={`kpi-value ${diffPositive ? 'pos-color' : diffNegative ? 'neg-color' : ''}`} data-testid="card-diff">
                {diffPositive ? '+' : ''}{formatMoney(currentRow.diff)}
              </div>
              <div className="kpi-sub" data-testid="diff-explain">
                {diffPositive ? `买房累计少支出 ${formatMoney(currentRow.diff)} 元（买房更省）` : diffNegative ? `买房累计多支出 ${formatMoney(Math.abs(currentRow.diff))} 元（买房前期投入更大）` : '两者累计支出持平'}
              </div>
            </div>
            <div className="card kpi">
              <div className="kpi-label">回本年份（差额首次 ≥ 0）</div>
              <div className="kpi-value breakeven-color" data-testid="card-breakeven">
                {breakEvenYear ? `第 ${breakEvenYear} 年` : '30 年内未回本'}
              </div>
              <div className="kpi-sub">月均差额 {formatMoney(currentRow.monthlyAvgDiff)} 元/月</div>
            </div>
          </section>

          {/* 核心对比表 */}
          <section className="card" aria-label="首付与年成本对比表">
            <div className="card-head">
              <div>
                <h2>首付与年成本对比表</h2>
                <p className="scope-note" data-testid="scope-note">
                  统计口径：<strong>累计现金流支出口径</strong> —— 首付与佣金在第 0 期一次性计入，月供按期数展开（{currentParams.loanYears} 年共 {currentParams.loanYears * 12} 期，还完即停），物业费持续累计；不含房屋残值抵扣，押金不计入净支出。
                </p>
              </div>
              <div className="head-actions">
                <button type="button" className="btn btn-ghost" data-testid="toggle-all-years" onClick={() => setShowAllYears((s) => !s)}>
                  {showAllYears ? '收起为关键档位' : '展开全部 1–30 年'}
                </button>
                <button type="button" className="btn btn-primary" data-testid="export-csv-btn" onClick={exportCsv}>导出当前表 CSV</button>
              </div>
            </div>
            <div className="deposit-note" data-testid="deposit-note">
              租房押金资金占用提示：当前参考月租 × {selectedProp.rent_deposit_months} 个月 = <strong>{formatMoney(currentRow.deposit)} 元</strong>（退租可退还，单独列示，不计入累计净支出）。
            </div>
            <div className="table-scroll" data-testid="table-scroll">
              <table className="cashflow-table" data-testid="cashflow-table">
                <thead>
                  <tr>
                    <th>年份</th>
                    <th>一次性首付+佣金</th>
                    <th>累计月供支出</th>
                    <th>累计物业费</th>
                    <th>累计买房总支出</th>
                    <th>累计租金总支出</th>
                    <th>累计现金流差额(租−买)</th>
                    <th>月均差额</th>
                  </tr>
                </thead>
                <tbody>
                  {tableRows.map((r) => (
                    <tr
                      key={r.year}
                      data-testid="cf-row"
                      data-year={r.year}
                      className={r.year === horizon ? 'row-active' : ''}
                    >
                      <td className="year-cell">
                        第 {r.year} 年
                        {r.year === horizon && <span className="mini-tag">当前</span>}
                      </td>
                      <td data-cell="upfront">{formatMoney(r.upfront)}</td>
                      <td data-cell="cumMortgage">{formatMoney(r.cumMortgage)}</td>
                      <td data-cell="cumPropertyFee">{formatMoney(r.cumPropertyFee)}</td>
                      <td className="strong-cell" data-cell="totalBuy">{formatMoney(r.totalBuy)}</td>
                      <td className="strong-cell rent-color" data-cell="totalRent">{formatMoney(r.totalRent)}</td>
                      <td className={`strong-cell ${r.diff >= 0 ? 'pos-color' : 'neg-color'}`} data-cell="diff">
                        {r.diff > 0 ? '+' : ''}{formatMoney(r.diff)}
                        <small className="cell-note">{r.diff >= 0 ? '买房更省' : '买房多支'}</small>
                      </td>
                      <td data-cell="monthlyAvgDiff">{formatMoney(r.monthlyAvgDiff)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>

          {/* 图表与多方案排序 */}
          <div className="two-panel-grid">
            <section className="card" aria-label="成本曲线与回本点图表">
              <div className="card-head">
                <h2>累计成本曲线与回本交叉点</h2>
              </div>
              <CashflowChart
                series={series}
                horizon={horizon}
                breakEvenYear={breakEvenYear}
                mode={chartMode}
                onModeChange={setChartMode}
              />
            </section>

            <section className="card" aria-label="多方案差额排序" data-testid="ranking-section">
              <div className="card-head">
                <div>
                  <h2>方案差额排序（第 {horizon} 年）</h2>
                  <p className="scope-note">按累计差额（租−买）<strong>从小到大</strong>稳定排序；差额相同保持原顺序。</p>
                </div>
              </div>
              <div className="plan-picker">
                {dataset.properties.map((p) => (
                  <label key={p.id} className={`plan-check ${compareIds.includes(p.id) ? 'checked' : ''}`}>
                    <input
                      type="checkbox"
                      data-testid="plan-checkbox"
                      value={p.id}
                      checked={compareIds.includes(p.id)}
                      onChange={() => toggleCompare(p.id)}
                    />
                    <span>{p.id} {p.name}</span>
                  </label>
                ))}
              </div>
              {planHint && <p className="plan-hint" data-testid="plan-limit-hint">{planHint}</p>}
              <div className="table-scroll">
                <table className="ranking-table" data-testid="ranking-table">
                  <thead>
                    <tr>
                      <th>名次</th><th>候选方案</th><th>首付(一次性)</th><th>累计买房</th><th>累计租金</th><th>累计差额</th>
                    </tr>
                  </thead>
                  <tbody>
                    {rankedPlans.map((rp) => (
                      <tr key={rp.id} data-testid="ranking-row" data-plan-id={rp.id} data-rank={rp.rank}>
                        <td><span className={`rank-badge rank-${rp.rank}`}>{rp.rank}</span></td>
                        <td className="plan-name-cell">
                          <strong>{rp.name}</strong>
                          <small>首付比例 {Math.round(rp.downRatio * 100)}%</small>
                        </td>
                        <td>{formatMoney(rp.downPayment)}</td>
                        <td>{formatMoney(rp.totalBuy)}</td>
                        <td>{formatMoney(rp.totalRent)}</td>
                        <td className={rp.diff >= 0 ? 'pos-color strong-cell' : 'neg-color strong-cell'} data-cell="diff">
                          {rp.diff > 0 ? '+' : ''}{formatMoney(rp.diff)}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <p className="rank-footnote">
                注：名次 1 表示该年份下累计差额数值最小（最负，买房前期现金流占用相对租金投入最大）；差额越大（越正）表示买房相对租房越省。当前主方案（若已勾选）随参数面板实时更新。
              </p>
            </section>
          </div>

          <footer className="footer-note">
            数据与房源均为 seed=8620 原创合成示意值，不含真实房产与客户联系方式 · 计算逻辑纯前端本地运行 · 授权覆盖 AI 训练、评测与改写加工（MIT）
          </footer>
        </div>
      </main>
    </div>
  );
}
