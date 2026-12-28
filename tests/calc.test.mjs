import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  KEY_YEARS,
  buildCsv,
  computeSeries,
  computeYearRow,
  findBreakEvenYear,
  monthlyPayment,
  normalizeParams,
  paramsFromProperty,
  rankPlans,
  round2,
} from '../reference/src/lib/calc.mjs';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, '..');
const dataset = JSON.parse(fs.readFileSync(path.join(ROOT, 'materials/properties.json'), 'utf8'));

// 基准参数：H01 澄湾景苑，总价 2,680,000，首付 30%，贷款 30 年，利率 3.6%，物业 420，月租 5600，佣金 2%
const BASE = {
  totalPrice: 2680000,
  downRatio: 0.3,
  loanYears: 30,
  annualRate: 0.036,
  monthlyPropertyFee: 420,
  monthlyRent: 5600,
  buyAgencyFeeRate: 0.02,
  rentDepositMonths: 2,
};

test('T01 round2 标准十进制四舍五入保留 2 位小数', () => {
  assert.equal(round2(1.005), 1.01);
  assert.equal(round2(1.234), 1.23);
  assert.equal(round2(-1.235), -1.24);
  assert.equal(round2(0), 0);
});

test('T02 等额本息月供公式正确（独立手算公式对照）', () => {
  const P = 1876000;
  const r = 0.036 / 12;
  const n = 360;
  const expected = Math.round(((P * r * Math.pow(1 + r, n)) / (Math.pow(1 + r, n) - 1)) * 100) / 100;
  assert.equal(monthlyPayment(P, 0.036, 30), expected);
  assert.equal(monthlyPayment(P, 0.036, 30), 8529.15);
});

test('T03 r=0 时月供退化为 P/n，不出现 NaN 或 Infinity', () => {
  assert.equal(monthlyPayment(1200000, 0, 20), 5000);
  assert.equal(monthlyPayment(1200000, 0, 10), 10000);
  assert.ok(Number.isFinite(monthlyPayment(1200000, 0, 30)));
});

test('T04 首付一次性计入：第 1、5、10 年 upfront 完全相同且不随时间翻倍', () => {
  const r1 = computeYearRow(BASE, 1);
  const r5 = computeYearRow(BASE, 5);
  const r10 = computeYearRow(BASE, 10);
  assert.equal(r1.downPayment, 804000);
  assert.equal(r1.commission, 53600);
  assert.equal(r1.upfront, 857600);
  assert.equal(r5.upfront, 857600);
  assert.equal(r10.upfront, 857600);
});

test('T05 月费按期数展开：第 5 年累计月供 = 60 × M，累计物业 = 60 × 420', () => {
  const r5 = computeYearRow(BASE, 5);
  assert.equal(r5.monthlyPayment, 8529.15);
  assert.equal(r5.monthsHeld, 60);
  assert.equal(r5.cumMortgage, 8529.15 * 60); // 511749.00
  assert.equal(r5.cumPropertyFee, 25200);
  assert.equal(r5.totalBuy, 857600 + 511749 + 25200); // 1,394,549.00
  assert.equal(r5.totalRent, 336000);
  assert.equal(r5.diff, 336000 - 1394549); // -1,058,549.00
});

test('T06 贷款还完后月供停止增长，但物业费继续累计', () => {
  const shortLoan = { ...BASE, loanYears: 5 };
  const y5 = computeYearRow(shortLoan, 5);
  const y10 = computeYearRow(shortLoan, 10);
  assert.equal(y5.activeLoanMonths, 60);
  assert.equal(y10.activeLoanMonths, 60);
  assert.equal(y10.cumMortgage, y5.cumMortgage);
  assert.ok(y10.totalBuy > y5.totalBuy); // 仅因物业费增加
  assert.equal(round2(y10.totalBuy - y5.totalBuy), round2(5 * 12 * 420));
});

test('T07 累计差额符号定义：累计租金 − 累计买房', () => {
  const r = computeYearRow(BASE, 1);
  assert.ok(r.diff < 0);
  assert.equal(r.diff, round2(r.totalRent - r.totalBuy));
  assert.equal(r.monthlyAvgDiff, round2(r.diff / 12));
});

test('T08 高租金高首付场景存在回本交叉点，且回本年份与逐年扫描完全一致', () => {
  const h03 = dataset.properties.find((p) => p.id === 'H03');
  const params = paramsFromProperty(h03); // 月租 8900，第 21 年回本
  const be = findBreakEvenYear(params, 30);
  assert.equal(be, 21);
  assert.ok(computeYearRow(params, be - 1).diff < 0);
  assert.ok(computeYearRow(params, be).diff >= 0);
  for (let y = 1; y < be; y += 1) assert.ok(computeYearRow(params, y).diff < 0);
});

test('T09 30 年内未回本返回 null（不返回 0 或 -1）', () => {
  const be = findBreakEvenYear(BASE, 30);
  assert.equal(be, null);
});

test('T10 第 1 年即回本时 findBreakEvenYear 返回 1', () => {
  const extreme = { ...BASE, monthlyRent: 500000, downRatio: 0.7 };
  assert.equal(findBreakEvenYear(extreme, 30), 1);
});

test('T11 押金单独计算但不计入累计净支出', () => {
  const r = computeYearRow(BASE, 5);
  assert.equal(r.deposit, 11200); // 5600 * 2
  assert.equal(r.totalBuy, 857600 + r.cumMortgage + r.cumPropertyFee);
  assert.equal(r.diff, r.totalRent - r.totalBuy);
});

test('T12 方案差额排序：按累计差额从小到大升序', () => {
  const plans = [
    { id: 'A', name: '方案A', params: { ...BASE, totalPrice: 2680000 } },
    { id: 'B', name: '方案B', params: { ...BASE, totalPrice: 1750000, monthlyRent: 8900 } },
    { id: 'C', name: '方案C', params: { ...BASE, totalPrice: 6180000 } },
  ];
  const ranked = rankPlans(plans, 10);
  for (let i = 1; i < ranked.length; i += 1) {
    assert.ok(ranked[i - 1].diff <= ranked[i].diff, '差额必须单调不减');
    assert.equal(ranked[i].rank, i + 1);
  }
});

test('T13 方案差额排序稳定性：差额完全相同时保持原输入顺序', () => {
  const plans = [
    { id: 'P2', name: '第二', params: BASE },
    { id: 'P1', name: '第一', params: BASE },
    { id: 'P3', name: '第三', params: BASE },
  ];
  const ranked = rankPlans(plans, 10);
  assert.deepEqual(ranked.map((x) => x.id), ['P2', 'P1', 'P3']);
  assert.deepEqual(ranked.map((x) => x.rank), [1, 2, 3]);
});

test('T14 参数边界 0% 首付不崩溃且首付为 0、月供等于全额贷款月供', () => {
  const r = computeYearRow({ ...BASE, downRatio: 0 }, 5);
  assert.equal(r.downPayment, 0);
  assert.equal(r.principal, BASE.totalPrice);
  assert.equal(r.upfront, 53600);
  assert.equal(r.monthlyPayment, monthlyPayment(BASE.totalPrice, 0.036, 30));
});

test('T15 参数边界 100% 全款（0 贷款本金）月供为 0 不除零', () => {
  const r = computeYearRow({ ...BASE, downRatio: 1 }, 10);
  assert.equal(r.principal, 0);
  assert.equal(r.monthlyPayment, 0);
  assert.equal(r.cumMortgage, 0);
  assert.equal(r.totalBuy, r.upfront + r.cumPropertyFee);
});

test('T16 最短租期第 1 年、非法年份兜底（0/负数/NaN）均不崩溃', () => {
  assert.equal(computeYearRow(BASE, 1).monthsHeld, 12);
  assert.equal(computeYearRow(BASE, 0).year, 1);
  assert.equal(computeYearRow(BASE, -3).monthsHeld, 12);
  assert.ok(Number.isFinite(computeYearRow(BASE, NaN).totalBuy));
});

test('T17 年利率 0% 边界下累计月供 = 月数 × round2(P/n)', () => {
  const r = computeYearRow({ ...BASE, annualRate: 0, loanYears: 20 }, 10);
  assert.equal(r.monthlyPayment, 7816.67); // 1876000 / 240 = 7816.6666...
  assert.equal(r.cumMortgage, round2(120 * 7816.67));
});

test('T18 computeSeries 生成完整 1..30 年且单调累计买房支出不降', () => {
  const s = computeSeries(BASE, 30);
  assert.equal(s.length, 30);
  assert.equal(s[0].year, 1);
  assert.equal(s[29].year, 30);
  for (let i = 1; i < s.length; i += 1) assert.ok(s[i].totalBuy >= s[i - 1].totalBuy);
});

test('T19 KEY_YEARS 为需求指定的 8 个关键档位', () => {
  assert.deepEqual([...KEY_YEARS], [1, 2, 3, 5, 10, 15, 20, 30]);
});

test('T20 CSV 导出带 UTF-8 BOM、正确表头、无千分位逗号、金额 2 位小数', () => {
  const rows = KEY_YEARS.map((y) => computeYearRow(BASE, y));
  const csv = buildCsv(rows);
  assert.ok(csv.startsWith('\uFEFF'));
  const lines = csv.replace(/[\r\n]+$/, '').split('\r\n');
  assert.equal(lines.length, 9); // 表头 + 8 行
  assert.equal(lines[0], '\uFEFF年份,月数,一次性首付,一次性佣金,一次性首付加佣金,累计月供支出,累计物业费,累计买房总支出,累计租金总支出,累计现金流差额(租-买),月均差额');
  const cols = lines[1].split(',');
  assert.equal(cols.length, 11);
  assert.equal(cols[8], '67200.00');
});

test('T21 合成数据集包含 8 套房源且所有参数均合法', () => {
  assert.equal(dataset.properties.length, 8);
  for (const prop of dataset.properties) {
    assert.ok(prop.total_price > 0);
    assert.ok(prop.monthly_rent > 0);
    assert.ok(prop.is_synthetic === true);
    const p = paramsFromProperty(prop);
    assert.ok(Number.isFinite(monthlyPayment(p.totalPrice * (1 - p.downRatio), p.annualRate, p.loanYears)));
  }
});

test('T22 normalizeParams 对负首付/负租金等异常输入做安全钳制', () => {
  const p = normalizeParams({ totalPrice: -100, downRatio: -0.5, annualRate: -0.02, monthlyPropertyFee: -10 });
  assert.equal(p.totalPrice, 0);
  assert.equal(p.downRatio, 0);
  assert.equal(p.annualRate, 0);
  assert.equal(p.monthlyPropertyFee, 0);
});
