#!/usr/bin/env python3
"""Reference acceptance tests for the Qiwan Homes item.

The oracle module computes expected values independently of solution/*.js.
Browser tests run against a local static server in an isolated context.
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest
from playwright.sync_api import expect

from verifier import oracle

ROOT = Path(__file__).resolve().parents[1]
MATERIALS = ROOT / "materials"
LISTING_BUNDLE = json.loads((MATERIALS / "data" / "listings.json").read_text(encoding="utf-8"))
AGENT_BUNDLE = json.loads((MATERIALS / "data" / "agents.json").read_text(encoding="utf-8"))
LISTINGS = LISTING_BUNDLE["listings"]
AGENTS = AGENT_BUNDLE["agents"]
BY_ID = {item["id"]: item for item in LISTINGS}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def assert_close(actual: float, expected: float, tolerance: float = 0.02) -> None:
    assert abs(float(actual) - float(expected)) <= tolerance, f"{actual} != {expected}"


def goto_home(page, base_url):
    page.goto(base_url)
    page.wait_for_selector('[data-testid="home-hero"]')


def goto_listings(page, base_url):
    page.goto(base_url + "#/listings")
    page.wait_for_selector('[data-testid="result-count"]')


def goto_detail(page, base_url, listing_id):
    page.goto(base_url + f"#/listing/{listing_id}")
    page.wait_for_selector('[data-testid="detail-title"], [data-testid="not-found"]')


def wait_result_count(page, count):
    expect(page.locator('[data-testid="result-count"]')).to_have_text(str(count))


def card_ids(page):
    return page.locator('[data-testid="listing-grid"] .listing-card').evaluate_all(
        "els => els.map(el => el.dataset.listingId)"
    )


def reset_filters(page):
    page.locator('[data-testid="filter-reset"]').click()


def load_all_listings(page):
    cards = page.locator('[data-testid="listing-grid"] .listing-card')
    for _ in range(6):
        more = page.locator('[data-testid="load-more"]')
        if more.count() == 0:
            break
        before = cards.count()
        more.click()
        expect(cards).to_have_count(before + 9)
    return cards


def open_booking_from_detail(page, base_url, listing_id):
    goto_detail(page, base_url, listing_id)
    page.locator('[data-testid="detail-book"]').click()
    page.wait_for_function("document.querySelector('#booking-dialog').open")


def fill_booking(page, name="测试看房人", phone="13800000000", slot_index=0):
    page.locator('#booking-slots input[name="booking-slot"]:not([disabled])').nth(slot_index).check()
    page.locator('[data-testid="booking-name"]').fill(name)
    page.locator('[data-testid="booking-phone"]').fill(phone)


def submit_booking_ok(page):
    page.locator('[data-testid="booking-submit"]').click()
    page.wait_for_function("!document.querySelector('#booking-dialog').open")
    expect(page.locator('[data-testid="toast"]')).to_contain_text("预约成功")


def add_init_storage(context, values: dict[str, object]):
    statements = []
    for key, value in values.items():
        raw = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
        statements.append(
            "localStorage.setItem(" + json.dumps(key) + ", " + json.dumps(raw) + ");"
        )
    context.add_init_script(" ".join(statements))


def text_value(page, selector, attr):
    return float(page.locator(selector).get_attribute(attr))


# ---------------------------------------------------------------------------
# Visual criteria
# ---------------------------------------------------------------------------


def test_v1_brand_nav_and_active_state(page, base_url):
    goto_home(page, base_url)
    expect(page.locator('[data-testid="brand"]')).to_contain_text("栖湾找房")
    for testid in ("nav-home", "nav-listings", "nav-compare", "nav-favorites", "nav-appointments"):
        expect(page.locator(f'[data-testid="{testid}"]')).to_be_visible()
    assert not page.locator('[data-testid="mobile-nav"]').is_visible()
    page.locator('[data-testid="nav-listings"]').click()
    page.wait_for_selector('[data-testid="result-count"]')
    expect(page.locator('[data-testid="nav-listings"]')).to_have_attribute("aria-current", "page")
    page.locator('[data-testid="listing-grid"] .card-title a').first.click()
    page.wait_for_selector('[data-testid="detail-title"]')
    expect(page.locator('[data-testid="nav-listings"]')).to_have_attribute("aria-current", "page")


def test_v2_home_hero_search_featured_agents(page, base_url):
    goto_home(page, base_url)
    hero = page.locator('[data-testid="home-hero"]')
    assert hero.evaluate("el => getComputedStyle(el).backgroundColor") == "rgb(18, 38, 58)"
    expect(page.locator("#home-title")).to_contain_text("把回家这件事")
    expect(page.locator('[data-testid="home-search-district"]')).to_be_visible()
    expect(page.locator('[data-testid="home-search-budget"]')).to_be_visible()
    expect(page.locator('[data-testid="home-search-layout"]')).to_be_visible()
    expect(page.locator('[data-testid="home-search-submit"]')).to_be_visible()
    expect(page.locator('[data-testid="featured-grid"] .listing-card')).to_have_count(3)
    expect(page.locator('[data-testid="agent-grid"] [data-testid="agent-card"]')).to_have_count(4)
    expect(page.locator('[data-testid="market-chart"] .market-row')).to_have_count(6)


def test_v3_listing_cards_layout_and_breakpoints(page, base_url):
    page.set_viewport_size({"width": 1440, "height": 900})
    goto_listings(page, base_url)
    card = page.locator('[data-testid="listing-grid"] .listing-card').first
    expect(card.locator("img")).to_have_count(1)
    expect(card.locator(".card-title")).to_have_count(1)
    expect(card.locator(".price-amount")).to_have_count(1)
    expect(card.locator('[data-testid="card-unit-price"]')).to_have_count(1)
    expect(card.locator(".card-facts")).to_have_count(1)
    expect(card.locator(".tag-row .tag").first).to_be_visible()
    expect(card.locator('[data-action="favorite"]')).to_have_count(1)
    expect(card.locator('[data-action="compare"]')).to_have_count(1)
    grid = page.locator('[data-testid="listing-grid"]')
    assert grid.evaluate("el => getComputedStyle(el).gridTemplateColumns.split(' ').length") == 3
    page.set_viewport_size({"width": 1024, "height": 900})
    page.wait_for_timeout(100)
    assert grid.evaluate("el => getComputedStyle(el).gridTemplateColumns.split(' ').length") == 2
    page.set_viewport_size({"width": 390, "height": 844})
    page.wait_for_timeout(100)
    assert grid.evaluate("el => getComputedStyle(el).gridTemplateColumns.split(' ').length") == 1


def test_v4_detail_layout_gallery_and_facts(page, base_url):
    goto_detail(page, base_url, "QW-001")
    expect(page.locator('[data-testid="detail-gallery-main"]')).to_be_visible()
    expect(page.locator('[data-testid="detail-gallery"] .gallery-thumb')).to_have_count(3)
    expect(page.locator('[data-testid="detail-title"]')).to_contain_text("澜庭花园")
    expect(page.locator('[data-testid="detail-price"]')).to_have_attribute("data-value", "242")
    expect(page.locator('[data-testid="detail-unit-price"]')).to_contain_text("49,794")
    expect(page.locator(".detail-facts")).to_contain_text("1室1厅1卫")
    expect(page.locator(".detail-facts")).to_contain_text("48.6㎡")
    expect(page.locator('[data-testid="detail-book"]')).to_be_visible()
    expect(page.locator('[data-testid="detail-favorite"]')).to_be_visible()
    expect(page.locator('[data-testid="detail-compare"]')).to_be_visible()
    assert page.locator(".detail-top").evaluate(
        "el => getComputedStyle(el).gridTemplateColumns.split(' ').length"
    ) == 2
    gallery_box = page.locator('[data-testid="detail-gallery"]').bounding_box()
    panel_box = page.locator(".detail-panel").bounding_box()
    assert gallery_box and panel_box and panel_box["x"] > gallery_box["x"]


def test_v5_compare_favorites_appointments_empty_states(page, base_url):
    for path, testid in (
        ("#/compare", "compare-empty"),
        ("#/favorites", "favorites-empty"),
        ("#/appointments", "appointments-empty"),
    ):
        page.goto(base_url + path)
        page.wait_for_selector(f'[data-testid="{testid}"]')
        expect(page.locator(f'[data-testid="{testid}"] .empty-state')).to_be_visible()
        expect(page.locator(f'[data-testid="{testid}"] .empty-state h2')).to_be_visible()


def test_v6_charts_and_mortgage_labels(page, base_url):
    goto_home(page, base_url)
    expect(page.locator('[data-testid="market-chart"] .market-row')).to_have_count(6)
    expect(page.locator('[data-testid="market-chart"] .market-track')).to_have_count(6)
    goto_detail(page, base_url, "QW-001")
    chart = page.locator('[data-testid="price-history-chart"]')
    expect(chart).to_be_visible()
    expect(chart).to_have_attribute("role", "img")
    expect(chart.locator(".spark-dot")).to_have_count(4)
    expect(page.locator('[data-testid="mortgage-card"]')).to_be_visible()
    for testid in ("mortgage-down", "mortgage-years", "mortgage-rate", "mortgage-monthly", "mortgage-interest"):
        expect(page.locator(f'[data-testid="{testid}"]')).to_be_visible()


def test_v7_breakpoint_boundary(page, base_url):
    page.set_viewport_size({"width": 860, "height": 900})
    goto_listings(page, base_url)
    expect(page.locator(".site-nav")).to_be_visible()
    expect(page.locator('[data-testid="mobile-nav"]')).to_be_hidden()
    grid = page.locator('[data-testid="listing-grid"]')
    assert grid.evaluate("el => getComputedStyle(el).gridTemplateColumns.split(' ').length") == 2
    page.set_viewport_size({"width": 859, "height": 900})
    page.wait_for_timeout(100)
    expect(page.locator(".site-nav")).to_be_hidden()
    expect(page.locator('[data-testid="mobile-nav"]')).to_be_visible()
    assert grid.evaluate("el => getComputedStyle(el).gridTemplateColumns.split(' ').length") == 2


def test_v7_mobile_responsive_and_filter_drawer(page, base_url):
    page.set_viewport_size({"width": 390, "height": 844})
    goto_home(page, base_url)
    assert page.evaluate(
        "() => document.documentElement.scrollWidth <= document.documentElement.clientWidth"
    )
    expect(page.locator('[data-testid="mobile-nav"]')).to_be_visible()
    assert not page.locator(".site-nav").is_visible()
    goto_listings(page, base_url)
    assert page.evaluate(
        "() => document.documentElement.scrollWidth <= document.documentElement.clientWidth"
    )
    grid = page.locator('[data-testid="listing-grid"]')
    assert grid.evaluate("el => getComputedStyle(el).gridTemplateColumns.split(' ').length") == 1
    open_button = page.locator('[data-testid="filter-open"]')
    expect(open_button).to_be_visible()
    open_button.click()
    page.wait_for_function("document.querySelector('#filters').classList.contains('is-open')")
    expect(page.locator('[data-testid="filter-backdrop"]')).to_be_visible()
    assert page.evaluate("() => getComputedStyle(document.body).overflow === 'hidden'")
    page.keyboard.press("Escape")
    page.wait_for_function("!document.querySelector('#filters').classList.contains('is-open')")
    assert not page.locator('[data-testid="filter-backdrop"]').is_visible()
    page.wait_for_function(
        "document.activeElement && document.activeElement.dataset.testid === 'filter-open'"
    )
    min_height = min(
        page.locator('[data-testid="mobile-nav"] a').evaluate_all(
            "els => els.map(el => el.getBoundingClientRect().height)"
        )
    )
    assert min_height >= 44
    page.set_viewport_size({"width": 320, "height": 700})
    page.wait_for_timeout(100)
    assert page.evaluate(
        "() => document.documentElement.scrollWidth <= document.documentElement.clientWidth"
    )


# ---------------------------------------------------------------------------
# Functional criteria
# ---------------------------------------------------------------------------


def test_f1_home_search_applies_filters(page, base_url):
    goto_home(page, base_url)
    page.select_option('[data-testid="home-search-district"]', "北岸新城")
    page.select_option('[data-testid="home-search-budget"]', "300-")
    page.select_option('[data-testid="home-search-layout"]', "2")
    page.locator('[data-testid="home-search-submit"]').click()
    page.wait_for_selector('[data-testid="result-count"]')
    expect(page.locator('[data-testid="filter-district"]')).to_have_value("北岸新城")
    expect(page.locator('[data-testid="filter-rooms"]')).to_have_value("2")
    expect(page.locator('[data-testid="filter-price-min"]')).to_have_value("")
    expect(page.locator('[data-testid="filter-price-max"]')).to_have_value("300")
    expected = oracle.filter_listings(LISTINGS, district="北岸新城", rooms=2, price_max=300)
    wait_result_count(page, len(expected))
    assert card_ids(page) == [item["id"] for item in oracle.sort_listings(expected, "latest")]
    expect(page.locator('[data-testid="sort-select"]')).to_have_value("latest")


def test_f2_filters_combine_and_keyword(page, base_url):
    goto_listings(page, base_url)
    reset_filters(page)
    page.fill('[data-testid="filter-keyword"]', "澜庭")
    wait_result_count(page, 3)
    page.fill('[data-testid="filter-area-min"]', "70")
    wait_result_count(page, 1)
    assert card_ids(page) == ["QW-003"]
    page.select_option('[data-testid="filter-rooms"]', "2")
    wait_result_count(page, 1)
    assert card_ids(page) == ["QW-003"]
    page.select_option('[data-testid="filter-rooms"]', "3")
    wait_result_count(page, 0)
    expect(page.locator('[data-testid="empty-state"]')).to_be_visible()
    reset_filters(page)
    wait_result_count(page, 36)
    expect(page.locator('[data-testid="filter-keyword"]')).to_have_value("")


def test_f3_sort_options(page, base_url):
    goto_listings(page, base_url)
    for key in ("latest", "price_asc", "price_desc", "unit_asc", "unit_desc", "area_desc"):
        page.select_option('[data-testid="sort-select"]', key)
        expected = [item["id"] for item in oracle.sort_listings(LISTINGS, key)[:9]]
        page.wait_for_function(
            "(first) => { const el = document.querySelector('[data-testid=listing-grid] .listing-card'); return el && el.dataset.listingId === first; }",
            arg=expected[0],
        )
        assert card_ids(page) == expected, key


def test_f4_load_more_reset_and_empty(page, base_url):
    goto_listings(page, base_url)
    wait_result_count(page, 36)
    expect(page.locator('[data-testid="listing-grid"] .listing-card')).to_have_count(9)
    for expected_visible in (18, 27, 36):
        page.locator('[data-testid="load-more"]').click()
        expect(page.locator('[data-testid="listing-grid"] .listing-card')).to_have_count(expected_visible)
    expect(page.locator('[data-testid="load-more"]')).to_have_count(0)
    page.select_option('[data-testid="filter-rooms"]', "3")
    page.fill('[data-testid="filter-price-max"]', "500")
    wait_result_count(page, 8)
    expect(page.locator('[data-testid="listing-grid"] .listing-card')).to_have_count(8)
    expect(page.locator('[data-testid="load-more"]')).to_have_count(0)
    reset_filters(page)
    wait_result_count(page, 36)
    expect(page.locator('[data-testid="listing-grid"] .listing-card')).to_have_count(9)
    expect(page.locator('[data-testid="sort-select"]')).to_have_value("latest")
    page.fill('[data-testid="filter-keyword"]', "没有这个小区")
    wait_result_count(page, 0)
    expect(page.locator('[data-testid="empty-state"]')).to_be_visible()
    page.locator('[data-testid="empty-state"] [data-action="reset-filters"]').click()
    wait_result_count(page, 36)
    expect(page.locator('[data-testid="empty-state"]')).to_have_count(0)


def test_f5_favorites_toggle_and_persist(page, base_url):
    goto_listings(page, base_url)
    favorite = page.locator('[data-listing-id="QW-001"] [data-action="favorite"]')
    expect(favorite).to_have_attribute("aria-pressed", "false")
    favorite.click()
    expect(favorite).to_have_attribute("aria-pressed", "true")
    expect(page.locator('[data-testid="nav-favorites"] .nav-count')).to_have_text("1")
    page.reload()
    page.wait_for_selector('[data-testid="result-count"]')
    expect(page.locator('[data-listing-id="QW-001"] [data-action="favorite"]')).to_have_attribute(
        "aria-pressed", "true"
    )
    page.locator('[data-testid="nav-favorites"]').click()
    page.wait_for_selector('[data-testid="favorites-grid"]')
    expect(page.locator('[data-testid="favorites-grid"] .listing-card')).to_have_count(1)
    page.locator('[data-testid="favorites-grid"] [data-action="favorite"]').click()
    page.wait_for_selector('[data-testid="favorites-empty"]')
    page.reload()
    page.wait_for_selector('[data-testid="favorites-empty"]')
    expect(page.locator('[data-testid="nav-favorites"] .nav-count')).to_be_hidden()


def test_f6_compare_limit_and_persist(page, base_url):
    goto_listings(page, base_url)
    for listing_id in ("QW-023", "QW-026", "QW-001"):
        button = page.locator(
            f'[data-testid="listing-card"][data-listing-id="{listing_id}"] [data-action="compare"]'
        )
        button.click()
        expect(button).to_have_attribute("aria-pressed", "true")
    fourth = page.locator(
        '[data-testid="listing-card"][data-listing-id="QW-033"] [data-action="compare"]'
    )
    fourth.click()
    expect(page.locator('[data-testid="toast"]')).to_contain_text("最多比较 3 套")
    expect(fourth).to_have_attribute("aria-pressed", "false")
    expect(page.locator('[data-testid="compare-tray"]')).to_be_visible()
    expect(page.locator('[data-testid="compare-count"]')).to_have_text("3")
    page.reload()
    page.wait_for_selector('[data-testid="result-count"]')
    expect(page.locator('[data-testid="nav-compare"] .nav-count')).to_have_text("3")
    expect(page.locator('[data-testid="compare-tray"]')).to_be_visible()
    page.locator('[data-testid="nav-compare"]').click()
    page.wait_for_selector('[data-testid="compare-table"]')
    expect(page.locator('[data-testid="compare-table"] thead th[data-listing-id]')).to_have_count(3)


def test_f7_compare_highlights(page, context, base_url):
    add_init_storage(context, {"qiwan:v1:compare": ["QW-001", "QW-002", "QW-003"]})
    page.goto(base_url + "#/compare")
    page.wait_for_selector('[data-testid="compare-table"]')
    page.set_default_timeout(6000)
    assert page.locator('[data-testid="compare-table"] .best-badge').count() == 3
    expect(
        page.locator('tr[data-row="price"] td[data-listing-id="QW-001"] .best-badge')
    ).to_have_text("总价最低")
    expect(
        page.locator('tr[data-row="unit"] td[data-listing-id="QW-003"] .best-badge')
    ).to_have_text("单价最低")
    expect(
        page.locator('tr[data-row="area"] td[data-listing-id="QW-003"] .best-badge')
    ).to_have_text("面积最大")
    page.locator(
        '[data-action="remove-compare"][data-listing-id="QW-003"]'
    ).click()
    page.wait_for_selector('[data-testid="compare-table"]')
    expect(
        page.locator('tr[data-row="unit"] td[data-listing-id="QW-002"] .best-badge')
    ).to_have_text("单价最低")
    expect(
        page.locator('tr[data-row="area"] td[data-listing-id="QW-002"] .best-badge')
    ).to_have_text("面积最大")
    page.locator(
        '[data-action="remove-compare"][data-listing-id="QW-002"]'
    ).click()
    page.wait_for_selector('[data-testid="compare-table"]')
    assert page.locator('[data-testid="compare-table"] .best-badge').count() == 0


def test_f8_detail_binding_gallery_and_not_found(page, base_url):
    goto_detail(page, base_url, "QW-001")
    main = page.locator('[data-testid="detail-gallery-main"]')
    first_src = main.get_attribute("src")
    page.locator('[data-testid="detail-gallery"] .gallery-thumb').nth(1).click()
    page.wait_for_function(
        "(previous) => document.querySelector('[data-testid=detail-gallery-main]').getAttribute('src') !== previous",
        arg=first_src,
    )
    assert main.get_attribute("src") != first_src
    expect(page.locator('[data-testid="detail-gallery"] .gallery-thumb').nth(1)).to_have_attribute(
        "aria-pressed", "true"
    )
    page.goto(base_url + "#/listing/QW-999")
    page.wait_for_selector('[data-testid="not-found"]')
    expect(page.locator('[data-testid="not-found"]')).to_contain_text("未找到该房源")


def test_f9_price_history_and_change(page, base_url):
    goto_detail(page, base_url, "QW-001")
    expect(page.locator('[data-testid="price-change"]')).to_have_text("+6.1%")
    chart = page.locator('[data-testid="price-history-chart"]')
    expect(chart).to_have_attribute("data-change-pct", "6.1")
    expect(chart.locator(".spark-dot")).to_have_count(4)
    page.goto(base_url + "#/listing/QW-002")
    page.wait_for_selector('[data-testid="detail-title"]')
    expect(page.locator('[data-testid="price-change"]')).to_have_text("-3.7%")


def test_f10_mortgage_updates_and_validation(page, base_url):
    goto_detail(page, base_url, "QW-001")
    default_expected = oracle.amortization(BY_ID["QW-001"]["priceWan"], 30, 30, 3.10)
    assert_close(
        text_value(page, '[data-testid="mortgage-monthly"]', "data-value"),
        default_expected["monthlyPayment"],
    )
    page.fill('[data-testid="mortgage-rate"]', "0")
    expect(page.locator('[data-testid="mortgage-error"]')).to_be_visible()
    expect(page.locator('[data-testid="mortgage-monthly"]')).to_have_text("—")
    assert "NaN" not in page.locator("#app").inner_text()
    page.fill('[data-testid="mortgage-rate"]', "3.10")
    page.select_option('[data-testid="mortgage-down"]', "40")
    page.select_option('[data-testid="mortgage-years"]', "20")
    expected = oracle.amortization(BY_ID["QW-001"]["priceWan"], 40, 20, 3.10)
    expect(page.locator('[data-testid="mortgage-error"]')).to_be_hidden()
    assert_close(
        text_value(page, '[data-testid="mortgage-downpayment"]', "data-value"),
        expected["downPaymentYuan"],
    )
    for key, selector in (
        ("monthlyPayment", "mortgage-monthly"),
        ("totalInterest", "mortgage-interest"),
        ("totalPayment", "mortgage-total"),
    ):
        assert_close(text_value(page, f'[data-testid="{selector}"]', "data-value"), expected[key])


def test_f11_market_chart_values_and_filter(page, base_url):
    goto_home(page, base_url)
    expect(page.locator('[data-testid="market-total"]')).to_have_text("36")
    expect(page.locator('[data-testid="market-avg"]')).to_have_text("42,572")
    page.locator('[data-market-district="观海街道"]').click()
    page.wait_for_selector('[data-testid="result-count"]')
    expect(page.locator('[data-testid="filter-district"]')).to_have_value("观海街道")
    wait_result_count(page, 6)


def test_f12_booking_slots_seed_availability(page, base_url):
    open_booking_from_detail(page, base_url, "QW-001")
    expect(page.locator('[data-testid="booking-listing"]')).to_have_value("QW-001")
    expect(page.locator('#booking-slots input[name="booking-slot"]')).to_have_count(4)
    expect(page.locator('#booking-slots input[name="booking-slot"]:not([disabled])')).to_have_count(3)
    expect(page.locator('#booking-slots input[name="booking-slot"]:disabled')).to_have_count(1)
    page.keyboard.press("Escape")
    page.wait_for_function("!document.querySelector('#booking-dialog').open")


def test_f13_booking_validation_and_cancel(page, base_url):
    open_booking_from_detail(page, base_url, "QW-001")
    page.locator('[data-testid="booking-submit"]').click()
    expect(page.locator('[data-testid="booking-error"]')).to_contain_text("请选择一个可预约时段")
    page.locator('#booking-slots input[name="booking-slot"]:not([disabled])').first.check()
    page.fill('[data-testid="booking-name"]', "A")
    page.fill('[data-testid="booking-phone"]', "13800000000")
    page.locator('[data-testid="booking-submit"]').click()
    expect(page.locator('[data-testid="booking-error"]')).to_contain_text("姓名")
    page.fill('[data-testid="booking-name"]', "测试看房人")
    page.fill('[data-testid="booking-phone"]', "123")
    page.locator('[data-testid="booking-submit"]').click()
    expect(page.locator('[data-testid="booking-error"]')).to_contain_text("手机号")
    page.fill('[data-testid="booking-phone"]', "13800000000")
    submit_booking_ok(page)
    page.goto(base_url + "#/appointments")
    page.wait_for_selector('[data-testid="appointments-list"]')
    expect(page.locator('[data-testid="appointment-card"]')).to_have_count(1)
    page.reload()
    page.wait_for_selector('[data-testid="appointments-list"]')
    expect(page.locator('[data-testid="appointment-card"]')).to_have_count(1)
    page.locator('[data-testid="cancel-booking"]').click()
    page.wait_for_selector('[data-testid="appointments-empty"]')
    open_booking_from_detail(page, base_url, "QW-001")
    expect(page.locator('#booking-slots input[name="booking-slot"]:not([disabled])')).to_have_count(3)
    page.keyboard.press("Escape")


def test_f13b_booking_limits(page, base_url):
    for listing_id in ("QW-001", "QW-002", "QW-003"):
        open_booking_from_detail(page, base_url, listing_id)
        fill_booking(page, name="测试看房人", phone="13800000000")
        submit_booking_ok(page)
    open_booking_from_detail(page, base_url, "QW-004")
    fill_booking(page, name="第四位", phone="13900000000")
    page.locator('[data-testid="booking-submit"]').click()
    expect(page.locator('[data-testid="booking-error"]')).to_contain_text("最多保留 3 条")
    page.keyboard.press("Escape")
    page.wait_for_function("!document.querySelector('#booking-dialog').open")
    open_booking_from_detail(page, base_url, "QW-001")
    expect(page.locator("#booking-slot-hint")).to_contain_text("已有有效预约")
    expect(page.locator('#booking-slots input[name="booking-slot"]:not([disabled])')).to_have_count(0)
    page.keyboard.press("Escape")


def test_f14_corrupt_storage_fallback(page, base_url):
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    goto_home(page, base_url)
    page.evaluate(
        """() => {
          localStorage.setItem('qiwan:v1:favorites', '{broken');
          localStorage.setItem('qiwan:v1:compare', 'not json');
          localStorage.setItem('qiwan:v1:bookings', '[1,2,3');
        }"""
    )
    page.reload()
    page.wait_for_selector('[data-testid="home-hero"]')
    page.goto(base_url + "#/favorites")
    page.wait_for_selector('[data-testid="favorites-empty"]')
    page.goto(base_url + "#/compare")
    page.wait_for_selector('[data-testid="compare-empty"]')
    page.goto(base_url + "#/appointments")
    page.wait_for_selector('[data-testid="appointments-empty"]')
    assert errors == []


def test_f15_hash_routing_and_back(page, base_url):
    goto_home(page, base_url)
    page.locator('[data-testid="nav-listings"]').click()
    page.wait_for_selector('[data-testid="result-count"]')
    page.locator('[data-testid="listing-grid"] .card-title a').first.click()
    page.wait_for_selector('[data-testid="detail-title"]')
    page.go_back()
    page.wait_for_selector('[data-testid="result-count"]')
    assert page.url.endswith("#/listings")
    page.go_back()
    page.wait_for_selector('[data-testid="home-hero"]')
    page.goto(base_url + "#/listing/QW-001")
    page.wait_for_selector('[data-testid="detail-title"]')
    page.goto(base_url + "#/definitely-not-a-route")
    page.wait_for_selector('[data-testid="not-found"]')
    page.goto(base_url + "#/listing/QW-999")
    page.wait_for_selector('[data-testid="not-found"]')


def test_f16_skip_link_focuses_main_without_changing_route(page, base_url):
    goto_listings(page, base_url)
    page.locator(".skip-link").focus()
    expect(page.locator(".skip-link")).to_be_focused()
    page.keyboard.press("Enter")
    page.wait_for_function("document.activeElement && document.activeElement.id === 'main'")
    assert page.url.endswith("#/listings")
    expect(page.locator('[data-testid="result-count"]')).to_be_visible()
    expect(page.locator('[data-testid="not-found"]')).to_have_count(0)


def test_f16_booking_success_restores_focus_after_rerender(page, base_url):
    page.goto(base_url + "#/appointments")
    page.wait_for_selector('[data-testid="appointments-empty"]')
    trigger = page.locator('[data-testid="appointment-open"]')
    trigger.focus()
    page.keyboard.press("Enter")
    page.wait_for_function("document.querySelector('#booking-dialog').open")
    fill_booking(page, name="键盘预约", phone="13900000000")
    page.locator('[data-testid="booking-submit"]').focus()
    page.keyboard.press("Enter")
    page.wait_for_selector('[data-testid="appointments-list"]')
    expect(page.locator('[data-testid="appointment-card"]')).to_have_count(1)
    page.wait_for_function(
        "document.activeElement && document.activeElement.dataset.testid === 'appointment-open'"
    )


def test_f16_keyboard_dialog_and_focus(page, base_url):
    goto_detail(page, base_url, "QW-001")
    trigger = page.locator('[data-testid="detail-book"]')
    trigger.focus()
    page.keyboard.press("Enter")
    page.wait_for_function("document.querySelector('#booking-dialog').open")
    page.keyboard.press("Escape")
    page.wait_for_function("!document.querySelector('#booking-dialog').open")
    page.wait_for_function(
        "document.activeElement && document.activeElement.dataset.testid === 'detail-book'"
    )
    goto_listings(page, base_url)
    favorite = page.locator(
        '[data-testid="listing-card"][data-listing-id="QW-001"] [data-action="favorite"]'
    )
    favorite.focus()
    page.keyboard.press("Enter")
    expect(favorite).to_have_attribute("aria-pressed", "true")
    expect(page.locator('[data-testid="toast"]')).to_have_attribute("aria-live", "polite")


# ---------------------------------------------------------------------------
# Quantitative criteria
# ---------------------------------------------------------------------------


def test_q1_unit_prices_all_listings(page, base_url):
    goto_listings(page, base_url)
    cards = load_all_listings(page)
    expect(cards).to_have_count(36)
    rows = cards.evaluate_all(
        "els => els.map(el => ({id: el.dataset.listingId, unit: Number(el.dataset.unitPrice)}))"
    )
    assert len(rows) == 36
    for row in rows:
        expected = oracle.unit_price(BY_ID[row["id"]])
        assert row["unit"] == expected, (row["id"], row["unit"], expected)
    expect(page.locator('[data-testid="result-count"]')).to_have_text("36")


def test_q2_filter_counts_match_oracle(page, base_url):
    goto_listings(page, base_url)
    scenarios = [
        ({"rooms": 3, "price_max": 500}, lambda: (
            page.select_option('[data-testid="filter-rooms"]', "3"),
            page.fill('[data-testid="filter-price-max"]', "500"),
        )),
        ({"tags": ["近地铁", "学区房"]}, lambda: (
            page.locator('[data-filter-tag="近地铁"]').click(),
            page.locator('[data-filter-tag="学区房"]').click(),
        )),
        ({"district": "北岸新城", "rooms": 2, "price_max": 300, "area_min": 75}, lambda: (
            page.select_option('[data-testid="filter-district"]', "北岸新城"),
            page.select_option('[data-testid="filter-rooms"]', "2"),
            page.fill('[data-testid="filter-price-max"]', "300"),
            page.fill('[data-testid="filter-area-min"]', "75"),
        )),
    ]
    for filters, apply in scenarios:
        reset_filters(page)
        wait_result_count(page, 36)
        apply()
        expected = oracle.filter_listings(LISTINGS, **filters)
        wait_result_count(page, len(expected))
        assert set(card_ids(page)) == {item["id"] for item in expected}


def test_q3_market_average_and_district_order(page, base_url):
    goto_home(page, base_url)
    overview = oracle.market_overview(LISTINGS)
    expect(page.locator('[data-testid="market-total"]')).to_have_text(str(overview["listingCount"]))
    expect(page.locator('[data-testid="market-avg"]')).to_have_text(
        f"{overview['avgUnitPrice']:,}"
    )
    rows = page.locator('[data-testid="market-chart"] .market-row').evaluate_all(
        "els => els.map(el => ({district: el.dataset.marketDistrict, unit: Number(el.dataset.avgUnit), count: Number(el.dataset.count)}))"
    )
    assert rows == [
        {"district": row["district"], "unit": row["avgUnitPrice"], "count": row["count"]}
        for row in overview["districts"]
    ]
    assert [row["unit"] for row in rows] == sorted([row["unit"] for row in rows], reverse=True)


def test_q4_mortgage_values_match_oracle(page, base_url):
    goto_detail(page, base_url, "QW-010")
    expected = oracle.amortization(BY_ID["QW-010"]["priceWan"], 30, 30, 3.10)
    assert_close(text_value(page, '[data-testid="mortgage-downpayment"]', "data-value"), expected["downPaymentYuan"])
    assert_close(text_value(page, '[data-testid="mortgage-monthly"]', "data-value"), expected["monthlyPayment"])
    assert_close(text_value(page, '[data-testid="mortgage-interest"]', "data-value"), expected["totalInterest"])
    assert_close(text_value(page, '[data-testid="mortgage-total"]', "data-value"), expected["totalPayment"])
    page.select_option('[data-testid="mortgage-down"]', "40")
    page.select_option('[data-testid="mortgage-years"]', "20")
    expected2 = oracle.amortization(BY_ID["QW-010"]["priceWan"], 40, 20, 3.10)
    assert_close(text_value(page, '[data-testid="mortgage-downpayment"]', "data-value"), expected2["downPaymentYuan"])
    assert_close(text_value(page, '[data-testid="mortgage-monthly"]', "data-value"), expected2["monthlyPayment"])
    assert_close(text_value(page, '[data-testid="mortgage-interest"]', "data-value"), expected2["totalInterest"])
    assert_close(text_value(page, '[data-testid="mortgage-total"]', "data-value"), expected2["totalPayment"])


def test_q5_compare_best_value_flags(page, context, base_url):
    add_init_storage(context, {"qiwan:v1:compare": ["QW-001", "QW-002", "QW-003"]})
    page.goto(base_url + "#/compare")
    page.wait_for_selector('[data-testid="compare-table"]')
    highlights = oracle.compare_highlights([BY_ID["QW-001"], BY_ID["QW-002"], BY_ID["QW-003"]])
    for row_key, labels in (
        ("price", {"QW-001": "总价最低"}),
        ("unit", {"QW-003": "单价最低"}),
        ("area", {"QW-003": "面积最大"}),
    ):
        for listing_id, label in labels.items():
            expect(
                page.locator(
                    f'tr[data-row="{row_key}"] td[data-listing-id="{listing_id}"] .best-badge'
                )
            ).to_have_text(label)
    assert highlights["cheapestPrice"] == ["QW-001"]
    assert highlights["cheapestUnit"] == ["QW-003"]
    assert highlights["largestArea"] == ["QW-003"]
    for listing_id in ("QW-001", "QW-002", "QW-003"):
        expected_unit = oracle.unit_price(BY_ID[listing_id])
        actual_unit = float(
            page.locator(
                f'tr[data-row="unit"] td[data-listing-id="{listing_id}"]'
            ).get_attribute("data-value")
        )
        assert actual_unit == expected_unit
        down = float(
            page.locator(
                f'tr[data-row="downpayment"] td[data-listing-id="{listing_id}"]'
            ).get_attribute("data-value")
        )
        assert_close(down, BY_ID[listing_id]["priceWan"] * 10000 * 0.3)
        monthly = float(
            page.locator(
                f'tr[data-row="monthly"] td[data-listing-id="{listing_id}"]'
            ).get_attribute("data-value")
        )
        assert_close(monthly, oracle.amortization(BY_ID[listing_id]["priceWan"], 30, 30, 3.10)["monthlyPayment"])


def test_q6_price_change_matches_oracle(page, base_url):
    for listing_id in ("QW-001", "QW-002", "QW-010"):
        goto_detail(page, base_url, listing_id)
        expected = oracle.price_change_pct(BY_ID[listing_id])
        actual = float(
            page.locator('[data-testid="price-history-chart"]').get_attribute("data-change-pct")
        )
        assert_close(actual, expected, 0.11)
        expect(page.locator('[data-testid="price-change"]')).to_have_text(
            ("+" if expected > 0 else "") + f"{expected:.1f}%"
        )


def test_q7_slot_counts_and_booking_constraints(page, base_url):
    for listing_id, enabled_count in (("QW-001", 3), ("QW-009", 4)):
        open_booking_from_detail(page, base_url, listing_id)
        expected = oracle.slot_stats(BY_ID[listing_id])
        expect(page.locator('[data-testid="booking-listing"]')).to_have_value(listing_id)
        expect(page.locator('#booking-slots input[name="booking-slot"]')).to_have_count(expected["total"])
        expect(
            page.locator('#booking-slots input[name="booking-slot"]:not([disabled])')
        ).to_have_count(expected["available"])
        assert expected["available"] == enabled_count
        page.keyboard.press("Escape")
        page.wait_for_function("!document.querySelector('#booking-dialog').open")


# ---------------------------------------------------------------------------
# Sources, reproducibility and gates
# ---------------------------------------------------------------------------


def test_s1_sources_license_and_disclosure():
    sources = (ROOT / "SOURCES.md").read_text(encoding="utf-8")
    license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
    docs_license = (ROOT / "LICENSE-DOCS.md").read_text(encoding="utf-8")
    assert "MIT" in license_text and "ClawHunt task 8633" in license_text
    assert "CC BY 4.0" in docs_license
    for phrase in ("AI", "合成", "训练", "评测", "改写", "不是真实委托脱敏", "不申请豁免", "MIT", "CC BY 4.0"):
        assert phrase in sources, phrase
    assert "真实委托" in sources


def test_s2_data_assets_reproducible():
    checksums = MATERIALS / "SHA256SUMS"
    assert checksums.exists()
    for line in checksums.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        digest, relative = line.split("  ", 1)
        target = ROOT / relative
        assert target.exists(), relative
        assert sha256(target) == digest, relative
    with tempfile.TemporaryDirectory() as tmp:
        temp = Path(tmp)
        (temp / "data").mkdir()
        (temp / "assets").mkdir()
        for script in ("generate_data.py", "generate_assets.py"):
            shutil.copyfile(MATERIALS / script, temp / script)
        subprocess.run([sys.executable, str(temp / "generate_data.py")], cwd=temp, check=True, capture_output=True)
        subprocess.run([sys.executable, str(temp / "generate_assets.py")], cwd=temp, check=True, capture_output=True)
        for name in ("listings.json", "agents.json"):
            assert sha256(temp / "data" / name) == sha256(MATERIALS / "data" / name), name
        for asset in sorted((MATERIALS / "assets").glob("*.svg")):
            assert sha256(temp / "assets" / asset.name) == sha256(asset), asset.name


def test_g1_four_parts_in_one_repo():
    required = [
        "README.md",
        "rubric.md",
        "SOURCES.md",
        "LICENSE",
        "LICENSE-DOCS.md",
        "task/brief.md",
        "task/feedback/round-1.md",
        "task/feedback/round-2.md",
        "materials/README.md",
        "materials/data/listings.json",
        "materials/data/agents.json",
        "materials/design/tokens.json",
        "materials/design/VISUAL_SPEC.md",
        "materials/reference/home-1440.png",
        "materials/reference/listings-1440.png",
        "materials/reference/detail-1440.png",
        "materials/reference/listings-390.png",
        "solution/index.html",
        "solution/styles.css",
        "solution/README.md",
        "solution/src/app.js",
        "solution/src/views.js",
        "solution/src/store.js",
        "solution/src/query.js",
        "solution/src/components.js",
        "solution/src/util.js",
        "verifier/oracle.py",
        "verifier/rubric_map.json",
        "tests/test_site.py",
    ]
    missing = [item for item in required if not (ROOT / item).is_file() or (ROOT / item).stat().st_size == 0]
    assert missing == [], missing
    assert len(list((ROOT / "materials/assets").glob("property-*.svg"))) == 12
    assert len(list((ROOT / "solution/assets").glob("property-*.svg"))) == 12


def test_g2_clean_offline_no_console_errors(page, base_url):
    errors = []
    external = []
    failed = []
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("request", lambda request: external.append(request.url) if not (
        request.url.startswith(base_url) or request.url.startswith("data:") or request.url.startswith("blob:")
    ) else None)
    page.on("requestfailed", lambda request: failed.append(request.url))
    for path in ("", "#/listings", "#/listing/QW-001", "#/compare", "#/favorites", "#/appointments"):
        page.goto(base_url + path)
        page.wait_for_timeout(150)
    assert errors == []
    assert external == []
    assert failed == []


def test_g3_no_real_or_third_party_content():
    listings_text = (MATERIALS / "data" / "listings.json").read_text(encoding="utf-8")
    agents_text = (MATERIALS / "data" / "agents.json").read_text(encoding="utf-8")
    assert LISTING_BUNDLE["meta"]["synthetic"] is True
    assert AGENT_BUNDLE["meta"]["synthetic"] is True
    for listing in LISTINGS:
        assert listing["address"].endswith("（虚构）"), listing["id"]
    for agent in AGENTS:
        assert agent["email"].endswith(".example"), agent["email"]
    assert not re.search(r"(?<!\d)1[3-9]\d{9}(?!\d)", listings_text + agents_text)
    assert '"phone"' not in listings_text
    for path in (ROOT / "solution").rglob("*"):
        if path.suffix in (".html", ".js", ".css") and path.is_file():
            text = path.read_text(encoding="utf-8")
            assert not re.search(r"(?i)fetch\s*\(|XMLHttpRequest|WebSocket|sendBeacon", text), str(path)
            if path.suffix == ".html":
                for match in re.findall(r'(?:src|href)=["\']([^"\']+)["\']', text):
                    assert not match.startswith("http"), (path.name, match)
    html = (ROOT / "solution" / "index.html").read_text(encoding="utf-8")
    assert 'name="viewport"' in html
    assert 'lang="zh-CN"' in html
    assert 'name="description"' in html
