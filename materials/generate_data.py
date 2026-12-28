#!/usr/bin/env python3
"""生成《栖湾找房》题包的全部合成数据（固定随机种子）。

产物：
  materials/data/listings.json  36 条虚构二手房 + 预约时段
  materials/data/agents.json    4 名虚构置业顾问

所有名称、地址、价格、面积、日期、评分与描述均为本脚本生成的演示数据，
不对应任何真实房源、真实人物或真实交易。基准日为 2026-12-28。
"""
from __future__ import annotations

import json
import random
from datetime import date, timedelta
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
SNAPSHOT = date(2026, 12, 28)
SEED = 20261228
IMAGE_COUNT = 12

DISTRICTS = [
    # 名称, 基础总价(万元), 学区, 通勤, 商业, 安静, 建成年代区间, 主要楼层选项
    ("栖湾新区", 430, 88, 92, 84, 80, (2012, 2024), (11, 18, 24, 33)),
    ("观海街道", 610, 84, 78, 88, 86, (2008, 2022), (6, 11, 18, 18, 27)),
    ("北岸新城", 340, 82, 86, 79, 76, (2010, 2023), (11, 18, 18, 24)),
    ("梧桐里", 480, 93, 90, 78, 88, (2004, 2019), (6, 7, 11, 18)),
    ("栖河东岸", 300, 79, 80, 72, 83, (2000, 2018), (6, 7, 11, 18)),
    ("老城厢", 225, 86, 88, 92, 64, (1996, 2012), (6, 6, 7, 11)),
]

COMMUNITIES = {
    "栖湾新区": ["澜庭花园", "云栖里"],
    "观海街道": ["潮汐公寓", "枕海云庭"],
    "北岸新城": ["北岸晴川", "汀兰苑"],
    "梧桐里": ["梧桐公馆", "栖霞里"],
    "栖河东岸": ["河东映月", "青芦湾"],
    "老城厢": ["仓前小筑", "旧巷人家"],
}

ADDRESS_ROADS = {
    "栖湾新区": "云栖路",
    "观海街道": "望海路",
    "北岸新城": "北岸大道",
    "梧桐里": "梧桐街",
    "栖河东岸": "河东路",
    "老城厢": "老城巷",
}

ROOM_PATTERN = [
    [1, 2, 2, 3, 3, 4],
    [2, 2, 3, 3, 3, 4],
    [1, 2, 2, 2, 3, 3],
    [2, 2, 2, 3, 3, 4],
    [1, 2, 2, 3, 3, 3],
    [1, 2, 2, 3, 3, 4],
]

ROOM_AREA = {1: (42.0, 58.0), 2: (68.0, 92.0), 3: (95.0, 130.0), 4: (135.0, 172.0)}
ROOM_PRICE_FACTOR = {1: 0.56, 2: 0.82, 3: 1.0, 4: 1.24}
LAYOUT = {1: "1室1厅1卫", 2: "2室1厅1卫", 3: "3室2厅2卫", 4: "4室2厅2卫"}
ORIENTATIONS = ["南北", "朝南", "朝南", "朝南", "朝东", "朝东", "朝西", "东南", "西南"]

AGENTS = [
    {
        "id": "A01",
        "name": "林澄",
        "role": "资深置业顾问",
        "years": 9,
        "focus": "栖湾新区 / 北岸新城",
        "email": "lin.cheng@qiwan.example",
        "bio": "专注北部板块新房与次新房，擅长帮首次置业家庭做总价与通勤的平衡。",
    },
    {
        "id": "A02",
        "name": "周屿",
        "role": "置业顾问",
        "years": 6,
        "focus": "观海街道 / 梧桐里",
        "email": "zhou.yu@qiwan.example",
        "bio": "熟悉海景房与学区房的楼层、朝向和采光差异，习惯把优缺点都说在前面。",
    },
    {
        "id": "A03",
        "name": "沈禾",
        "role": "高级置业顾问",
        "years": 11,
        "focus": "栖河东岸 / 老城厢",
        "email": "shen.he@qiwan.example",
        "bio": "长期服务东岸与老城厢，擅长老房翻新、置换节奏与过户时间安排。",
    },
    {
        "id": "A04",
        "name": "顾北",
        "role": "置业顾问",
        "years": 4,
        "focus": "全区域",
        "email": "gu.bei@qiwan.example",
        "bio": "喜欢用数据讲房子，负责跨区域对比和周末集中带看。",
    },
]

DISTRICT_AGENT = {
    "栖湾新区": "A01",
    "北岸新城": "A01",
    "观海街道": "A02",
    "梧桐里": "A02",
    "栖河东岸": "A03",
    "老城厢": "A04",
}

WEEKDAY_TIMES = ["10:00", "14:00", "16:00"]
WEEKEND_TIMES = ["10:00", "11:30", "14:00", "16:00"]
WEEKDAYS_CN = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]


def clamp(value: int, low: int, high: int) -> int:
    return max(low, min(high, value))


def pick_slots(rng: random.Random, listing_id: str, agent_id: str) -> list[dict]:
    """在基准日后 7 天里挑 4 个不同时段；至少 2 个可预约。"""
    candidates: list[tuple[str, str]] = []
    for offset in range(1, 8):
        day = SNAPSHOT + timedelta(days=offset)
        times = WEEKEND_TIMES if day.weekday() >= 5 else WEEKDAY_TIMES
        for time in times:
            candidates.append((day.isoformat(), time))
    chosen = rng.sample(candidates, 4)
    chosen.sort()
    booked_flags = [False, False, False, False]
    if rng.random() < 0.85:
        booked_flags[rng.randrange(4)] = True
    slots = []
    for index, ((iso, time), booked) in enumerate(zip(chosen, booked_flags), start=1):
        slots.append(
            {
                "id": f"{listing_id}-S{index}",
                "date": iso,
                "time": time,
                "agentId": agent_id,
                "booked": booked,
            }
        )
    if sum(not slot["booked"] for slot in slots) < 2:  # 防御性分支，当前逻辑不会触发
        slots[0]["booked"] = False
        slots[1]["booked"] = False
    return slots


def build() -> tuple[dict, dict]:
    rng = random.Random(SEED)
    listings: list[dict] = []
    number = 0
    for district, base_price, school, transit, shopping, quiet, years, floors in DISTRICTS:
        district_communities = COMMUNITIES[district]
        for index, rooms in enumerate(ROOM_PATTERN[len(listings) // 6]):
            number += 1
            listing_id = f"QW-{number:03d}"
            community = district_communities[index // 3]
            low_area, high_area = ROOM_AREA[rooms]
            area = round(rng.uniform(low_area, high_area), 1)
            price = round(
                base_price
                * ROOM_PRICE_FACTOR[rooms]
                * rng.uniform(0.88, 1.12)
                * (1.16 if community == district_communities[1] else 1.0)
            )
            price = int(round(price))
            orientation = rng.choice(ORIENTATIONS)
            total_floors = rng.choice(floors)
            build_year = rng.randint(*years)
            build_year = clamp(build_year, 1995, 2024)
            elevator = total_floors >= 7 and (build_year >= 2002 or rng.random() < 0.55)
            if total_floors <= 6:
                elevator = False
            floor_index = rng.randrange(total_floors)
            if floor_index == 0:
                floor_level = "低"
            elif floor_index >= total_floors - 2:
                floor_level = "高"
            else:
                floor_level = "中"
            transit_score = clamp(transit + rng.randint(-6, 6), 50, 99)
            school_score = clamp(school + rng.randint(-6, 6), 50, 99)
            shopping_score = clamp(shopping + rng.randint(-6, 6), 50, 99)
            quiet_score = clamp(quiet + rng.randint(-8, 6), 45, 99)

            tags: list[str] = []
            if transit_score >= 88:
                tags.append("近地铁")
            if build_year <= 2019:
                tags.append("满五年")
            if orientation == "南北":
                tags.append("南北通透")
            if rng.random() < 0.62:
                tags.append("精装修")
            if elevator:
                tags.append("电梯房")
            if rng.random() < 0.30:
                tags.append("带车位")
            if school_score >= 92:
                tags.append("学区房")
            if rng.random() < 0.34:
                tags.append("随时可看")
            if not tags:
                tags.append("满五年")
            seen = set()
            tags = [tag for tag in tags if not (tag in seen or seen.add(tag))]

            days_ago = rng.randint(5, 100)
            listed = SNAPSHOT - timedelta(days=days_ago)
            views = rng.randint(38, 360) + (40 if days_ago < 20 else 0)

            earlier = [
                round(price * rng.uniform(0.94, 1.07)),
                round(price * rng.uniform(0.96, 1.05)),
                round(price * rng.uniform(0.97, 1.04)),
            ]
            price_history = [
                {"month": "2026-09", "priceWan": max(50, earlier[0])},
                {"month": "2026-10", "priceWan": max(50, earlier[1])},
                {"month": "2026-11", "priceWan": max(50, earlier[2])},
                {"month": "2026-12", "priceWan": price},
            ]

            first = rng.randint(1, 80)
            address = f"{district}{ADDRESS_ROADS[district]} {first} 号（虚构）"
            house_no = rng.randint(1, 36)
            description = (
                f"这套位于{community}的{LAYOUT[rooms]}，建筑面积约 {area}㎡，"
                f"{orientation}，位于{floor_level}楼层。小区周边商业与通勤评价见下方评分，"
                f"楼栋共 {total_floors} 层，{build_year} 年建成。"
                f"业主置换出售，看房时间以下方可预约时段为准；本房源信息为演示合成内容。"
            )
            image_ids = rng.sample(range(1, IMAGE_COUNT + 1), 3)
            listings.append(
                {
                    "id": listing_id,
                    "title": f"{community} · {LAYOUT[rooms]} · {orientation}",
                    "district": district,
                    "community": community,
                    "address": address,
                    "priceWan": price,
                    "areaSqm": area,
                    "layout": LAYOUT[rooms],
                    "rooms": rooms,
                    "orientation": orientation,
                    "floorLevel": floor_level,
                    "floor": f"{floor_level}楼层",
                    "totalFloors": total_floors,
                    "unitNo": f"{house_no}0{house_no % 9 + 1}",
                    "buildYear": build_year,
                    "elevator": elevator,
                    "tags": tags,
                    "listedAt": listed.isoformat(),
                    "views": views,
                    "agentId": DISTRICT_AGENT[district],
                    "images": [f"property-{image:02d}.svg" for image in image_ids],
                    "description": description,
                    "scores": {
                        "school": school_score,
                        "transit": transit_score,
                        "shopping": shopping_score,
                        "quiet": quiet_score,
                    },
                    "priceHistory": price_history,
                    "viewingSlots": pick_slots(rng, listing_id, DISTRICT_AGENT[district]),
                }
            )

    meta = {
        "dataset": "qiwan-homes-synthetic-v1",
        "title": "栖湾找房 · 合成二手房数据",
        "synthetic": True,
        "snapshotDate": SNAPSHOT.isoformat(),
        "currency": "CNY",
        "priceUnit": "万元",
        "notes": "全部记录由 generate_data.py 使用固定种子生成，不对应任何真实房源、地址或人物。",
    }
    return {"meta": meta, "listings": listings}, {"meta": {"synthetic": True}, "agents": AGENTS}


def main() -> None:
    listings, agents = build()
    DATA.mkdir(parents=True, exist_ok=True)
    (DATA / "listings.json").write_text(
        json.dumps(listings, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    (DATA / "agents.json").write_text(
        json.dumps(agents, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    print(f"listings: {len(listings['listings'])} -> {DATA / 'listings.json'}")
    print(f"agents: {len(agents['agents'])} -> {DATA / 'agents.json'}")


if __name__ == "__main__":
    main()
