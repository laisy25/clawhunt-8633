(function () {
  'use strict';

  const QW = (window.QW = window.QW || {});
  const data = QW.data;
  const KEYS = {
    favorites: 'qiwan:v1:favorites',
    compare: 'qiwan:v1:compare',
    bookings: 'qiwan:v1:bookings'
  };
  const PHONE_RE = /^1[3-9]\d{9}$/;
  let recovered = false;

  function defaultFilters() {
    return {
      district: '',
      rooms: '',
      priceMin: '',
      priceMax: '',
      areaMin: '',
      areaMax: '',
      tags: [],
      keyword: ''
    };
  }

  function readArray(key) {
    let raw;
    try {
      raw = window.localStorage.getItem(key);
    } catch (error) {
      recovered = true;
      return null;
    }
    if (raw === null) return [];
    try {
      const parsed = JSON.parse(raw);
      if (!Array.isArray(parsed)) {
        recovered = true;
        return null;
      }
      return parsed;
    } catch (error) {
      recovered = true;
      return null;
    }
  }

  function persist(key, value) {
    try {
      window.localStorage.setItem(key, JSON.stringify(value));
    } catch (error) {
      // 本地存储不可用或已满时，界面仍以内存状态工作；不抛出错误。
    }
  }

  function normalizeFavorites(raw) {
    if (!raw) return [];
    const seen = {};
    return raw.filter(function (id) {
      if (typeof id !== 'string' || !data.listingById.has(id) || seen[id]) return false;
      seen[id] = true;
      return true;
    });
  }

  function normalizeCompare(raw) {
    if (!raw) return [];
    const seen = {};
    const result = [];
    raw.forEach(function (id) {
      if (typeof id === 'string' && data.listingById.has(id) && !seen[id] && result.length < 3) {
        seen[id] = true;
        result.push(id);
      }
    });
    return result;
  }

  function validSlot(listingId, slotId) {
    const listing = data.listingById.get(listingId);
    if (!listing) return null;
    const slot = (listing.viewingSlots || []).find(function (item) { return item.id === slotId; });
    if (!slot || slot.booked) return null;
    return { listing: listing, slot: slot };
  }

  function normalizeBookings(raw) {
    if (!raw) return [];
    const result = [];
    const seenListing = {};
    raw.forEach(function (item) {
      if (!item || typeof item !== 'object') return;
      if (result.length >= 3) return;
      const match = validSlot(item.listingId, item.slotId);
      if (!match) return;
      if (seenListing[item.listingId]) return;
      if (typeof item.name !== 'string' || item.name.trim().length < 2 || item.name.trim().length > 20) return;
      if (typeof item.phone !== 'string' || !PHONE_RE.test(item.phone.trim())) return;
      if (typeof item.note !== 'string' || item.note.length > 100) return;
      if (typeof item.id !== 'string' || !item.id) return;
      seenListing[item.listingId] = true;
      result.push({
        id: item.id,
        listingId: item.listingId,
        slotId: item.slotId,
        name: item.name.trim(),
        phone: item.phone.trim(),
        note: item.note.trim(),
        createdAt: typeof item.createdAt === 'string' ? item.createdAt : ''
      });
    });
    return result;
  }

  const state = {
    favorites: normalizeFavorites(readArray(KEYS.favorites)),
    compare: normalizeCompare(readArray(KEYS.compare)),
    bookings: normalizeBookings(readArray(KEYS.bookings)),
    filters: defaultFilters(),
    sort: 'latest',
    visibleCount: 9
  };

  function isFavorite(id) {
    return state.favorites.indexOf(id) !== -1;
  }

  function isCompared(id) {
    return state.compare.indexOf(id) !== -1;
  }

  function toggleFavorite(id) {
    if (!data.listingById.has(id)) return false;
    const index = state.favorites.indexOf(id);
    if (index === -1) {
      state.favorites.unshift(id);
    } else {
      state.favorites.splice(index, 1);
    }
    persist(KEYS.favorites, state.favorites);
    return index === -1;
  }

  function toggleCompare(id) {
    if (!data.listingById.has(id)) return { ok: false, message: '房源不存在。' };
    const index = state.compare.indexOf(id);
    if (index !== -1) {
      state.compare.splice(index, 1);
      persist(KEYS.compare, state.compare);
      return { ok: true, added: false };
    }
    if (state.compare.length >= 3) {
      return { ok: false, message: '最多比较 3 套房源，请先移除一套。' };
    }
    state.compare.push(id);
    persist(KEYS.compare, state.compare);
    return { ok: true, added: true };
  }

  function removeCompare(id) {
    const index = state.compare.indexOf(id);
    if (index !== -1) {
      state.compare.splice(index, 1);
      persist(KEYS.compare, state.compare);
    }
  }

  function clearCompare() {
    state.compare = [];
    persist(KEYS.compare, state.compare);
  }

  function bookingForListing(listingId) {
    return state.bookings.find(function (item) { return item.listingId === listingId; }) || null;
  }

  function isSlotTaken(listingId, slotId) {
    return state.bookings.some(function (item) { return item.listingId === listingId && item.slotId === slotId; });
  }

  function addBooking(payload) {
    const listing = data.listingById.get(payload.listingId);
    if (!listing) return { ok: false, message: '请选择有效的房源。' };
    const slot = (listing.viewingSlots || []).find(function (item) { return item.id === payload.slotId; });
    if (!slot) return { ok: false, message: '请选择一个可预约时段。' };
    if (state.bookings.length >= 3) {
      return { ok: false, message: '最多保留 3 条有效预约，请先取消一条。' };
    }
    if (bookingForListing(listing.id)) {
      return { ok: false, message: '该房源已有有效预约，可在“我的预约”取消后再约。' };
    }
    if (slot.booked || isSlotTaken(listing.id, slot.id)) {
      return { ok: false, message: '该时段已被预约，请选择其他时段。' };
    }
    const name = String(payload.name || '').trim();
    const phone = String(payload.phone || '').trim();
    const note = String(payload.note || '').trim();
    if (name.length < 2 || name.length > 20) {
      return { ok: false, message: '姓名请输入 2–20 个字符。' };
    }
    if (!PHONE_RE.test(phone)) {
      return { ok: false, message: '手机号请输入 11 位中国大陆手机号。' };
    }
    if (note.length > 100) {
      return { ok: false, message: '备注最多 100 字。' };
    }
    const booking = {
      id: 'bk-' + Date.now().toString(36) + '-' + Math.random().toString(36).slice(2, 8),
      listingId: listing.id,
      slotId: slot.id,
      name: name,
      phone: phone,
      note: note,
      createdAt: new Date().toISOString()
    };
    state.bookings.push(booking);
    persist(KEYS.bookings, state.bookings);
    return { ok: true, booking: booking };
  }

  function cancelBooking(bookingId) {
    const index = state.bookings.findIndex(function (item) { return item.id === bookingId; });
    if (index === -1) return false;
    state.bookings.splice(index, 1);
    persist(KEYS.bookings, state.bookings);
    return true;
  }

  function sortedBookings() {
    return state.bookings.slice().sort(function (a, b) {
      const listingA = data.listingById.get(a.listingId);
      const listingB = data.listingById.get(b.listingId);
      const slotA = listingA ? listingA.viewingSlots.find(function (item) { return item.id === a.slotId; }) : null;
      const slotB = listingB ? listingB.viewingSlots.find(function (item) { return item.id === b.slotId; }) : null;
      const keyA = slotA ? slotA.date + ' ' + slotA.time : '';
      const keyB = slotB ? slotB.date + ' ' + slotB.time : '';
      return keyA.localeCompare(keyB) || a.id.localeCompare(b.id);
    });
  }

  function resetFilters() {
    state.filters = defaultFilters();
    state.sort = 'latest';
    state.visibleCount = 9;
  }

  function applyHomeSearch(district, budget, rooms) {
    const range = QW.util.budgetToRange(budget);
    state.filters = defaultFilters();
    state.filters.district = district || '';
    state.filters.rooms = rooms || '';
    state.filters.priceMin = range.priceMin;
    state.filters.priceMax = range.priceMax;
    state.sort = 'latest';
    state.visibleCount = 9;
  }

  function consumeRecovered() {
    if (!recovered) return false;
    recovered = false;
    return true;
  }

  QW.store = {
    keys: KEYS,
    state: state,
    defaultFilters: defaultFilters,
    isFavorite: isFavorite,
    isCompared: isCompared,
    toggleFavorite: toggleFavorite,
    toggleCompare: toggleCompare,
    removeCompare: removeCompare,
    clearCompare: clearCompare,
    bookingForListing: bookingForListing,
    isSlotTaken: isSlotTaken,
    addBooking: addBooking,
    cancelBooking: cancelBooking,
    sortedBookings: sortedBookings,
    resetFilters: resetFilters,
    applyHomeSearch: applyHomeSearch,
    consumeRecovered: consumeRecovered
  };
})();
