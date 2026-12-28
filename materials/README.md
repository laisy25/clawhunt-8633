# 《栖湾找房》输入素材

本目录是题目的输入素材，不含参考解代码：

- `data/listings.json`：36 条完全合成的在售二手房；
- `data/agents.json`：4 位虚构置业顾问；
- `assets/property-01..12.svg`：12 张原创 SVG 房源示意插画（外景/室内交替，无照片）；
- `design/tokens.json`：颜色、字体、字号、间距、圆角、阴影、断点；
- `design/VISUAL_SPEC.md`：视觉与布局规格；
- `reference/*.png`：从参考成品同版本重拍的四张目标截图；
- `generate_data.py` / `generate_assets.py`：固定种子生成器（仅 Python 标准库）；
- `render_reference.py`：重拍四张参考截图的脚本（需要 Playwright + Chromium，可选）；
- `SHA256SUMS`：本目录内容校验和（相对题包根目录）。

所有内容均为 Visual Coding 评测而原创合成，不对应任何真实房源、机构、地址或个人。详见题包根目录 `SOURCES.md` 与 `LICENSE-DOCS.md`。

## 数据概览

| 项目 | 值 |
| --- | --- |
| 基准日 | 2026-12-28 |
| 在售房源 | 36 条（6 个片区 × 6） |
| 顾问 | 4 人 |
| 预约时段 | 每套 4 个，共 144 个（30 个预占，114 个可约） |
| 房源插画 | 12 张 |
| 总价范围 | 123–820 万元 |
| 建筑面积范围 | 44.3–148.7 ㎡ |
| 全市挂牌均价 | 42,572 元/㎡（总价合计÷面积合计，四舍五入到元） |

## listings.json 字段

顶层为 `{ "meta": {...}, "listings": [...] }`。`meta.synthetic = true`，`meta.snapshotDate = "2026-12-28"`。

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | string | `QW-001` … `QW-036` |
| `title` | string | 小区 · 户型 · 朝向 |
| `district` / `community` | string | 片区 / 小区 |
| `address` | string | 虚构地址（以“（虚构）”结尾） |
| `priceWan` | number | 总价，万元 |
| `areaSqm` | number | 建筑面积，㎡，1 位小数 |
| `layout` | string | 例如 `3室2厅2卫` |
| `rooms` | number | 1、2、3 或 4（4 表示四室及以上） |
| `orientation` | string | 南北 / 朝南 / 朝东 / 朝西 / 东南 / 西南 |
| `floor` / `floorLevel` | string | 例如 `中楼层` / `中` |
| `totalFloors` | number | 总楼层 |
| `unitNo` | string | 演示房号 |
| `buildYear` | number | 建成年份 |
| `elevator` | boolean | 是否有电梯 |
| `tags` | string[] | 房源标签 |
| `listedAt` | string | 上架日期（YYYY-MM-DD） |
| `views` | number | 演示浏览量 |
| `agentId` | string | 对应 `agents.json` 的 id |
| `images` | string[] | 3 个 `assets/` 文件名 |
| `description` | string | 房源介绍（合成文案） |
| `scores` | object | `school` / `transit` / `shopping` / `quiet`，0–100 |
| `priceHistory` | object[] | 4 个点：`month`（YYYY-MM）与 `priceWan`（万元） |
| `viewingSlots` | object[] | 4 个时段：`id`、`date`（YYYY-MM-DD）、`time`（HH:MM）、`agentId`、`booked` |

`agents.json` 字段：`id`、`name`、`role`、`years`、`focus`、`email`（`@qiwan.example` 保留域）、`bio`。

## 口径摘要

- 单价 = `round_half_up(priceWan × 10000 / areaSqm)`，单位元/㎡。
- 区域均价 = `round_half_up(Σ(priceWan×10000) / Σ(areaSqm))`。
- 涨跌幅 = `(最新价 − 最早价) / 最早价 × 100`，保留 1 位小数。
- 筛选、排序、首页预算边界、房贷公式与预约约束以 `task/DOM_CONTRACT.md` 和 `task/brief.md` 为准。

## 重建命令

在题包根目录执行：

```sh
python materials/generate_data.py
python materials/generate_assets.py
python materials/render_reference.py   # 可选；需要 Playwright + Chromium
python scripts/sync_solution.py        # 将 JSON/插画同步到参考站
```

`generate_data.py` 与 `generate_assets.py` 只使用 Python 标准库。`render_reference.py` 需要可选的 Playwright + Chromium（见根目录 README）；不安装它们不影响参考站运行。

## 校验

`SHA256SUMS` 使用 `sha256sum` 格式（相对题包根目录）：

```sh
sha256sum -c materials/SHA256SUMS
```

参考截图与源站同版本重拍；`evidence/` 记录实际测试版本与输出。

## 许可

- 文档、数据、插画、参考截图：CC BY 4.0（见根目录 `LICENSE-DOCS.md`）。
- 生成脚本与代码：MIT（见根目录 `LICENSE`）。
- 授权覆盖 AI 模型训练、评测与改写加工；无真实数据、个人隐私、有效凭证或第三方素材。
