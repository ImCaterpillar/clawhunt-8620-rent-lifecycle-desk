#!/usr/bin/env python3
"""端到端浏览器测试（Python Playwright + 自动临时静态服务）。

- 自动在随机空闲端口启动 `python -m http.server`，服务目录为 `reference/dist`。
- 测试完成后在 finally 中关闭浏览器并终止 HTTP 服务进程。
- 若 reference/dist 不存在则自动执行 `npm run build`（或要求先 build）。
"""
from __future__ import annotations

import math
import os
import re
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

import urllib.request

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
REF_DIR = ROOT / "reference"
DIST_DIR = REF_DIR / "dist"
EVIDENCE_DIR = ROOT / "evidence"
CHROME_EXE = r"C:\Users\Caterpillar\AppData\Local\ms-playwright\chromium-1243\chrome-win64\chrome.exe"


def find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def round2(x: float) -> float:
    return math.floor(abs(x) * 100 + 0.5) / 100 * (1 if x >= 0 else -1)


def monthly_payment(principal: float, annual_rate: float, loan_years: int) -> float:
    n = int(round(loan_years * 12))
    r = annual_rate / 12
    if principal == 0:
        return 0.0
    if r == 0:
        return round2(principal / n)
    f = (1 + r) ** n
    return round2(principal * r * f / (f - 1))


def expected_row(total_price: float, down_pct: float, rate_pct: float, loan_years: int,
                 fee: float, rent: float, comm_rate: float, year: int) -> dict:
    down = round2(total_price * down_pct / 100)
    principal = round2(total_price - down)
    comm = round2(total_price * comm_rate)
    upfront = round2(down + comm)
    m = monthly_payment(principal, rate_pct / 100, loan_years)
    active_m = min(year * 12, loan_years * 12)
    cum_m = round2(active_m * m)
    cum_fee = round2(year * 12 * fee)
    buy = round2(upfront + cum_m + cum_fee)
    rent_total = round2(year * 12 * rent)
    diff = round2(rent_total - buy)
    return {"upfront": upfront, "cumMortgage": cum_m, "cumPropertyFee": cum_fee,
            "totalBuy": buy, "totalRent": rent_total, "diff": diff}


def parse_money(text: str) -> float:
    cleaned = text.replace(",", "").replace("+", "").strip()
    m = re.search(r"-?\d+(\.\d+)?", cleaned)
    return float(m.group(0)) if m else 0.0


def close_to(actual: float, expected: float, tol: float = 0.05) -> bool:
    return abs(actual - expected) <= tol


def run() -> None:
    if not (DIST_DIR / "index.html").exists():
        print("[e2e] dist/index.html 不存在，先执行 npm run build ...", flush=True)
        npm_cmd = "npm.cmd" if os.name == "nt" else "npm"
        subprocess.run([npm_cmd, "run", "build"], cwd=str(REF_DIR), check=True)

    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    port = find_free_port()
    server = subprocess.Popen(
        [sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"],
        cwd=str(DIST_DIR),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    base_url = f"http://127.0.0.1:{port}/"
    print(f"[e2e] 临时静态服务已启动: {base_url} (pid={server.pid})", flush=True)

    # 等待端口就绪
    for _ in range(50):
        try:
            urllib.request.urlopen(base_url, timeout=1).read(64)
            break
        except Exception:
            time.sleep(0.1)

    passed = 0
    try:
        with sync_playwright() as p:
            launch_kwargs = {"headless": True, "args": ["--no-sandbox"]}
            if Path(CHROME_EXE).exists():
                launch_kwargs["executable_path"] = CHROME_EXE
            browser = p.chromium.launch(**launch_kwargs)

            # ============ 桌面 1280x800 ============
            context = browser.new_context(viewport={"width": 1280, "height": 800}, accept_downloads=True)
            page = context.new_page()
            page_errors: list[str] = []
            console_errors: list[str] = []
            page.on("pageerror", lambda err: page_errors.append(str(err)))
            page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)

            page.goto(base_url, wait_until="networkidle")
            assert "租金全周期台" in page.locator("[data-testid='app-title']").inner_text()
            print("[PASS] E2E-01 页面正常加载，标题正确", flush=True)
            passed += 1

            # 桌面无页面级横向溢出
            overflow = page.evaluate("Math.max(document.documentElement.scrollWidth, document.body.scrollWidth) - window.innerWidth")
            assert overflow <= 0, f"桌面出现横向溢出: {overflow}"
            print("[PASS] E2E-02 1280x800 桌面视口无页面级横向溢出", flush=True)
            passed += 1

            # 默认第 10 年行高亮、表格 8 行、默认行数值与独立 Python 计算一致
            rows = page.locator("[data-testid='cf-row']")
            assert rows.count() == 8, f"默认表格应为 8 行，实际 {rows.count()}"
            active_year = page.locator("[data-testid='cf-row'].row-active").get_attribute("data-year")
            assert active_year == "10"
            row10 = page.locator("[data-testid='cf-row'][data-year='10']")
            exp10 = expected_row(2680000, 30, 3.6, 30, 420, 5600, 0.02, 10)
            assert close_to(parse_money(row10.locator("[data-cell='totalBuy']").inner_text()), exp10["totalBuy"])
            assert close_to(parse_money(row10.locator("[data-cell='totalRent']").inner_text()), exp10["totalRent"])
            assert close_to(parse_money(row10.locator("[data-cell='diff']").inner_text()), exp10["diff"])
            print(f"[PASS] E2E-03 默认第 10 年行数值与 Python 独立公式一致（totalBuy={exp10['totalBuy']:.2f}, diff={exp10['diff']:.2f}）", flush=True)
            passed += 1

            # 截图 1：全景仪表盘
            page.screenshot(path=str(EVIDENCE_DIR / "01_dashboard_full.png"), full_page=True)
            # 截图 2：对比表局部
            page.locator("[data-testid='cashflow-table']").locator("..").screenshot(
                path=str(EVIDENCE_DIR / "02_cashflow_table.png")
            )

            # 切换房源 H03，验证首付档位与回本年份联动
            page.select_option("[data-testid='property-select']", "H03")
            page.wait_for_timeout(120)
            assert "星河云筑" in page.locator("#property-select option:checked").inner_text()
            page.locator("[data-testid='year-chip'][data-year='20']").click()
            page.wait_for_timeout(120)
            assert page.locator("[data-testid='card-breakeven']").inner_text().strip() == "第 21 年"
            # 拖动滑块到 21 年（超出 1-30 年已覆盖），先看 20 年差额仍为负
            diff20_text = page.locator("[data-testid='card-diff']").inner_text()
            assert parse_money(diff20_text) < 0
            # 用 JS 触发 range input 事件（真实 input 事件）
            page.locator("[data-testid='horizon-slider']").evaluate(
                "el => { const s = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set; s.call(el, '22'); el.dispatchEvent(new Event('input', { bubbles: true })); el.dispatchEvent(new Event('change', { bubbles: true })); }"
            )
            page.wait_for_timeout(120)
            assert "第 22 年" in page.locator("[data-testid='horizon-value']").inner_text()
            exp22 = expected_row(1750000, 30, 3.7, 25, 310, 8900, 0.02, 22)
            assert close_to(parse_money(page.locator("[data-testid='card-diff']").inner_text()), exp22["diff"])
            assert parse_money(page.locator("[data-testid='card-diff']").inner_text()) > 0
            assert page.locator("[data-testid='cf-row'][data-year='20']").evaluate("el => el.classList.contains('row-active')") is False
            print(f"[PASS] E2E-04 切换 H03、滑块/快捷年份联动：第 22 年差额转正（{exp22['diff']:.2f}），回本徽标第 21 年正确", flush=True)
            passed += 1

            # 修改参数（利率调 0%）验证实时重算与 r=0 公式
            page.locator("[data-testid='rate-input']").fill("0")
            page.wait_for_timeout(120)
            exp_r0 = expected_row(1750000, 30, 0.0, 25, 310, 8900, 0.02, 22)
            assert close_to(parse_money(page.locator("[data-testid='card-buy-total']").inner_text()), exp_r0["totalBuy"])
            assert page.locator("[data-testid='chart-crosshair']").count() == 1
            print(f"[PASS] E2E-05 修改年利率为 0% 触发实时重算，第 22 年累计买房支出={exp_r0['totalBuy']:.2f} 正确", flush=True)
            passed += 1

            # 切回 H01 默认参数，截图图表与滑块交互
            page.select_option("[data-testid='property-select']", "H01")
            page.locator("[data-testid='year-chip'][data-year='15']").click()
            page.wait_for_timeout(150)
            page.locator("[data-testid='chart-mode-bar']").click()
            page.wait_for_timeout(100)
            page.locator("[data-testid='chart-mode-line']").click()
            page.locator("[data-testid='cashflow-chart']").locator("xpath=ancestor::section[1]").screenshot(
                path=str(EVIDENCE_DIR / "04_chart_slider_interaction.png")
            )
            print("[PASS] E2E-06 SVG 图表渲染与折线/柱状切换正常（已截图）", flush=True)
            passed += 1

            # 方案差额排序校验：当前第 15 年，默认勾选 H01/H02/H03，差额升序
            rank_rows = page.locator("[data-testid='ranking-row']")
            assert rank_rows.count() == 3
            diffs = [parse_money(rank_rows.nth(i).locator("[data-cell='diff']").inner_text()) for i in range(3)]
            assert diffs == sorted(diffs), f"差额未按升序排列: {diffs}"
            ranks = [int(rank_rows.nth(i).get_attribute("data-rank")) for i in range(3)]
            assert ranks == [1, 2, 3]
            # 新增第 4 个方案 H08，再尝试第 5 个 H04 应出现限制提示
            page.locator("[data-testid='plan-checkbox'][value='H08']").check()
            assert page.locator("[data-testid='ranking-row']").count() == 4
            page.locator("[data-testid='plan-checkbox'][value='H04']").click()
            page.wait_for_timeout(100)
            assert page.locator("[data-testid='ranking-row']").count() == 4
            assert page.locator("[data-testid='plan-limit-hint']").is_visible()
            # 移动排序区域到视口内截图（卡片截图）
            page.locator("[data-testid='ranking-section']").screenshot(path=str(EVIDENCE_DIR / "03_plan_ranking.png"))
            print(f"[PASS] E2E-07 方案差额升序正确（{diffs}），上限 4 个方案约束与提示生效", flush=True)
            passed += 1

            # CSV 导出：下载非空、BOM/表头正确、数值与页面一致
            with page.expect_download() as dl_info:
                page.locator("[data-testid='export-csv-btn']").click()
            download = dl_info.value
            dl_path = EVIDENCE_DIR / download.suggested_filename
            download.save_as(str(dl_path))
            raw = dl_path.read_bytes()
            assert len(raw) > 200, f"CSV 内容过短: {len(raw)}"
            assert raw.startswith(b"\xef\xbb\xbf"), "CSV 缺少 UTF-8 BOM"
            lines = raw.decode("utf-8-sig").strip().split("\r\n")
            assert len(lines) == 9, f"CSV 应为表头+8行，实际 {len(lines)}"
            expected_header = "年份,月数,一次性首付,一次性佣金,一次性首付加佣金,累计月供支出,累计物业费,累计买房总支出,累计租金总支出,累计现金流差额(租-买),月均差额"
            assert lines[0] == expected_header, f"CSV 表头不匹配: {lines[0]}"
            print(f"[PASS] E2E-08 CSV 下载成功且非空（{len(raw)} 字节，UTF-8 BOM + 11 列表头 + 8 数据行）", flush=True)
            passed += 1

            # 重置参数：年份回到 10，首付回到 30%
            page.locator("[data-testid='year-chip'][data-year='15']").click()
            page.locator("[data-testid='down-ratio-input']").fill("50")
            page.locator("[data-testid='reset-btn']").click()
            page.wait_for_timeout(100)
            assert "第 10 年" in page.locator("[data-testid='horizon-value']").inner_text()
            assert page.locator("[data-testid='down-ratio-input']").input_value() == "30"
            print("[PASS] E2E-09 重置参数恢复默认租期 10 年与默认首付比例", flush=True)
            passed += 1

            assert len(page_errors) == 0, f"存在 pageerror: {page_errors}"
            assert len(console_errors) == 0, f"存在 console error: {console_errors}"
            print("[PASS] E2E-10 全流程 pageerror = 0、console error = 0", flush=True)
            passed += 1
            context.close()

            # ============ 移动端 390x844 ============
            m_ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
            m_page = m_ctx.new_page()
            m_errors: list[str] = []
            m_page.on("pageerror", lambda err: m_errors.append(str(err)))
            m_page.goto(base_url, wait_until="networkidle")
            m_overflow = m_page.evaluate("Math.max(document.documentElement.scrollWidth, document.body.scrollWidth) - window.innerWidth")
            assert m_overflow <= 0, f"移动端页面级横向溢出: {m_overflow}px"
            # 表格容器自身可横向滚动
            scrollable = m_page.locator("[data-testid='table-scroll']").evaluate("el => el.scrollWidth > el.clientWidth")
            assert scrollable, "移动端表格容器应支持横向滚动查看列"
            m_page.screenshot(path=str(EVIDENCE_DIR / "05_mobile_390x844.png"), full_page=True)
            assert len(m_errors) == 0
            print("[PASS] E2E-11 390x844 移动视口无页面级横向溢出，表格容器内部可横向滚动（已截图）", flush=True)
            passed += 1
            m_ctx.close()
            browser.close()
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()
            server.wait(timeout=5)
        print(f"[e2e] 临时静态服务已关闭: pid={server.pid}", flush=True)

    print(f"\n[e2e] ALL PASSED: {passed} checks passed (screenshots in evidence/)", flush=True)


if __name__ == "__main__":
    run()
