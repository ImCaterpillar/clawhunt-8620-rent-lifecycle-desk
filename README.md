# ClawHunt 订单 #8620 题包：《租金全周期台：首付与年成本对比》

- **场景与题型**：房产中介 · Visual Coding 网站开发 · 中等
- **原投标选题承诺**：把首付、月租、物业费和租期放在同一张可比表，页面直接给出每年现金流差额；首付一次性计入、月费按期数展开、方案差额排序。
- **交付方式**：单仓库自包含题包（根目录即四件套），`SOURCES.md` 与 `materials/SOURCES_LICENSE.md` 说明素材来源与 MIT 授权。

## 四部分目录导航（全部在同一仓库根目录）

| 题包组成 | 目录 / 关键文件 |
| --- | --- |
| 1. 原始需求（像真实委托，含两轮演进与手算规则） | [`requirements/README_BRIEF.md`](requirements/README_BRIEF.md)（镜像入口 [`request/requirement.md`](request/requirement.md)） |
| 2. 输入素材（8 套合成房源 JSON/CSV + 4 张原创 SVG 参考图 + 生成脚本 + 授权说明） | [`materials/properties.json`](materials/properties.json)、[`materials/properties.csv`](materials/properties.csv)、[`materials/images/`](materials/images/)、[`materials/generate_materials.py`](materials/generate_materials.py)、[`materials/SOURCES_LICENSE.md`](materials/SOURCES_LICENSE.md)（索引 [`assets/README.md`](assets/README.md)） |
| 3. 参考成品（React 18 + Vite 5 完整可运行代码 + 构建说明） | [`reference/`](reference/)（构建说明 [`reference/README.md`](reference/README.md)） |
| 3b. 附赠学习者起始骨架（纯 HTML + 原生 JS，函数留空供作答） | [`starter/`](starter/)（说明 [`starter/README.md`](starter/README.md)） |
| 4. 验收 Rubric（32 条是/否判据：视觉 10、功能 12、定量 10） | [`rubric/rubric.json`](rubric/rubric.json)、[`rubric/RUBRIC.md`](rubric/RUBRIC.md) |
| 自动化测试与一键复验 | `tests/calc.test.mjs`、`tests/e2e_test.py`、`tests/verify_rubric.py`、`tests/parent_independent_check.py`、`verify.sh` |
| 实测证据与交付报告 | `evidence/`（5 张真实浏览器截图、干净环境日志 `cleanroom_verify_8620.log`、变异与负例日志 `mutation_and_negative_check.log` 等）、`DELIVERY_REPORT.md` |

## 环境、一键启动与断网复现

- 运行环境：Node.js ≥ 18（实测 `v24.16.0`）、npm（实测 `11.13.0`）、Python 3.10+（实测 `3.12.3`）；E2E 需 Python Playwright 与 Chromium。
- 依赖锁定：`reference/package-lock.json` 锁定 `react 18.3.1`、`react-dom 18.3.1`、`vite 5.4.21`、`@vitejs/plugin-react`。首次执行 `npm ci` 需可访问 npm registry（或本地已预热 npm 缓存时用 `npm ci --offline`）。
- **断网/无外网复现**：仓库已包含构建好的静态产物 `reference/dist/`（若通过 git 分发因 `.gitignore` 未跟踪 `dist/`，可在有网机器 `npm ci && npm run build` 后拷贝 `dist/` 或离线 npm 缓存），随后直接用 `python -m http.server 8000 --bind 127.0.0.1 --directory reference/dist` 即可离线访问完整成品；单元测试 `node --test tests/calc.test.mjs` 不依赖任何 node_modules，可纯离线运行。

### 有网干净环境一键构建与全量测试

```bash
cd reference && npm ci && npm run build && cd ..
node --test tests/calc.test.mjs
python tests/e2e_test.py
python tests/verify_rubric.py
python tests/parent_independent_check.py
```

`tests/e2e_test.py` 与 `tests/verify_rubric.py` 会自动在操作系统分配的空闲端口启动临时 `python -m http.server` 指向 `reference/dist/`，测完自动关闭，无需手工启动服务器。手动预览端口默认 `4173`（`npm run preview -- --host 127.0.0.1 --port 4173`）或 `8000`（上述 `http.server`）。

## 授权

本题包内所有数据、SVG 图形、网页代码和文档均为本题原创（合成数据固定种子 `seed=8620`），采用 MIT License 释放（全文见根目录 [`LICENSE`](LICENSE)），**授权覆盖 AI 模型训练、评测与改写加工**，不含任何真实房产挂牌或客户个人信息。详见 `SOURCES.md`、`docs/source_license.md` 与 `materials/SOURCES_LICENSE.md`。
