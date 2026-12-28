/**
 * 学习者任务：补全本文件的纯计算函数。
 * 业务规则详见 requirements/README_BRIEF.md 第 3 节。
 */

export const KEY_YEARS = [1, 2, 3, 5, 10, 15, 20, 30];

export function round2(x) {
  // TODO: 实现标准四舍五入保留 2 位小数（注意浮点尾差）
  throw new Error('TODO: round2 待实现');
}

export function monthlyPayment(principal, annualRate, loanYears) {
  // TODO: 实现等额本息月供公式 M = P*r*(1+r)^n / ((1+r)^n - 1)，r=0 时退化为 P/n，结果 round2
  throw new Error('TODO: monthlyPayment 待实现');
}

export function computeYearRow(params, year) {
  // TODO: 首付一次性计入（含 2% 佣金）、月费按期数展开（月供不超过贷款期数 n）、
  // 累计差额 = 累计租金 − 累计买房（押金不计入），返回该行全部指标
  throw new Error('TODO: computeYearRow 待实现');
}

export function findBreakEvenYear(params, maxYears = 30) {
  // TODO: 返回 1..maxYears 中首个累计差额 >= 0 的年份；都不满足则返回 null
  throw new Error('TODO: findBreakEvenYear 待实现');
}

export function rankPlans(plans, year) {
  // TODO: 计算每个方案在 year 年的累计差额，按差额从小到大稳定排序并赋予 rank（1 开始）
  throw new Error('TODO: rankPlans 待实现');
}
