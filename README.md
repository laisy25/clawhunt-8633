# 栖湾找房 · Visual Coding 房产中介网站题包（困难）

**一句话**：36 条合成二手房、6 个片区、4 位顾问、12 张原创插画；一道必须用数据完成搜索、比较、试算和预约的静态房产经纪网站题，配齐题面、素材、可运行参考解、32 条二值 rubric 与独立复算验收。

- 场景：房产中介 · Visual Coding 网站开发 · 困难
- 基准日：2026-12-28
- 参考站：零构建、零运行时依赖、零外链
- 题包：四部分 + 来源许可 + 自动验收 + 证据
- 来源披露：**AI 辅助的原创合成题，不是真实委托脱敏，也不是真人从业者制作**；详见 `SOURCES.md`

## 四部分在哪里

| 验收要求的四部分 | 位置 | 内容 |
| --- | --- | --- |
| 1. 原始需求（含多轮演进） | `task/` | `brief.md`（最终口径）、`feedback/round-1.md`、`feedback/round-2.md`、`DOM_CONTRACT.md` |
| 2. 输入素材 | `materials/` | 36 条合成房源、4 位顾问、12 张 SVG、26 色 tokens、视觉规范、4 张参考截图、固定种子生成器、SHA256SUMS |
| 3. 参考成品 + 构建说明 | `solution/` | `index.html` + CSS + 6 个原生 JS 模块 + 数据/插画；`README.md` 写启动、口径和边界；无需构建 |
| 4. 验收 rubric | `rubric.md`、`verifier/`、`tests/` | 32 条二值判据（V7/F16/Q7/S2）+ 4 道阻断闸门；独立 Python oracle + Playwright 端到端 |

其它：`SOURCES.md`、`LICENSE`、`LICENSE-DOCS.md`、`evidence/`、`identify.py`、`scripts/`。

## 60 秒验收

环境：Python 3.10+、pytest 9.2.0、Playwright 1.62.0、Chromium（仅验收需要；参考站运行时只需要浏览器）。

```sh
# 1) 看参考站（在仓库根目录）
python -m http.server 8633 --bind 127.0.0.1
# 浏览器打开 http://127.0.0.1:8633/solution/

# 2) 全量参考验收（浏览器 + 独立复算）
python -m pip install pytest==9.2.0 playwright==1.62.0
python -m playwright install chromium
python -m pytest -q tests/test_site.py

# 3) rubric 计分、闸门与版本摘要
python verifier/run_verifier.py

# 4) 素材指纹
python identify.py --json
sha256sum -c materials/SHA256SUMS     # Windows 可用 Python 脚本或参考 tests/test_site.py
```

当前实际结果、测试版本（`solution` 内容摘要）与原始输出见 `evidence/`。参考站也可直接双击 `solution/index.html`；自动验收统一用静态服务。

## 本次验证摘要（2026-12-28）

- `pytest -q tests/test_site.py`：**38/38 passed**；`clean_run.py` 将 `solution/` 复制到临时目录后 **38/38 passed**（CLEAN RUN PASS）。
- `verifier/run_verifier.py`：**100/100**，32/32 条判据、4/4 道闸门，status **resolved**。
- 被测版本：`solution` 内容摘要 `764c2f1e37cbbc41e1b9f6d33859507f851ec7d52ea0dc98355e159d4d0f647b`（23 个文件）；`materials` 摘要 `e05f09fed6cdcc3dfa10e6e410945761f65d4e862cd2e7e0977608c22e128db0`（25 个文件）。摘要只随代码/素材内容变化，不随日志增改。
- 工具：Python 3.14.0、pytest 9.2.0、Playwright 1.62.0、Chromium。
- 去重：对公开团队题包 #9836、#10718 的逐文件字节比对，相同内容文件 **0**（范围见 `evidence/cross-check.txt`）；平台全量查重由平台执行。
- 最终 git 提交号不写入仓库；在中控交付说明中给出。

## 参考站实现

- 6 个 hash 视图：首页、找房、详情、对比、收藏、预约；刷新/后退可用。
- 找房：区域/户型/总价/面积/标签（AND）/关键词组合；6 种排序；每页 9 张加载更多；结果数、空态、重置。
- 首页：品牌首屏 + 搜索、区域均价条图、浏览量前 3 精选、4 位顾问。
- 详情：3 图画廊、单价、评分、4 点价格史、房贷试算、顾问、收藏/对比/预约。
- 对比最多 3 套并标记总价最低/单价最低/面积最大；收藏/对比/预约持久化；预约上限、同房源限制与取消释放。
- 1440/1024/390 响应式；移动底部导航、筛选抽屉；键盘、焦点归还、`aria-live`、`prefers-reduced-motion`。
- 完整选择器/文案口径见 `task/DOM_CONTRACT.md`；计算口径见 `solution/README.md`。

## 关键数值（独立 oracle 已核）

- 全市挂牌均价 **42,572 元/㎡**；六区均价 59,466 / 50,365 / 46,065 / 36,046 / 35,229 / 23,956 元/㎡（降序）。
- 3 室且总价 ≤500 万 = **8 套**；近地铁 + 学区房 = **1 套**（QW-024）；北岸新城 + 2 室 + ≤300 万 + ≥75㎡ = **3 套**。
- QW-001 默认房贷（242 万、30%/30 年/3.10%）月供 **7,233.66** 元、总利息 **910,116.81** 元。
- QW-001 单价 49,794 元/㎡；QW-009 可选时段 4/4，QW-001 为 3/4。

## 验收对照

| 客户验收原文 | 本包对应 |
| --- | --- |
| 1. 四部分放一个目录/仓库 | 上表四部分同仓；`test_g1_four_parts_in_one_repo` 检查必需文件；`rubric.md` 与 `evidence/` 索引可核对 |
| 2. 参考成品在干净环境启动运行、逐条对应、达交付水准 | 静态站；`scripts/clean_run.py` 复制 `solution/` 到临时目录后跑全套测试；`test_g2...` 检查离线、无外链、无 console error；参考截图同版本重拍；`evidence/clean-run.txt` 与 `evidence/tests.txt` |
| 3. rubric 对视觉/功能/定量有是/否条件 | 32 条二值判据：V1–V7、F1–F16、Q1–Q7、S1–S2；每条有“是/否”、检查方法、期望和反例；4 道闸门 |
| 4. 素材来源与授权覆盖训练并允许改写 | `SOURCES.md` + `LICENSE`（MIT）+ `LICENSE-DOCS.md`（CC BY 4.0），明确 AI 训练/评测/改写；生成脚本与哈希 |
| 5. 指定场景与题型、不重复 | 房产中介·网站开发·困难；独立数据/场景/视觉/交互；`scripts/cross_check.py` 与 `evidence/cross-check.txt` 对公开团队题包做文件级比对；平台全量查重由平台复核 |

## 目录

```
task/            题面、两轮反馈、DOM 契约
materials/       输入数据、插画、设计 token、视觉规范、参考截图，固定种子生成器
solution/        可运行参考站（数据/插画同步自 materials）
rubric.md        32 条二值 rubric + 4 道阻断闸门
verifier/        独立 oracle、rubric 映射、计分器
tests/           Playwright 端到端与复算比对（38 条测试）
scripts/         干净环境复跑、数据同步、跨包去重、截图/哈希辅助
evidence/        测试原始输出、rubric 计分、oracle、截图、指纹、去重、干净环境
SOURCES.md       来源、制作方式、权利、披露
LICENSE          代码 MIT
LICENSE-DOCS.md  文档/数据/图像 CC BY 4.0
identify.py      题面与数据 SHA-256 指纹
```

## 权利与限制

- 代码 MIT；文本、数据、图像与截图 CC BY 4.0；覆盖 AI 模型训练、评测与改写加工。无真实数据/隐私/凭证或第三方受限素材。
- **不宣称**满足“真实委托脱敏”或“真人从业者制作”的来源路径；本包为 AI 辅助原创合成，是否接受由平台与买方判断。详见 `SOURCES.md`。
- 不做后端、账号、支付、短信/邮件、地图 API、多用户并发锁定、Safari/真机逐像素对比或性能基准；预约等本地状态只在当前浏览器有效。
- 价格、月供与评分仅用于演示，不构成置业或贷款建议。
- 测试版本由 `solution` 内容摘要标识；最终提交号在仓库外的交付说明中给出。
