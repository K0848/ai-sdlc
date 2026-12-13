(function () {
  function list(rows, status, page) {
    const matches = rows
      .filter(row => status === 'all' || row.status === status)
      .map(row => row.id)
      .sort();
    const start = (page - 1) * 2;
    return { ids: matches.slice(start, start + 2), total: matches.length };
  }

  const api = { list };
  globalThis.OrderDemo = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})();
