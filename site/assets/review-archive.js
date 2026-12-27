/* 我的复盘标记 · 档案清单页
 *
 * 从 site/data/reviews.json 读「我是否看过这份报告」，在每张卡片标题后加状态徽标与点评摘要，
 * 并给行加上 data-review，交给清单页的筛选脚本按「已复盘 / 已看 / 未看」过滤。
 * 只读，不写：标记在报告页里做。
 */
(function () {
  'use strict';

  var DATA_URL = 'data/reviews.json';
  var VERDICT_TEXT = { watch: '值得观察', focus: '重点观察', unsure: '看不懂没想法', junk: '垃圾股' };

  var rows = [].slice.call(document.querySelectorAll('.report-row'));
  if (!rows.length) return;

  function codeOf(row) {
    var link = row.querySelector('h3 a');
    var href = (link && link.getAttribute('href')) || '';
    var matched = href.match(/([a-z0-9]+)-\d{8}\.html?$/i);
    return matched ? matched[1].toUpperCase() : '';
  }

  function apply(companies) {
    var counts = { reviewed: 0, read: 0, none: 0 };
    rows.forEach(function (row) {
      var code = row.__derCode || codeOf(row);
      row.__derCode = code;
      var entry = code ? companies[code] : null;
      var status = entry && entry.status && entry.status !== 'none' ? entry.status : 'none';
      var verdict = (entry && entry.verdict) || '';
      row.setAttribute('data-review', status);
      row.setAttribute('data-myverdict', verdict || 'none');
      counts[status] = (counts[status] || 0) + 1;

      var head = row.querySelector('h3');
      if (!head) return;
      var old = row.querySelector('.row-review');
      if (old) old.parentNode.removeChild(old);
      if (status === 'none' && !verdict && !(entry && entry.comment)) return;

      var line = document.createElement('p');
      line.className = 'row-review';
      if (verdict && VERDICT_TEXT[verdict]) {
        var myVerdict = document.createElement('span');
        myVerdict.className = 'review-verdict review-verdict--' + verdict;
        myVerdict.textContent = VERDICT_TEXT[verdict];
        line.appendChild(myVerdict);
      }
      if (status !== 'none') {
        var pill = document.createElement('span');
        pill.className = 'review-pill review-pill--' + status;
        pill.textContent = status === 'reviewed' ? '已复盘' : '已看';
        line.appendChild(pill);
      }
      if (entry && entry.comment) {
        var quote = document.createElement('span');
        quote.className = 'review-quote';
        quote.textContent = '“' + entry.comment + '”';
        line.appendChild(quote);
      }
      head.parentNode.insertBefore(line, head.nextSibling);
    });

    ['review-filter-row', 'verdict-filter-row'].forEach(function (id) {
      var row = document.getElementById(id);
      if (row) row.hidden = false;
    });
    if (typeof window.DERReviewRefresh === 'function') window.DERReviewRefresh();
    document.documentElement.setAttribute('data-review-ready', '1');
  }

  rows.forEach(function (row) {
    row.__derCode = codeOf(row);
    row.setAttribute('data-review', 'none');
    row.setAttribute('data-myverdict', 'none');
  });
  if (typeof window.DERReviewRefresh === 'function') window.DERReviewRefresh();

  fetch(DATA_URL + '?t=' + Date.now(), { cache: 'no-store' })
    .then(function (response) {
      if (!response.ok) throw new Error('HTTP ' + response.status);
      return response.json();
    })
    .then(function (data) {
      apply((data && data.companies) || {});
    })
    .catch(function () {
      // 数据没取到时清单保持原样，只把复盘筛选条藏起来，不给读者空筛选
      var row = document.getElementById('review-filter-row');
      if (row) row.hidden = true;
    });
})();
