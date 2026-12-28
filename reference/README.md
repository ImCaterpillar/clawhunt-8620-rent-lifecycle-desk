# 参考成品：`reference/` —— 租金全周期台：首付与年成本对比

React 18 + Vite 5 纯前端实现，无任何后端依赖；房源数据打包进静态资源，离线也能运行。

## 一、环境要求与启动命令

- Node.js `>= 18`（本包实测 Node `v24.16.0`，npm `11.13.0`）。

```bash
# 1. 进入参考成品目录（本目录即 reference/）
cd reference

# 2. 按 package-lock.json 精确安装依赖
npm ci

# 3. 构建生产静态产物（输出到 reference/dist/）
npm run build

# 4. 方式 A：用 Vite 预览（默认 http://localhost:4173）
npm run preview -- --host 127.0.0.1 --port 4173

# 4. 方式 B：或用任意静态 HTTP 服务器直接服务 dist/（例如 Python）
# python -m http.server 4173 --bind 127.0.0.1 --directory dist
```

开发模式（可选）：`npm run dev`。

---

## 二、页面结构与参数含义

| 区域 | 内容 |
| --- | --- |
| 左侧参数面板 | 8 套合成房源下拉框、首付档位按钮（20%/30%/40% 等）与自定义首付输入（0%–70%）、年利率（%，0–10）、贷款年限（5–30 年）、月物业费、参考月租金、1–30 年持有/租期滑块与 8 个快捷年份按钮、`重置参数` 按钮 |
| 顶部 4 张指标卡 | 当前第 `T` 年的累计买房总支出、累计租金总支出、累计现金流差额（租−买，正绿负橙）、回本年份 |
| 核心对比表 | 默认展示第 1、2、3、5、10、15、20、30 年 8 档；点击「展开全部 1–30 年」展示每年一行。高亮当前选定年 `T`，表头明确标注「累计现金流支出口径」，上方单独提示押金资金占用 |
| SVG 折线/柱状图 | 纯内联 SVG 绘制 1–30 年累计买房与累计租金两条曲线（可切换柱状图），橙色竖向虚线跟随滑块联动，标注回本交叉点 |
| 方案差额排序 | 8 套合成房源复选框（限制 2–4 个，越界给出友好提示），表格按当前第 `T` 年累计差额 `Diff` **从小到大**稳定排序，显示 1-based 名次与正负颜色 |
| CSV 导出 | 导出当前参数下 8 个关键年份档位行，带 UTF-8 BOM，表头 11 列，金额固定 2 位小数、不含千分位逗号 |

---

## 三、计算口径速查（与 `src/lib/calc.mjs` 同源）

设房屋总价 `V`、首付比例 `d`、贷款年利率 `r_annual`、贷款年限 `y_loan`、月物业费 `F_prop`、月租金 `R`、买房佣金率 `c_comm = 0.02`：

1. `首付 Down = V × d`；`贷款本金 P = V − Down`；`贷款月数 n = y_loan × 12`；`月利率 r = r_annual / 12`。
2. **月供**（结果四舍五入 2 位小数）：
   - `r > 0`：`M = round2(P × r × (1+r)^n / ((1+r)^n − 1))`
   - `r = 0`：`M = round2(P / n)`
3. **一次性投入**：`upfront = Down + round2(V × c_comm)`，只在第 0 期计入一次。
4. **第 `t` 年累计月供**：实际还供月数 `m = min(12 × t, n)`，即 `cumMortgage(t) = round2(m × M)`。贷款结清后不再继续累加月供。
5. **累计物业费**：`cumPropertyFee(t) = round2(12 × t × F_prop)`。
6. **累计买房总支出（默认现金流支出口径）**：`totalBuy(t) = round2(upfront + cumMortgage(t) + cumPropertyFee(t))`。
   > 本口径不把房屋残值或已还本金抵扣进来，是为了让顾问和客户用计算器当场核对。
7. **累计租金总支出**：`totalRent(t) = round2(12 × t × R)`。押金 `Deposit = R × rentDepositMonths` 单独提示，**不计入**。
8. **累计差额与月均差额**：`diff(t) = round2(totalRent(t) − totalBuy(t))`，`monthlyAvgDiff = round2(diff / (12 × t))`。
   - `diff > 0`（绿）：累计租金支出更高，买房累计现金流更省；
   - `diff < 0`（橙）：买房累计现金支出更高。
9. **回本年份**：`t ∈ [1, 30]` 中第一个满足 `diff(t) >= 0` 的年份；若 30 年都没出现，显示 `30 年内未回本`。
10. **排序说明**：`rankPlans(plans, T)` 对 `diff_plan(T)` 做**升序**排列（最负的差额排第 1 名）。名次 1 代表「当前差额数值最小」，同值按勾选先后顺序保持稳定。

---

## 四、自动化验证

在包根目录（`reference/` 的上一级）运行：

```bash
npm --prefix reference run build
node --test tests/calc.test.mjs
python tests/e2e_test.py
```

或直接执行包根 `verify.sh`（Git Bash / WSL）。E2E 脚本会自动用 `python -m http.server` 启动临时端口服务 `reference/dist/` 并在测完后关闭。
