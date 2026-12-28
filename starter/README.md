# `starter/` —— 学习者起始骨架（纯 HTML + 原生 JS）

本目录是题目附赠的简化起始工程：**不需要 npm、不需要打包工具**，直接起任意静态 HTTP 服务即可打开：

```bash
# 在包根目录执行
python -m http.server 8080
# 浏览器访问 http://localhost:8080/starter/
```

## 目录结构
- `index.html`：参数表单、对比表表头与排序区占位骨架；
- `styles.css`：基础布局与移动端媒体查询骨架；
- `js/calc.js`：**待学习者补全**的 5 个核心函数签名（`round2`、`monthlyPayment`、`computeYearRow`、`findBreakEvenYear`、`rankPlans`），当前函数体抛出 `TODO` 异常；
- `js/app.js`：已加载 `data/properties.json` 并填充房源下拉框，其余渲染与交互逻辑留给学习者实现；
- `data/properties.json` / `data/properties.csv`：与 `materials/` 完全一致的 8 套合成脱敏房源数据。

完整可运行标答请见 `reference/`。
