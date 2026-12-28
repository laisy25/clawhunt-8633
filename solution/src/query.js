(function () {
  'use strict';

  const QW = (window.QW = window.QW || {});
  const util = QW.util;

  function asNumber(value) {
    if (value === '' || value === null || value === undefined) return null;
    const number = Number(value);
    return Number.isFinite(number) ? number : null;
  }

  function filterListings(listings, filters) {
    const source = filters || {};
    const selectedTags = Array.isArray(source.tags) ? source.tags : [];
    const needle = String(source.keyword || '').trim().toLowerCase();
    const priceMin = asNumber(source.priceMin);
    const priceMax = asNumber(source.priceMax);
    const areaMin = asNumber(source.areaMin);
    const areaMax = asNumber(source.areaMax);
    const rooms = asNumber(source.rooms);

    return listings.filter(function (listing) {
      if (source.district && listing.district !== source.district) return false;
      if (rooms !== null) {
        if (rooms >= 4) {
          if (listing.rooms < 4) return false;
        } else if (listing.rooms !== rooms) {
          return false;
        }
      }
      if (priceMin !== null && listing.priceWan < priceMin) return false;
      if (priceMax !== null && listing.priceWan > priceMax) return false;
      if (areaMin !== null && listing.areaSqm < areaMin) return false;
      if (areaMax !== null && listing.areaSqm > areaMax) return false;
      if (selectedTags.length && !selectedTags.every(function (tag) { return listing.tags.indexOf(tag) !== -1; })) {
        return false;
      }
      if (needle) {
        const haystack = [
          listing.title,
          listing.community,
          listing.district,
          listing.description,
          listing.tags.join(' ')
        ].join(' ').toLowerCase();
        if (haystack.indexOf(needle) === -1) return false;
      }
      return true;
    });
  }

  function sortListings(listings, sortKey) {
    const rows = listings.slice();
    switch (sortKey) {
      case 'price_asc':
        return rows.sort(function (a, b) { return a.priceWan - b.priceWan || a.id.localeCompare(b.id); });
      case 'price_desc':
        return rows.sort(function (a, b) { return b.priceWan - a.priceWan || a.id.localeCompare(b.id); });
      case 'unit_asc':
        return rows.sort(function (a, b) { return util.unitPrice(a) - util.unitPrice(b) || a.id.localeCompare(b.id); });
      case 'unit_desc':
        return rows.sort(function (a, b) { return util.unitPrice(b) - util.unitPrice(a) || a.id.localeCompare(b.id); });
      case 'area_desc':
        return rows.sort(function (a, b) { return b.areaSqm - a.areaSqm || a.id.localeCompare(b.id); });
      case 'latest':
      default:
        return rows.sort(function (a, b) {
          return b.listedAt.localeCompare(a.listedAt) || a.id.localeCompare(b.id);
        });
    }
  }

  function marketOverview(listings) {
    const totalValue = listings.reduce(function (sum, item) { return sum + Number(item.priceWan) * 10000; }, 0);
    const totalArea = listings.reduce(function (sum, item) { return sum + Number(item.areaSqm); }, 0);
    const byDistrict = {};
    listings.forEach(function (item) {
      if (!byDistrict[item.district]) {
        byDistrict[item.district] = { district: item.district, count: 0, value: 0, area: 0 };
      }
      byDistrict[item.district].count += 1;
      byDistrict[item.district].value += Number(item.priceWan) * 10000;
      byDistrict[item.district].area += Number(item.areaSqm);
    });
    const districts = Object.keys(byDistrict).map(function (name) {
      const row = byDistrict[name];
      return {
        district: name,
        count: row.count,
        avgUnitPrice: Math.floor(row.value / row.area + 0.5)
      };
    }).sort(function (a, b) {
      return b.avgUnitPrice - a.avgUnitPrice || a.district.localeCompare(b.district, 'zh-CN');
    });
    return {
      listingCount: listings.length,
      avgUnitPrice: totalArea ? Math.floor(totalValue / totalArea + 0.5) : 0,
      districts: districts
    };
  }

  function featuredListings(listings) {
    return listings.slice().sort(function (a, b) {
      return b.views - a.views || a.id.localeCompare(b.id);
    }).slice(0, 3);
  }

  function compareHighlights(listings) {
    if (!listings || listings.length < 2) {
      return { cheapestPrice: [], cheapestUnit: [], largestArea: [] };
    }
    const minPrice = Math.min.apply(null, listings.map(function (item) { return item.priceWan; }));
    const minUnit = Math.min.apply(null, listings.map(function (item) { return util.unitPrice(item); }));
    const maxArea = Math.max.apply(null, listings.map(function (item) { return item.areaSqm; }));
    return {
      cheapestPrice: listings.filter(function (item) { return item.priceWan === minPrice; }).map(function (item) { return item.id; }),
      cheapestUnit: listings.filter(function (item) { return util.unitPrice(item) === minUnit; }).map(function (item) { return item.id; }),
      largestArea: listings.filter(function (item) { return item.areaSqm === maxArea; }).map(function (item) { return item.id; })
    };
  }

  QW.query = {
    filterListings: filterListings,
    sortListings: sortListings,
    marketOverview: marketOverview,
    featuredListings: featuredListings,
    compareHighlights: compareHighlights
  };
})();
