/* 我的复盘标记 · 档案清单页
 *
 * 个人筛选条默认不渲染，也不请求 reviews.json。只有本机已有所有者 GitHub token，
 * 并通过 /user 校验为 TangHuaiZhe 后，才拉取复盘数据、显示筛选条和卡片标记。
 * 这只是静态站点的前端解锁；公开仓库里的 reviews.json 仍可被直接访问。
 */
(function () {
  'use strict';

  var auth = window.DERReviewAuth;
  if (!auth) return;

  var DATA_URL = 'data/reviews.json';
  var VERDICT_TEXT = { watch: '值得观察', focus: '重点观察', unsure: '看不懂没想法', junk: '垃圾股' };

  var rows = [].slice.call(document.querySelectorAll('.report-row'));
  if (!rows.length) return;

  var reviewRow = document.getElementById('review-filter-row');
  var verdictRow = document.getElementById('verdict-filter-row');
  var authRow = document.getElementById('review-auth-row');
  var authForm = document.getElementById('review-auth-form');
  var tokenInput = document.getElementById('review-token-input');
  var saveButton = document.getElementById('review-token-save');
  var cancelButton = document.getElementById('review-token-cancel');
  var authMessage = document.getElementById('review-auth-msg');

  var busy = false;

  function codeOf(row) {
    var link = row.querySelector('h3 a');
    var href = (link && link.getAttribute('href')) || '';
    var matched = href.match(/([a-z0-9]+)-\d{8}\.html?$/i);
    return matched ? matched[1].toUpperCase() : '';
  }

  function setAuthMessage(text, isError) {
    if (!authMessage) return;
    authMessage.textContent = text || '';
    authMessage.classList.toggle('review-auth-msg--error', !!isError);
  }

  function showAuth(message, focusInput) {
    if (reviewRow) reviewRow.hidden = true;
    if (verdictRow) verdictRow.hidden = true;
    if (authRow) authRow.hidden = false;
    if (cancelButton) cancelButton.hidden = false;
    setAuthMessage(message || '', !!message);
    if (focusInput && tokenInput) {
      window.setTimeout(function () { tokenInput.focus(); }, 0);
    }
  }

  function hideAuth() {
    if (authRow) authRow.hidden = true;
    if (tokenInput) tokenInput.value = '';
    setAuthMessage('', false);
  }

  function showFilters() {
    hideAuth();
    if (reviewRow) reviewRow.hidden = false;
    if (verdictRow) verdictRow.hidden = false;
  }

  function render(companies) {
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

    if (typeof window.DERReviewRefresh === 'function') window.DERReviewRefresh();
    document.documentElement.setAttribute('data-review-ready', '1');
  }

  function fetchReviews() {
    return fetch(DATA_URL + '?t=' + Date.now(), { cache: 'no-store' })
      .then(function (response) {
        if (!response.ok) {
          var error = new Error('HTTP ' + response.status);
          error.code = 'REVIEWS_FETCH';
          throw error;
        }
        return response.json();
      })
      .then(function (data) {
        return (data && data.companies) || {};
      })
      .catch(function (error) {
        if (error && error.code === 'REVIEWS_FETCH') throw error;
        var wrapped = new Error('网络异常');
        wrapped.code = 'REVIEWS_FETCH';
        throw wrapped;
      });
  }

  function errorMessage(error) {
    if (error && error.code === 'NOT_OWNER') {
      return '这个 GitHub 账号不是站点所有者，个人筛选保持隐藏。';
    }
    if (error && error.code === 'AUTH') {
      return 'GitHub 令牌无效、过期或权限不足；请重新粘贴令牌。';
    }
    return '暂时无法验证 GitHub 身份，请检查网络后重试。';
  }

  function unlockWithToken(token) {
    if (busy) return Promise.resolve();
    busy = true;
    if (saveButton) saveButton.disabled = true;
    setAuthMessage('正在验证 GitHub 身份并加载复盘数据…', false);

    return auth.verifyToken(token)
      .then(function (user) {
        auth.saveSession(token, user);
        return fetchReviews();
      })
      .then(function (companies) {
        render(companies);
        showFilters();
      })
      .catch(function (error) {
        if (error && error.code === 'REVIEWS_FETCH') {
          showAuth('身份已验证，但复盘数据加载失败，请刷新页面重试。', false);
        } else {
          showAuth(errorMessage(error), true);
        }
      })
      .then(function () {
        busy = false;
        if (saveButton) saveButton.disabled = false;
      });
  }

  function ownerEntryRequested() {
    try {
      var query = new URLSearchParams(window.location.search);
      return query.get('owner') === '1' || /(?:#|&)owner-login\b/.test(window.location.hash || '');
    } catch (error) {
      return false;
    }
  }

  rows.forEach(function (row) {
    row.__derCode = codeOf(row);
    row.setAttribute('data-review', 'none');
    row.setAttribute('data-myverdict', 'none');
  });
  if (typeof window.DERReviewRefresh === 'function') window.DERReviewRefresh();

  if (authForm) {
    authForm.addEventListener('submit', function (event) {
      event.preventDefault();
      var token = (tokenInput && tokenInput.value || '').trim();
      if (!token) {
        showAuth('先粘贴 GitHub 令牌。', true);
        return;
      }
      unlockWithToken(token).then(function () {
        if (authRow && authRow.hidden && tokenInput) tokenInput.value = '';
      });
    });
  }

  if (cancelButton) {
    cancelButton.addEventListener('click', function () {
      hideAuth();
    });
  }

  var savedToken = auth.getToken();
  if (savedToken) {
    unlockWithToken(savedToken);
  } else if (ownerEntryRequested()) {
    showAuth('', true);
  } else {
    if (reviewRow) reviewRow.hidden = true;
    if (verdictRow) verdictRow.hidden = true;
    if (authRow) authRow.hidden = true;
  }
})();
