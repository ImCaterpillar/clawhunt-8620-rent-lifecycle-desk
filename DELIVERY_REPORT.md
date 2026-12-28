# 交付报告（DELIVERY REPORT）—— ClawHunt 订单 #8620

- **选题**：《租金全周期台：首付与年成本对比》
- **题型场景**：房产中介 · Visual Coding 网站开发 · 中等
- **交付包根目录**：仓库根目录（本地原路径 `D:\clawhunt-work\accounts\old_trial_bids\8620_order\deliverable\`；公开仓库 `https://github.com/ImCaterpillar/clawhunt-8620-rent-buy-cashflow`，本文件位于包根）
- **原投标承诺对齐**：把首付、月租、物业费和租期放在同一张可比表，直接给出每年现金流差额；**首付一次性计入、月费按期数展开、方案差额排序**。

---

## 一、本机测试环境版本（真实读取）

| 组件 | 版本 / 路径 |
| --- | --- |
| 操作系统 | Windows（PowerShell 执行环境） |
| Node.js | `v24.16.0` |
| npm | `11.13.0`（registry 使用 `https://registry.npmmirror.com` 加速安装） |
| Python | `3.12.3`（命令行 `python --version` 实测输出） |
| Python Playwright + Chromium | Playwright Chromium `153.0.8010.12`，可执行文件 `C:\Users\Caterpillar\AppData\Local\ms-playwright\chromium-1243\chrome-win64\chrome.exe`（启动参数 `headless=True, args=["--no-sandbox"]`） |
| React / Vite | `react ^18.3.1`、`react-dom ^18.3.1`；构建实测 `vite v5.4.21`（锁定于 `reference/package-lock.json`） |

---

## 二、真实运行的命令与原始输出摘要（未编造，完整日志见 `evidence/`）

### 1. 干净临时复制目录完整复验（排除 `node_modules` / `dist` / `.git`）

- 临时复制目录：`D:\clawhunt-work\cleanroom_8620_verify`（用 `robocopy /E /XD node_modules dist .git` 全新复制）。
- 依次真实执行：
  ```
  cd reference && npm ci && npm run build
  node --test tests/calc.test.mjs
  python tests/e2e_test.py
  ```
- **真实退出码汇总**（摘自 `evidence/clean_env_verify.log`）：
  ```
  npm ci && npm run build EXIT CODE = 0
  node --test EXIT CODE = 0
  e2e_test.py EXIT CODE = 0
  === SUMMARY: build=0 unit=0 e2e=0 ===
  ```
- **Vite 构建原始 stdout 摘要**：
  ```
  vite v5.4.21 building for production...
  ✓ 34 modules transformed.
  dist/index.html                   0.84 kB │ gzip:  0.63 kB
  dist/assets/index-BVRX8Zsy.css    7.65 kB │ gzip:  2.29 kB
  dist/assets/index-Br-04hMp.js   164.87 kB │ gzip: 53.64 kB
  ✓ built in 1.26s
  ```
- **纯计算单元测试（`node --test tests/calc.test.mjs`）原始 stdout 摘要**：
  ```
  ℹ tests 22
  ℹ pass 22
  ℹ fail 0
  ℹ duration_ms 198.7264
  ```
- **浏览器 E2E（`tests/e2e_test.py`）原始 stdout 全文**（脚本自行启动并关闭临时 `python -m http.server`）：
  ```
  [e2e] 临时静态服务已启动: http://127.0.0.1:22615/ (pid=55824)
  [PASS] E2E-01 页面正常加载，标题正确
  [PASS] E2E-02 1280x800 桌面视口无页面级横向溢出
  [PASS] E2E-03 默认第 10 年行数值与 Python 独立公式一致（totalBuy=1931498.00, diff=-1259498.00）
  [PASS] E2E-04 切换 H03、滑块/快捷年份联动：第 22 年差额转正（53847.52），回本徽标第 21 年正确
  [PASS] E2E-05 修改年利率为 0% 触发实时重算，第 22 年累计买房支出=1719839.12 正确
  [PASS] E2E-06 SVG 图表渲染与折线/柱状切换正常（已截图）
  [PASS] E2E-07 方案差额升序正确（[-2137884.2, -1460447.0, -129535.4]），上限 4 个方案约束与提示生效
  [PASS] E2E-08 CSV 下载成功且非空（982 字节，UTF-8 BOM + 11 列表头 + 8 数据行）
  [PASS] E2E-09 重置参数恢复默认租期 10 年与默认首付比例
  [PASS] E2E-10 全流程 pageerror = 0、console error = 0
  [PASS] E2E-11 390x844 移动视口无页面级横向溢出，表格容器内部可横向滚动（已截图）
  [e2e] 临时静态服务已关闭: pid=55824

  [e2e] ALL PASSED: 11 checks passed (screenshots in evidence/)
  ```
  > 注：E2E 端口每次运行由操作系统分配随机空闲端口，包根复跑时端口号与 pid 会不同，属正常行为。E2E 在截图时会覆盖更新 `evidence/` 下 5 张 PNG。

### 2. Rubric 补充自动化核验（`python tests/verify_rubric.py`）

日志：`evidence/rubric_extra_check.log`，全部通过，真实输出：
```
[PASS] rubric.json 结构校验通过：total=32, categories={'visual': 10, 'functional': 12, 'quantitative': 10}
[PASS] V04 scope-note 明确标注「累计现金流支出口径」与「一次性计入」
[PASS] V10 押金提示含金额 11,200.00 与「不计入」
[PASS] F05 展开全部 1–30 年（30 行）与收起关键档位（8 行）切换正确
[PASS] Q07 贷款 5 年结清后第 5 年与第 10 年累计月供均为 2,052,707.40（完全相等）
[PASS] F09 柱状图模式数据柱 rect 数量 61 >= 60
[PASS] F08 候选方案下限 2 个约束与提示正确
[PASS] Q10 CSV 各行买房支出与页面表格完全相等（误差 <0.01）
```

### 3. 起始骨架（`starter/`）可用性实测

用 `python -m http.server` 在包根起临时服务访问 `/starter/`：页面无 `pageerror`，下拉框成功加载 8 个合成房源 option，表格显示占位提示「请补全计算与渲染逻辑」（`calc.js` 函数体留空待学习者实现，符合定位）。

---

## 三、真实浏览器截图清单（全部来自 Playwright 实测页面，存于 `evidence/`）

| 序号 | 文件名 | 实测尺寸（像素） | 内容说明 |
| --- | --- | --- | --- |
| 1 | `evidence/01_dashboard_full.png` | 1280 × 2094 | 桌面 1280×800 全景仪表盘（完整长截图：标题、左参数栏、四指标卡、对比表、折线图、差额排序） |
| 2 | `evidence/02_cashflow_table.png` | 836 × 471 | 核心「首付与年成本对比表」局部（默认 H01 第 10 年行高亮，8 档行与口径说明、押金提示） |
| 3 | `evidence/03_plan_ranking.png` | 874 × 593 | 多方案差额排序面板（当前第 15 年，H08 已加入共 4 个方案，差额升序与名次徽标） |
| 4 | `evidence/04_chart_slider_interaction.png` | 874 × 513 | 图表与滑块交互结果（当前游标切到第 15 年，虚线参考线与图例/说明同步更新） |
| 5 | `evidence/05_mobile_390x844.png` | 780 × 6006（390 CSS px × 2 DPR） | 移动端 390×844 完整布局（纵向堆叠卡片、表内横向滚动、无页面级横向溢出） |

---

## 四、验收标准 5 条 → 包内文件相对路径逐条对应

> 以下列出的每一个文件相对路径均真实存在于仓库中，且已纳入 git 跟踪（未列入的只是 `node_modules/`、`dist/` 等可再生产物）。

1. **一道完整的「房产中介·Visual Coding 网站开发·中等」题：原始需求、输入素材、参考成品、rubric 四部分齐全，放一个目录/仓库**
   - 原始需求：`requirements/README_BRIEF.md`
   - 输入素材：`materials/properties.json`、`materials/properties.csv`、`materials/generate_materials.py`、`materials/images/01_cost_structure.svg`、`materials/images/02_cashflow_crossover.svg`、`materials/images/03_down_payment_tiers.svg`、`materials/images/04_plan_ranking.svg`
   - 参考成品：`reference/package.json`、`reference/package-lock.json`、`reference/vite.config.js`、`reference/index.html`、`reference/src/App.jsx`、`reference/src/lib/calc.mjs`、`reference/src/components/CashflowChart.jsx`、`reference/src/styles.css`、`reference/README.md`（及附赠起始骨架 `starter/index.html`、`starter/js/calc.js`、`starter/js/app.js`、`starter/README.md`）
   - rubric：`rubric/rubric.json`、`rubric/RUBRIC.md`
   - 根导航与说明：`README.md`

2. **参考成品能在干净环境启动运行，与原始需求逐条对应，达可交付水准**
   - 构建与启动说明：`reference/README.md`
   - 一键复验脚本：`verify.sh`
   - 单元测试：`tests/calc.test.mjs`（22/22 通过）
   - 浏览器 E2E：`tests/e2e_test.py`（11/11 通过，自动启停临时静态服务）
   - 补充判据核验脚本：`tests/verify_rubric.py`
   - 干净环境实测日志：`evidence/clean_env_verify.log`、`evidence/calc_test.log`、`evidence/e2e_test.log`、`evidence/rubric_extra_check.log`

3. **rubric 对视觉、功能、定量结果各有可判定（是/否）的达标条件**
   - `rubric/rubric.json`：共 32 条（`visual` 10 条 V01–V10、`functional` 12 条 F01–F12、`quantitative` 10 条 Q01–Q10），每条含 `id`、`category`、`description`、`pass_condition`（明确阈值/期望值）。
   - `rubric/RUBRIC.md`：人类可读表格、5 条验收标准与原始需求映射、测试用例编号及手算基准。

4. **附素材来源与授权说明（覆盖训练并允许改写）**
   - `materials/SOURCES_LICENSE.md`：明确全部数据 seed=8620 合成、SVG 与代码新作、MIT 许可全文，授权覆盖 AI 模型训练、评测与改写加工，无真实个人信息与第三方无权素材。

5. **属指定场景与题型，不与其他单重复**
   - `requirements/README_BRIEF.md`：明确房产中介置业顾问场景、现金流展开与回本交叉核心机制；区别于投标中提及的其他已提交项目 #10729（数据看板·行情走势）和 #14202（参考设计稿像素级复刻），本题无外部设计稿复刻任务，核心是业务计算口径与多方案可比表。
   - `DELIVERY_REPORT.md` 与 `README.md`：包级说明与承诺对齐。

---

## 五、诚实边界声明

1. **合成脱敏数据**：`materials/properties.json` 与 `properties.csv` 中的 8 套房源（澄湾景苑、青屿华庭、星河云筑、枫林悦府、鹿鸣春晓、汀兰雅苑、远岫名邸、拾光里弄）全部由 `materials/generate_materials.py` 以固定种子 `seed=8620` 原创合成。小区名、示意板块名、价格、租金均为虚构示意值，**不对应任何真实挂牌房源，不含任何真实客户姓名、电话、身份证号或联系方式**。
2. **固定业务假设**：本工具为帮助房产顾问现场心算对比，主口径固定采用**累计现金流支出口径**（不假设房价涨跌或残值增值，不计租金通胀，租金设为常数），押金单独作为可退资金占用展示而不计入净支出。这些都是题面明确的简化模型，不代表投资收益率建议。
3. **原创与第三方边界**：网页代码、内联 SVG 图表、4 张素材示意图、计算脚本、测试与文档均为本题新作，未抓取任何第三方页面或受版权保护的图片/字体；运行时仅依赖开源 MIT 包 React 与构建工具 Vite（见 `reference/package-lock.json` 与 `materials/SOURCES_LICENSE.md`）。
4. **平台提交边界与复核记录**：本地制作阶段未调用 ClawHunt 平台任何写接口、未发消息；交付阶段已将本包推送至公开 GitHub 仓库 `https://github.com/ImCaterpillar/clawhunt-8620-rent-buy-cashflow` 并发布 Release ZIP，正式 `/solution` 提交在 precheck 通过后由用户明确许可后执行。
5. **交付前二次独立复核（parent clean verify）**：
   - 全新临时目录（`D:\Temp\cleanroom_8620_20261228_192409`，robocopy 排除 `node_modules`/`dist`/`.git`）重跑 `npm.cmd --prefix reference ci --no-audit --no-fund`、`npm.cmd --prefix reference run build`、`node --test tests/calc.test.mjs`（22 pass / 0 fail）、`python -X utf8 tests/e2e_test.py`（11/11 PASS）、`python -X utf8 tests/verify_rubric.py`（结构 + 8 项补充判据 PASS），退出码全部为 0，完整 stdout 见 `evidence/parent_clean_verify.log`。
   - 新增独立 Python Decimal（`ROUND_HALF_UP` 高精度十进制，50 位精度）重算脚本 `tests/parent_independent_check.py`：对 13 组参数集（8 套默认房源 + 0 利率/短贷款/0 首付/全款等边界）× 30 年共 390 行 × 15 个字段与 `reference/src/lib/calc.mjs` 逐项交叉比对，不一致字段数为 **0**；对 8 个参数集回本年份与方案差额稳定排序比对一致；并在真实浏览器 DOM 上核对默认 H01 全部 8 个档位行与 H03 第 22 年共享利率排序面板数值，全部与 Python 独立重算完全相等。
   - 复跑独立核验：`python -X utf8 tests/parent_independent_check.py`（纯公式比对，无需浏览器；加 `--url=http://127.0.0.1:<port>/` 可同时核验页面 DOM）。
