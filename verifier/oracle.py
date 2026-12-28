#!/usr/bin/env python3
"""《栖湾找房》独立复算器（只依赖 Python 标准库，不引用参考解）。

口径以 task/brief.md 为准。本文件供验收器与测试计算期望值，也可单独运行
输出关键期望结果，便于人工核对。
"""
from __future__ import annotations

import argparse
import json
from decimal import Decimal, ROUND_HALF_UP, getcontext
from pathlib import Path

getcontext().prec = 50

SORT_KEYS = ("latest", "price_asc", "price_desc", "unit_asc", "unit_desc", "area_desc")
TAG_FILTER_KEYS = (
    "近地铁",
    "满五年",
    "南北通透",
    "精装修",
    "电梯房",
    "带车位",
    "学区房",
    "随时可看",
)


def half_up(value: Decimal | float | int, digits: int = 0) -> Decimal:
    quantum = Decimal(1).scaleb(-digits)
    if not isinstance(value, Decimal):
        value = Decimal(str(value))
    return value.quantize(quantum, rounding=ROUND_HALF_UP)


def round_int(value: Decimal | float | int) -> int:
    return int(half_up(value, 0))


def load_bundle(listings_path: str | Path) -> dict:
    path = Path(listings_path)
    bundle = json.loads(path.read_text(encoding="utf-8"))
    if "listings" not in bundle:
        raise ValueError("listings.json 缺少 listings")
    return bundle


def listings_of(bundle: dict) -> list[dict]:
    return bundle["listings"]


def unit_price(listing: dict) -> int:
    """总价→单价：priceWan*10000/areaSqm，0.5 入到元。"""
    value = Decimal(listing["priceWan"]) * Decimal(10000) / Decimal(str(listing["areaSqm"]))
    return int(half_up(value, 0))


def filter_listings(
    listings: list[dict],
    *,
    district: str | None = None,
    rooms: int | None = None,
    price_min: float | None = None,
    price_max: float | None = None,
    area_min: float | None = None,
    area_max: float | None = None,
    tags: list[str] | None = None,
    keyword: str | None = None,
) -> list[dict]:
    """按 brief 的口径筛选：类别之间 AND；tags 全部命中；keyword 子串。"""
    selected_tags = list(tags or [])
    needle = (keyword or "").strip().casefold()
    result: list[dict] = []
    for listing in listings:
        if district is not None and listing["district"] != district:
            continue
        if rooms is not None:
            if rooms >= 4:
                if listing["rooms"] < 4:
                    continue
            elif listing["rooms"] != rooms:
                continue
        if price_min is not None and listing["priceWan"] < price_min:
            continue
        if price_max is not None and listing["priceWan"] > price_max:
            continue
        if area_min is not None and listing["areaSqm"] < area_min:
            continue
        if area_max is not None and listing["areaSqm"] > area_max:
            continue
        if any(tag not in listing["tags"] for tag in selected_tags):
            continue
        if needle:
            haystack = " ".join(
                [
                    listing["title"],
                    listing["community"],
                    listing["district"],
                    listing["description"],
                    *listing["tags"],
                ]
            ).casefold()
            if needle not in haystack:
                continue
        result.append(listing)
    return result


def sort_listings(listings: list[dict], sort_key: str = "latest") -> list[dict]:
    if sort_key not in SORT_KEYS:
        raise ValueError(f"unknown sort key: {sort_key}")
    if sort_key == "latest":
        return sorted(sorted(listings, key=lambda item: item["id"]), key=lambda item: item["listedAt"], reverse=True)
    if sort_key == "price_asc":
        return sorted(listings, key=lambda item: (item["priceWan"], item["id"]))
    if sort_key == "price_desc":
        return sorted(listings, key=lambda item: (-item["priceWan"], item["id"]))
    if sort_key == "unit_asc":
        return sorted(listings, key=lambda item: (unit_price(item), item["id"]))
    if sort_key == "unit_desc":
        return sorted(listings, key=lambda item: (-unit_price(item), item["id"]))
    if sort_key == "area_desc":
        return sorted(listings, key=lambda item: (-item["areaSqm"], item["id"]))
    raise AssertionError(sort_key)


def filter_and_sort(listings: list[dict], filters: dict, sort_key: str = "latest") -> list[dict]:
    clean = {key: value for key, value in filters.items() if value not in (None, "", [])}
    return sort_listings(filter_listings(listings, **clean), sort_key)


def amortization(
    price_wan: float,
    down_payment_pct: float = 30,
    years: int = 30,
    annual_rate_pct: float = 3.10,
) -> dict:
    """等额本息。返回精确到分的人民币金额。"""
    price = Decimal(str(price_wan)) * Decimal(10000)
    down_ratio = Decimal(str(down_payment_pct)) / Decimal(100)
    principal = price * (Decimal(1) - down_ratio)
    annual_rate = Decimal(str(annual_rate_pct)) / Decimal(100)
    monthly_rate = annual_rate / Decimal(12)
    months = Decimal(int(years) * 12)
    growth = (Decimal(1) + monthly_rate) ** months
    monthly_exact = principal * monthly_rate * growth / (growth - Decimal(1))
    total_interest_exact = monthly_exact * months - principal
    return {
        "downPaymentYuan": float(half_up(price * down_ratio, 2)),
        "loanYuan": float(half_up(principal, 2)),
        "monthlyPayment": float(half_up(monthly_exact, 2)),
        "totalInterest": float(half_up(total_interest_exact, 2)),
        "totalPayment": float(half_up(principal + total_interest_exact, 2)),
        "months": int(years) * 12,
    }


def market_overview(listings: list[dict]) -> dict:
    total_value = sum(Decimal(item["priceWan"]) * Decimal(10000) for item in listings)
    total_area = sum(Decimal(str(item["areaSqm"])) for item in listings)
    districts: dict[str, dict] = {}
    for district in sorted({item["district"] for item in listings}):
        rows = [item for item in listings if item["district"] == district]
        value = sum(Decimal(item["priceWan"]) * Decimal(10000) for item in rows)
        area = sum(Decimal(str(item["areaSqm"])) for item in rows)
        districts[district] = {
            "count": len(rows),
            "avgUnitPrice": round_int(value / area),
        }
    rows = [
        {"district": district, **payload}
        for district, payload in districts.items()
    ]
    rows.sort(key=lambda item: (-item["avgUnitPrice"], item["district"]))
    return {
        "listingCount": len(listings),
        "avgUnitPrice": round_int(total_value / total_area),
        "districts": rows,
    }


def price_change_pct(listing: dict) -> float:
    history = listing["priceHistory"]
    first = Decimal(history[0]["priceWan"])
    last = Decimal(history[-1]["priceWan"])
    return float(half_up((last - first) / first * Decimal(100), 1))


def compare_highlights(listings: list[dict]) -> dict:
    if not listings:
        return {"cheapestPrice": [], "cheapestUnit": [], "largestArea": []}
    prices = [item["priceWan"] for item in listings]
    units = [unit_price(item) for item in listings]
    areas = [item["areaSqm"] for item in listings]
    return {
        "cheapestPrice": [item["id"] for item in listings if item["priceWan"] == min(prices)],
        "cheapestUnit": [item["id"] for item in listings if unit_price(item) == min(units)],
        "largestArea": [item["id"] for item in listings if item["areaSqm"] == max(areas)],
    }


def slot_stats(listing: dict) -> dict:
    slots = listing["viewingSlots"]
    return {
        "total": len(slots),
        "available": sum(1 for slot in slots if not slot["booked"]),
        "booked": sum(1 for slot in slots if slot["booked"]),
    }


def expected_summary(listings: list[dict]) -> dict:
    """预置场景的期望值，供 verifier 与人工预研共用。"""
    scenarios = {
        "district-qixian": {"district": "栖湾新区"},
        "rooms-3-price-500": {"rooms": 3, "price_max": 500},
        "tag-metro-school": {"tags": ["近地铁", "学区房"]},
        "keyword-lanting": {"keyword": "澜庭"},
        "combined": {"district": "北岸新城", "rooms": 2, "price_max": 300, "area_min": 75},
        "tag-metro": {"tags": ["近地铁"]},
        "price-under-300": {"price_max": 300},
        "area-over-120": {"area_min": 120},
        "rooms-4": {"rooms": 4},
        "price-300-500-room-3": {"rooms": 3, "price_min": 300, "price_max": 500},
    }
    scenario_results = {}
    for name, filters in scenarios.items():
        rows = filter_and_sort(listings, filters, "latest")
        scenario_results[name] = {
            "filters": filters,
            "count": len(rows),
            "ids": [item["id"] for item in rows],
            "sortedLatest": [item["id"] for item in rows],
        }
    sorted_examples = {
        key: [item["id"] for item in sort_listings(listings, key)][:8] for key in SORT_KEYS
    }
    return {
        "count": len(listings),
        "market": market_overview(listings),
        "scenarios": scenario_results,
        "sortExamples": sorted_examples,
        "sampleUnitPrices": {item["id"]: unit_price(item) for item in listings[:3]},
        "sampleMortgage": {
            "QW-001-default": amortization(
                next(item["priceWan"] for item in listings if item["id"] == "QW-001")
            ),
            "QW-010-40pct-20y-3.1": amortization(
                next(item["priceWan"] for item in listings if item["id"] == "QW-010"),
                40,
                20,
                3.10,
            ),
        },
        "samplePriceChange": {
            item["id"]: price_change_pct(item) for item in listings[:3]
        },
        "slots": {item["id"]: slot_stats(item) for item in listings[:3]},
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--data",
        default=str(Path(__file__).resolve().parents[1] / "materials" / "data" / "listings.json"),
    )
    parser.add_argument("--out")
    args = parser.parse_args()
    bundle = load_bundle(args.data)
    payload = expected_summary(listings_of(bundle))
    text = json.dumps(payload, ensure_ascii=False, indent=2)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8", newline="\n")
    print(text)


if __name__ == "__main__":
    main()
