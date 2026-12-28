# 栖湾找房 · 参考成品

零构建、零运行时依赖、零外链的原生 HTML/CSS/JavaScript 静态站。数据与插画已包含在 `data/` 与 `assets/`；运行不需要 Node、打包器或网络。

## 启动

在仓库根目录：

```sh
python -m http.server 8633 --bind 127.0.0.1
```

打开 <http://127.0.0.1:8633/solution/>。也可以直接双击 `solution/index.html`：数据用本地脚本载入，不依赖 `fetch`；hash 路由和 localStorage 在 Chromium 的 `file://` 下同样可用。自动验收统一使用静态服务。

停止服务按 Ctrl+C。干净环境只需要现代浏览器；运行自动验收另需 Python 3.10+、pytest、Playwright 与 Chromium（见仓库根目录 README）。

## 目录

```
solution/
├── index.html
├── styles.css
├── data/listings.js, agents.js       # 由 materials/*.json 同步而来
├── assets/property-01..12.svg        # 由 materials/assets 复制
└── src/
    ├── util.js       # 格式化、金额与房贷、日期
    ├── query.js      # 筛选、排序、行情、最值
    ├── store.js      # localStorage、收藏/对比/预约状态
    ├── components.js # 卡片、顾问、行情行、迷你折线、评分
    ├── views.js      # 六个视图的 HTML
    └── app.js        # hash 路由、事件委托、对话框、焦点
```

数据只在维护时由 `python scripts/sync_solution.py` 同步，避免在页面里手填数字。`materials/data` 是唯一事实源。

## 实现要点

- 6 个 hash 视图：`#/`、`#/listings`、`#/listing/<ID>`、`#/compare`、`#/favorites`、`#/appointments`；刷新和浏览器前进/后退都可用。
- 找房：区域、户型、总价/面积（含边界）、标签（全部满足）、关键词（标题/小区/区域/描述/标签）组合筛选；6 种排序，并列按 id 升序；每页 9 张“加载更多”；空状态与重置。
- 首页搜索把区域、预算、户型带入找房页；预算映射为含边界的 `priceMin/priceMax`。
- 单价、区域均价、涨跌幅、房贷均实时由数据计算；只格式化显示，不硬编码样例结果。
- 详情：画廊切换、数据绑定、价格史 SVG、评分条、房贷试算、顾问名片、收藏/对比/预约。
- 对比最多 3 套，高亮当前总价最低/单价最低/面积最大；移除后重算；少于 2 套不显示。
- 预约：种子预占、已预约时段不可选；同一房源 1 条、全局 3 条；取消释放；只在当前浏览器保存。
- localStorage 键：`qiwan:v1:favorites`、`qiwan:v1:compare`、`qiwan:v1:bookings`；损坏 JSON 回退为空，不抛异常。
- 响应式：≥1200 三列、640–1199 两列、<640 单列；<860 顶部导航换底部五项；<1024 筛选变抽屉；抽屉打开时锁定页面滚动，Esc 关闭并归还焦点。
- 无障碍：语义标签、跳过链接、可见焦点、`aria-pressed`、`role="alert"`/`role="status"`、对话框焦点归还、`prefers-reduced-motion`。自动化选择器与文案见 `task/DOM_CONTRACT.md`。

## 计算口径（与独立 oracle 对齐）

- 单价：`round_half_up(priceWan × 10000 / areaSqm)` 到元。
- 全市/片区均价：`round_half_up(Σ(priceWan × 10000) / Σ(areaSqm))`。
- 涨跌幅：`(latest - earliest) / earliest × 100`，显示 1 位小数；正数带 `+`，零显示 `0.0%`。
- 房贷（等额本息）：`P = 总价 × (1 - 首付比例)`；`r = 年利率/12`；`n = 年限×12`；`月供 = P×r×(1+r)^n / ((1+r)^n-1)`；首付、月供、总利息、还款总额均保留 2 位小数。默认 30%/30 年/3.10%；年利率有效范围 0.10–10.00。

## 验证

在仓库根目录：

```sh
python -m pytest -q tests/test_site.py
python verifier/run_verifier.py
```

测试使用本地静态服务，在离线 Chromium 上下文中运行；`verifier/oracle.py` 只用 Python 标准库，不 import 参考站代码。`verifier/run_verifier.py` 根据 `verifier/rubric_map.json` 映射 32 条判据与 4 道闸门，输出加权分、通过状态和 solution 内容摘要。实际测试版本与原始输出见 `evidence/`。

## 边界

- 无后端/账号/支付/短信/地图；预约、收藏和对比只在本机 localStorage，不提供跨设备或多用户并发锁定。
- 数据、人物、价格、日期全部为虚构合成；页面不构成置业或贷款建议。
- 自动验收以 Chromium 为主；未做 Safari/真机跨像素比较。
