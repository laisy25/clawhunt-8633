# 《栖湾找房》验收 rubric

**总则**：32 条独立、二值的加权判据（总分 100）加 4 道阻断闸门。每条只取“是/否”，不设“部分通过”。全部 32 条为“是”且 4 道闸门全过，状态才是 **resolved**；任一闸门为“否”即 **unresolved**（即使其它条通过也不交付）。自动检查由 `tests/test_site.py` 执行，独立数值由 `verifier/oracle.py` 复算；`verifier/run_verifier.py` 读取 pytest JUnit 输出并汇总。

权重：视觉 7 条共 20；功能 16 条共 45；定量 7 条共 25；来源 2 条共 10。

## 视觉（V1–V7，共 20 分）

- **V1｜3 分｜品牌与导航**。是：在 1440px 首页可看到文字“栖湾找房”的品牌、5 个主导航项（首页/找房/对比/收藏/预约），进入找房和详情后“找房”为 `aria-current="page"`；桌面隐藏移动底部导航。否：缺品牌/导航、当前项不标、或桌面同时出现两套主导航。检查：`test_v1_brand_nav_and_active_state`。反例：导航项只有图标无文字，或点进详情后导航全不选中。
- **V2｜3 分｜首页首屏**。是：1440×900 首屏含深蓝 `#12263A` hero、主标题“把回家这件事，交给懂这座城的人。”、三字段搜索、主按钮；下方有 3 张精选卡片、4 位顾问、6 条区域行情。否：主标题换文案、搜索字段缺失、精选或顾问数量不对、hero 不是声明的主色。检查：`test_v2_home_hero_search_featured_agents`。反例：把 hero 做成白底通栏图，或用假数据硬编码“36 套”。
- **V3｜3 分｜卡片与栅格**。是：1440px 三列、1024px 两列、390px 单列；每张卡片有封面、标题、总价、单价、户型/面积/朝向、标签、收藏和对比控件。否：任一断点列数错误、卡片缺价格/单价/标签/动作、或出现破图。检查：`test_v3_listing_cards_layout_and_breakpoints`。反例：1440px 仍两列、价格只显示“面议”。
- **V4｜3 分｜详情首屏**。是：1440px 详情页图库在左、白色信息面板在右；1 张大图 + 3 个缩略图；标题、总价、单价、关键参数、预约/收藏/对比按钮可见。否：只有单列、缩略图少于 3、或缺少单价/关键参数/任一动作。检查：`test_v4_detail_layout_gallery_and_facts`。反例：把详情做成只有大图的 landing page。
- **V5｜2 分｜空状态**。是：对比、收藏、预约在无数据时都显示带解释和出口的 `.empty-state`；对应 `compare-empty`、`favorites-empty`、`appointments-empty` 可见。否：空页面、只显示“暂无数据”、或无返回入口。检查：`test_v5_compare_favorites_appointments_empty_states`。反例：空收藏夹显示一张空白网格。
- **V6｜3 分｜数据可视化与试算标注**。是：区域行情有 6 条可点击条形（`.market-row` / `.market-track`）；详情有 4 个数据点的折线（`.spark-dot`）和 `role="img"`；房贷卡片有字段标签、金额、说明。否：图表缺失/无标签、数据点不是 4 个、或房贷只有一个“月供”数字。检查：`test_v6_charts_and_mortgage_labels`。反例：用静态截图冒充行情图，或折线只画 3 个点。
- **V7｜3 分｜移动端与筛选抽屉**。是：860px 时顶部导航仍可见、底部导航隐藏；859px 起切换为底部五项导航；卡片列数遵循 640/1200 断点（859/860px 为两列，<640px 才单列）；390×844 下无页面级横向滚动；“筛选”打开 `#filters.is-open`，遮罩可见，`body` 不滚动；Esc 关闭并把焦点还给“筛选”；底部导航点击高度 ≥44px。再测 320px 无横向溢出。否：边界宽度行为与 `<860px` 不符、任一视口横向溢出、抽屉不能关、焦点不归还、或触控区过小。检查：`test_v7_breakpoint_boundary`、`test_v7_mobile_responsive_and_filter_drawer`。反例：390px 下筛选侧栏仍挤在页面左侧造成横向滚动。

## 功能（F1–F16，共 45 分）

- **F1｜3 分｜首页搜索带入**。是：选择“北岸新城 + 300 万及以下 + 2 室”提交后进入 `#/listings`，筛选控件同步为该区域/户型/最高 300 万，结果数 = oracle 的 3 套，排序为最新。否：停留在首页、条件没有带入、或结果数量不对。检查：`test_f1_home_search_applies_filters`。
- **F2｜3 分｜组合筛选与关键词**。是：关键词“澜庭”得 3 套；加面积 ≥70㎡ 得 QW-003；再加 2 室仍 1 套；切 3 室变 0 并显示空状态；重置回 36 套且清空输入。否：关键词不生效、条件变成 OR、或重置不清控件。检查：`test_f2_filters_combine_and_keyword`。
- **F3｜2 分｜六种排序**。是：`latest`、`price_asc`、`price_desc`、`unit_asc`、`unit_desc`、`area_desc` 的前 9 个 id 与 oracle 一致（并列按 id 升序）。否：任一排序错序、或同值顺序不稳定。检查：`test_f3_sort_options`。
- **F4｜3 分｜加载更多、重置与空态**。是：初始 9 张；连续加载为 18/27/36 后按钮消失；筛成 8 套时只显示 8 张且无加载按钮；重置回 36 套/9 张/最新排序；无结果时出空状态，清除后恢复 36 套。否：一次加载全部、无法重置、空态没有清除入口。检查：`test_f4_load_more_reset_and_empty`。
- **F5｜3 分｜收藏与持久化**。是：收藏 QW-001 后按钮 `aria-pressed=true`、导航计数 1；刷新仍在；收藏页只有 1 张；移除后显示 `favorites-empty`，刷新仍为空，计数隐藏。否：只变颜色不持久化、计数不更新、收藏页不随移除更新。检查：`test_f5_favorites_toggle_and_persist`。
- **F6｜3 分｜对比上限与持久化**。是：选 3 套后第 4 套不加入并出现包含“最多比较 3 套”的 toast；计数为 3，对比托盘显示；刷新保持 3 套；对比页有 3 列。否：允许第 4 套、计数错、刷新丢失。检查：`test_f6_compare_limit_and_persist`。
- **F7｜3 分｜对比最值动态重算**。是：QW-001/002/003 三套时标记总价最低=QW-001、单价最低/面积最大=QW-003，共 3 个徽标；移除 QW-003 后单价/面积改标 QW-002；再移除 QW-002 后无徽标。否：徽标不更新、只一套仍标高亮、或徽标数不等于 3/1/0。检查：`test_f7_compare_highlights`。
- **F8｜3 分｜详情绑定、画廊与未知 id**。是：访问 QW-001 显示其标题、总价、单价；点第 2 张缩略图后大图 src 改变且缩略图 `aria-pressed=true`；QW-999 显示“未找到该房源”。否：详情展示错房源、缩略图不切主图、未知 id 崩溃或空白。检查：`test_f8_detail_binding_gallery_and_not_found`。
- **F9｜2 分｜价格史与涨跌幅**。是：QW-001 显示 `+6.1%`、图表 `data-change-pct=6.1`、4 个 `.spark-dot`；QW-002 为 `-3.7%`。否：涨跌幅算错/不显示、图表不是 4 个点、或符号错误。检查：`test_f9_price_history_and_change`。
- **F10｜3 分｜房贷更新与校验**。是：QW-001 默认月供 = 7,233.66；将年利率改成 0 时错误条可见、月供显示 `—`、页面无 `NaN`；恢复 3.10、首付 40%、20 年后四项金额与 oracle 误差 ≤0.02 元。否：输入不重算、非法值出 `NaN`/空白、错误不显示。检查：`test_f10_mortgage_updates_and_validation`。
- **F11｜3 分｜行情数值与跳转**。是：首页显示 36 和 42,572；点“观海街道”后进入找房页，区域筛选为观海街道，结果 6 套。否：数字不对、点击不跳转、筛选未带入。检查：`test_f11_market_chart_values_and_filter`。
- **F12｜3 分｜预约时段与预占**。是：从 QW-001 详情打开预约，对话框选中 QW-001，4 个时段中 3 个可选、1 个禁用。否：房源选错、预占仍可选、或时段数量不对。检查：`test_f12_booking_slots_seed_availability`。
- **F13｜3 分｜预约校验、取消与上限**。是：不选时段/姓名过短/手机号非法分别被对应文案拦住；合法提交后对话框关闭、toast 含“预约成功”、预约页出现 1 条、刷新保留；取消后显示空状态、原时段恢复；第 4 条预约被“最多保留 3 条”拦住；同一房源已有预约时提示含“已有有效预约”且该房源时段不可选。否：任一校验缺失、取消不释放、可超过 3 条、或同房源可重复预约。检查：`test_f13_booking_validation_and_cancel`、`test_f13b_booking_limits`。
- **F14｜3 分｜存储损坏回退**。是：把三个 localStorage 键写成非法 JSON 后刷新，首页正常、收藏/对比/预约页均为空状态，且无 pageerror。否：页面白屏、请求永久卡住、或抛异常。检查：`test_f14_corrupt_storage_fallback`。
- **F15｜2 分｜hash 路由与历史**。是：首页 → 找房 → 详情 → 后退回找房 → 再后退回首页；直接打开 `#/listing/QW-001` 可显示详情；未知路由和 QW-999 都显示未找到。否：刷新/后退丢视图、未知路由空白、或详情只能用点击进入。检查：`test_f15_hash_routing_and_back`。
- **F16｜3 分｜键盘与焦点**。是：键盘 Enter 打开预约对话框，Esc 关闭后焦点回到 `detail-book`；键盘 Enter 可切换收藏 `aria-pressed`；toast 具备 `aria-live="polite"`；激活“跳到主要内容”后焦点落到 `#main` 且 hash 路由不被改写；从预约页用键盘成功预约并重渲染后焦点回到“新增预约”按钮。否：只能鼠标操作、Esc 不关、焦点丢失、成功预约后焦点落到 `BODY`，或 skip link 跳到“未找到”/改坏路由。检查：`test_f16_skip_link_focuses_main_without_changing_route`、`test_f16_booking_success_restores_focus_after_rerender`、`test_f16_keyboard_dialog_and_focus`。

## 定量（Q1–Q7，共 25 分）

- **Q1｜4 分｜全部 36 条单价**。是：加载全部卡片后，逐条 `data-unit-price` 等于 `round_half_up(priceWan×10000/areaSqm)`（例：QW-001 = 49,794，QW-003 = 41,816）。否：任一条不符、用单价×面积反推总价、或只校验样例。检查：`test_q1_unit_prices_all_listings`。
- **Q2｜4 分｜三组筛选计数**。是：3 室且总价 ≤500 万 = 8 套；近地铁 + 学区房（标签 AND）= 1 套（QW-024）；北岸新城 + 2 室 + ≤300 万 + ≥75㎡ = 3 套；其余场景计数与 oracle 一致。否：任一计数不够或标签按 OR 处理。检查：`test_q2_filter_counts_match_oracle`。
- **Q3｜3 分｜均价与区域排序**。是：全市 42,572 元/㎡；六区均价依次为 观海 59,466、梧桐里 50,365、栖湾 46,065、北岸 36,046、栖河东 35,229、老城厢 23,956，按降序，套数均为 6。否：用简单平均、除以套数、或展示顺序不是降序。检查：`test_q3_market_average_and_district_order`。
- **Q4｜4 分｜房贷数值**。是：QW-010 默认（30%/30 年/3.10%）首付 1,971,000、月供 19,638.48、总利息 2,470,854.31；改 40%/20 年后首付 2,628,000、月供 22,060.10、总利息 1,352,423.54（与 Decimal oracle 误差 ≤0.02 元）。否：使用非等额本息公式、舍入错、或首付不含进总价。检查：`test_q4_mortgage_values_match_oracle`。
- **Q5｜3 分｜对比数值**。是：QW-001/002/003 的单价、30% 首付和 30 年参考月供与 oracle 一致；最值列与 oracle 一致（QW-001 总价最低，QW-003 单价最低/面积最大）。否：月供直接抄单价、首付算错、或最值标错。检查：`test_q5_compare_best_value_flags`。
- **Q6｜3 分｜涨跌幅口径**。是：QW-001 = `+6.1%`，QW-002 = `-3.7%`，QW-010 = `+0.6%`（保留 1 位小数，正数带 +）。否：用相邻月计算、分母不对、或小数位/符号错。检查：`test_q6_price_change_matches_oracle`。
- **Q7｜4 分｜预约时段计数**。是：QW-001 为 4 个时段/3 个可用、QW-009 为 4/4，与 oracle 和对话框里的禁用状态一致。否：把已约时段算可用、或数量不来自 `viewingSlots`。检查：`test_q7_slot_counts_and_booking_constraints`。

## 来源（S1–S2，共 10 分）

- **S1｜6 分｜来源、授权与披露**。是：`SOURCES.md` 与 `LICENSE`/`LICENSE-DOCS.md` 存在；代码 MIT、文档/数据/图像 CC BY 4.0；明确覆盖 AI 训练、评测与改写；如实说明为 AI 辅助原创合成、**不是**真实委托脱敏、不是真人从业者制作，且不申请豁免；数据/图像/截图可追溯到生成脚本或参考站。否：缺许可、声称真实委托/真人署名、或缺少训练/评测/改写授权表述。检查：`test_s1_sources_license_and_disclosure`。
- **S2｜4 分｜可重建与校验**。是：`materials/generate_data.py`、`generate_assets.py` 在临时目录重跑后与提交产物逐字节一致；`materials/SHA256SUMS` 覆盖并匹配素材/脚本；数据确定。否：随机输出、缺生成器、哈希不符。检查：`test_s2_data_assets_reproducible`。

## 阻断闸门（不计分，必须全过）

- **G1｜四部分同仓**：原始需求（`task/brief.md` + 两轮反馈）、输入素材（`materials/`）、参考成品（`solution/`）、rubric（本文件）与运行说明在同一仓库。检查：`test_g1_four_parts_in_one_repo`。
- **G2｜干净离线启动**：只启动静态服务，六个视图无 console error、无 pageerror、无外部请求、无失败请求。检查：`test_g2_clean_offline_no_console_errors`。
- **G3｜无真实或第三方受限内容**：数据 `synthetic=true`、地址以“（虚构）”结尾、邮箱 `.example`、无手机号/凭证；参考站无 fetch/远程脚本/远程链接。检查：`test_g3_no_real_or_third_party_content`。
- **G4｜参考解通过功能与定量**：F1–F16 与 Q1–Q7 全部为“是”（由 `run_verifier.py` 按 JUnit 结果计算）。

## 运行与证据

在仓库根目录：

```sh
python -m pip install pytest==9.2.0 playwright==1.62.0
python -m playwright install chromium
python -m pytest -q tests/test_site.py
python verifier/run_verifier.py
```

`run_verifier.py` 输出 `evidence/verifier.json`，其中包含 32 条得分、4 道闸门、`solution` 内容摘要、测试栈版本与实际测试时间。`evidence/tests.txt` 保存 pytest 的原始输出。参考截图与结果摘要见 `evidence/`。
