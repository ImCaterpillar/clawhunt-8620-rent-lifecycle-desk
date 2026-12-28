# ClawHunt 订单 #8620 题包：《租金全周期台：首付与年成本对比》

- **场景与题型**：房产中介 · Visual Coding 网站开发 · 中等
- **原投标选题承诺**：把首付、月租、物业费和租期放在同一张可比表，页面直接给出每年现金流差额；首付一次性计入、月费按期数展开、方案差额排序。
- **交付方式**：单仓库自包含题包（根目录即四件套），`SOURCES.md` 与 `materials/SOURCES_LICENSE.md` 说明素材来源与 MIT 授权。

## 四部分目录导航（全部在同一仓库根目录 `deliverable/`）

| 题包组成 | 目录 / 关键文件 |
| --- | --- |
| 1. 原始需求（含两轮演进与手算规则） | [`requirements/README_BRIEF.md`](requirements/README_BRIEF.md) |
| 2. 输入素材（8 套合成房源 JSON/CSV + 4 张原创 SVG + 生成脚本 + 授权说明） | [`materials/properties.json`](materials/properties.json)、[`materials/properties.csv`](materials/properties.csv)、[`materials/images/`](materials/images/)、[`materials/generate_materials.py`](materials/generate_materials.py)、[`materials/SOURCES_LICENSE.md`](materials/SOURCES_LICENSE.md) |
| 3. 参考成品（React 18 + Vite 5 完整可运行代码 + 构建说明） | [`reference/`](reference/)（构建说明 [`reference/README.md`](reference/README.md)） |
| 3b. 附赠学习者起始骨架（纯 HTML + 原生 JS，打开即用） | [`starter/`](starter/)（说明 [`starter/README.md`](starter/README.md)） |
| 4. 验收 Rubric（32 条是/否判据 + 人类可读映射与手算基准） | [`rubric/rubric.json`](rubric/rubric.json)、[`rubric/RUBRIC.md`](rubric/RUBRIC.md) |
| 自动化测试与一键复验 | `tests/calc.test.mjs`、`tests/e2e_test.py`、`verify.sh` |
| 实测证据与交付报告 | `evidence/`（5 张真实浏览器截图与测试日志）、`DELIVERY_REPORT.md` |

## 干净环境一键复验

环境要求：Node.js ≥ 18（实测 v24.16.0）、npm（实测 11.13.0）、Python 3.10+ 与 Python Playwright（已安装 Chromium）。若 Chromium 默认查找路径不同，`tests/e2e_test.py` 会自动回退使用 Playwright 自带浏览器；也可通过环境变量或编辑脚本顶部 `CHROME_EXE` 指定 `chrome.exe`。

```bash
# Linux / macOS / Git Bash（一键脚本）
bash verify.sh

# 或手动逐条执行（Windows PowerShell 同样适用）
cd reference && npm ci && npm run build && cd ..
node --test tests/calc.test.mjs
python tests/e2e_test.py
python tests/verify_rubric.py
python tests/parent_independent_check.py
```

`tests/parent_independent_check.py` 为独立 Python `Decimal`（`ROUND_HALF_UP`）重算核验脚本，覆盖 13 组参数 × 30 年 × 15 字段与 JS 模块比对、回本年份、差额排序与 CSV 勾稽校验；传入 `--url=http://127.0.0.1:<port>/` 还可在 Playwright 页面 DOM 上核对数值。二次复核完整日志见 `evidence/parent_clean_verify.log`。

测试无需手工开启服务器：`tests/e2e_test.py` 自动在空闲端口启动临时 `python -m http.server` 指向 `reference/dist`，测完自动关闭。

## 授权

本题包内所有数据、SVG 图形、网页代码和文档均为本题原创（合成数据固定种子 `seed=8620`），采用 MIT License 释放，**授权覆盖 AI 模型训练、评测与改写加工**，不含任何真实房产挂牌或客户个人信息。详见 `materials/SOURCES_LICENSE.md`。
