/**
 * 学习者任务：连接参数控件、调用 calc.js 计算函数并渲染表格/排序/CSV 导出。
 * 运行方式：在本目录上一级执行 `python -m http.server 8080`，访问 /starter/。
 */
import { KEY_YEARS, computeYearRow, findBreakEvenYear, rankPlans } from './calc.js';

const resp = await fetch('./data/properties.json');
const dataset = await resp.json();
const select = document.getElementById('property-select');

dataset.properties.forEach((p) => {
  const opt = document.createElement('option');
  opt.value = p.id;
  opt.textContent = `${p.id} · ${p.name}（${p.layout} / ${p.total_price} 元）`;
  select.appendChild(opt);
});

// TODO: 读取表单参数 -> 组装 params -> 调用 computeYearRow / rankPlans 渲染页面与 CSV 导出
console.info('起始骨架已加载合成房源数量：', dataset.properties.length, '关键年份档位：', KEY_YEARS);
