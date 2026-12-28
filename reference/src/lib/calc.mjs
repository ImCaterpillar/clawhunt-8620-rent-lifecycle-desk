/**
 * 《租金全周期台：首付与年成本对比》核心纯计算模块（无任何 DOM / React 依赖）。
 * 同一文件同时被 React 参考成品（Vite）与 Node 单元测试直接 import，保证口径完全一致。
 *
 * 口径摘要（详见 requirements/README_BRIEF.md 第 3 节）：
 * - 主口径：累计现金流支出口径。首付与买房中介佣金在第 0 期一次性计入，只计一次；
 * - 月供按等额本息公式计算并四舍五入到分（round2），按期数展开，且最多展开 loanYears*12 个月（还完即止）；
 * - 物业费按实际持有月数持续展开；
 * - 累计差额 = 累计租金总支出 − 累计买房总支出；租房押金仅作资金占用单独展示，不计入净支出；
 * - 方案排序：按当前选定年份的累计差额从小到大升序，差额相同时保持原始顺序（稳定排序）。
 */

export const KEY_YEARS = Object.freeze([1, 2, 3, 5, 10, 15, 20, 30]);
export const DEFAULT_HORIZON = 10;
export const MIN_COMPARE_PLANS = 2;
export const MAX_COMPARE_PLANS = 4;

/** 标准十进制四舍五入保留 2 位小数，规避 1.005*100=100.49999 类浮点尾差。 */
export function round2(x) {
  if (!Number.isFinite(x)) return 0;
  const sign = x < 0 ? -1 : 1;
  return (sign * Math.round((Math.abs(x) + Number.EPSILON) * 100 + 1e-9)) / 100;
}

/** 规范化输入参数并填充安全默认值。 */
export function normalizeParams(params = {}) {
  const totalPrice = Math.max(0, Number(params.totalPrice ?? params.total_price ?? 0) || 0);
  const rawDownRatio = Number(params.downRatio ?? params.down_ratio ?? 0.3);
  const downRatio = Math.min(1, Math.max(0, Number.isFinite(rawDownRatio) ? rawDownRatio : 0.3));
  const rawLoanYears = Number(params.loanYears ?? params.loan_years ?? 30);
  const loanYears = Math.min(40, Math.max(1, Number.isFinite(rawLoanYears) ? rawLoanYears : 30));
  const annualRate = Math.max(0, Number(params.annualRate ?? params.annual_rate ?? 0.036) || 0);
  const monthlyPropertyFee = Math.max(0, Number(params.monthlyPropertyFee ?? params.monthly_property_fee ?? 0) || 0);
  const monthlyRent = Math.max(0, Number(params.monthlyRent ?? params.monthly_rent ?? 0) || 0);
  const buyAgencyFeeRate = Math.max(0, Number(params.buyAgencyFeeRate ?? params.buy_agency_fee_rate ?? 0.02) || 0);
  const rentDepositMonths = Math.max(0, Number(params.rentDepositMonths ?? params.rent_deposit_months ?? 2) || 0);

  return {
    totalPrice,
    downRatio,
    loanYears,
    annualRate,
    monthlyPropertyFee,
    monthlyRent,
    buyAgencyFeeRate,
    rentDepositMonths,
  };
}

/**
 * 等额本息月供（四舍五入到分）。
 * r > 0: M = P * r * (1 + r)^n / ((1 + r)^n - 1)
 * r = 0: M = P / n
 * n 为贷款总月数（loanYears * 12）。
 */
export function monthlyPayment(principal, annualRate, loanYears) {
  const P = Math.max(0, Number(principal) || 0);
  const n = Math.max(1, Math.round((Number(loanYears) || 1) * 12));
  const r = Math.max(0, Number(annualRate) || 0) / 12;
  if (P === 0) return 0;
  if (r === 0) return round2(P / n);
  const factor = Math.pow(1 + r, n);
  return round2((P * r * factor) / (factor - 1));
}

/** 计算指定年份 t（1..30 整数）的一整行对比指标。 */
export function computeYearRow(params, year) {
  const p = normalizeParams(params);
  const t = Math.max(1, Math.floor(Number(year) || 1));
  const monthsHeld = t * 12;
  const totalLoanMonths = Math.max(1, Math.round(p.loanYears * 12));

  const downPayment = round2(p.totalPrice * p.downRatio);
  const principal = round2(p.totalPrice - downPayment);
  const commission = round2(p.totalPrice * p.buyAgencyFeeRate);
  const upfront = round2(downPayment + commission); // 首付 + 佣金：一次性计入

  const monthlyMortgage = monthlyPayment(principal, p.annualRate, p.loanYears);
  const activeLoanMonths = Math.min(monthsHeld, totalLoanMonths); // 贷款还清后月供不再增长
  const cumMortgage = round2(activeLoanMonths * monthlyMortgage);
  const cumPropertyFee = round2(monthsHeld * p.monthlyPropertyFee);
  const totalBuy = round2(upfront + cumMortgage + cumPropertyFee);

  const totalRent = round2(monthsHeld * p.monthlyRent);
  const diff = round2(totalRent - totalBuy); // 租 − 买
  const monthlyAvgDiff = round2(diff / monthsHeld);

  const deposit = round2(p.monthlyRent * p.rentDepositMonths); // 单独列示，不计入支出

  return {
    year: t,
    monthsHeld,
    activeLoanMonths,
    downPayment,
    commission,
    upfront,
    principal,
    monthlyPayment: monthlyMortgage,
    cumMortgage,
    cumPropertyFee,
    totalBuy,
    totalRent,
    diff,
    monthlyAvgDiff,
    deposit,
  };
}

/** 计算 1..maxYears 全部年份序列。 */
export function computeSeries(params, maxYears = 30) {
  const list = [];
  for (let y = 1; y <= maxYears; y += 1) list.push(computeYearRow(params, y));
  return list;
}

/**
 * 回本年份：1..maxYears 中首个满足 累计差额(租−买) >= 0 的整数年。
 * 30 年内未回本返回 null（前端展示「30 年内未回本」）。
 */
export function findBreakEvenYear(params, maxYears = 30) {
  for (let y = 1; y <= maxYears; y += 1) {
    if (computeYearRow(params, y).diff >= 0) return y;
  }
  return null;
}

/**
 * 将合成房源对象与全局/个人覆盖参数合并为计算参数。
 */
export function paramsFromProperty(prop, overrides = {}) {
  return normalizeParams({
    totalPrice: prop.total_price,
    downRatio: prop.default_down_ratio,
    loanYears: prop.loan_years,
    annualRate: prop.annual_rate,
    monthlyPropertyFee: prop.monthly_property_fee,
    monthlyRent: prop.monthly_rent,
    buyAgencyFeeRate: prop.buy_agency_fee_rate,
    rentDepositMonths: prop.rent_deposit_months,
    ...overrides,
  });
}

/**
 * 方案差额排序：按当前选定年份的累计差额（租−买）从小到大升序排序。
 * 稳定排序：差额完全相同时保持输入顺序不变。返回项包含 1-based rank 与 gapToPrev。
 * @param {Array<{id:string, name:string, params:object}>} plans
 * @param {number} year 当前对比年份 T
 */
export function rankPlans(plans, year) {
  const decorated = (plans || []).map((plan, index) => {
    const row = computeYearRow(plan.params, year);
    return {
      id: plan.id,
      name: plan.name,
      _index: index,
      params: normalizeParams(plan.params),
      downRatio: normalizeParams(plan.params).downRatio,
      totalPrice: normalizeParams(plan.params).totalPrice,
      downPayment: row.downPayment,
      upfront: row.upfront,
      totalBuy: row.totalBuy,
      totalRent: row.totalRent,
      diff: row.diff,
      monthlyAvgDiff: row.monthlyAvgDiff,
    };
  });
  decorated.sort((a, b) => (a.diff !== b.diff ? a.diff - b.diff : a._index - b._index));
  return decorated.map((item, i) => {
    const { _index, ...clean } = item;
    return {
      ...clean,
      rank: i + 1,
      gapToPrev: i === 0 ? 0 : round2(item.diff - decorated[i - 1].diff),
    };
  });
}

export function formatMoney(value) {
  return Number(value || 0).toLocaleString('zh-CN', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
}

export function formatWan(value) {
  return (Number(value || 0) / 10000).toFixed(1);
}

export const CSV_HEADERS = [
  '年份', '月数', '一次性首付', '一次性佣金', '一次性首付加佣金',
  '累计月供支出', '累计物业费', '累计买房总支出', '累计租金总支出',
  '累计现金流差额(租-买)', '月均差额',
];

/** 生成当前对比表 CSV 文本（带 UTF-8 BOM，数值固定 2 位小数、不带千分位逗号）。 */
export function buildCsv(rows) {
  const lines = [CSV_HEADERS.join(',')];
  for (const r of rows) {
    lines.push([
      r.year,
      r.monthsHeld,
      r.downPayment.toFixed(2),
      r.commission.toFixed(2),
      r.upfront.toFixed(2),
      r.cumMortgage.toFixed(2),
      r.cumPropertyFee.toFixed(2),
      r.totalBuy.toFixed(2),
      r.totalRent.toFixed(2),
      r.diff.toFixed(2),
      r.monthlyAvgDiff.toFixed(2),
    ].join(','));
  }
  return '\uFEFF' + lines.join('\r\n') + '\r\n';
}
