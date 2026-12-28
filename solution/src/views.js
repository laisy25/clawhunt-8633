(function () {
  'use strict';

  const QW = (window.QW = window.QW || {});
  const util = QW.util;
  const data = QW.data;
  const store = QW.store;
  const C = QW.components;
  const TAGS = ['近地铁', '满五年', '南北通透', '精装修', '电梯房', '带车位', '学区房', '随时可看'];
  const DISTRICTS = ['栖湾新区', '观海街道', '北岸新城', '梧桐里', '栖河东岸', '老城厢'];

  function selected(value, current) {
    return String(value) === String(current) ? ' selected' : '';
  }

  function home() {
    const overview = QW.query.marketOverview(data.listings);
    const featured = QW.query.featuredListings(data.listings);
    const first = featured[0];
    return '' +
      '<div class="container hero-wrap">' +
        '<section class="hero" data-testid="home-hero" aria-labelledby="home-title">' +
          '<div class="hero-inner">' +
            '<div class="hero-copy">' +
              '<p class="eyebrow">QIWAN LOCAL LIVING</p>' +
              '<h1 id="home-title">把回家这件事，<br>交给懂这座城的人。</h1>' +
              '<p class="hero-lead">栖湾找房把 ' + data.listings.length + ' 套在售房源、6 个片区和 4 位本地顾问放在同一张地图上：先用数据看清价格，再约一次不赶时间的看房。</p>' +
              '<div class="hero-stats" aria-label="平台概览">' +
                '<div><strong>' + data.listings.length + '</strong><span>套在售房源</span></div>' +
                '<div><strong>' + util.formatNumber(overview.avgUnitPrice) + '</strong><span>元/㎡ · 全市挂牌均价</span></div>' +
                '<div><strong>4</strong><span>位本地置业顾问</span></div>' +
              '</div>' +
              '<form class="hero-search" id="home-search-form" data-testid="home-search-form" novalidate>' +
                '<div class="hero-search-fields">' +
                  '<label class="field" for="home-search-district"><span>区域</span>' +
                    '<select id="home-search-district" data-testid="home-search-district">' +
                      '<option value="">全城</option>' + DISTRICTS.map(function (name) { return '<option value="' + name + '">' + name + '</option>'; }).join('') +
                    '</select>' +
                  '</label>' +
                  '<label class="field" for="home-search-budget"><span>预算</span>' +
                    '<select id="home-search-budget" data-testid="home-search-budget">' +
                      '<option value="">不限预算</option>' +
                      '<option value="300-">300 万及以下</option>' +
                      '<option value="300-500">300–500 万</option>' +
                      '<option value="500-800">500–800 万</option>' +
                      '<option value="800+">800 万及以上</option>' +
                    '</select>' +
                  '</label>' +
                  '<label class="field" for="home-search-layout"><span>户型</span>' +
                    '<select id="home-search-layout" data-testid="home-search-layout">' +
                      '<option value="">不限户型</option>' +
                      '<option value="1">1 室</option><option value="2">2 室</option>' +
                      '<option value="3">3 室</option><option value="4">4 室及以上</option>' +
                    '</select>' +
                  '</label>' +
                  '<button class="btn btn-primary" type="submit" data-testid="home-search-submit">开始找房</button>' +
                '</div>' +
                '<p class="hero-search-hint">进入找房页后还可以叠加面积、标签与关键词筛选。</p>' +
              '</form>' +
            '</div>' +
            '<div class="hero-visual" aria-hidden="false">' +
              '<img class="hero-photo" src="assets/property-02.svg" alt="栖湾找房室内房源示意插画" width="1200" height="800">' +
              '<img class="hero-photo-small" src="assets/property-05.svg" alt="栖湾找房建筑外景示意插画" width="1200" height="800">' +
              '<div class="hero-note">' +
                '<p class="hero-note-kicker">本周精选</p>' +
                '<strong>' + util.escapeHtml(first.community) + ' · ' + util.escapeHtml(first.layout) + '</strong>' +
                '<span>' + first.priceWan + ' 万 · ' + first.areaSqm + '㎡ · ' + util.escapeHtml(first.district) + '</span>' +
              '</div>' +
            '</div>' +
          '</div>' +
        '</section>' +
      '</div>' +
      '<section class="section" aria-labelledby="market-title">' +
        '<div class="container">' +
          '<div class="section-head">' +
            '<div>' +
              '<p class="eyebrow">MARKET PULSE</p>' +
              '<h2 id="market-title">先看懂这座城，再看懂一套房</h2>' +
              '<p>按在售房源的“总价合计 ÷ 面积合计”计算片区平均单价；点击任一片区，直接查看该片区在售房源。</p>' +
            '</div>' +
            '<a class="section-link" href="#/listings">查看全部房源</a>' +
          '</div>' +
          '<div class="market-grid">' +
            '<div class="market-summary">' +
              '<p class="eyebrow">挂牌均价</p>' +
              '<div class="market-big">' +
                '<strong data-testid="market-avg">' + util.formatNumber(overview.avgUnitPrice) + '</strong>' +
                '<span>元/㎡ · 全部在售房源加权</span>' +
              '</div>' +
              '<div class="market-meta">' +
                '<div><strong data-testid="market-total">' + overview.listingCount + '</strong><span>套在售</span></div>' +
                '<div><strong>' + overview.districts.length + '</strong><span>个片区</span></div>' +
                '<div><strong>4</strong><span>位顾问</span></div>' +
              '</div>' +
            '</div>' +
            '<div class="market-chart-card">' +
              '<div class="market-chart-head"><h3>各片区平均单价</h3><span>点击查看房源</span></div>' +
              '<div class="market-chart" data-testid="market-chart" aria-label="各片区平均单价柱图">' + C.marketRows() + '</div>' +
            '</div>' +
          '</div>' +
        '</div>' +
      '</section>' +
      '<section class="section section-tight" aria-labelledby="featured-title">' +
        '<div class="container">' +
          '<div class="section-head">' +
            '<div>' +
              '<p class="eyebrow">EDITOR’S PICKS</p>' +
              '<h2 id="featured-title">本周被看得最多的 3 套</h2>' +
              '<p>按演示浏览量取前 3 套；它们只是入口，真正的判断要从户型、楼层与价格史开始。</p>' +
            '</div>' +
            '<a class="section-link" href="#/listings">按条件筛选</a>' +
          '</div>' +
          '<div class="listing-grid" data-testid="featured-grid">' + featured.map(C.listingCard).join('') + '</div>' +
        '</div>' +
      '</section>' +
      '<section class="section" aria-labelledby="agents-title">' +
        '<div class="container">' +
          '<div class="section-head">' +
            '<div>' +
              '<p class="eyebrow">THE PEOPLE</p>' +
              '<h2 id="agents-title">把人放在房源前面</h2>' +
              '<p>4 位虚构顾问覆盖 6 个片区；预约看房时可以选时段，也可以先看他们的服务片区。</p>' +
            '</div>' +
            '<a class="section-link" href="#/appointments">查看我的预约</a>' +
          '</div>' +
          '<div class="agent-grid" data-testid="agent-grid">' + data.agents.map(C.agentCard).join('') + '</div>' +
        '</div>' +
      '</section>';
  }

  function filterPanel() {
    const filters = store.state.filters;
    return '' +
      '<aside class="filters" id="filters" data-testid="filters" aria-label="筛选房源">' +
        '<div class="filters-head">' +
          '<h2>筛选</h2>' +
          '<button type="button" class="icon-btn filter-close" data-action="close-filters" data-testid="filter-close" aria-label="关闭筛选抽屉">' +
            '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m6 6 12 12M18 6 6 18"/></svg>' +
          '</button>' +
        '</div>' +
        '<form id="filter-form" novalidate autocomplete="off">' +
          '<div class="filter-group">' +
            '<label class="filter-group-title" for="filter-district">区域</label>' +
            '<select id="filter-district" data-filter="district" data-testid="filter-district">' +
              '<option value="">全部区域</option>' + DISTRICTS.map(function (name) { return '<option value="' + name + '"' + selected(name, filters.district) + '>' + name + '</option>'; }).join('') +
            '</select>' +
          '</div>' +
          '<div class="filter-group">' +
            '<label class="filter-group-title" for="filter-rooms">户型</label>' +
            '<select id="filter-rooms" data-filter="rooms" data-testid="filter-rooms">' +
              '<option value="">不限户型</option>' +
              '<option value="1"' + selected('1', filters.rooms) + '>1 室</option>' +
              '<option value="2"' + selected('2', filters.rooms) + '>2 室</option>' +
              '<option value="3"' + selected('3', filters.rooms) + '>3 室</option>' +
              '<option value="4"' + selected('4', filters.rooms) + '>4 室及以上</option>' +
            '</select>' +
          '</div>' +
          '<div class="filter-group">' +
            '<span class="filter-group-title" id="filter-price-label">总价（万元）</span>' +
            '<div class="range-row" role="group" aria-labelledby="filter-price-label">' +
              '<input type="number" inputmode="decimal" min="0" step="1" placeholder="最低" aria-label="最低总价（万元）" data-filter="priceMin" data-testid="filter-price-min" value="' + util.escapeHtml(filters.priceMin) + '">' +
              '<input type="number" inputmode="decimal" min="0" step="1" placeholder="最高" aria-label="最高总价（万元）" data-filter="priceMax" data-testid="filter-price-max" value="' + util.escapeHtml(filters.priceMax) + '">' +
            '</div>' +
          '</div>' +
          '<div class="filter-group">' +
            '<span class="filter-group-title" id="filter-area-label">建筑面积（㎡）</span>' +
            '<div class="range-row" role="group" aria-labelledby="filter-area-label">' +
              '<input type="number" inputmode="decimal" min="0" step="0.1" placeholder="最小" aria-label="最小建筑面积（平方米）" data-filter="areaMin" data-testid="filter-area-min" value="' + util.escapeHtml(filters.areaMin) + '">' +
              '<input type="number" inputmode="decimal" min="0" step="0.1" placeholder="最大" aria-label="最大建筑面积（平方米）" data-filter="areaMax" data-testid="filter-area-max" value="' + util.escapeHtml(filters.areaMax) + '">' +
            '</div>' +
          '</div>' +
          '<div class="filter-group">' +
            '<span class="filter-group-title" id="filter-tags-label">标签（全部满足）</span>' +
            '<div class="tag-filters" data-testid="filter-tags" role="group" aria-labelledby="filter-tags-label">' +
              TAGS.map(function (tag) {
                const pressed = filters.tags.indexOf(tag) !== -1;
                return '<button type="button" class="tag-filter" data-filter-tag="' + tag + '" aria-pressed="' + (pressed ? 'true' : 'false') + '">' + tag + '</button>';
              }).join('') +
            '</div>' +
          '</div>' +
          '<div class="filter-group">' +
            '<label class="filter-group-title" for="filter-keyword">关键词</label>' +
            '<input id="filter-keyword" type="search" data-filter="keyword" data-testid="filter-keyword" placeholder="小区、区域、描述或标签" value="' + util.escapeHtml(filters.keyword) + '">' +
          '</div>' +
          '<button type="button" class="btn btn-ghost btn-block" data-action="reset-filters" data-testid="filter-reset">重置筛选</button>' +
        '</form>' +
      '</aside>';
  }

  function resultsHtml() {
    const state = store.state;
    const filtered = QW.query.filterListings(data.listings, state.filters);
    const sorted = QW.query.sortListings(filtered, state.sort);
    const count = sorted.length;
    const visible = Math.min(count, state.visibleCount);
    const cards = sorted.slice(0, visible).map(C.listingCard).join('');
    const hasMore = visible < count;
    let body;
    if (!count) {
      body = '<div data-testid="empty-state">' +
        C.emptyState(
          '没有符合条件的房源',
          '可以换一个区域，或减少一两个标签；重置后会回到全部 36 套。',
          '<button type="button" class="btn btn-primary" data-action="reset-filters">清除全部筛选</button>' +
          '<a class="btn btn-ghost" href="#/">回首页</a>',
          'search'
        ) + '</div>';
    } else {
      body = '<div class="listing-grid" data-testid="listing-grid">' + cards + '</div>' +
        '<div class="listings-bottom">' +
          (hasMore
            ? '<button type="button" class="btn btn-ghost" data-action="load-more" data-testid="load-more">加载更多（还有 ' + (count - visible) + ' 套）</button>'
            : '<p>已显示全部 ' + count + ' 套房源。</p>') +
        '</div>';
    }
    return '' +
      '<div class="results-head">' +
        '<h2>筛选结果</h2>' +
        '<p>共 <strong class="result-count" data-testid="result-count">' + count + '</strong> 套' +
          (count ? ' · 已显示 <span data-testid="visible-count">' + visible + '</span> 套' : '') +
        '</p>' +
      '</div>' +
      body;
  }

  function listings() {
    const state = store.state;
    const sortOptions = [
      ['latest', '最新上架'],
      ['price_asc', '总价从低到高'],
      ['price_desc', '总价从高到低'],
      ['unit_asc', '单价从低到高'],
      ['unit_desc', '单价从高到低'],
      ['area_desc', '面积从大到小']
    ];
    return '' +
      '<div class="container">' +
        '<header class="page-head">' +
          '<p class="eyebrow">FIND YOUR HOME</p>' +
          '<h1>在售房源</h1>' +
          '<p>' + data.listings.length + ' 套完全合成的演示房源。筛选条件会即时生效；标签为“全部满足”，排序与加载更多不会改变筛选口径。</p>' +
        '</header>' +
        '<div class="listing-layout">' +
          filterPanel() +
          '<div class="filter-backdrop" data-action="close-filters" data-testid="filter-backdrop" hidden></div>' +
          '<section class="listings-main" aria-label="房源结果">' +
            '<div class="listings-toolbar">' +
              '<div class="listings-toolbar-left">' +
                '<button type="button" class="btn btn-ghost btn-sm mobile-filter-btn" data-action="open-filters" data-testid="filter-open" aria-controls="filters" aria-expanded="false">' +
                  '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M7 12h10M10 17h4"/></svg>筛选' +
                '</button>' +
                '<label for="sort-select">排序</label>' +
                '<select id="sort-select" data-sort data-testid="sort-select">' +
                  sortOptions.map(function (item) {
                    return '<option value="' + item[0] + '"' + (state.sort === item[0] ? ' selected' : '') + '>' + item[1] + '</option>';
                  }).join('') +
                '</select>' +
              '</div>' +
            '</div>' +
            '<div id="listing-results" data-testid="listing-results">' + resultsHtml() + '</div>' +
          '</section>' +
        '</div>' +
      '</div>';
  }

  function mortgageValues(listing, down, years, rate) {
    const amount = util.mortgage(listing.priceWan, down, years, rate);
    return {
      down: util.formatYuan(amount.downPayment),
      monthly: util.formatYuan(amount.monthly),
      interest: util.formatYuan(amount.totalInterest),
      total: util.formatYuan(amount.totalPayment),
      raw: {
        down: amount.downPayment.toFixed(2),
        monthly: amount.monthly.toFixed(2),
        interest: amount.totalInterest.toFixed(2),
        total: amount.totalPayment.toFixed(2)
      }
    };
  }

  function mortgageCard(listing) {
    const amount = mortgageValues(listing, 30, 30, 3.10);
    const downOptions = [20, 25, 30, 35, 40, 45, 50];
    const yearOptions = [10, 20, 30];
    return '' +
      '<div class="info-card" data-testid="mortgage-card" data-listing-id="' + util.escapeHtml(listing.id) + '">' +
        '<div class="info-card-head"><h2>房贷试算</h2><span>等额本息</span></div>' +
        '<div class="mortgage-controls">' +
          '<label class="field" for="mortgage-down"><span>首付比例</span>' +
            '<select id="mortgage-down" data-mortgage="down" data-testid="mortgage-down">' +
              downOptions.map(function (value) { return '<option value="' + value + '"' + (value === 30 ? ' selected' : '') + '>' + value + '%</option>'; }).join('') +
            '</select>' +
          '</label>' +
          '<label class="field" for="mortgage-years"><span>贷款年限</span>' +
            '<select id="mortgage-years" data-mortgage="years" data-testid="mortgage-years">' +
              yearOptions.map(function (value) { return '<option value="' + value + '"' + (value === 30 ? ' selected' : '') + '>' + value + ' 年</option>'; }).join('') +
            '</select>' +
          '</label>' +
          '<label class="field mortgage-rate" for="mortgage-rate"><span>年利率（%）</span>' +
            '<input id="mortgage-rate" type="number" inputmode="decimal" min="0.1" max="10" step="0.01" value="3.10" data-mortgage="rate" data-testid="mortgage-rate" aria-describedby="mortgage-error">' +
          '</label>' +
        '</div>' +
        '<div class="mortgage-result">' +
          '<div class="mortgage-metric"><span>首付</span><strong data-testid="mortgage-downpayment" data-value="' + amount.raw.down + '">' + amount.down + '</strong></div>' +
          '<div class="mortgage-metric major"><span>月供</span><strong data-testid="mortgage-monthly" data-value="' + amount.raw.monthly + '">' + amount.monthly + '</strong></div>' +
          '<div class="mortgage-metric"><span>总利息</span><strong data-testid="mortgage-interest" data-value="' + amount.raw.interest + '">' + amount.interest + '</strong></div>' +
          '<div class="mortgage-metric"><span>还款总额</span><strong data-testid="mortgage-total" data-value="' + amount.raw.total + '">' + amount.total + '</strong></div>' +
        '</div>' +
        '<p class="form-error mortgage-error" id="mortgage-error" data-testid="mortgage-error" role="alert" hidden>年利率请输入 0.10–10.00 之间的数值。</p>' +
        '<p class="mortgage-note">首付 = 总价 × 首付比例；贷款额 = 总价 − 首付；月供按等额本息公式计算，结果四舍五入到分。仅为演示试算，不构成贷款承诺。</p>' +
      '</div>';
  }

  function priceHistoryCard(listing) {
    const history = listing.priceHistory || [];
    const change = util.priceChange(listing);
    const classNames = change > 0 ? 'change-up' : (change < 0 ? 'change-down' : 'change-flat');
    const range = history.length ? history[0].month + ' 至 ' + history[history.length - 1].month : '';
    return '' +
      '<div class="info-card" data-testid="price-history">' +
        '<div class="info-card-head"><h2>价格走势</h2><span>' + range + '</span></div>' +
        '<p class="price-history-now">首末变化 <span class="change-badge ' + classNames + '" data-testid="price-change">' + util.formatChange(change) + '</span></p>' +
        '<div class="spark-wrap">' + C.sparkline(listing) + '</div>' +
        '<p class="spark-note">展示最近 4 个月的演示挂牌价，单位：万元；不构成价格承诺。</p>' +
      '</div>';
  }

  function gallery(listing) {
    const images = listing.images || [];
    return '' +
      '<div class="gallery" data-testid="detail-gallery">' +
        '<div class="gallery-main">' +
          '<img id="gallery-main" data-testid="detail-gallery-main" src="assets/' + util.escapeHtml(images[0]) + '" alt="' + util.escapeHtml(listing.title) + ' 封面示意插画" width="1200" height="800">' +
        '</div>' +
        '<div class="gallery-thumbs" role="group" aria-label="房源图片">' +
          images.map(function (image, index) {
            return '<button type="button" class="gallery-thumb" data-action="gallery" data-index="' + index + '" data-src="assets/' + util.escapeHtml(image) + '" data-alt="' + util.escapeHtml(listing.title) + ' 第 ' + (index + 1) + ' 张示意插画" aria-label="查看第 ' + (index + 1) + ' 张图片" aria-pressed="' + (index === 0 ? 'true' : 'false') + '">' +
              '<img src="assets/' + util.escapeHtml(image) + '" alt="" width="1200" height="800">' +
            '</button>';
          }).join('') +
        '</div>' +
      '</div>';
  }

  function detail(id) {
    const listing = data.listingById.get(id);
    if (!listing) {
      return '<div class="container">' + notFound('未找到该房源', '这套房源可能已下架，或链接里的编号不正确。', '<a class="btn btn-primary" href="#/listings">返回找房</a><a class="btn btn-ghost" href="#/">回首页</a>') + '</div>';
    }
    const agent = data.agentById.get(listing.agentId);
    const favorite = store.isFavorite(listing.id);
    const compared = store.isCompared(listing.id);
    const title = util.escapeHtml(listing.title);
    const tags = (listing.tags || []).map(function (tag) { return '<span class="tag">' + util.escapeHtml(tag) + '</span>'; }).join('');
    const change = util.priceChange(listing);
    return '' +
      '<div class="container">' +
        '<nav class="breadcrumb" aria-label="面包屑">' +
          '<a href="#/">首页</a><span aria-hidden="true">/</span>' +
          '<a href="#/listings">找房</a><span aria-hidden="true">/</span>' +
          '<span aria-current="page">' + util.escapeHtml(listing.community) + '</span>' +
        '</nav>' +
        '<div class="detail-top">' +
          gallery(listing) +
          '<div class="detail-panel">' +
            '<p class="eyebrow">FOR SALE · ' + util.escapeHtml(listing.district) + '</p>' +
            '<h1 data-testid="detail-title">' + title + '</h1>' +
            '<p class="detail-sub">' + util.escapeHtml(listing.community) + ' · ' + util.escapeHtml(listing.address) + '</p>' +
            '<div class="detail-price">' +
              '<strong data-testid="detail-price" data-value="' + listing.priceWan + '">' + listing.priceWan + '</strong>' +
              '<span class="price-unit">万</span>' +
              '<span class="detail-unit" data-testid="detail-unit-price" data-value="' + util.unitPrice(listing) + '">' + util.formatUnitPrice(listing) + '</span>' +
            '</div>' +
            '<div class="tag-row detail-tags">' + tags + '</div>' +
            '<dl class="detail-facts">' +
              '<div><dt>户型</dt><dd>' + util.escapeHtml(listing.layout) + '</dd></div>' +
              '<div><dt>建筑面积</dt><dd>' + listing.areaSqm + '㎡</dd></div>' +
              '<div><dt>朝向</dt><dd>' + util.escapeHtml(listing.orientation) + '</dd></div>' +
              '<div><dt>楼层</dt><dd>' + util.escapeHtml(listing.floor) + ' / 共 ' + listing.totalFloors + ' 层</dd></div>' +
              '<div><dt>建成年代</dt><dd>' + listing.buildYear + ' 年</dd></div>' +
              '<div><dt>电梯</dt><dd>' + (listing.elevator ? '有' : '无') + '</dd></div>' +
              '<div><dt>上架日期</dt><dd>' + util.escapeHtml(listing.listedAt) + '</dd></div>' +
              '<div><dt>浏览</dt><dd>' + listing.views + ' 次</dd></div>' +
            '</dl>' +
            '<div class="detail-actions">' +
              '<button type="button" class="btn btn-primary" data-action="book" data-listing-id="' + util.escapeHtml(listing.id) + '" data-testid="detail-book">预约看房</button>' +
              '<button type="button" class="btn btn-ghost" data-action="favorite" data-listing-id="' + util.escapeHtml(listing.id) + '" data-testid="detail-favorite" aria-pressed="' + (favorite ? 'true' : 'false') + '" aria-label="' + (favorite ? '取消收藏：' : '收藏：') + title + '">' + C.icon('heart') + '<span>收藏</span></button>' +
              '<button type="button" class="btn btn-ghost" data-action="compare" data-listing-id="' + util.escapeHtml(listing.id) + '" data-testid="detail-compare" aria-pressed="' + (compared ? 'true' : 'false') + '" aria-label="' + (compared ? '移除对比：' : '加入对比：') + title + '">' + C.icon('compare') + '<span>对比</span></button>' +
            '</div>' +
            (agent ? '<div class="agent-line">' +
              '<span class="agent-avatar" aria-hidden="true">' + util.escapeHtml(agent.name.slice(0, 1)) + '</span>' +
              '<div><strong>' + util.escapeHtml(agent.name) + ' · ' + util.escapeHtml(agent.role) + '</strong>' +
              '<span>' + agent.years + ' 年经验 · ' + util.escapeHtml(agent.focus) + '</span></div>' +
            '</div>' : '') +
          '</div>' +
        '</div>' +
        '<div class="detail-grid">' +
          '<div class="detail-column">' +
            '<section class="info-card" aria-labelledby="intro-title">' +
              '<div class="info-card-head"><h2 id="intro-title">房源介绍</h2><span>编号 ' + util.escapeHtml(listing.id) + '</span></div>' +
              '<p class="long-desc">' + util.escapeHtml(listing.description) + '</p>' +
              '<dl class="spec-list">' +
                '<div><dt>房屋地址</dt><dd>' + util.escapeHtml(listing.address) + '</dd></div>' +
                '<div><dt>房号</dt><dd>' + util.escapeHtml(listing.community) + ' · ' + util.escapeHtml(listing.unitNo) + ' 室</dd></div>' +
                '<div><dt>电梯配置</dt><dd>' + (listing.elevator ? '有电梯' : '无电梯') + '</dd></div>' +
                '<div><dt>上架日期</dt><dd>' + util.escapeHtml(listing.listedAt) + '</dd></div>' +
              '</dl>' +
              '<div class="tag-row subject-tags" aria-label="房源标签">' + tags + '</div>' +
            '</section>' +
            '<section class="info-card" aria-labelledby="score-title">' +
              '<div class="info-card-head"><h2 id="score-title">小区评分</h2><span>满分 100</span></div>' +
              '<div class="score-list" data-testid="scores">' + C.scoreBars(listing) + '</div>' +
              '<p class="card-lead">评分由演示数据生成；请把它当作看房问题的起点，而不是结论。</p>' +
            '</section>' +
          '</div>' +
          '<aside class="detail-column" aria-label="试算与参考信息">' +
            mortgageCard(listing) +
            priceHistoryCard(listing) +
            '<div class="info-card" aria-labelledby="agent-title">' +
              '<div class="info-card-head"><h2 id="agent-title">你的置业顾问</h2><span>' + (agent ? util.escapeHtml(agent.role) : '') + '</span></div>' +
              (agent ? C.agentCard(agent) : '') +
            '</div>' +
          '</aside>' +
        '</div>' +
      '</div>';
  }

  function compare() {
    const ids = store.state.compare;
    const rows = ids.map(function (id) { return data.listingById.get(id); }).filter(Boolean);
    if (!rows.length) {
      return '<div class="container compare-page">' +
        pageHead('房源对比', '把 2–3 套房源放在一起，比较总价、单价、面积、首付和参考月供。', 'COMPARE') +
        '<div data-testid="compare-empty">' + C.emptyState('还没有加入对比的房源', '在找房页或房源详情页点击“对比”，最多可以同时比较 3 套。', '<a class="btn btn-primary" href="#/listings">去挑房源</a>', 'compare') + '</div>' +
      '</div>';
    }
    const highlights = QW.query.compareHighlights(rows);
    function best(id, list, label) {
      return list.indexOf(id) !== -1 ? '<span class="best-badge">' + label + '</span>' : '';
    }
    function cells(row, html, badge, dataAttrs) {
      return '<td data-listing-id="' + util.escapeHtml(row.id) + '"' + (dataAttrs || '') + '>' + html + (badge || '') + '</td>';
    }
    const head = rows.map(function (row) {
      return '<th scope="col" data-testid="compare-col-' + util.escapeHtml(row.id) + '" data-listing-id="' + util.escapeHtml(row.id) + '">' +
        '<div class="compare-col-head">' +
          '<img src="assets/' + util.escapeHtml(row.images[0]) + '" alt="' + util.escapeHtml(row.title) + ' 房源示意插画" width="1200" height="800">' +
          '<a class="compare-col-title" href="#/listing/' + util.escapeHtml(row.id) + '">' + util.escapeHtml(row.title) + '</a>' +
          '<button type="button" class="compare-remove" data-action="remove-compare" data-listing-id="' + util.escapeHtml(row.id) + '">移除</button>' +
        '</div>' +
      '</th>';
    }).join('');
    const rowDefs = [
      {
        key: 'price', label: '总价',
        render: function (row) { return '<span class="compare-price">' + row.priceWan + '<span class="price-unit">万</span></span>'; },
        data: function (row) { return ' data-value="' + row.priceWan + '"'; },
        badge: function (row) { return best(row.id, highlights.cheapestPrice, '总价最低'); }
      },
      {
        key: 'unit', label: '单价',
        render: function (row) { return '<span class="compare-value">' + util.formatNumber(util.unitPrice(row)) + ' 元/㎡</span>'; },
        data: function (row) { return ' data-value="' + util.unitPrice(row) + '"'; },
        badge: function (row) { return best(row.id, highlights.cheapestUnit, '单价最低'); }
      },
      {
        key: 'area', label: '建筑面积',
        render: function (row) { return '<span class="compare-value">' + row.areaSqm + '㎡</span>'; },
        data: function (row) { return ' data-value="' + row.areaSqm + '"'; },
        badge: function (row) { return best(row.id, highlights.largestArea, '面积最大'); }
      },
      {
        key: 'layout', label: '户型',
        render: function (row) { return '<span class="compare-value">' + util.escapeHtml(row.layout) + '</span>'; }
      },
      {
        key: 'orientation', label: '朝向',
        render: function (row) { return '<span class="compare-value">' + util.escapeHtml(row.orientation) + '</span>'; }
      },
      {
        key: 'floor', label: '楼层',
        render: function (row) { return '<span class="compare-value">' + util.escapeHtml(row.floor) + ' / 共 ' + row.totalFloors + ' 层</span>'; }
      },
      {
        key: 'year', label: '建成年代',
        render: function (row) { return '<span class="compare-value">' + row.buildYear + ' 年</span>'; }
      },
      {
        key: 'elevator', label: '电梯',
        render: function (row) { return '<span class="compare-value">' + (row.elevator ? '有' : '无') + '</span>'; }
      },
      {
        key: 'tags', label: '标签',
        render: function (row) { return '<div class="tag-row">' + row.tags.map(function (tag) { return '<span class="tag">' + util.escapeHtml(tag) + '</span>'; }).join('') + '</div>'; }
      },
      {
        key: 'downpayment', label: '首付（30%）',
        render: function (row) { return '<span class="compare-value">' + util.formatYuan(row.priceWan * 10000 * 0.3) + '</span>'; },
        data: function (row) { return ' data-value="' + (row.priceWan * 10000 * 0.3).toFixed(2) + '"'; }
      },
      {
        key: 'monthly', label: '参考月供',
        render: function (row) {
          const monthly = util.mortgage(row.priceWan, 30, 30, 3.10).monthly;
          return '<span class="compare-value" data-ref-monthly="' + monthly.toFixed(2) + '">' + util.formatYuanInt(Math.round(monthly)) + '</span><span class="compare-muted"> /月</span>';
        },
        data: function (row) { return ' data-value="' + util.mortgage(row.priceWan, 30, 30, 3.10).monthly.toFixed(2) + '"'; }
      }
    ];
    const body = rowDefs.map(function (def) {
      return '<tr data-row="' + def.key + '"><th scope="row">' + def.label + '</th>' +
        rows.map(function (row) { return cells(row, def.render(row), def.badge ? def.badge(row) : '', def.data ? def.data(row) : ''); }).join('') +
      '</tr>';
    }).join('');
    return '<div class="container compare-page">' +
      pageHead('房源对比', '高亮表示当前对比范围内的最优值；参考月供统一按 30% 首付、30 年、年利率 3.10% 试算并取整到元。', 'COMPARE') +
      '<div class="compare-toolbar">' +
        '<p>已选 ' + rows.length + ' 套 · 最多 3 套</p>' +
        '<div><button type="button" class="btn btn-ghost btn-sm" data-action="clear-compare" data-testid="compare-clear">清空对比</button> ' +
        '<a class="btn btn-ghost btn-sm" href="#/listings">继续找房</a></div>' +
      '</div>' +
      '<div class="compare-scroll">' +
        '<table class="compare-table" data-testid="compare-table">' +
          '<thead><tr><th scope="col">对比项</th>' + head + '</tr></thead>' +
          '<tbody>' + body + '</tbody>' +
        '</table>' +
      '</div>' +
    '</div>';
  }

  function favorites() {
    const rows = store.state.favorites.map(function (id) { return data.listingById.get(id); }).filter(Boolean);
    let body;
    if (!rows.length) {
      body = '<div data-testid="favorites-empty">' + C.emptyState('收藏夹还是空的', '在房源卡片或详情页点亮爱心，就能把想再看一遍的房子留在这里。', '<a class="btn btn-primary" href="#/listings">去挑房源</a>', 'heart') + '</div>';
    } else {
      body = '<div class="listing-grid" data-testid="favorites-grid">' + rows.map(C.listingCard).join('') + '</div>';
    }
    return '<div class="container favorites-page">' +
      pageHead('我的收藏', rows.length ? '已收藏 ' + rows.length + ' 套房源；点击爱心可移除，收藏会保存在本机浏览器。' : '把想再看一遍的房子留在这里。', 'SAVED HOMES') +
      body +
    '</div>';
  }

  function appointments() {
    const bookings = store.sortedBookings();
    let body;
    if (!bookings.length) {
      body = '<div data-testid="appointments-empty">' + C.emptyState(
        '还没有看房预约',
        '每套房源提供 4 个演示时段。你可以从房源详情页预约，也可以在这里点“新增预约”。',
        '<button type="button" class="btn btn-primary" data-action="book">新增预约</button>' +
        '<a class="btn btn-ghost" href="#/listings">先看看房源</a>',
        'calendar'
      ) + '</div>';
    } else {
      body = '<div class="appointments-list" data-testid="appointments-list">' + bookings.map(function (booking) {
        const listing = data.listingById.get(booking.listingId);
        if (!listing) return '';
        const slot = (listing.viewingSlots || []).find(function (item) { return item.id === booking.slotId; });
        if (!slot) return '';
        const agent = data.agentById.get(listing.agentId);
        const weekday = util.formatDate(slot.date).split(' ')[1] || '';
        return '<article class="appointment-card" data-testid="appointment-card" data-booking-id="' + util.escapeHtml(booking.id) + '">' +
          '<div class="appointment-date"><strong>' + slot.date.slice(5) + '</strong><span>' + weekday + ' · ' + slot.time + '</span></div>' +
          '<div class="appointment-main">' +
            '<h3><a href="#/listing/' + util.escapeHtml(listing.id) + '">' + util.escapeHtml(listing.title) + '</a></h3>' +
            '<div class="appointment-meta">' +
              '<span>' + util.escapeHtml(listing.district) + ' · ' + util.escapeHtml(listing.community) + '</span>' +
              '<span>顾问：' + (agent ? util.escapeHtml(agent.name) : '—') + '</span>' +
              '<span>预约人：' + util.escapeHtml(booking.name) + '</span>' +
              '<span>手机：' + util.escapeHtml(util.maskPhone(booking.phone)) + '</span>' +
            '</div>' +
            (booking.note ? '<p class="appointment-note">备注：' + util.escapeHtml(booking.note) + '</p>' : '') +
          '</div>' +
          '<div class="appointment-side">' +
            '<span class="tag">已预约</span>' +
            '<button type="button" class="btn btn-ghost btn-sm" data-action="cancel-booking" data-booking-id="' + util.escapeHtml(booking.id) + '" data-testid="cancel-booking" aria-label="取消预约：' + util.escapeHtml(listing.title) + '">取消预约</button>' +
          '</div>' +
        '</article>';
      }).join('') + '</div>';
    }
    return '<div class="container appointments-page">' +
      '<header class="page-head">' +
        '<p class="eyebrow">VIEWINGS</p>' +
        '<h1>我的预约</h1>' +
        '<p>预约只保存在当前浏览器的 localStorage，不会上传；最多 3 条有效预约，同一房源只能约 1 条。</p>' +
        '<div class="empty-actions" style="justify-content:flex-start;margin-top:16px">' +
          '<button type="button" class="btn btn-primary" data-action="book" data-testid="appointment-open">新增预约</button>' +
        '</div>' +
      '</header>' +
      body +
    '</div>';
  }

  function pageHead(title, description, eyebrow) {
    return '<header class="page-head">' +
      '<p class="eyebrow">' + eyebrow + '</p>' +
      '<h1>' + title + '</h1>' +
      '<p>' + description + '</p>' +
    '</header>';
  }

  function notFound(title, body, actions) {
    return '<section class="section" aria-labelledby="notfound-title">' +
      '<div data-testid="not-found">' +
        C.emptyState(title || '没有找到这个页面', body || '地址可能写错了；可以从首页或找房页继续。', actions || '<a class="btn btn-primary" href="#/">回首页</a><a class="btn btn-ghost" href="#/listings">去找房</a>', 'search') +
      '</div>' +
    '</section>';
  }

  QW.views = {
    home: home,
    listings: listings,
    resultsHtml: resultsHtml,
    detail: detail,
    compare: compare,
    favorites: favorites,
    appointments: appointments,
    notFound: notFound,
    mortgageCard: mortgageCard
  };
})();
