(function () {
  'use strict';

  const QW = (window.QW = window.QW || {});
  const util = QW.util;
  const data = QW.data;
  const store = QW.store;

  const ICONS = {
    heart: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20.8 4.7a5.5 5.5 0 0 0-7.8 0L12 5.8l-1-1.1a5.5 5.5 0 0 0-7.8 7.8l1 1L12 21.2l7.8-7.7 1-1a5.5 5.5 0 0 0 0-7.8Z"/></svg>',
    compare: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 6h7v12H4zM13 6h7v12h-7z"/></svg>',
    search: '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m15.5 15.5 5 5"/></svg>',
    calendar: '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3.5" y="5.5" width="17" height="15" rx="2"/><path d="M8 3.5v4M16 3.5v4M3.5 10h17"/></svg>',
    house: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 11.5 12 4l8 7.5"/><path d="M6.5 10.5V20h11v-9.5"/><path d="M10 20v-5.5h4V20"/></svg>'
  };

  function icon(name) {
    return ICONS[name] || '';
  }

  function listingCard(listing) {
    const id = listing.id;
    const title = util.escapeHtml(listing.title);
    const district = util.escapeHtml(listing.district);
    const community = util.escapeHtml(listing.community);
    const favorite = store.isFavorite(id);
    const compared = store.isCompared(id);
    const tags = listing.tags || [];
    const visibleTags = tags.slice(0, 3).map(function (tag) {
      return '<span class="tag">' + util.escapeHtml(tag) + '</span>';
    }).join('');
    const moreTags = tags.length > 3 ? '<span class="tag tag-more">+' + (tags.length - 3) + '</span>' : '';
    const image = listing.images && listing.images[0] ? listing.images[0] : 'property-01.svg';
    return '' +
      '<article class="listing-card" data-testid="listing-card" data-listing-id="' + util.escapeHtml(id) + '" ' +
      'data-unit-price="' + util.unitPrice(listing) + '" data-price="' + listing.priceWan + '" ' +
      'data-area="' + listing.areaSqm + '" data-rooms="' + listing.rooms + '" data-district="' + district + '">' +
        '<div class="card-media">' +
          '<a class="card-image" href="#/listing/' + encodeURIComponent(id) + '" aria-label="查看 ' + title + ' 详情">' +
            '<img src="assets/' + util.escapeHtml(image) + '" alt="' + title + ' 房源示意插画" width="1200" height="800" loading="lazy">' +
          '</a>' +
          '<button type="button" class="compare-btn" data-action="compare" data-listing-id="' + util.escapeHtml(id) + '" ' +
            'aria-pressed="' + (compared ? 'true' : 'false') + '" aria-label="' + (compared ? '移除对比：' : '加入对比：') + title + '">' +
            icon('compare') + '<span>对比</span>' +
          '</button>' +
          '<button type="button" class="icon-btn favorite-btn" data-action="favorite" data-listing-id="' + util.escapeHtml(id) + '" ' +
            'aria-pressed="' + (favorite ? 'true' : 'false') + '" aria-label="' + (favorite ? '取消收藏：' : '收藏：') + title + '">' +
            icon('heart') +
          '</button>' +
        '</div>' +
        '<div class="card-body">' +
          '<p class="card-kicker">' + district + ' · ' + community + '</p>' +
          '<h3 class="card-title"><a href="#/listing/' + encodeURIComponent(id) + '">' + title + '</a></h3>' +
          '<div class="card-price">' +
            '<span class="price-amount">' + listing.priceWan + '</span><span class="price-unit">万</span>' +
            '<span class="card-unit" data-testid="card-unit-price">' + util.formatUnitPrice(listing) + '</span>' +
          '</div>' +
          '<p class="card-facts">' + util.escapeHtml(listing.layout) + ' · ' + listing.areaSqm + '㎡ · ' + util.escapeHtml(listing.orientation) + '</p>' +
          '<div class="tag-row">' + visibleTags + moreTags + '</div>' +
        '</div>' +
      '</article>';
  }

  function agentCard(agent) {
    return '' +
      '<article class="agent-card" data-testid="agent-card" data-agent-id="' + util.escapeHtml(agent.id) + '">' +
        '<span class="agent-avatar" aria-hidden="true">' + util.escapeHtml(agent.name.slice(0, 1)) + '</span>' +
        '<div>' +
          '<h3>' + util.escapeHtml(agent.name) + '</h3>' +
          '<p class="agent-role">' + util.escapeHtml(agent.role) + '</p>' +
          '<p class="agent-focus">' + agent.years + ' 年经验 · ' + util.escapeHtml(agent.focus) + '</p>' +
          '<p class="agent-bio">' + util.escapeHtml(agent.bio) + '</p>' +
          '<a class="agent-mail" href="mailto:' + util.escapeHtml(agent.email) + '">' + util.escapeHtml(agent.email) + '</a>' +
        '</div>' +
      '</article>';
  }

  function marketRows() {
    const overview = QW.query.marketOverview(data.listings);
    const max = Math.max.apply(null, overview.districts.map(function (row) { return row.avgUnitPrice; })) || 1;
    return overview.districts.map(function (row) {
      const percent = Math.max(4, Math.round(row.avgUnitPrice / max * 1000) / 10);
      return '' +
        '<button type="button" class="market-row" data-market-district="' + util.escapeHtml(row.district) + '" data-avg-unit="' + row.avgUnitPrice + '" data-count="' + row.count + '" ' +
          'aria-label="' + util.escapeHtml(row.district) + '，' + row.count + ' 套在售，平均单价 ' + util.formatNumber(row.avgUnitPrice) + ' 元每平方米，点击查看该区域房源">' +
          '<span class="market-row-name">' + util.escapeHtml(row.district) + '</span>' +
          '<span class="market-track" aria-hidden="true"><span class="market-bar" style="width:' + percent + '%"></span></span>' +
          '<span class="market-row-value"><strong>' + util.formatNumber(row.avgUnitPrice) + '</strong> 元/㎡</span>' +
        '</button>';
    }).join('');
  }

  function sparkline(listing) {
    const history = listing.priceHistory || [];
    const change = util.priceChange(listing);
    if (history.length < 2) {
      return '<p class="spark-note">暂无价格记录。</p>';
    }
    const values = history.map(function (row) { return Number(row.priceWan); });
    const min = Math.min.apply(null, values);
    const max = Math.max.apply(null, values);
    const span = max - min || 1;
    const left = 34;
    const right = 326;
    const top = 24;
    const bottom = 106;
    const points = history.map(function (row, index) {
      const x = left + (right - left) * index / (history.length - 1);
      const y = bottom - (Number(row.priceWan) - min) / span * (bottom - top);
      return { x: x, y: y, value: Number(row.priceWan), month: row.month };
    });
    const linePoints = points.map(function (point) { return point.x.toFixed(1) + ',' + point.y.toFixed(1); }).join(' ');
    const areaPoints = linePoints + ' ' + right + ',' + bottom + ' ' + left + ',' + bottom;
    const grid = [top, (top + bottom) / 2, bottom].map(function (y) {
      return '<line class="spark-grid" x1="' + left + '" y1="' + y + '" x2="' + right + '" y2="' + y + '"></line>';
    }).join('');
    const labels = points.map(function (point) {
      const month = String(point.month).slice(5);
      return '<text class="spark-label" x="' + point.x.toFixed(1) + '" y="142" text-anchor="middle">' + month + '月</text>';
    }).join('');
    const dots = points.map(function (point) {
      return '<circle class="spark-dot" cx="' + point.x.toFixed(1) + '" cy="' + point.y.toFixed(1) + '" r="4"></circle>' +
        '<text class="spark-value" x="' + point.x.toFixed(1) + '" y="' + (point.y - 11).toFixed(1) + '" text-anchor="middle">' + point.value + '</text>';
    }).join('');
    const aria = '价格走势：' + points.map(function (point) { return point.month + ' ' + point.value + ' 万元'; }).join('，') +
      '；首末变化 ' + util.formatChange(change) + '。';
    return '' +
      '<svg class="spark-chart" viewBox="0 0 360 150" role="img" aria-label="' + util.escapeHtml(aria) + '" ' +
        'data-testid="price-history-chart" data-change-pct="' + change.toFixed(1) + '">' +
        grid +
        '<polygon class="spark-area" points="' + areaPoints + '"></polygon>' +
        '<polyline class="spark-line" points="' + linePoints + '"></polyline>' +
        dots +
        labels +
      '</svg>';
  }

  function scoreBars(listing) {
    const labels = { school: '教育', transit: '通勤', shopping: '商业', quiet: '安静' };
    const scores = listing.scores || {};
    return Object.keys(labels).map(function (key) {
      const value = Number(scores[key] || 0);
      return '' +
        '<div class="score-row">' +
          '<span class="score-name">' + labels[key] + '</span>' +
          '<span class="score-track" aria-hidden="true"><span class="score-bar" style="width:' + value + '%"></span></span>' +
          '<span class="score-value">' + value + '</span>' +
        '</div>';
    }).join('');
  }

  function emptyState(title, body, actions, iconName) {
    return '' +
      '<div class="empty-state">' +
        '<span class="empty-icon" aria-hidden="true">' + icon(iconName || 'search') + '</span>' +
        '<h2>' + title + '</h2>' +
        '<p>' + body + '</p>' +
        (actions ? '<div class="empty-actions">' + actions + '</div>' : '') +
      '</div>';
  }

  QW.components = {
    icon: icon,
    listingCard: listingCard,
    agentCard: agentCard,
    marketRows: marketRows,
    sparkline: sparkline,
    scoreBars: scoreBars,
    emptyState: emptyState
  };
})();
