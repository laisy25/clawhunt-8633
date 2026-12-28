# 需求 → 实现 → 判据 → 测试 追溯

| 需求（brief / feedback） | 参考实现位置 | 判据 | 自动检查 |
| --- | --- | --- | --- |
| 品牌导航、首页首屏、搜索、精选、顾问 | `solution/src/views.js` home / `components.js` | V1、V2、F1 | `test_v1…`、`test_v2…`、`test_f1…` |
| 找房筛选、排序、加载更多、空态、预算带入 | `views.js` listings/filterPanel、`query.js`、`app.js` | V3、V7、F1–F4、F11、Q2 | `test_v3…`、`test_f2…`–`test_f4…`、`test_f11…`、`test_q2…` |
| 卡片、收藏、对比 | `components.js` listingCard、`store.js`、`app.js` | V3、F5–F7、Q5 | `test_f5…`–`test_f7…`、`test_q5…` |
| 详情数据、画廊、价格史 | `views.js` detail、`components.js` sparkline | V4、V6、F8、F9、Q1、Q6 | `test_f8…`、`test_f9…`、`test_q1…`、`test_q6…` |
| 房贷试算 | `views.js` mortgageCard、`util.js` mortgage、`app.js` updateMortgageCard | V6、F10、Q4 | `test_f10…`、`test_q4…` |
| 预约时段、表单、上限、取消 | `views.js` appointments、`app.js` booking、`store.js` bookings | V5、F12、F13、Q7 | `test_f12…`、`test_f13…`、`test_f13b…`、`test_q7…` |
| 行情加权均价与点击筛选 | `query.js` marketOverview、`components.js` marketRows | V6、F11、Q3 | `test_f11…`、`test_q3…` |
| localStorage 持久化与损坏回退 | `store.js` | F5、F6、F14 | `test_f5…`、`test_f6…`、`test_f14…` |
| hash 路由与历史 | `app.js` parseRoute/renderCurrent | F15 | `test_f15…` |
| 键盘、焦点、对话框、skip link | `app.js` openBooking/dialog/onClick、`styles.css` | V7、F16 | `test_v7…`、`test_f16…` |
| 移动底部导航、抽屉与 860px 边界 | `index.html` mobile-nav、`views.js` filters、`app.js` openFilters/closeFilters、`styles.css` | V7 | `test_v7_breakpoint_boundary`、`test_v7…` |
| 数据/插画可重建 | `materials/generate_data.py`、`generate_assets.py` | S2 | `test_s2…` |
| 来源、许可、披露 | `SOURCES.md`、`LICENSE`、`LICENSE-DOCS.md` | S1 | `test_s1…` |
| 四部分同仓 | `task/`、`materials/`、`solution/`、`rubric.md` | G1 | `test_g1…` |
| 干净离线启动 | `solution/` 静态站 | G2 | `test_g2…`、`scripts/clean_run.py` |
| 无真实/第三方受限内容 | 数据与 `solution/` | G3 | `test_g3…` |
| 功能与定量全通过 | 全部 | G4 | `run_verifier.py`（F/Q） |
