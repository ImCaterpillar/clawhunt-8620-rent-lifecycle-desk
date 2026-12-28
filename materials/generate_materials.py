#!/usr/bin/env python3
"""生成《租金全周期台：首付与年成本对比》原创合成脱敏数据集与原创几何 SVG 配图。

- 固定随机种子（seed=8620），输出完全可复现。
- 所有小区名称、板块名称、价格、租金均为虚构合成示意值，不对应任何真实房源或真实个人。
- 同时把 properties.json 同步到 reference/src/data/ 与 starter/data/，保证三处一致。
"""
from __future__ import annotations

import csv
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SEED = 8620

RAW_PROPERTIES = [
    # id, 小区名(虚构), 板块示意, 户型, 面积, 总价, 首付档位, 默认首付, 贷款年限, 年利率, 月物业费, 参考月租
    ("H01", "澄湾景苑", "云澜东岸·示意板块", "两室一厅", 78.5, 2680000, [0.2, 0.3, 0.4], 0.30, 30, 0.036, 420, 5600),
    ("H02", "青屿华庭", "青屿北岸·示意板块", "三室两厅", 108.0, 3850000, [0.2, 0.3, 0.4], 0.30, 30, 0.0365, 580, 7800),
    ("H03", "星河云筑", "星港科创·示意板块", "一室一厅", 52.0, 1750000, [0.2, 0.3, 0.4], 0.30, 25, 0.037, 310, 8900),
    ("H04", "枫林悦府", "枫林半山·示意板块", "三室两厅", 126.0, 4600000, [0.3, 0.35, 0.4], 0.35, 30, 0.0355, 760, 9200),
    ("H05", "鹿鸣春晓", "鹿鸣新城·示意板块", "两室两厅", 89.0, 3120000, [0.2, 0.3, 0.4], 0.30, 20, 0.0345, 500, 6300),
    ("H06", "汀兰雅苑", "汀兰水岸·示意板块", "两室一厅", 74.0, 2360000, [0.2, 0.25, 0.3], 0.25, 30, 0.036, 390, 4950),
    ("H07", "远岫名邸", "远岫西山·示意板块", "四室两厅", 142.0, 6180000, [0.3, 0.4, 0.5], 0.40, 30, 0.034, 980, 11800),
    ("H08", "拾光里弄", "拾光老城·示意板块", "一室一厅", 46.0, 1520000, [0.2, 0.3, 0.4], 0.30, 20, 0.0375, 280, 5950),
]


def build_properties() -> list[dict]:
    rng = random.Random(SEED)
    items = []
    for idx, row in enumerate(RAW_PROPERTIES):
        (pid, name, district, layout, area, price, opts, default_down, loan_years,
         rate, fee, rent) = row
        # 仅用于生成稳定、非敏感的业务备注编号，不参与任何计算
        code = f"SYN-{rng.randint(10000, 99999)}"
        items.append({
            "id": pid,
            "code": code,
            "name": name,
            "district_label": district,
            "layout": layout,
            "area_sqm": area,
            "total_price": price,
            "down_payment_options": opts,
            "default_down_ratio": default_down,
            "loan_years": loan_years,
            "annual_rate": rate,
            "monthly_property_fee": fee,
            "monthly_rent": rent,
            "buy_agency_fee_rate": 0.02,
            "rent_deposit_months": 2,
            "is_synthetic": True,
            "note": "合成脱敏示意房源；不对应真实楼盘、真实业主或任何联系方式。",
            "sort_seed_index": idx,
        })
    return items


def write_json_and_csv(items: list[dict]) -> None:
    meta = {
        "dataset_name": "租金全周期台·合成脱敏房源数据集 v1.0",
        "seed": SEED,
        "license": "MIT（100% 原创合成数据，允许 AI 模型训练、评测与改写加工）",
        "privacy_note": "全部小区名称、板块、价格、租金均为虚构合成示意，不含真实房产信息、真实客户姓名或电话。",
        "units": {
            "total_price": "元",
            "monthly_property_fee": "元/月",
            "monthly_rent": "元/月",
            "down_payment_options": "比例小数（如 0.3 表示 30%）",
            "annual_rate": "年利率小数（如 0.036 表示 3.6%）",
            "buy_agency_fee_rate": "买房中介佣金率（按房屋总价一次性计取）",
            "rent_deposit_months": "租房押金月数（单独展示资金占用，不计入累计净支出）",
        },
    }
    payload = {"meta": meta, "properties": items}
    text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    (HERE / "properties.json").write_text(text, encoding="utf-8")
    for target in [ROOT / "reference/src/data/properties.json", ROOT / "starter/data/properties.json"]:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")

    fields = [
        "id", "name", "district_label", "layout", "area_sqm", "total_price",
        "down_payment_options", "default_down_ratio", "loan_years", "annual_rate",
        "monthly_property_fee", "monthly_rent", "buy_agency_fee_rate", "rent_deposit_months",
    ]
    for csv_path in [HERE / "properties.csv", ROOT / "starter/data/properties.csv"]:
        with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(fields)
            for it in items:
                writer.writerow([
                    it["id"], it["name"], it["district_label"], it["layout"], it["area_sqm"],
                    it["total_price"], "|".join(f"{x:.2f}" for x in it["down_payment_options"]),
                    f"{it['default_down_ratio']:.2f}", it["loan_years"], f"{it['annual_rate']:.4f}",
                    it["monthly_property_fee"], it["monthly_rent"],
                    f"{it['buy_agency_fee_rate']:.2f}", it["rent_deposit_months"],
                ])


def svg_wrap(width: int, height: int, title: str, body: str) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{title}">
  <title>{title}</title>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#f8fafc"/>
      <stop offset="100%" stop-color="#eef2ff"/>
    </linearGradient>
  </defs>
  <rect width="{width}" height="{height}" rx="18" fill="url(#bg)"/>
  {body}
</svg>
'''


def build_svgs() -> None:
    out = HERE / "images"
    out.mkdir(parents=True, exist_ok=True)

    # 1. 成本构成几何示意
    body1 = '''
  <text x="36" y="52" font-family="Microsoft YaHei, sans-serif" font-size="22" font-weight="700" fill="#0f172a">买房前期投入 vs 租房月度投入（原创示意）</text>
  <text x="36" y="80" font-family="Microsoft YaHei, sans-serif" font-size="14" fill="#475569">首付与佣金一次性计入第 0 期；月供、物业费、租金按期数展开</text>
  <rect x="40" y="116" width="250" height="310" rx="14" fill="#ffffff" stroke="#cbd5e1"/>
  <polygon points="70,180 165,112 260,180" fill="#2563eb"/>
  <rect x="92" y="180" width="146" height="120" fill="#3b82f6"/>
  <rect x="146" y="238" width="38" height="62" fill="#dbeafe"/>
  <rect x="106" y="198" width="28" height="28" fill="#bfdbfe"/>
  <rect x="196" y="198" width="28" height="28" fill="#bfdbfe"/>
  <rect x="68" y="316" width="194" height="34" rx="6" fill="#1d4ed8"/>
  <text x="165" y="339" text-anchor="middle" font-family="Microsoft YaHei, sans-serif" font-size="15" font-weight="700" fill="#ffffff">一次性：首付 + 佣金</text>
  <rect x="68" y="362" width="92" height="40" rx="6" fill="#dbeafe"/>
  <text x="114" y="388" text-anchor="middle" font-family="Microsoft YaHei, sans-serif" font-size="14" fill="#1e40af">月供</text>
  <rect x="170" y="362" width="92" height="40" rx="6" fill="#e0e7ff"/>
  <text x="216" y="388" text-anchor="middle" font-family="Microsoft YaHei, sans-serif" font-size="14" fill="#3730a3">物业费</text>
  <rect x="330" y="116" width="310" height="310" rx="14" fill="#ffffff" stroke="#cbd5e1"/>
  <g fill="#0d9488">
    <rect x="356" y="330" width="24" height="70" rx="3"/><rect x="388" y="310" width="24" height="90" rx="3"/>
    <rect x="420" y="292" width="24" height="108" rx="3"/><rect x="452" y="274" width="24" height="126" rx="3"/>
    <rect x="484" y="256" width="24" height="144" rx="3"/><rect x="516" y="238" width="24" height="162" rx="3"/>
    <rect x="548" y="220" width="24" height="180" rx="3"/><rect x="580" y="202" width="24" height="198" rx="3"/>
  </g>
  <line x1="352" y1="400" x2="616" y2="400" stroke="#64748b" stroke-width="2"/>
  <text x="485" y="168" text-anchor="middle" font-family="Microsoft YaHei, sans-serif" font-size="17" font-weight="700" fill="#0f766e">月租 × 12 × 年数</text>
  <text x="485" y="192" text-anchor="middle" font-family="Microsoft YaHei, sans-serif" font-size="13" fill="#64748b">押金单独列示，不计入支出</text>
'''
    (out / "01_cost_structure.svg").write_text(svg_wrap(680, 456, "买房与租房成本结构几何示意", body1), encoding="utf-8")

    # 2. 累计现金流交叉示意
    body2 = '''
  <text x="36" y="52" font-family="Microsoft YaHei, sans-serif" font-size="22" font-weight="700" fill="#0f172a">累计成本曲线与回本交叉点（原创几何示意）</text>
  <line x1="80" y1="370" x2="620" y2="370" stroke="#475569" stroke-width="2"/>
  <line x1="80" y1="370" x2="80" y2="100" stroke="#475569" stroke-width="2"/>
  <g stroke="#e2e8f0" stroke-dasharray="4 4"><line x1="80" y1="300" x2="620" y2="300"/><line x1="80" y1="230" x2="620" y2="230"/><line x1="80" y1="160" x2="620" y2="160"/></g>
  <path d="M80,356 L180,298 L280,246 L380,204 L480,164 L600,116" fill="none" stroke="#2563eb" stroke-width="5" stroke-linecap="round"/>
  <path d="M80,356 L180,330 L280,304 L380,278 L480,252 L600,222" fill="none" stroke="#0d9488" stroke-width="5" stroke-linecap="round"/>
  <line x1="288" y1="100" x2="288" y2="370" stroke="#f59e0b" stroke-width="2" stroke-dasharray="6 5"/>
  <circle cx="288" cy="243" r="11" fill="#f59e0b" stroke="#ffffff" stroke-width="3"/>
  <rect x="316" y="112" width="204" height="52" rx="8" fill="#fffbeb" stroke="#f59e0b"/>
  <text x="418" y="134" text-anchor="middle" font-family="Microsoft YaHei, sans-serif" font-size="14" font-weight="700" fill="#92400e">回本点：租 − 买 ≥ 0</text>
  <text x="418" y="154" text-anchor="middle" font-family="Microsoft YaHei, sans-serif" font-size="12" fill="#b45309">此后买房累计现金流支出更低</text>
  <text x="516" y="108" font-family="Microsoft YaHei, sans-serif" font-size="13" fill="#1d4ed8">— 累计买房支出</text>
  <text x="516" y="222" font-family="Microsoft YaHei, sans-serif" font-size="13" fill="#0f766e">— 累计租金支出</text>
  <text x="350" y="400" text-anchor="middle" font-family="Microsoft YaHei, sans-serif" font-size="13" fill="#475569">持有 / 租期（年） →</text>
'''
    (out / "02_cashflow_crossover.svg").write_text(svg_wrap(680, 430, "累计成本交叉与回本点示意", body2), encoding="utf-8")

    # 3. 首付档位与贷款月供关系几何示意
    body3 = '''
  <text x="36" y="52" font-family="Microsoft YaHei, sans-serif" font-size="22" font-weight="700" fill="#0f172a">首付比例档位如何改变月供（原创几何示意）</text>
  <text x="36" y="80" font-family="Microsoft YaHei, sans-serif" font-size="14" fill="#475569">贷款本金 P = 总价 − 首付；首付比例越高，月供压力越小但一次性投入越大</text>
  <rect x="48" y="120" width="120" height="240" rx="10" fill="#1d4ed8"/>
  <rect x="48" y="120" width="120" height="72" rx="10" fill="#93c5fd"/>
  <text x="108" y="162" text-anchor="middle" font-family="Microsoft YaHei, sans-serif" font-size="15" font-weight="700" fill="#1e3a8a">30% 首付</text>
  <text x="108" y="390" text-anchor="middle" font-family="Microsoft YaHei, sans-serif" font-size="15" fill="#0f172a">70% 贷款</text>
  <rect x="218" y="120" width="120" height="240" rx="10" fill="#1d4ed8"/>
  <rect x="218" y="120" width="120" height="96" rx="10" fill="#93c5fd"/>
  <text x="278" y="174" text-anchor="middle" font-family="Microsoft YaHei, sans-serif" font-size="15" font-weight="700" fill="#1e3a8a">40% 首付</text>
  <text x="278" y="390" text-anchor="middle" font-family="Microsoft YaHei, sans-serif" font-size="15" fill="#0f172a">60% 贷款</text>
  <g fill="#e0f2fe" stroke="#38bdf8">
    <rect x="410" y="156" width="210" height="54" rx="8"/><rect x="410" y="232" width="174" height="54" rx="8"/><rect x="410" y="308" width="132" height="54" rx="8"/>
  </g>
  <g font-family="Microsoft YaHei, sans-serif" font-size="14" fill="#0c4a6e" font-weight="700">
    <text x="426" y="189">等额本息月供 M</text><text x="426" y="265">M = P·r·(1+r)ⁿ / …</text><text x="426" y="341">r=0 时 M = P/n</text>
  </g>
'''
    (out / "03_down_payment_tiers.svg").write_text(svg_wrap(680, 430, "首付档位与月供示意", body3), encoding="utf-8")

    # 4. 多方案差额排序几何示意
    body4 = '''
  <text x="36" y="52" font-family="Microsoft YaHei, sans-serif" font-size="22" font-weight="700" fill="#0f172a">多方案差额排序（第 N 年租−买累计差额升序示意）</text>
  <rect x="48" y="104" width="584" height="76" rx="10" fill="#fff7ed" stroke="#fdba74"/>
  <circle cx="84" cy="142" r="20" fill="#ea580c"/><text x="84" y="148" text-anchor="middle" font-family="Arial" font-size="18" font-weight="700" fill="#fff">1</text>
  <text x="120" y="134" font-family="Microsoft YaHei, sans-serif" font-size="16" font-weight="700" fill="#0f172a">方案 A（差额最小 / 最负）</text>
  <text x="120" y="160" font-family="Microsoft YaHei, sans-serif" font-size="14" fill="#9a3412">第 N 年累计差额：-186,420.50 元</text>
  <rect x="48" y="196" width="584" height="76" rx="10" fill="#f8fafc" stroke="#cbd5e1"/>
  <circle cx="84" cy="234" r="20" fill="#64748b"/><text x="84" y="240" text-anchor="middle" font-family="Arial" font-size="18" font-weight="700" fill="#fff">2</text>
  <text x="120" y="226" font-family="Microsoft YaHei, sans-serif" font-size="16" font-weight="700" fill="#0f172a">方案 B</text>
  <text x="120" y="252" font-family="Microsoft YaHei, sans-serif" font-size="14" fill="#334155">第 N 年累计差额：-92,310.00 元</text>
  <rect x="48" y="288" width="584" height="76" rx="10" fill="#ecfdf5" stroke="#6ee7b7"/>
  <circle cx="84" cy="326" r="20" fill="#059669"/><text x="84" y="332" text-anchor="middle" font-family="Arial" font-size="18" font-weight="700" fill="#fff">3</text>
  <text x="120" y="318" font-family="Microsoft YaHei, sans-serif" font-size="16" font-weight="700" fill="#0f172a">方案 C（差额最大）</text>
  <text x="120" y="344" font-family="Microsoft YaHei, sans-serif" font-size="14" fill="#065f46">第 N 年累计差额：+48,760.80 元</text>
'''
    (out / "04_plan_ranking.svg").write_text(svg_wrap(680, 400, "多方案差额排序示意", body4), encoding="utf-8")


if __name__ == "__main__":
    props = build_properties()
    write_json_and_csv(props)
    build_svgs()
    print(f"generated {len(props)} synthetic properties (seed={SEED}), CSV and 4 SVG illustrations.")
