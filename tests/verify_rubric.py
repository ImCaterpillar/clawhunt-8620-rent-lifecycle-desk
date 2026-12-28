#!/usr/bin/env python3
"""补充核验脚本：在真实浏览器中逐条验证 Rubric 中可直接自动化的补充判据。

产出 evidence/rubric_extra_check.log，并检查 rubric.json 结构（32 条、10/12/10、字段完整）。
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "evidence"
CHROME_EXE = r"C:\Users\Caterpillar\AppData\Local\ms-playwright\chromium-1243\chrome-win64\chrome.exe"


def main() -> None:
    rubric = json.loads((ROOT / "rubric/rubric.json").read_text(encoding="utf-8"))
    items = rubric["items"]
    assert len(items) == 32, f"rubric 条数应为 32，实际 {len(items)}"
    cats = {}
    for it in items:
        assert set(["id", "category", "description", "pass_condition"]).issubset(it.keys())
        cats[it["category"]] = cats.get(it["category"], 0) + 1
    assert cats == {"visual": 10, "functional": 12, "quantitative": 10}, cats
    print(f"[PASS] rubric.json 结构校验通过：total={len(items)}, categories={cats}")

    import socket
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    server = subprocess.Popen(
        [sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"],
        cwd=str(ROOT / "reference/dist"), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    time.sleep(0.8)
    url = f"http://127.0.0.1:{port}/"
    try:
        with sync_playwright() as p:
            kw = {"headless": True, "args": ["--no-sandbox"]}
            if Path(CHROME_EXE).exists():
                kw["executable_path"] = CHROME_EXE
            b = p.chromium.launch(**kw)
            ctx = b.new_context(viewport={"width": 1280, "height": 800}, accept_downloads=True)
            pg = ctx.new_page()
            pg.goto(url, wait_until="networkidle")

            # V04 scope-note
            note = pg.locator("[data-testid='scope-note']").inner_text()
            assert "累计现金流支出口径" in note and "一次性计入" in note
            print("[PASS] V04 scope-note 明确标注「累计现金流支出口径」与「一次性计入」")

            # V10 deposit-note
            dep = pg.locator("[data-testid='deposit-note']").inner_text()
            assert "11,200.00" in dep and "不计入" in dep
            print("[PASS] V10 押金提示含金额 11,200.00 与「不计入」")

            # F05 展开全部 1-30 年切换
            assert pg.locator("[data-testid='cf-row']").count() == 8
            pg.locator("[data-testid='toggle-all-years']").click()
            assert pg.locator("[data-testid='cf-row']").count() == 30
            pg.locator("[data-testid='toggle-all-years']").click()
            assert pg.locator("[data-testid='cf-row']").count() == 8
            print("[PASS] F05 展开全部 1–30 年（30 行）与收起关键档位（8 行）切换正确")

            # Q07 贷款 5 年后月供封顶
            pg.locator("[data-testid='loan-years-input']").fill("5")
            pg.locator("[data-testid='year-chip'][data-year='10']").click()
            pg.wait_for_timeout(80)
            cm10 = pg.locator("[data-testid='cf-row'][data-year='10'] [data-cell='cumMortgage']").inner_text()
            cm5 = pg.locator("[data-testid='cf-row'][data-year='5'] [data-cell='cumMortgage']").inner_text()
            assert cm10 == cm5, f"贷款结清后累计月供应相同: {cm5} vs {cm10}"
            print(f"[PASS] Q07 贷款 5 年结清后第 5 年与第 10 年累计月供均为 {cm5}（完全相等）")

            # F09 柱状图模式柱子数量 >= 60
            pg.locator("[data-testid='chart-mode-bar']").click()
            rect_count = pg.locator("[data-testid='cashflow-chart'] rect").count()
            assert rect_count >= 60
            print(f"[PASS] F09 柱状图模式数据柱 rect 数量 {rect_count} >= 60")

            # F08 下限 2 个方案限制
            for val in ["H03", "H01"]:
                pg.locator(f"[data-testid='plan-checkbox'][value='{val}']").click()
            assert pg.locator("[data-testid='ranking-row']").count() == 2
            pg.locator("[data-testid='plan-checkbox'][value='H02']").click()
            assert pg.locator("[data-testid='ranking-row']").count() == 2
            assert pg.locator("[data-testid='plan-limit-hint']").is_visible()
            print("[PASS] F08 候选方案下限 2 个约束与提示正确")

            # Q10 CSV 与页面数值一致
            with pg.expect_download() as di:
                pg.locator("[data-testid='export-csv-btn']").click()
            dl = di.value
            raw = Path(dl.path()).read_bytes().decode("utf-8-sig").strip().split("\r\n")[1:]
            for i, line in enumerate(raw):
                cols = line.split(",")
                yr = cols[0]
                page_buy = pg.locator(f"[data-testid='cf-row'][data-year='{yr}'] [data-cell='totalBuy']").inner_text().replace(",", "")
                assert abs(float(cols[7]) - float(page_buy)) < 0.01, f"{yr}: {cols[7]} vs {page_buy}"
            print("[PASS] Q10 CSV 各行买房支出与页面表格完全相等（误差 <0.01）")
            b.close()
    finally:
        server.terminate()
        server.wait(timeout=5)


if __name__ == "__main__":
    main()
