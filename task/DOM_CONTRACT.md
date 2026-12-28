# 《栖湾找房》自动验收 DOM 契约

本文件是题面的一部分。`verifier/run_verifier.py` 与 `tests/test_site.py` 使用下列稳定选择器、文案和状态约定；未列出的内部结构可自行设计。自动验收以 Chromium 为准。

## 1. 路由与页面名称

使用 hash 路由，刷新后仍停留在当前视图：

| hash | 视图 |
| --- | --- |
| 空或 `#/` | 首页 |
| `#/listings` | 找房 |
| `#/listing/<ID>` | 房源详情（未知 ID 显示未找到） |
| `#/compare` | 对比 |
| `#/favorites` | 收藏 |
| `#/appointments` | 我的预约 |

未知路由显示未找到；页面的 `h1` 可聚焦或由 `#main` 接收焦点。`#app` 是主内容容器。

## 2. 品牌、导航与页面骨架

- `data-testid="site-header"`、`data-testid="brand"`（含文字“栖湾找房”）、`data-testid="nav-home|nav-listings|nav-compare|nav-favorites|nav-appointments"`。
- 桌面导航容器使用 class `site-nav`；`data-testid="mobile-nav"` 在 <860px 显示，桌面隐藏。
- 导航项使用 `data-nav="home|listings|compare|favorites|appointments"`，当前项设置 `aria-current="page"`（详情页归入 `listings`）。
- 收藏和对比的导航计数元素使用 class `nav-count`；数量为 0 时隐藏（`hidden`）。
- 手机视口（390×844）应无页面级横向滚动；底部导航每个链接的点击高度 ≥44px。

## 3. 必须存在的稳定选择器

| 区域 | `data-testid` / 选择器 |
| --- | --- |
| 首页 | `home-hero`（背景色 `#12263A`）、`#home-title`、`home-search-form`、`home-search-district`、`home-search-budget`、`home-search-layout`、`home-search-submit` |
| 首页数据 | `market-chart`（内含 6 个 `.market-row`，每个含 `data-market-district`、`data-avg-unit`、`data-count` 和 `.market-track`）、`market-total`、`market-avg` |
| 首页列表 | `featured-grid`（3 张 `.listing-card`）、`agent-grid`（4 个 `agent-card`） |
| 找房筛选 | `filters`、`filter-district`、`filter-rooms`、`filter-price-min`、`filter-price-max`、`filter-area-min`、`filter-area-max`、`filter-tags`、`filter-keyword`、`filter-reset`、`filter-open`、`filter-close`、`filter-backdrop` |
| 筛选抽屉 | `#filters` 打开时加 class `is-open`，遮罩可见，`body` 的 `overflow` 为 `hidden`；Esc 关闭并将焦点还给 `filter-open` |
| 找房结果 | `sort-select`、`result-count`（只含数字）、`visible-count`、`listing-results`、`listing-grid`、`listing-card`（带 `data-listing-id` 与 `data-unit-price`）、`card-unit-price`、`load-more`、`empty-state` |
| 卡片动作 | 卡片内的收藏/对比按钮带 `data-action="favorite"` / `data-action="compare"` 和 `data-listing-id`，并用 `aria-pressed` 表达状态 |
| 详情 | `detail-gallery`、`detail-gallery-main`、`detail-title`、`detail-price`（带 `data-value`）、`detail-unit-price`、`detail-book`、`detail-favorite`、`detail-compare`、`price-history`、`price-change`、`price-history-chart`（带 `data-change-pct`）、`scores`、`agent-card` |
| 详情结构 | `.detail-top` 在桌面为两列；`.detail-panel`、`.detail-facts`、`.gallery-thumb` 与 `.spark-dot` 存在 |
| 房贷计算器 | `mortgage-card`、`mortgage-down`、`mortgage-years`、`mortgage-rate`、`mortgage-downpayment`、`mortgage-monthly`、`mortgage-interest`、`mortgage-total`、`mortgage-error`；金额输出带 `data-value`（见第 5 节） |
| 对比 | `compare-empty`、`compare-table`、`compare-clear`、`compare-count`、`compare-tray`；表头 `th` 与表体 `td` 带 `data-listing-id`；每行有 `data-row="price|unit|area|layout|orientation|floor|year|elevator|tags|downpayment|monthly"` |
| 对比最值 | 最值标记使用 class `best-badge`，文案只能是“总价最低”“单价最低”“面积最大”；少于 2 套时不显示任何标记 |
| 收藏 | `favorites-grid`、`favorites-empty` |
| 预约 | `appointments-list`、`appointments-empty`、`appointment-card`、`appointment-open`、`cancel-booking`（在预约卡片内） |
| 预约对话框 | `#booking-dialog`、`#booking-form`、`booking-listing`、`booking-slots`、`booking-name`、`booking-phone`、`booking-note`、`booking-submit`、`booking-error`、`booking-close`；`#booking-slot-hint` 是时段提示 |
| 其它 | `toast`（`role="status"`、`aria-live="polite"`）、`not-found`、`app` |

对比页和列表中的空状态必须在 `[data-testid="..."]` 包装内包含 `.empty-state`。

## 4. 筛选、排序与数据口径

- 筛选类别之间为 AND：区域；户型（1/2/3 室按 `rooms` 精确匹配，4 室及以上取 `rooms >= 4`）；总价上下限（万元，含边界）；面积上下限（㎡，含边界）；标签（已选标签全部满足）；关键词（去首尾空格后，在标题、小区、区域、描述和标签文本中做不区分大小写的包含匹配）。
- 6 种排序值：`latest`（上架日降序、id 升序）、`price_asc`、`price_desc`、`unit_asc`、`unit_desc`、`area_desc`。并列时按 id 升序。
- 每页 9 张，“加载更多”每次加 9；切换筛选或排序后回到 9 张。无结果时有空状态与清除筛选入口。
- 首页搜索映射：区域直接带入；预算 `300-` → 最高 300 万，`300-500` → 300–500 万，`500-800` → 500–800 万，`800+` → 最低 800 万（均为含边界）；户型直接带入。进入找房页后把结果同步到筛选控件。
- 单价 = 总价（万元）×10000 ÷ 建筑面积，四舍五入到元；界面格式为 `49,794 元/㎡`。
- 首页区域均价 = 片区内“总价合计（元）÷ 面积合计（㎡）”，四舍五入到元；全市均价同理。区域按平均单价降序，界面使用千位分隔（如 `42,572`）。
- 价格涨跌幅 =（最新价 − 最早价）÷ 最早价 ×100，保留 1 位小数；显示 `+6.1%`、`-3.7%` 或 `0.0%`。
- 房贷为等额本息：首付 = 总价×首付比例；贷款额 = 总价−首付；月供 = P×r×(1+r)^n / ((1+r)^n−1)，其中 r=年利率/12、n=年限×12；输出保留 2 位小数（以 `data-value` 保存两位小数字符串）。年利率有效范围 0.10–10.00；无效时显示 `mortgage-error`，金额显示 `—`，不得出现 `NaN`。
- 入口默认：首付 30%、30 年、年利率 3.10%。首页预算选项标签使用“300 万及以下 / 300–500 万 / 500–800 万 / 800 万及以上”。

## 5. 预约、收藏、对比与本地存储

- localStorage 键：`qiwan:v1:favorites`（字符串数组）、`qiwan:v1:compare`（最多 3 个字符串）、`qiwan:v1:bookings`（对象数组）。任一键的 JSON 无法解析时必须按空数组加载且不抛异常。
- 收藏为最近加入在前；取消收藏即时更新。对比最多 3 套；第 4 次点击不加入，并显示包含“最多比较 3 套”的 toast。对比页少于 2 套时不显示最值标记。清空对比、移除单套后即时重新计算。
- 每套房源 4 个演示时段；种子数据有预占时段，预占或已预约时段不可选。每套房源最多 1 条有效预约，全局最多 3 条有效预约；取消后时段释放。
- 预约表单校验：时段必选；姓名去空格后 2–20 个字符；手机号匹配 `^1[3-9]\d{9}$`；备注最多 100 字。错误显示在 `booking-error`（`role="alert"`）。
- 校验文案至少包含：`请选择一个可预约时段`、`姓名`、`手机号`、`最多保留 3 条`；同一房源已有预约时 `#booking-slot-hint` 包含“已有有效预约”。
- 预约成功时关闭对话框，`toast` 包含“预约成功”；新增预约出现在预约页。取消预约后该预约卡片消失，且对应时段恢复可选。
- 详情或列表页打开预约时，默认选中当前房源；从“新增预约”打开时默认选第一套可预约房源。Esc 关闭对话框，焦点回到打开它的按钮。
- 金额、单价、对比列、卡片价格使用声明中的格式；卡片收藏/对比按钮用 `aria-pressed` 表示状态。

## 6. 视觉与响应式

- 设计 token 见 `materials/design/tokens.json`；主色 `#12263A`、按钮主色 `#A95435`、页面底色 `#F7F3EC`、强调色 `#C96F4A`、辅助色 `#2F6F73`、金色 `#D8A657`。
- 卡片网格：≥1200px 三列，640–1199px 两列，<640px 单列；1440px 首页/找房/详情首屏与 390×844 找房首屏见 `materials/reference/`。
- 1440px 详情首屏：图片区在左、信息区在右；找房页筛选在左、结果在右。390px 时导航变为底部五项，筛选面板为抽屉。
- 所有图片有 `alt`；所有按钮/链接有可读名称；焦点可见；尊重 `prefers-reduced-motion`。
- 首页主标题必须为“把回家这件事，交给懂这座城的人。”；品牌名“栖湾找房”。列表数据、排序、计数和价格必须与输入数据一致，不硬编码样例数字。
