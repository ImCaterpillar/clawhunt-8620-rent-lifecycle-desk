import React from 'react';
import { formatMoney, formatWan } from '../lib/calc.mjs';

/**
 * 纯内联 SVG 双曲线/柱状对比图：展示 1..30 年累计买房支出与累计租金支出。
 * 标注当前选定年份竖向参考线、回本交叉点，并提供柱线切换。
 */
export default function CashflowChart({ series, horizon, breakEvenYear, mode, onModeChange }) {
  const W = 760;
  const H = 330;
  const padL = 68;
  const padR = 26;
  const padT = 30;
  const padB = 44;
  const innerW = W - padL - padR;
  const innerH = H - padT - padB;

  const maxVal = Math.max(
    1,
    ...series.map((d) => Math.max(d.totalBuy, d.totalRent)),
  );
  // 向上取整到整十万便于读数
  const yMax = Math.ceil((maxVal * 1.08) / 100000) * 100000 || 100000;

  const xOf = (year) => padL + ((year - 0.5) / 30) * innerW;
  const yOf = (val) => padT + innerH - (val / yMax) * innerH;

  const buyPath = series.map((d, i) => `${i === 0 ? 'M' : 'L'}${xOf(d.year).toFixed(1)},${yOf(d.totalBuy).toFixed(1)}`).join(' ');
  const rentPath = series.map((d, i) => `${i === 0 ? 'M' : 'L'}${xOf(d.year).toFixed(1)},${yOf(d.totalRent).toFixed(1)}`).join(' ');

  const ticks = [0, 0.25, 0.5, 0.75, 1].map((k) => ({
    val: yMax * k,
    y: yOf(yMax * k),
  }));
  const xTicks = [1, 5, 10, 15, 20, 25, 30];
  const current = series[Math.min(30, Math.max(1, horizon)) - 1];
  const crossItem = breakEvenYear ? series[breakEvenYear - 1] : null;

  return (
    <div className="chart-block">
      <div className="chart-toolbar">
        <div className="legend">
          <span className="legend-item"><i className="swatch swatch-buy" />累计买房总支出</span>
          <span className="legend-item"><i className="swatch swatch-rent" />累计租金总支出</span>
          <span className="legend-item"><i className="swatch swatch-be" />回本交叉点</span>
        </div>
        <div className="seg-group" role="group" aria-label="图表类型切换">
          <button
            type="button"
            data-testid="chart-mode-line"
            className={mode === 'line' ? 'seg active' : 'seg'}
            onClick={() => onModeChange('line')}
          >折线图</button>
          <button
            type="button"
            data-testid="chart-mode-bar"
            className={mode === 'bar' ? 'seg active' : 'seg'}
            onClick={() => onModeChange('bar')}
          >柱状图</button>
        </div>
      </div>

      <div className="chart-svg-wrap">
        <svg
          data-testid="cashflow-chart"
          viewBox={`0 0 ${W} ${H}`}
          width="100%"
          role="img"
          aria-label={`累计买房与累计租金成本对比图，当前第${horizon}年买房支出${formatMoney(current.totalBuy)}元，租金支出${formatMoney(current.totalRent)}元`}
        >
          {/* 网格与 Y 轴 */}
          {ticks.map((t, i) => (
            <g key={i}>
              <line x1={padL} x2={W - padR} y1={t.y} y2={t.y} stroke="#e2e8f0" strokeDasharray={i === 0 ? '0' : '4 4'} />
              <text x={padL - 10} y={t.y + 4} textAnchor="end" fontSize="11" fill="#64748b">{formatWan(t.val)}万</text>
            </g>
          ))}
          {/* X 轴 */}
          {xTicks.map((yr) => (
            <g key={yr}>
              <text x={xOf(yr)} y={H - 20} textAnchor="middle" fontSize="11" fill="#64748b">第{yr}年</text>
            </g>
          ))}
          <text x={padL} y={16} fontSize="11" fill="#64748b">单位：万元</text>

          {/* 当前选定年阴影带 */}
          <rect
            x={xOf(horizon) - innerW / 60}
            y={padT}
            width={innerW / 30}
            height={innerH}
            fill="#f59e0b"
            opacity="0.13"
          />

          {mode === 'line' ? (
            <>
              <path d={buyPath} fill="none" stroke="#2563eb" strokeWidth="3" strokeLinejoin="round" />
              <path d={rentPath} fill="none" stroke="#0d9488" strokeWidth="3" strokeLinejoin="round" />
            </>
          ) : (
            series.map((d) => {
              const groupW = innerW / 30;
              const bw = groupW * 0.36;
              const gx = xOf(d.year) - groupW / 2;
              return (
                <g key={d.year}>
                  <rect x={gx} y={yOf(d.totalBuy)} width={bw} height={padT + innerH - yOf(d.totalBuy)} fill="#2563eb" rx="1.5" />
                  <rect x={gx + bw + 1} y={yOf(d.totalRent)} width={bw} height={padT + innerH - yOf(d.totalRent)} fill="#0d9488" rx="1.5" />
                </g>
              );
            })
          )}

          {/* 交叉点标记 */}
          {crossItem && (
            <g data-testid="chart-breakeven-marker">
              <circle cx={xOf(breakEvenYear)} cy={yOf(crossItem.totalRent)} r="8" fill="#f59e0b" opacity="0.25" />
              <circle cx={xOf(breakEvenYear)} cy={yOf(crossItem.totalRent)} r="4.5" fill="#f59e0b" stroke="#fff" strokeWidth="2" />
              <text x={Math.min(W - 110, xOf(breakEvenYear) + 8)} y={Math.max(42, yOf(crossItem.totalRent) - 12)} fontSize="11" fontWeight="700" fill="#b45309">
                回本：第{breakEvenYear}年
              </text>
            </g>
          )}

          {/* 当前年竖向参考线与数据点 */}
          <line
            data-testid="chart-crosshair"
            x1={xOf(horizon)}
            x2={xOf(horizon)}
            y1={padT}
            y2={padT + innerH}
            stroke="#d97706"
            strokeWidth="1.8"
            strokeDasharray="5 4"
          />
          <circle cx={xOf(horizon)} cy={yOf(current.totalBuy)} r="5" fill="#2563eb" stroke="#fff" strokeWidth="2" />
          <circle cx={xOf(horizon)} cy={yOf(current.totalRent)} r="5" fill="#0d9488" stroke="#fff" strokeWidth="2" />
        </svg>
      </div>
      <p className="chart-caption">
        当前游标：第 <strong>{horizon}</strong> 年 · 买房支出 {formatMoney(current.totalBuy)} 元 / 租房支出 {formatMoney(current.totalRent)} 元。
        租金曲线上穿买房曲线（累计差额由负转正）即回本点。
      </p>
    </div>
  );
}
