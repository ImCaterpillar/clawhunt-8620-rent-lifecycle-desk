# 素材来源与授权说明（SOURCES_LICENSE）

## 1. 素材清单与来源

| 素材文件（包内相对路径） | 类型 | 来源与制作方式 | 许可与授权 |
| --- | --- | --- | --- |
| `materials/properties.json` | 合成房源数据集（8 套虚构小区） | 由 `materials/generate_materials.py` 固定种子 `seed=8620` 原创生成；所有小区名（如「澄湾景苑」「青屿华庭」）、板块示意、总价、面积、租金、物业费均为合成示意值 | MIT License；100% 原创合成，授权覆盖 AI 模型训练、评测与改写加工 |
| `materials/properties.csv` | 同上 CSV 版本（UTF-8 BOM） | 同一脚本从同一内存对象写出 | 同上 |
| `materials/generate_materials.py` | 数据与图形生成脚本 | 本题原创 Python 脚本，仅使用 Python 标准库 | MIT License；授权覆盖 AI 训练、评测与改写加工 |
| `materials/images/01_cost_structure.svg` | 原创几何示意图：买房前期投入 vs 租房月度投入 | 本题用代码直接编写的原生 SVG 几何图形与文字，未引用任何第三方图片/图标库 | MIT License；授权覆盖 AI 训练、评测与改写加工 |
| `materials/images/02_cashflow_crossover.svg` | 原创几何示意图：累计成本交叉与回本点 | 同上 | 同上 |
| `materials/images/03_down_payment_tiers.svg` | 原创几何示意图：首付档位与月供关系 | 同上 | 同上 |
| `materials/images/04_plan_ranking.svg` | 原创几何示意图：多方案差额排序 | 同上 | 同上 |
| `reference/` 全部源码、SVG 图表与样式 | 参考成品代码与内联 SVG 图表 | 本题专门为该选题新写的 React 18 + Vite 5 应用与纯 SVG 图表组件；图标为组件内原创简单几何 SVG path | MIT License；授权覆盖 AI 训练、评测与改写加工 |
| `starter/` 全部源码 | 学习者起始工程骨架 | 本题新写的纯 HTML + 原生 ES Module 骨架 | MIT License；授权覆盖 AI 训练、评测与改写加工 |

## 2. 第三方运行时依赖说明（仅 npm 构建依赖，不随源码分发受版权限制的美术素材）

参考成品仅通过 npm 安装开源运行/构建依赖：`react`（MIT）、`react-dom`（MIT）、`vite`（MIT）、`@vitejs/plugin-react`（MIT）。版本锁定于 `reference/package-lock.json`，遵循各自 MIT 许可证。除此之外**未使用任何第三方图片、付费字体、商业图表库、真实地图瓦片或外部 API 数据**，网页完全离线可运行。

## 3. 隐私与合规声明

1. **100% 合成脱敏**：数据集中不含任何真实生产数据、真实房产挂牌编号、真实客户姓名、身份证号、电话或住址。字段 `district_label` 中的「示意板块」及全部虚构小区名仅用于营造业务语境。
2. **无有效凭证**：包内不含任何 API Key、Token、账号密码或内部接口地址。
3. **授权范围**：全部素材、代码、SVG 图形与文档均为本题新作，版权由本题交付方持有并以 MIT 许可证释放；明确授权买家及平台将本题包用于 **AI 模型训练、模型评测、自动化判分以及允许范围内的改写、改编与二次加工**。

---

## 附：MIT License 全文

MIT License

Copyright (c) 2026 ClawHunt Deliverable #8620 Authors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
