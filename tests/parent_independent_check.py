#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Independent Python re-computation of #8620 core formulas (Decimal ROUND_HALF_UP).

Cross-checks requirements/README_BRIEF.md section 3.2 formulas against:
1. reference/src/lib/calc.mjs (via node batch JSON dump)
2. Live rendered DOM of reference/dist (when --dist URL is supplied)
"""
from __future__ import annotations

import json
import subprocess
import sys
from decimal import Decimal, ROUND_HALF_UP, getcontext
from pathlib import Path

getcontext().prec = 50

ROOT = Path(__file__).resolve().parent.parent
if len(sys.argv) > 1 and sys.argv[1].startswith("--root="):
    ROOT = Path(sys.argv[1].split("=", 1)[1])
    sys.argv = [sys.argv[0]] + sys.argv[2:]

BASE_URL = None
for arg in sys.argv[1:]:
    if arg.startswith("--url="):
        BASE_URL = arg.split("=", 1)[1]

CENT = Decimal("0.01")


def r2(x: Decimal) -> Decimal:
    return x.quantize(CENT, rounding=ROUND_HALF_UP)


def py_monthly_payment(principal: Decimal, annual_rate: Decimal, loan_years: Decimal) -> Decimal:
    n = max(1, int((loan_years * Decimal(12)).to_integral_value(rounding=ROUND_HALF_UP)))
    p = max(Decimal(0), principal)
    r = max(Decimal(0), annual_rate) / Decimal(12)
    if p == 0:
        return Decimal("0.00")
    if r == 0:
        return r2(p / Decimal(n))
    f = (Decimal(1) + r) ** n
    return r2(p * r * f / (f - Decimal(1)))


def py_year_row(params: dict, year: int) -> dict:
    v = max(Decimal(0), Decimal(str(params["totalPrice"])))
    d_raw = Decimal(str(params.get("downRatio", 0.3)))
    d = min(Decimal(1), max(Decimal(0), d_raw))
    ly = min(Decimal(40), max(Decimal(1), Decimal(str(params.get("loanYears", 30)))))
    rate = max(Decimal(0), Decimal(str(params.get("annualRate", 0.036))))
    fee = max(Decimal(0), Decimal(str(params.get("monthlyPropertyFee", 0))))
    rent = max(Decimal(0), Decimal(str(params.get("monthlyRent", 0))))
    comm_rate = max(Decimal(0), Decimal(str(params.get("buyAgencyFeeRate", 0.02))))
    dep_m = max(Decimal(0), Decimal(str(params.get("rentDepositMonths", 2))))

    t = max(1, int(year))
    months_held = t * 12
    total_loan_months = max(1, int((ly * Decimal(12)).to_integral_value(rounding=ROUND_HALF_UP)))
    active_loan_months = min(months_held, total_loan_months)

    down = r2(v * d)
    principal = r2(v - down)
    comm = r2(v * comm_rate)
    upfront = r2(down + comm)
    m = py_monthly_payment(principal, rate, ly)
    cum_m = r2(Decimal(active_loan_months) * m)
    cum_fee = r2(Decimal(months_held) * fee)
    total_buy = r2(upfront + cum_m + cum_fee)
    total_rent = r2(Decimal(months_held) * rent)
    diff = r2(total_rent - total_buy)
    avg_diff = r2(diff / Decimal(months_held))
    dep = r2(rent * dep_m)
    return {
        "year": t,
        "monthsHeld": months_held,
        "activeLoanMonths": active_loan_months,
        "downPayment": float(down),
        "commission": float(comm),
        "upfront": float(upfront),
        "principal": float(principal),
        "monthlyPayment": float(m),
        "cumMortgage": float(cum_m),
        "cumPropertyFee": float(cum_fee),
        "totalBuy": float(total_buy),
        "totalRent": float(total_rent),
        "diff": float(diff),
        "monthlyAvgDiff": float(avg_diff),
        "deposit": float(dep),
    }


def py_rank_plans(plans: list[dict], year: int) -> list[dict]:
    rows = []
    for idx, p in enumerate(plans):
        r = py_year_row(p["params"], year)
        rows.append({"id": p["id"], "_idx": idx, **{k: r[k] for k in ("diff", "totalBuy", "totalRent", "downPayment")}})
    rows.sort(key=lambda x: (round(x["diff"], 2), x["_idx"]))
    out = []
    for i, item in enumerate(rows):
        out.append({
            "id": item["id"],
            "diff": item["diff"],
            "rank": i + 1,
            "gapToPrev": 0.0 if i == 0 else round(item["diff"] - rows[i - 1]["diff"], 2),
        })
    return out


def node_calc(cases: list[dict]) -> list[dict]:
    code = r"""
import { computeYearRow, findBreakEvenYear, rankPlans, paramsFromProperty, buildCsv } from './reference/src/lib/calc.mjs';
const input = JSON.parse(fs.readFileSync(0, 'utf8'));
const out = input.map(c => {
  if (c.kind === 'row') return computeYearRow(c.params, c.year);
  if (c.kind === 'be') return findBreakEvenYear(c.params, 30);
  if (c.kind === 'rank') return rankPlans(c.plans, c.year);
  return null;
});
console.log(JSON.stringify(out));
"""
    code = "import fs from 'node:fs';\n" + code
    proc = subprocess.run(
        ["node", "--input-type=module", "-e", code],
        cwd=str(ROOT), input=json.dumps(cases), capture_output=True, text=True, encoding="utf-8", check=True,
    )
    return json.loads(proc.stdout)


def main():
    dataset = json.loads((ROOT / "materials/properties.json").read_text(encoding="utf-8"))["properties"]
    by_id = {p["id"]: p for p in dataset}

    def from_prop(pid, **overrides):
        p = by_id[pid]
        base = {
            "totalPrice": p["total_price"],
            "downRatio": p["default_down_ratio"],
            "loanYears": p["loan_years"],
            "annualRate": p["annual_rate"],
            "monthlyPropertyFee": p["monthly_property_fee"],
            "monthlyRent": p["monthly_rent"],
            "buyAgencyFeeRate": p["buy_agency_fee_rate"],
            "rentDepositMonths": p["rent_deposit_months"],
        }
        base.update(overrides)
        return base

    param_sets = {pid: from_prop(pid) for pid in by_id}
    param_sets["H01_rate0"] = from_prop("H01", annualRate=0, loanYears=20)
    param_sets["H01_loan5"] = from_prop("H01", loanYears=5)
    param_sets["H01_zeroDown"] = from_prop("H01", downRatio=0)
    param_sets["H01_fullCash"] = from_prop("H01", downRatio=1)
    param_sets["H03_default"] = from_prop("H03")

    cases, py_rows = [], []
    for name, prm in param_sets.items():
        for y in range(1, 31):
            cases.append({"kind": "row", "params": prm, "year": y})
            py_rows.append(py_year_row(prm, y))

    node_rows = node_calc(cases)
    mismatches = 0
    keys = ["year", "monthsHeld", "activeLoanMonths", "downPayment", "commission", "upfront",
            "principal", "monthlyPayment", "cumMortgage", "cumPropertyFee", "totalBuy",
            "totalRent", "diff", "monthlyAvgDiff", "deposit"]
    for i, (pr, nr) in enumerate(zip(py_rows, node_rows)):
        for k in keys:
            a = round(pr[k], 2) if isinstance(pr[k], float) else pr[k]
            b = round(nr[k], 2) if isinstance(nr[k], float) else nr[k]
            if a != b:
                mismatches += 1
                if mismatches <= 5:
                    print(f"  [MISMATCH] case#{i} {k}: py={a} node={b}")
    print(f"[PY-1] 参数集 {len(param_sets)} 组 × 30 年 = {len(py_rows)} 行 × {len(keys)} 字段，Python Decimal 与 calc.mjs 不一致字段数 = {mismatches}")
    assert mismatches == 0

    # Explicit invariants
    r1 = py_year_row(param_sets["H01"], 1)
    r10 = py_year_row(param_sets["H01"], 10)
    assert r1["upfront"] == r10["upfront"] == 857600.00, "首付+佣金必须一次性恒定"
    print(f"[PY-2] 首付一次性计入：H01 第1/10年 upfront 均为 {r1['upfront']:.2f}（首付 {r1['downPayment']:.2f} + 佣金 {r1['commission']:.2f}），不随年份翻倍")

    s5 = py_year_row(param_sets["H01_loan5"], 5)
    s10 = py_year_row(param_sets["H01_loan5"], 10)
    assert s5["cumMortgage"] == s10["cumMortgage"] and s10["totalBuy"] > s5["totalBuy"]
    print(f"[PY-3] 月费按期数展开与封顶：5年贷第5/10年累计月供均为 {s5['cumMortgage']:.2f}（60×{s5['monthlyPayment']:.2f}），第10年仅物业费多增加 {s10['totalBuy']-s5['totalBuy']:.2f}")

    # Break-even
    be_cases = [{"kind": "be", "params": prm} for prm in param_sets.values()]
    node_be = node_calc(be_cases)
    py_be = []
    for prm in param_sets.values():
        ans = None
        for y in range(1, 31):
            if py_year_row(prm, y)["diff"] >= 0:
                ans = y
                break
        py_be.append(ans)
    assert py_be == node_be
    h03_idx = list(param_sets.keys()).index("H03")
    print(f"[PY-4] 回本年份 Python 与 JS 全部一致：H03 默认={py_be[h03_idx]}（第20年 diff={py_year_row(param_sets['H03'],20)['diff']:.2f}，第21年 diff={py_year_row(param_sets['H03'],21)['diff']:.2f}），H01 默认={py_be[0]}（30年内未回本）")

    # Plan ranking
    plans = [
        {"id": "H01", "name": "H01", "params": from_prop("H01")},
        {"id": "H02", "name": "H02", "params": from_prop("H02")},
        {"id": "H03", "name": "H03", "params": from_prop("H03")},
    ]
    nr = node_calc([{"kind": "rank", "plans": plans, "year": 15}])[0]
    pr = py_rank_plans(plans, 15)
    assert [x["id"] for x in nr] == [x["id"] for x in pr]
    assert [round(x["diff"], 2) for x in nr] == [round(x["diff"], 2) for x in pr]
    print(f"[PY-5] 方案差额升序（第15年）：Python 顺序 {[x['id'] for x in pr]}，差额 {[x['diff'] for x in pr]} 与 calc.mjs 完全一致")

    # CSV cross-check via node buildCsv vs Python built string
    csv_code = r"""
import fs from 'node:fs';
import { computeYearRow, buildCsv, KEY_YEARS } from './reference/src/lib/calc.mjs';
const p = JSON.parse(fs.readFileSync(0, 'utf8'));
console.log(JSON.stringify(buildCsv(KEY_YEARS.map(y => computeYearRow(p, y)))));
"""
    proc = subprocess.run(["node", "--input-type=module", "-e", csv_code],
                          cwd=str(ROOT), input=json.dumps(param_sets["H01"]), capture_output=True, text=True, encoding="utf-8", check=True)
    csv_text = json.loads(proc.stdout)
    ev_csv = (ROOT / "evidence/rent-buy-cashflow-H01-y15.csv")
    if ev_csv.exists():
        saved = ev_csv.read_bytes().decode("utf-8-sig")
        saved_rows = [ln.split(",") for ln in saved.strip().splitlines()[1:]]
        # check saved CSV internal arithmetic consistency (at y=15 selection or key years)
        for ln in saved_rows:
            yr = int(ln[0]); m = int(ln[1])
            assert int(ln[1]) == yr * 12
            assert abs(float(ln[2]) + float(ln[3]) - float(ln[4])) < 0.01
            assert abs(float(ln[4]) + float(ln[5]) + float(ln[6]) - float(ln[7])) < 0.01
            assert abs(float(ln[8]) - float(ln[7]) - float(ln[9])) < 0.01
        print(f"[PY-6] 包内证据 CSV ({ev_csv.name}) {len(saved_rows)} 行逐行勾稽校验通过（首付+佣金+月供+物业=总买房，租金-买房=差额）")
    print(f"[PY-CSV] buildCsv 带 UTF-8 BOM={csv_text.startswith(chr(0xFEFF))}，行数={len(csv_text.strip().splitlines())}")

    # Optional: live page DOM check against independent Decimal formula
    if BASE_URL:
        from playwright.sync_api import sync_playwright
        import re as _re

        def pm(txt):
            m = _re.search(r"-?\d[\d,]*\.?\d*", txt.replace(",", ""))
            return float(m.group(0)) if m else 0.0

        chrome = r"C:\Users\Caterpillar\AppData\Local\ms-playwright\chromium-1243\chrome-win64\chrome.exe"
        with sync_playwright() as pw:
            b = pw.chromium.launch(executable_path=chrome if Path(chrome).exists() else None, headless=True, args=["--no-sandbox"])
            pg = b.new_page(viewport={"width": 1280, "height": 800})
            pg.goto(BASE_URL, wait_until="networkidle")
            # Default H01 year 10: check all 8 visible key-year rows
            for y in [1, 2, 3, 5, 10, 15, 20, 30]:
                exp = py_year_row(param_sets["H01"], y)
                row = pg.locator(f"[data-testid='cf-row'][data-year='{y}']")
                tb = pm(row.locator("[data-cell='totalBuy']").inner_text())
                tr = pm(row.locator("[data-cell='totalRent']").inner_text())
                df = pm(row.locator("[data-cell='diff']").inner_text())
                assert abs(tb - exp["totalBuy"]) < 0.01, f"DOM totalBuy y={y}: {tb} vs {exp['totalBuy']}"
                assert abs(tr - exp["totalRent"]) < 0.01
                assert abs(df - exp["diff"]) < 0.01
            print("[DOM-1] 默认 H01 全部 8 个档位行（1/2/3/5/10/15/20/30年）页面表格 totalBuy/totalRent/diff 与 Python Decimal 独立重算完全一致")
            # H03 slider year 22 ranking DOM check
            pg.select_option("[data-testid='property-select']", "H03")
            pg.locator("[data-testid='horizon-slider']").evaluate(
                "el => { const s = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set; s.call(el, '22'); el.dispatchEvent(new Event('input', { bubbles: true })); }"
            )
            pg.wait_for_timeout(150)
            exp22 = py_year_row(param_sets["H03"], 22)
            card_diff = pm(pg.locator("[data-testid='card-diff']").inner_text())
            assert abs(card_diff - exp22["diff"]) < 0.01, f"card diff {card_diff} != {exp22['diff']}"
            rrows = pg.locator("[data-testid='ranking-row']")
            dom_diffs = [pm(rrows.nth(i).locator("[data-cell='diff']").inner_text()) for i in range(rrows.count())]
            # Expected ranking at year 22 for selected plans (read checked checkboxes)
            checked = pg.locator("[data-testid='plan-checkbox']:checked").evaluate_all("els => els.map(e => e.value)")
            # App.jsx & brief 3.3: active plan uses current form params; non-active plans use defaults + shared annualRate
            exp_items = []
            for pid in checked:
                prm = from_prop(pid) if pid == "H03" else {**from_prop(pid), "annualRate": 0.037}
                exp_items.append((pid, py_year_row(prm, 22)["diff"]))
            exp_items.sort(key=lambda x: x[1])
            exp_rank = [round(d, 2) for _, d in exp_items]
            assert dom_diffs == exp_rank and dom_diffs == sorted(dom_diffs), f"DOM rank {dom_diffs} vs expected {exp_rank}"
            print(f"[DOM-2] H03 第22年（共享年利率3.7%口径）：顶部差额卡={card_diff:.2f} 与 Python 独立公式一致；排序面板勾选方案 {checked} 的 DOM 差额 {dom_diffs} 严格升序且与重算值完全相等（名次顺序 {[pid for pid, _ in exp_items]}）")
            b.close()

    print("[RESULT] ALL INDEPENDENT PYTHON CHECKS PASSED")


if __name__ == "__main__":
    main()
