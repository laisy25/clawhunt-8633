(function () {
  'use strict';

  const QW = window.QW;
  const util = QW.util;
  const data = QW.data;
  const store = QW.store;
  const views = QW.views;
  const PHONE_RE = /^1[3-9]\d{9}$/;

  let currentRoute = { name: 'home', id: null };
  let firstRender = true;
  let filterTimer = null;
  let toastTimer = null;
  let drawerReturnFocus = null;
  let lastDialogTrigger = null;
  let lastDialogTriggerSelector = '';

  function $(selector, root) {
    return (root || document).querySelector(selector);
  }
  function $$(selector, root) {
    return Array.from((root || document).querySelectorAll(selector));
  }

  function parseRoute() {
    const raw = decodeURIComponent(window.location.hash.replace(/^#\/?/, ''));
    if (!raw) return { name: 'home', id: null };
    const slash = raw.indexOf('/');
    const name = slash === -1 ? raw : raw.slice(0, slash);
    const id = slash === -1 ? '' : raw.slice(slash + 1);
    if (name === 'listings') return { name: 'listings', id: null };
    if (name === 'listing') return id ? { name: 'detail', id: id } : { name: 'notfound', id: null };
    if (name === 'compare') return { name: 'compare', id: null };
    if (name === 'favorites') return { name: 'favorites', id: null };
    if (name === 'appointments') return { name: 'appointments', id: null };
    return { name: 'notfound', id: null };
  }

  function activeNavName(route) {
    if (route.name === 'detail') return 'listings';
    if (route.name === 'notfound') return '';
    return route.name;
  }

  function updateNav() {
    const active = activeNavName(currentRoute);
    $$('[data-nav]').forEach(function (link) {
      if (link.dataset.nav === active) link.setAttribute('aria-current', 'page');
      else link.removeAttribute('aria-current');
    });
  }

  function updateCounts() {
    const values = {
      favorites: store.state.favorites.length,
      compare: store.state.compare.length,
      'favorites-mobile': store.state.favorites.length,
      'compare-mobile': store.state.compare.length
    };
    $$('[data-count-for]').forEach(function (badge) {
      const key = badge.dataset.countFor;
      const count = values[key] || 0;
      badge.textContent = String(count);
      badge.hidden = count === 0;
    });
  }

  function updateTray() {
    const holder = $('#compare-tray-container');
    if (!holder) return;
    if (!store.state.compare.length || currentRoute.name === 'compare') {
      holder.innerHTML = '';
      return;
    }
    holder.innerHTML = '' +
      '<div class="compare-tray" data-testid="compare-tray">' +
        '<span>已选 <strong data-testid="compare-count">' + store.state.compare.length + '</strong> 套</span>' +
        '<a class="btn btn-primary btn-sm" href="#/compare">去对比</a>' +
        '<button type="button" class="btn btn-ghost btn-sm" data-action="clear-compare" data-testid="compare-clear">清空</button>' +
      '</div>';
  }

  function syncActionButtons() {
    $$('[data-action="favorite"]').forEach(function (button) {
      const id = button.dataset.listingId;
      const listing = data.listingById.get(id);
      const active = store.isFavorite(id);
      button.setAttribute('aria-pressed', active ? 'true' : 'false');
      if (listing) {
        button.setAttribute('aria-label', (active ? '取消收藏：' : '收藏：') + listing.title);
      }
    });
    $$('[data-action="compare"]').forEach(function (button) {
      const id = button.dataset.listingId;
      const listing = data.listingById.get(id);
      const active = store.isCompared(id);
      button.setAttribute('aria-pressed', active ? 'true' : 'false');
      if (listing) {
        button.setAttribute('aria-label', (active ? '移除对比：' : '加入对比：') + listing.title);
      }
    });
  }

  function showToast(message, isError) {
    const toast = $('#toast');
    if (!toast) return;
    window.clearTimeout(toastTimer);
    toast.textContent = message;
    toast.classList.toggle('is-error', Boolean(isError));
    toast.hidden = false;
    toastTimer = window.setTimeout(function () {
      toast.hidden = true;
    }, 2800);
  }

  function refreshResults() {
    const holder = $('#listing-results');
    if (!holder) return;
    holder.innerHTML = views.resultsHtml();
    updateTray();
    updateCounts();
  }

  function syncFilterControls() {
    const form = $('#filter-form');
    if (!form) return;
    const filters = store.state.filters;
    ['district', 'rooms', 'priceMin', 'priceMax', 'areaMin', 'areaMax', 'keyword'].forEach(function (key) {
      const control = form.querySelector('[data-filter="' + key + '"]');
      if (control) control.value = filters[key] || '';
    });
    $$('[data-filter-tag]', form).forEach(function (button) {
      const active = filters.tags.indexOf(button.dataset.filterTag) !== -1;
      button.setAttribute('aria-pressed', active ? 'true' : 'false');
    });
    const sort = $('[data-sort]');
    if (sort) sort.value = store.state.sort;
  }

  function applyFilterControls() {
    const form = $('#filter-form');
    if (!form) return;
    const filters = store.state.filters;
    ['district', 'rooms', 'priceMin', 'priceMax', 'areaMin', 'areaMax', 'keyword'].forEach(function (key) {
      const control = form.querySelector('[data-filter="' + key + '"]');
      if (control) filters[key] = control.value;
    });
    store.state.visibleCount = 9;
    refreshResults();
  }

  function scheduleFilterApply() {
    window.clearTimeout(filterTimer);
    filterTimer = window.setTimeout(applyFilterControls, 180);
  }

  function openFilters() {
    const aside = $('#filters');
    const backdrop = $('[data-testid="filter-backdrop"]');
    if (!aside) return;
    const openButton = $('[data-testid="filter-open"]');
    drawerReturnFocus = openButton;
    aside.classList.add('is-open');
    if (backdrop) backdrop.hidden = false;
    document.body.classList.add('drawer-open');
    if (openButton) openButton.setAttribute('aria-expanded', 'true');
    const close = $('[data-testid="filter-close"]', aside);
    if (close) close.focus();
  }

  function closeFilters(restoreFocus) {
    const aside = $('#filters');
    const backdrop = $('[data-testid="filter-backdrop"]');
    const openButton = $('[data-testid="filter-open"]');
    if (aside) aside.classList.remove('is-open');
    if (backdrop) backdrop.hidden = true;
    document.body.classList.remove('drawer-open');
    if (openButton) openButton.setAttribute('aria-expanded', 'false');
    if (restoreFocus !== false) {
      if (drawerReturnFocus && drawerReturnFocus.isConnected) drawerReturnFocus.focus();
      else if (openButton) openButton.focus();
    }
  }

  function updateMortgageCard(card) {
    if (!card) return;
    const listing = data.listingById.get(card.dataset.listingId);
    if (!listing) return;
    const down = Number((card.querySelector('[data-mortgage="down"]') || {}).value);
    const years = Number((card.querySelector('[data-mortgage="years"]') || {}).value);
    const rateInput = card.querySelector('[data-mortgage="rate"]');
    const rateRaw = rateInput ? rateInput.value : '';
    const rate = Number(rateRaw);
    const error = card.querySelector('[data-testid="mortgage-error"]');
    const valid = String(rateRaw).trim() !== '' && Number.isFinite(rate) && rate >= 0.1 && rate <= 10;
    const outputs = {
      down: card.querySelector('[data-testid="mortgage-downpayment"]'),
      monthly: card.querySelector('[data-testid="mortgage-monthly"]'),
      interest: card.querySelector('[data-testid="mortgage-interest"]'),
      total: card.querySelector('[data-testid="mortgage-total"]')
    };
    if (!valid) {
      if (error) error.hidden = false;
      if (rateInput) rateInput.setAttribute('aria-invalid', 'true');
      Object.keys(outputs).forEach(function (key) {
        if (outputs[key]) {
          outputs[key].textContent = '—';
          outputs[key].setAttribute('data-value', '');
        }
      });
      return;
    }
    if (error) error.hidden = true;
    if (rateInput) rateInput.removeAttribute('aria-invalid');
    const amount = util.mortgage(listing.priceWan, down, years, rate);
    const values = {
      down: { text: util.formatYuan(amount.downPayment), raw: amount.downPayment.toFixed(2) },
      monthly: { text: util.formatYuan(amount.monthly), raw: amount.monthly.toFixed(2) },
      interest: { text: util.formatYuan(amount.totalInterest), raw: amount.totalInterest.toFixed(2) },
      total: { text: util.formatYuan(amount.totalPayment), raw: amount.totalPayment.toFixed(2) }
    };
    Object.keys(outputs).forEach(function (key) {
      if (outputs[key] && values[key]) {
        outputs[key].textContent = values[key].text;
        outputs[key].setAttribute('data-value', values[key].raw);
      }
    });
  }

  function syncMortgageCards() {
    $$('[data-testid="mortgage-card"]').forEach(updateMortgageCard);
  }

  function populateBookingListings() {
    const select = $('#booking-listing');
    if (!select) return;
    select.innerHTML = data.listings.map(function (listing) {
      return '<option value="' + util.escapeHtml(listing.id) + '">' +
        util.escapeHtml(listing.id + ' · ' + listing.district + ' · ' + listing.title) +
      '</option>';
    }).join('');
  }

  function clearBookingError() {
    const error = $('#booking-error');
    if (error) {
      error.hidden = true;
      error.textContent = '';
    }
    const name = $('#booking-name');
    const phone = $('#booking-phone');
    if (name) name.removeAttribute('aria-invalid');
    if (phone) phone.removeAttribute('aria-invalid');
  }

  function showBookingError(message, field) {
    const error = $('#booking-error');
    if (error) {
      error.textContent = message;
      error.hidden = false;
    }
    if (field) {
      field.setAttribute('aria-invalid', 'true');
      field.focus();
    }
  }

  function slotLabel(slot) {
    return util.formatDate(slot.date).slice(5) + ' · ' + slot.time;
  }

  function renderBookingSlots() {
    const select = $('#booking-listing');
    const holder = $('#booking-slots');
    const hint = $('#booking-slot-hint');
    if (!select || !holder) return;
    const listing = data.listingById.get(select.value);
    if (!listing) {
      holder.innerHTML = '<p class="slot-empty">请选择房源。</p>';
      return;
    }
    const activeBooking = store.bookingForListing(listing.id);
    const slots = (listing.viewingSlots || []).slice().sort(function (a, b) {
      return (a.date + ' ' + a.time).localeCompare(b.date + ' ' + b.time);
    });
    if (!slots.length) {
      holder.innerHTML = '<p class="slot-empty">该房源暂无可预约时段。</p>';
      if (hint) hint.textContent = '请选择其他房源。';
      return;
    }
    let usable = 0;
    holder.innerHTML = slots.map(function (slot) {
      const taken = Boolean(slot.booked) || store.isSlotTaken(listing.id, slot.id);
      const disabled = taken || Boolean(activeBooking);
      if (!disabled) usable += 1;
      let tag = '';
      if (taken) tag = '<span class="slot-taken">已约</span>';
      else if (activeBooking) tag = '<span class="slot-taken">不可选</span>';
      return '<label class="slot-option' + (disabled ? ' is-booked' : '') + '" data-slot-id="' + util.escapeHtml(slot.id) + '">' +
        '<input type="radio" name="booking-slot" value="' + util.escapeHtml(slot.id) + '"' + (disabled ? ' disabled' : '') + '>' +
        '<span>' + util.escapeHtml(slotLabel(slot)) + '</span>' + tag +
      '</label>';
    }).join('');
    if (hint) {
      if (activeBooking) {
        hint.textContent = '该房源已有有效预约，可在“我的预约”取消后再约。';
      } else if (!usable) {
        hint.textContent = '该房源暂无可预约时段，请选择其他房源。';
      } else {
        hint.textContent = '请选择一个时段；已约满的时段不可选。';
      }
    }
  }

  function triggerSelector(element) {
    if (!element) return '';
    if (element.dataset && element.dataset.testid) {
      return '[data-testid="' + element.dataset.testid + '"]';
    }
    if (element.id) return '#' + element.id;
    if (element.dataset && element.dataset.action === 'book') {
      return '[data-testid="appointment-open"]';
    }
    return '';
  }

  function openBooking(listingId) {
    const dialog = $('#booking-dialog');
    const select = $('#booking-listing');
    const form = $('#booking-form');
    if (!dialog || !select || !form) return;
    if (dialog.open) return;
    let preferred = listingId && data.listingById.has(listingId) ? listingId : '';
    if (!preferred) {
      const candidate = data.listings.find(function (listing) {
        return !store.bookingForListing(listing.id) &&
          (listing.viewingSlots || []).some(function (slot) { return !slot.booked; });
      });
      preferred = candidate ? candidate.id : (data.listings[0] ? data.listings[0].id : '');
    }
    form.reset();
    select.value = preferred;
    clearBookingError();
    renderBookingSlots();
    lastDialogTrigger = document.activeElement;
    lastDialogTriggerSelector = triggerSelector(lastDialogTrigger);
    dialog.showModal();
    select.focus();
  }

  function submitBooking(event) {
    event.preventDefault();
    const select = $('#booking-listing');
    const nameInput = $('#booking-name');
    const phoneInput = $('#booking-phone');
    const noteInput = $('#booking-note');
    const slotInput = $('#booking-form input[name="booking-slot"]:checked');
    clearBookingError();
    const name = nameInput.value.trim();
    const phone = phoneInput.value.trim();
    const note = noteInput ? noteInput.value.trim() : '';
    if (!slotInput) {
      const firstSlot = $('#booking-form input[name="booking-slot"]:not(:disabled)');
      showBookingError('请选择一个可预约时段。', firstSlot || select);
      return;
    }
    if (name.length < 2 || name.length > 20) {
      showBookingError('姓名请输入 2–20 个字符。', nameInput);
      return;
    }
    if (!PHONE_RE.test(phone)) {
      showBookingError('手机号请输入 11 位中国大陆手机号。', phoneInput);
      return;
    }
    if (note.length > 100) {
      showBookingError('备注最多 100 字。', noteInput);
      return;
    }
    const result = store.addBooking({
      listingId: select.value,
      slotId: slotInput.value,
      name: name,
      phone: phone,
      note: note
    });
    if (!result.ok) {
      showBookingError(result.message, null);
      return;
    }
    const dialog = $('#booking-dialog');
    if (dialog) dialog.close();
    showToast('预约成功，已保存到“我的预约”。');
    if (currentRoute.name === 'appointments') {
      renderCurrent({ scroll: false, focus: false });
      window.setTimeout(function () {
        const trigger = $('[data-testid="appointment-open"]');
        if (trigger) trigger.focus({ preventScroll: true });
        else {
          const main = $('#main');
          if (main) main.focus({ preventScroll: true });
        }
      }, 0);
    }
  }

  function renderCurrent(options) {
    const opts = options || {};
    const route = parseRoute();
    currentRoute = route;
    closeFilters(false);
    if (document.body.classList.contains('drawer-open')) document.body.classList.remove('drawer-open');
    let html;
    let title = '栖湾找房';
    if (route.name === 'home') {
      html = views.home();
      title = '栖湾找房 · 把回家这件事，交给懂这座城的人';
    } else if (route.name === 'listings') {
      html = views.listings();
      title = '在售房源 · 栖湾找房';
    } else if (route.name === 'detail') {
      html = views.detail(route.id);
      const listing = data.listingById.get(route.id);
      title = listing ? listing.title + ' · 栖湾找房' : '未找到房源 · 栖湾找房';
    } else if (route.name === 'compare') {
      html = views.compare();
      title = '房源对比 · 栖湾找房';
    } else if (route.name === 'favorites') {
      html = views.favorites();
      title = '我的收藏 · 栖湾找房';
    } else if (route.name === 'appointments') {
      html = views.appointments();
      title = '我的预约 · 栖湾找房';
    } else {
      html = '<div class="container">' + views.notFound() + '</div>';
      title = '未找到页面 · 栖湾找房';
    }
    const app = $('#app');
    app.innerHTML = html;
    document.title = title;
    updateNav();
    updateCounts();
    updateTray();
    syncActionButtons();
    syncMortgageCards();
    if (opts.scroll !== false) window.scrollTo({ top: 0, behavior: 'instant' });
    if (opts.focus !== false && !firstRender) {
      const main = $('#main');
      if (main) main.focus({ preventScroll: true });
    }
    firstRender = false;
  }

  function go(hash) {
    if (window.location.hash === hash) renderCurrent({ scroll: false, focus: false });
    else window.location.hash = hash;
  }

  function handleHomeSearch(event) {
    event.preventDefault();
    const form = event.currentTarget;
    const district = (form.querySelector('[data-testid="home-search-district"]') || {}).value || '';
    const budget = (form.querySelector('[data-testid="home-search-budget"]') || {}).value || '';
    const rooms = (form.querySelector('[data-testid="home-search-layout"]') || {}).value || '';
    store.applyHomeSearch(district, budget, rooms);
    go('#/listings');
  }

  function handleFilterChange(event) {
    const target = event.target;
    if (target.matches('[data-filter]')) scheduleFilterApply();
  }

  function handleFilterTagClick(button) {
    const tag = button.dataset.filterTag;
    const filters = store.state.filters;
    const index = filters.tags.indexOf(tag);
    if (index === -1) filters.tags.push(tag);
    else filters.tags.splice(index, 1);
    button.setAttribute('aria-pressed', index === -1 ? 'true' : 'false');
    store.state.visibleCount = 9;
    refreshResults();
  }

  function firstFocusableIn(container) {
    return $$('a,button,input,select,textarea,[tabindex]:not([tabindex="-1"])', container).filter(function (el) {
      return !el.disabled && el.offsetParent !== null;
    });
  }

  function onKeydown(event) {
    if (event.key === 'Escape') {
      const aside = $('#filters');
      if (aside && aside.classList.contains('is-open')) {
        event.preventDefault();
        closeFilters();
        return;
      }
    }
    if (event.key === 'Tab') {
      const aside = $('#filters');
      if (!aside || !aside.classList.contains('is-open')) return;
      const focusables = firstFocusableIn(aside);
      if (!focusables.length) return;
      const first = focusables[0];
      const last = focusables[focusables.length - 1];
      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault();
        last.focus();
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first.focus();
      }
    }
  }

  function onClick(event) {
    const skipLink = event.target.closest('.skip-link');
    if (skipLink) {
      event.preventDefault();
      const main = $('#main');
      if (main) main.focus({ preventScroll: false });
      return;
    }
    const galleryButton = event.target.closest('[data-action="gallery"]');
    if (galleryButton) {
      const main = $('[data-testid="detail-gallery-main"]');
      if (main) {
        main.src = galleryButton.dataset.src;
        main.alt = galleryButton.dataset.alt;
        $$('[data-action="gallery"]').forEach(function (button) {
          button.setAttribute('aria-pressed', button === galleryButton ? 'true' : 'false');
        });
      }
      return;
    }
    const marketButton = event.target.closest('[data-market-district]');
    if (marketButton) {
      store.resetFilters();
      store.state.filters.district = marketButton.dataset.marketDistrict;
      go('#/listings');
      return;
    }
    const tagButton = event.target.closest('[data-filter-tag]');
    if (tagButton) {
      handleFilterTagClick(tagButton);
      return;
    }
    const actionTarget = event.target.closest('[data-action]');
    if (!actionTarget) return;
    const action = actionTarget.dataset.action;
    const id = actionTarget.dataset.listingId;
    if (action === 'favorite') {
      store.toggleFavorite(id);
      syncActionButtons();
      updateCounts();
      updateTray();
      if (currentRoute.name === 'favorites') renderCurrent({ scroll: false, focus: false });
      return;
    }
    if (action === 'compare') {
      const result = store.toggleCompare(id);
      if (!result.ok) {
        showToast(result.message || '暂时无法加入对比。', true);
        return;
      }
      syncActionButtons();
      updateCounts();
      updateTray();
      if (currentRoute.name === 'compare') renderCurrent({ scroll: false, focus: false });
      return;
    }
    if (action === 'remove-compare') {
      store.removeCompare(id);
      syncActionButtons();
      updateCounts();
      updateTray();
      if (currentRoute.name === 'compare') renderCurrent({ scroll: false, focus: false });
      return;
    }
    if (action === 'clear-compare') {
      store.clearCompare();
      syncActionButtons();
      updateCounts();
      updateTray();
      if (currentRoute.name === 'compare') renderCurrent({ scroll: false, focus: false });
      showToast('已清空对比。');
      return;
    }
    if (action === 'load-more') {
      store.state.visibleCount += 9;
      refreshResults();
      const more = $('[data-testid="load-more"]');
      if (more) more.focus();
      return;
    }
    if (action === 'reset-filters') {
      store.resetFilters();
      syncFilterControls();
      refreshResults();
      return;
    }
    if (action === 'open-filters') {
      openFilters();
      return;
    }
    if (action === 'close-filters') {
      closeFilters();
      return;
    }
    if (action === 'gallery') {
      return;
    }
    if (action === 'book') {
      openBooking(id || '');
      return;
    }
    if (action === 'close-booking') {
      const dialog = $('#booking-dialog');
      if (dialog) dialog.close();
      return;
    }
    if (action === 'cancel-booking') {
      const bookingId = actionTarget.dataset.bookingId;
      if (store.cancelBooking(bookingId)) {
        showToast('预约已取消，时段已释放。');
        if (currentRoute.name === 'appointments') renderCurrent({ scroll: false, focus: false });
      }
      return;
    }
  }

  function onInput(event) {
    const target = event.target;
    if (target.matches('[data-filter]')) {
      scheduleFilterApply();
      return;
    }
    if (target.matches('[data-mortgage]')) {
      const card = target.closest('[data-testid="mortgage-card"]');
      updateMortgageCard(card);
      return;
    }
    if (target.closest('#booking-form')) {
      if (target.matches('#booking-name, #booking-phone, #booking-note, [name="booking-slot"]')) {
        const error = $('#booking-error');
        if (error && !error.hidden) clearBookingError();
      }
    }
  }

  function onChange(event) {
    const target = event.target;
    if (target.matches('[data-filter]')) {
      scheduleFilterApply();
      return;
    }
    if (target.matches('[data-sort]')) {
      store.state.sort = target.value;
      store.state.visibleCount = 9;
      refreshResults();
      return;
    }
    if (target.matches('[data-mortgage]')) {
      updateMortgageCard(target.closest('[data-testid="mortgage-card"]'));
      return;
    }
    if (target.matches('[data-booking-listing]')) {
      clearBookingError();
      renderBookingSlots();
      return;
    }
  }

  function onSubmit(event) {
    const form = event.target;
    if (form.id === 'home-search-form') {
      handleHomeSearch(event);
      return;
    }
    if (form.id === 'booking-form') {
      submitBooking(event);
      return;
    }
    if (form.id === 'filter-form') {
      event.preventDefault();
    }
  }

  function boot() {
    populateBookingListings();
    const dialog = $('#booking-dialog');
    if (dialog) {
      dialog.addEventListener('close', function () {
        let restore = null;
        if (lastDialogTrigger && lastDialogTrigger.isConnected) {
          restore = lastDialogTrigger;
        } else if (lastDialogTriggerSelector) {
          restore = document.querySelector(lastDialogTriggerSelector);
        }
        if (restore) {
          restore.focus({ preventScroll: true });
        } else {
          const main = $('#main');
          if (main) main.focus({ preventScroll: true });
        }
        lastDialogTrigger = null;
        lastDialogTriggerSelector = '';
      });
      dialog.addEventListener('click', function (event) {
        if (event.target === dialog) dialog.close();
      });
    }
    document.addEventListener('click', onClick);
    document.addEventListener('input', onInput);
    document.addEventListener('change', onChange);
    document.addEventListener('submit', onSubmit);
    document.addEventListener('keydown', onKeydown);
    window.addEventListener('hashchange', function () {
      renderCurrent({ scroll: true, focus: true });
    });
    window.addEventListener('resize', function () {
      if (window.innerWidth > 1023) {
        const aside = $('#filters');
        if (aside && aside.classList.contains('is-open')) closeFilters(false);
      }
    });
    renderCurrent({ scroll: false, focus: false });
    if (store.consumeRecovered()) {
      window.setTimeout(function () {
        showToast('本地存储数据异常，已按空数据加载。', true);
      }, 50);
    }
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
