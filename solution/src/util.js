(function () {
  'use strict';

  const QW = (window.QW = window.QW || {});
  const listings = Array.isArray(window.QIWAN_LISTINGS) ? window.QIWAN_LISTINGS : [];
  const agents = Array.isArray(window.QIWAN_AGENTS) ? window.QIWAN_AGENTS : [];
  const meta = window.QIWAN_META || {};

  QW.data = {
    listings: listings,
    agents: agents,
    meta: meta,
    listingById: new Map(listings.map(function (item) { return [item.id, item]; })),
    agentById: new Map(agents.map(function (item) { return [item.id, item]; }))
  };

  function escapeHtml(value) {
    return String(value == null ? '' : value)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  function formatNumber(value) {
    return Number(value).toLocaleString('zh-CN');
  }

  function formatYuan(value) {
    return '¥' + Number(value).toLocaleString('zh-CN', {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2
    });
  }

  function formatYuanInt(value) {
    return '¥' + Number(value).toLocaleString('zh-CN', { maximumFractionDigits: 0 });
  }

  function unitPrice(listing) {
    return Math.floor(listing.priceWan * 10000 / listing.areaSqm + 0.5);
  }

  function formatUnitPrice(listing) {
    return formatNumber(unitPrice(listing)) + ' 元/㎡';
  }

  function priceChange(listing) {
    const history = listing.priceHistory || [];
    if (history.length < 2) return 0;
    const first = Number(history[0].priceWan);
    const last = Number(history[history.length - 1].priceWan);
    if (!first) return 0;
    const value = Math.round(((last - first) / first * 100) * 10) / 10;
    return Object.is(value, -0) ? 0 : value;
  }

  function formatChange(value) {
    if (value > 0) return '+' + value.toFixed(1) + '%';
    if (value < 0) return value.toFixed(1) + '%';
    return '0.0%';
  }

  function mortgage(priceWan, downPercent, years, annualRatePercent) {
    const price = Number(priceWan) * 10000;
    const downRatio = Number(downPercent) / 100;
    const downPayment = price * downRatio;
    const principal = price - downPayment;
    const monthlyRate = Number(annualRatePercent) / 100 / 12;
    const months = Number(years) * 12;
    let monthly;
    if (monthlyRate === 0) {
      monthly = principal / months;
    } else {
      const growth = Math.pow(1 + monthlyRate, months);
      monthly = principal * monthlyRate * growth / (growth - 1);
    }
    const totalInterest = monthly * months - principal;
    return {
      downPayment: downPayment,
      principal: principal,
      monthly: monthly,
      totalInterest: totalInterest,
      totalPayment: principal + totalInterest,
      months: months
    };
  }

  const WEEKDAYS = ['周日', '周一', '周二', '周三', '周四', '周五', '周六'];
  function formatDate(isoDate) {
    const parts = String(isoDate).split('-').map(Number);
    if (parts.length !== 3) return String(isoDate);
    const date = new Date(Date.UTC(parts[0], parts[1] - 1, parts[2]));
    return isoDate + ' ' + WEEKDAYS[date.getUTCDay()];
  }

  function budgetToRange(code) {
    switch (code) {
      case '300-': return { priceMin: '', priceMax: '300' };
      case '300-500': return { priceMin: '300', priceMax: '500' };
      case '500-800': return { priceMin: '500', priceMax: '800' };
      case '800+': return { priceMin: '800', priceMax: '' };
      default: return { priceMin: '', priceMax: '' };
    }
  }

  function maskPhone(phone) {
    const text = String(phone || '');
    if (text.length !== 11) return text;
    return text.slice(0, 3) + '****' + text.slice(7);
  }

  QW.util = {
    escapeHtml: escapeHtml,
    formatNumber: formatNumber,
    formatYuan: formatYuan,
    formatYuanInt: formatYuanInt,
    unitPrice: unitPrice,
    formatUnitPrice: formatUnitPrice,
    priceChange: priceChange,
    formatChange: formatChange,
    mortgage: mortgage,
    formatDate: formatDate,
    budgetToRange: budgetToRange,
    maskPhone: maskPhone
  };
})();
