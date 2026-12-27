/* 我的复盘标记 · 报告页
 *
 * 每份报告顶部一条标记：未看 / 已看 / 已复盘 + 一段不超过 200 字的点评。
 * 状态存在仓库 site/data/reviews.json 里（一家公司一条，按证券代码合并），
 * 页面写入走 GitHub Contents API：需要一次个人访问令牌，只保存在本机浏览器。
 *
 * 令牌要求：fine-grained token，只授权 TangHuaiZhe/deep-equity-research，
 * 权限 Contents = Read and write。
 */
(function () {
  'use strict';

  var REPO = 'TangHuaiZhe/deep-equity-research';
  var BRANCH = 'main';
  var DATA_PATH = 'site/data/reviews.json';
  var API = 'https://api.github.com/repos/' + REPO + '/contents/' + DATA_PATH;
  var DATA_URL = '../data/reviews.json';
  var TOKEN_URL = 'https://github.com/settings/personal-access-tokens/new';

  var LS_TOKEN = 'derReviewToken';
  var LS_USER = 'derReviewUser';
  var LS_CACHE = 'derReviewCache';

  var STATUS_TEXT = { none: '未看', read: '已看', reviewed: '已复盘' };
  var STATUS_ORDER = ['none', 'read', 'reviewed'];
  var VERDICT_TEXT = { watch: '值得观察', focus: '重点观察', unsure: '看不懂没想法', junk: '垃圾股' };
  var VERDICT_ORDER = ['watch', 'focus', 'unsure', 'junk'];
  var MAX_COMMENT = 200;

  var code = reportCode();
  if (!code) return;
  var name = reportName();
  var state = {
    data: { version: 1, updated_at: null, companies: {} },
    sha: '',
    busy: false,
    editing: false
  };

  /* ---------- 基础工具 ---------- */

  function reportCode() {
    var matched = (location.pathname || '').match(/([a-z0-9]+)-(\d{8})\.html?$/i);
    return matched ? matched[1].toUpperCase() : '';
  }

  function reportName() {
    var title = (document.title || '').replace(/深度研究报告\s*$/, '').trim();
    return title || code;
  }

  function readLS(key) {
    try { return window.localStorage.getItem(key) || ''; } catch (error) { return ''; }
  }

  function writeLS(key, value) {
    try { window.localStorage.setItem(key, value); } catch (error) {}
  }

  function token() { return readLS(LS_TOKEN); }

  function b64encode(text) {
    var bytes = new TextEncoder().encode(text);
    var binary = '';
    for (var i = 0; i < bytes.length; i += 1) binary += String.fromCharCode(bytes[i]);
    return btoa(binary);
  }

  function b64decode(text) {
    var binary = atob((text || '').replace(/\s/g, ''));
    var bytes = new Uint8Array(binary.length);
    for (var i = 0; i < binary.length; i += 1) bytes[i] = binary.charCodeAt(i);
    return new TextDecoder().decode(bytes);
  }

  function pad(value) { return value < 10 ? '0' + value : '' + value; }

  function stampText(entry) {
    if (!entry || !entry.updated_at) return '';
    var date = new Date(entry.updated_at);
    if (isNaN(date.getTime())) return '';
    return date.getFullYear() + '-' + pad(date.getMonth() + 1) + '-' + pad(date.getDate()) +
      ' ' + pad(date.getHours()) + ':' + pad(date.getMinutes());
  }

  function entryFor(data) {
    return (data && data.companies && data.companies[code]) || null;
  }

  function normalize(data) {
    if (!data || typeof data !== 'object') return { version: 1, updated_at: null, companies: {} };
    if (!data.companies || typeof data.companies !== 'object') data.companies = {};
    return data;
  }

  // 远端与本地缓存各存一份时，按条目的 updated_at 取新的，避免拿旧缓存盖掉别处刚写的结果
  function mergeInto(target, source) {
    var incoming = normalize(source).companies;
    Object.keys(incoming).forEach(function (key) {
      var mine = target.companies[key];
      var theirs = incoming[key];
      if (!mine || !mine.updated_at || (theirs.updated_at && theirs.updated_at > mine.updated_at)) {
        target.companies[key] = theirs;
      }
    });
    return target;
  }

  /* ---------- 样式 ---------- */

  var STYLE = [
    '.rm{margin:0 0 1rem;padding:.7rem .9rem;border:1px solid #d5dfda;border-radius:.5rem;background:#f7f9f6;font-size:.9rem;line-height:1.5}',
    '.rm__main{display:flex;flex-wrap:wrap;align-items:center;gap:.5rem .7rem}',
    '.rm__label{margin:0;font-size:.78rem;letter-spacing:.14em;color:#425957;font-weight:600}',
    '.rm__states{display:inline-flex;gap:.3rem}',
    '.rm__state{cursor:pointer;border:1px solid #cfd9d3;background:#fff;color:#425957;border-radius:999px;padding:.12rem .6rem;font:inherit;font-size:.82rem}',
    '.rm__state:hover{border-color:#16746b;color:#075a59}',
    '.rm__state[aria-pressed="true"]{background:#16746b;border-color:#16746b;color:#fff;font-weight:600}',
    '.rm__state[aria-pressed="true"][data-status="read"]{background:#3f6b8a;border-color:#3f6b8a}',
    '.rm__state[aria-pressed="true"][data-status="none"]{background:#8a8f88;border-color:#8a8f88}',
    '.rm__row{display:flex;flex-wrap:wrap;align-items:center;gap:.5rem .7rem;margin-top:.45rem}',
    '.rm__verdict{cursor:pointer;border:1px solid #cfd9d3;background:#fff;color:#425957;border-radius:999px;padding:.12rem .6rem;font:inherit;font-size:.82rem}',
    '.rm__verdict:hover{border-color:#16746b;color:#075a59}',
    '.rm__verdict[aria-pressed="true"]{color:#fff;font-weight:600}',
    '.rm__verdict[aria-pressed="true"][data-verdict="focus"]{background:#c2410c;border-color:#c2410c}',
    '.rm__verdict[aria-pressed="true"][data-verdict="watch"]{background:#16746b;border-color:#16746b}',
    '.rm__verdict[aria-pressed="true"][data-verdict="unsure"]{background:#7c848c;border-color:#7c848c}',
    '.rm__verdict[aria-pressed="true"][data-verdict="junk"]{background:#a3271f;border-color:#a3271f}',
    '.rm__stamp{margin-left:auto;color:#6b7c77;font-size:.78rem;font-variant-numeric:tabular-nums}',
    '.rm__note{margin:.5rem 0 0;color:#1f3b3a}',
    '.rm__note--empty{color:#8d9a95;font-style:normal}',
    '.rm__note-mark{color:#16746b;font-weight:600}',
    '.rm__actions{display:flex;flex-wrap:wrap;gap:.5rem;margin-top:.5rem}',
    '.rm__btn{cursor:pointer;border:1px solid #cfd9d3;background:#fff;color:#075a59;border-radius:.35rem;padding:.16rem .6rem;font:inherit;font-size:.82rem}',
    '.rm__btn:hover{border-color:#16746b}',
    '.rm__btn--quiet{border-color:transparent;background:transparent;color:#6b7c77}',
    '.rm__btn--primary{background:#16746b;border-color:#16746b;color:#fff;font-weight:600}',
    '.rm__btn[disabled]{opacity:.55;cursor:default}',
    '.rm__form{margin-top:.55rem}',
    '.rm__form[hidden]{display:none}',
    '.rm textarea{width:100%;box-sizing:border-box;padding:.45rem .55rem;border:1px solid #cfd9d3;border-radius:.35rem;background:#fff;color:inherit;font:inherit;font-size:.86rem;line-height:1.55;resize:vertical}',
    '.rm__form-bar{display:flex;flex-wrap:wrap;align-items:center;gap:.5rem;margin-top:.4rem}',
    '.rm__count{color:#8d9a95;font-size:.78rem;font-variant-numeric:tabular-nums}',
    '.rm__msg{margin:.45rem 0 0;font-size:.8rem;color:#425957;min-height:0}',
    '.rm__msg--error{color:#a4402f}',
    '.rm__auth{display:flex;flex-wrap:wrap;gap:.45rem;align-items:center;margin-top:.5rem;padding-top:.5rem;border-top:1px dashed #d5dfda}',
    '.rm__auth[hidden]{display:none}',
    '.rm input[type="password"],.rm input[type="text"]{flex:1 1 18rem;min-width:0;padding:.35rem .5rem;border:1px solid #cfd9d3;border-radius:.35rem;font:inherit;font-size:.84rem;background:#fff;color:inherit}',
    '.rm__tip{margin:.4rem 0 0;color:#6b7c77;font-size:.78rem;line-height:1.5}',
    '.rm__tip a{color:#075a59}',
    '@media screen and (prefers-color-scheme: dark){',
    '.rm{background:#171a18;border-color:#333a35;color:#dfe5e0}',
    '.rm__label{color:#9fb3ac}',
    '.rm__state{background:#1d211e;border-color:#3a413b;color:#c6d2cc}',
    '.rm__state[aria-pressed="true"]{background:#2f8b7d;border-color:#2f8b7d;color:#0d1210}',
    '.rm__state[aria-pressed="true"][data-status="read"]{background:#4b7fa4;border-color:#4b7fa4}',
    '.rm__state[aria-pressed="true"][data-status="none"]{background:#6c736d;border-color:#6c736d}',
    '.rm__verdict{background:#1d211e;border-color:#3a413b;color:#c6d2cc}',
    '.rm__verdict[aria-pressed="true"]{color:#0d1210}',
    '.rm__verdict[aria-pressed="true"][data-verdict="focus"]{background:#e07a3c;border-color:#e07a3c}',
    '.rm__verdict[aria-pressed="true"][data-verdict="watch"]{background:#2f8b7d;border-color:#2f8b7d}',
    '.rm__verdict[aria-pressed="true"][data-verdict="unsure"]{background:#8b949d;border-color:#8b949d}',
    '.rm__verdict[aria-pressed="true"][data-verdict="junk"]{background:#c2483c;border-color:#c2483c}',
    '.rm__stamp{color:#8a9791}',
    '.rm__note{color:#d5e0da}',
    '.rm__note--empty{color:#78847e}',
    '.rm__note-mark{color:#7fd0b0}',
    '.rm__btn{background:#1d211e;border-color:#3a413b;color:#a9e6c9}',
    '.rm__btn--primary{background:#2f8b7d;border-color:#2f8b7d;color:#0d1210}',
    '.rm textarea,.rm input[type="password"],.rm input[type="text"]{background:#121513;border-color:#3a413b;color:#e4ece7}',
    '.rm__auth{border-top-color:#333a35}',
    '.rm__msg{color:#9fb3ac}',
    '.rm__tip{color:#8a9791}',
    '.rm__tip a{color:#a9e6c9}',
    '}',
    '@media print{.rm{display:none}}'
  ].join('');

  function injectStyle() {
    var style = document.createElement('style');
    style.textContent = STYLE;
    document.head.appendChild(style);
  }

  /* ---------- 界面 ---------- */

  var root = null;
  var refs = {};

  function build() {
    root = document.createElement('aside');
    root.className = 'rm';
    root.setAttribute('aria-label', '我的复盘标记');

    var main = document.createElement('div');
    main.className = 'rm__main';

    var label = document.createElement('p');
    label.className = 'rm__label';
    label.textContent = '我的复盘';
    main.appendChild(label);

    var states = document.createElement('div');
    states.className = 'rm__states';
    states.setAttribute('role', 'group');
    states.setAttribute('aria-label', '复盘状态');
    STATUS_ORDER.forEach(function (key) {
      var button = document.createElement('button');
      button.type = 'button';
      button.className = 'rm__state';
      button.setAttribute('data-status', key);
      button.setAttribute('aria-pressed', 'false');
      button.textContent = STATUS_TEXT[key];
      button.addEventListener('click', function () { setStatus(key); });
      states.appendChild(button);
    });
    main.appendChild(states);

    var stamp = document.createElement('span');
    stamp.className = 'rm__stamp';
    main.appendChild(stamp);
    refs.stamp = stamp;
    refs.states = states;
    root.appendChild(main);

    var verdictRow = document.createElement('div');
    verdictRow.className = 'rm__row';
    var verdictLabel = document.createElement('p');
    verdictLabel.className = 'rm__label';
    verdictLabel.textContent = '我的结论';
    verdictRow.appendChild(verdictLabel);

    var verdicts = document.createElement('div');
    verdicts.className = 'rm__states';
    verdicts.setAttribute('role', 'group');
    verdicts.setAttribute('aria-label', '我的结论');
    VERDICT_ORDER.forEach(function (key) {
      var button = document.createElement('button');
      button.type = 'button';
      button.className = 'rm__verdict';
      button.setAttribute('data-verdict', key);
      button.setAttribute('aria-pressed', 'false');
      button.title = '再点一次取消';
      button.textContent = VERDICT_TEXT[key];
      button.addEventListener('click', function () { setVerdict(key); });
      verdicts.appendChild(button);
    });
    verdictRow.appendChild(verdicts);
    root.appendChild(verdictRow);
    refs.verdicts = verdicts;

    var note = document.createElement('p');
    note.className = 'rm__note';
    root.appendChild(note);
    refs.note = note;

    var actions = document.createElement('div');
    actions.className = 'rm__actions';

    var edit = document.createElement('button');
    edit.type = 'button';
    edit.className = 'rm__btn';
    edit.textContent = '写点评';
    edit.addEventListener('click', toggleForm);
    actions.appendChild(edit);
    refs.edit = edit;

    var auth = document.createElement('button');
    auth.type = 'button';
    auth.className = 'rm__btn rm__btn--quiet';
    auth.textContent = '设置令牌';
    auth.addEventListener('click', function () { toggleAuth(true); });
    actions.appendChild(auth);
    refs.authButton = auth;

    root.appendChild(actions);

    var form = document.createElement('form');
    form.className = 'rm__form';
    form.hidden = true;
    form.addEventListener('submit', function (event) {
      event.preventDefault();
      submitComment();
    });

    var textarea = document.createElement('textarea');
    textarea.rows = 2;
    textarea.maxLength = MAX_COMMENT;
    textarea.placeholder = '一句话点评这家公司：生意看不看得懂、最担心什么、值不值得继续跟踪';
    textarea.addEventListener('input', function () { refs.count.textContent = textarea.value.length + ' / ' + MAX_COMMENT; });
    form.appendChild(textarea);
    refs.textarea = textarea;

    var bar = document.createElement('div');
    bar.className = 'rm__form-bar';

    var count = document.createElement('span');
    count.className = 'rm__count';
    count.textContent = '0 / ' + MAX_COMMENT;
    bar.appendChild(count);
    refs.count = count;

    var save = document.createElement('button');
    save.type = 'submit';
    save.className = 'rm__btn rm__btn--primary';
    save.textContent = '保存点评';
    bar.appendChild(save);
    refs.save = save;

    var cancel = document.createElement('button');
    cancel.type = 'button';
    cancel.className = 'rm__btn rm__btn--quiet';
    cancel.textContent = '取消';
    cancel.addEventListener('click', function () { toggleForm(false); });
    bar.appendChild(cancel);

    form.appendChild(bar);
    root.appendChild(form);
    refs.form = form;

    var authBox = document.createElement('div');
    authBox.className = 'rm__auth';
    authBox.hidden = true;

    var input = document.createElement('input');
    input.type = 'password';
    input.autocomplete = 'off';
    input.spellcheck = false;
    input.placeholder = '粘贴 GitHub 个人访问令牌（只存在本机浏览器）';
    authBox.appendChild(input);
    refs.tokenInput = input;

    var saveToken = document.createElement('button');
    saveToken.type = 'button';
    saveToken.className = 'rm__btn rm__btn--primary';
    saveToken.textContent = '验证并保存';
    saveToken.addEventListener('click', submitToken);
    authBox.appendChild(saveToken);
    refs.saveToken = saveToken;

    var clearToken = document.createElement('button');
    clearToken.type = 'button';
    clearToken.className = 'rm__btn rm__btn--quiet';
    clearToken.textContent = '清除令牌';
    clearToken.addEventListener('click', function () {
      writeLS(LS_TOKEN, '');
      writeLS(LS_USER, '');
      toggleAuth(false);
      message('令牌已从本机清除。', false);
      paint();
    });
    authBox.appendChild(clearToken);

    var tip = document.createElement('p');
    tip.className = 'rm__tip';
    tip.innerHTML = '创建方式：' + '<a href="' + TOKEN_URL + '" target="_blank" rel="noopener">GitHub → Fine-grained tokens</a>' +
      '，只勾选仓库 <strong>' + REPO + '</strong>，权限 <strong>Contents: Read and write</strong>。' +
      '令牌只写入本机浏览器 localStorage，不会发给除 api.github.com 以外的任何地址。';
    authBox.appendChild(tip);
    root.appendChild(authBox);
    refs.authBox = authBox;

    var msg = document.createElement('p');
    msg.className = 'rm__msg';
    msg.setAttribute('role', 'status');
    msg.setAttribute('aria-live', 'polite');
    root.appendChild(msg);
    refs.msg = msg;

    var anchor = document.querySelector('.report-shell') || document.querySelector('main');
    if (anchor && anchor.parentNode) anchor.parentNode.insertBefore(root, anchor);
    else document.body.insertBefore(root, document.body.firstChild);
  }

  function message(text, isError) {
    if (!refs.msg) return;
    refs.msg.textContent = text || '';
    refs.msg.className = 'rm__msg' + (isError ? ' rm__msg--error' : '');
  }

  function paint() {
    var entry = entryFor(state.data);
    var status = entry && STATUS_TEXT[entry.status] ? entry.status : 'none';
    [].forEach.call(refs.states.children, function (button) {
      button.setAttribute('aria-pressed', button.getAttribute('data-status') === status ? 'true' : 'false');
    });
    var verdict = (entry && entry.verdict) || '';
    [].forEach.call(refs.verdicts.children, function (button) {
      button.setAttribute('aria-pressed', button.getAttribute('data-verdict') === verdict ? 'true' : 'false');
    });
    var comment = (entry && entry.comment) || '';
    if (comment) {
      refs.note.textContent = '';
      var mark = document.createElement('span');
      mark.className = 'rm__note-mark';
      mark.textContent = '点评：';
      refs.note.appendChild(mark);
      refs.note.appendChild(document.createTextNode(comment));
      refs.note.className = 'rm__note';
    } else {
      refs.note.textContent = '还没有点评。';
      refs.note.className = 'rm__note rm__note--empty';
    }
    var stamp = stampText(entry);
    refs.stamp.textContent = stamp ? ('更新 ' + stamp) : '';
    refs.edit.textContent = comment ? '改点评' : '写点评';
    var user = readLS(LS_USER);
    refs.authButton.textContent = token() ? ('令牌 ' + (user || '已设置')) : '设置令牌';
  }

  function toggleForm(open) {
    state.editing = typeof open === 'boolean' ? open : !state.editing;
    if (state.editing) {
      var entry = entryFor(state.data);
      refs.textarea.value = (entry && entry.comment) || '';
      refs.count.textContent = refs.textarea.value.length + ' / ' + MAX_COMMENT;
      refs.form.hidden = false;
      refs.textarea.focus();
    } else {
      refs.form.hidden = true;
    }
  }

  function toggleAuth(open) {
    refs.authBox.hidden = !open;
    if (open) refs.tokenInput.focus();
  }

  /* ---------- 读写仓库 ---------- */

  function apiHeaders(auth) {
    var headers = { Accept: 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28' };
    if (auth) headers.Authorization = 'Bearer ' + auth;
    return headers;
  }

  function loadCache() {
    var raw = readLS(LS_CACHE);
    if (!raw) return;
    try {
      state.data = mergeInto(normalize(state.data), JSON.parse(raw));
      paint();
    } catch (error) {}
  }

  function saveCache() {
    try { writeLS(LS_CACHE, JSON.stringify(state.data)); } catch (error) {}
  }

  function loadRemote() {
    var request = function () {
      return fetch(DATA_URL + '?t=' + Date.now(), { cache: 'no-store' })
        .then(function (response) {
          if (!response.ok) throw new Error('HTTP ' + response.status);
          return response.json();
        });
    };
    // 本地用 file:// 打开时这道请求必然失败，静默退回缓存
    return request().then(function (data) {
      state.data = mergeInto(normalize(state.data), data);
      saveCache();
      paint();
    }).catch(function () {});
  }

  function fetchSha() {
    return fetch(API + '?ref=' + BRANCH + '&t=' + Date.now(), { headers: apiHeaders(token()), cache: 'no-store' })
      .then(function (response) {
        if (response.status === 401 || response.status === 403) throw new Error('AUTH');
        if (response.status === 404) return { sha: '', data: { version: 1, updated_at: null, companies: {} } };
        if (!response.ok) throw new Error('HTTP ' + response.status);
        return response.json().then(function (body) {
          return { sha: body.sha || '', data: normalize(JSON.parse(b64decode(body.content || '') || '{}')) };
        });
      });
  }

  function putData(data, sha, note) {
    var payload = JSON.stringify(data, null, 2) + '\n';
    return fetch(API, {
      method: 'PUT',
      headers: apiHeaders(token()),
      body: JSON.stringify({
        message: note,
        content: b64encode(payload),
        sha: sha || undefined,
        branch: BRANCH
      })
    }).then(function (response) {
      if (response.status === 401 || response.status === 403) throw new Error('AUTH');
      if (response.status === 409 || response.status === 422) throw new Error('CONFLICT');
      if (!response.ok) throw new Error('HTTP ' + response.status);
      return response.json();
    });
  }

  function entryPayload(patch) {
    var previous = entryFor(state.data) || {};
    return {
      code: code,
      name: name,
      status: patch.status || previous.status || 'none',
      verdict: patch.verdict !== undefined ? patch.verdict : (previous.verdict || ''),
      comment: patch.comment !== undefined ? patch.comment : (previous.comment || ''),
      updated_at: new Date().toISOString(),
      by: readLS(LS_USER) || ''
    };
  }

  function commit(patch, note, retry) {
    if (state.busy) return;
    if (!token()) {
      message('先设置一次 GitHub 令牌，标记才能写回仓库。', true);
      toggleAuth(true);
      return;
    }
    state.busy = true;
    setBusy(true);
    message('保存中…', false);
    var done = function (body) {
      state.busy = false;
      setBusy(false);
      state.sha = body && body.commit ? (body.content && body.content.sha) || state.sha : state.sha;
      saveCache();
      paint();
      message('已保存到仓库。GitHub Pages 重启约需 1 分钟，其它设备稍后可见。', false);
    };
    fetchSha().then(function (remote) {
      var data = normalize(remote.data);
      data.version = data.version || 1;
      data.companies[code] = entryPayload(patch);
      data.updated_at = new Date().toISOString();
      return putData(data, remote.sha, note).then(function (body) {
        state.data = data;
        state.sha = (body && body.content && body.content.sha) || remote.sha;
        done(body);
      });
    }).catch(function (error) {
      state.busy = false;
      setBusy(false);
      if (error && error.message === 'CONFLICT' && !retry) {
        message('仓库刚被改过一次，正在按最新版本重试…', false);
        commit(patch, note, true);
        return;
      }
      if (error && error.message === 'AUTH') {
        message('令牌无效，或没有这个仓库的写权限（需要 Contents: Read and write）。', true);
        toggleAuth(true);
      } else if (error && error.message === 'CONFLICT') {
        message('同一时间有人改了复盘数据，请再点一次。', true);
      } else {
        message('保存失败：' + ((error && error.message) || '网络异常') + '。标记没有写入，可稍后重试。', true);
      }
      paint();
    });
  }

  function setBusy(busy) {
    [].forEach.call(refs.states.children, function (button) { button.disabled = busy; });
    [].forEach.call(refs.verdicts.children, function (button) { button.disabled = busy; });
    refs.save.disabled = busy;
    refs.saveToken.disabled = busy;
  }

  function setStatus(next) {
    var entry = entryFor(state.data);
    if (entry && entry.status === next && !state.busy) {
      message('已经是「' + STATUS_TEXT[next] + '」状态。', false);
      return;
    }
    commit({ status: next }, 'review: ' + name + '（' + code + '）标记为' + STATUS_TEXT[next]);
  }

  function setVerdict(next) {
    if (state.busy) return;
    var entry = entryFor(state.data);
    var current = (entry && entry.verdict) || '';
    var value = current === next ? '' : next;
    commit(
      { verdict: value },
      'review: ' + name + '（' + code + '）我的结论：' + (VERDICT_TEXT[value] || '清空')
    );
  }

  function submitComment() {
    var text = (refs.textarea.value || '').replace(/\s+/g, ' ').trim().slice(0, MAX_COMMENT);
    var entry = entryFor(state.data);
    var status = (entry && entry.status) || 'read';
    commit({ status: status, comment: text }, 'review: ' + name + '（' + code + '）更新点评');
    toggleForm(false);
  }

  function submitToken() {
    var value = (refs.tokenInput.value || '').trim();
    if (!value) {
      message('先粘贴令牌。', true);
      return;
    }
    refs.saveToken.disabled = true;
    message('正在验证令牌…', false);
    fetch('https://api.github.com/user', { headers: apiHeaders(value), cache: 'no-store' })
      .then(function (response) {
        if (!response.ok) throw new Error('令牌无效或已过期（HTTP ' + response.status + '）');
        return response.json();
      })
      .then(function (user) {
        writeLS(LS_TOKEN, value);
        writeLS(LS_USER, user.login || '');
        refs.tokenInput.value = '';
        toggleAuth(false);
        paint();
        message('令牌已验证，登录身份 ' + (user.login || '') + '。现在可以标记了。', false);
      })
      .catch(function (error) {
        message(error.message || '验证失败，检查网络或令牌权限。', true);
      })
      .then(function () { refs.saveToken.disabled = false; });
  }

  /* ---------- 启动 ---------- */

  function start() {
    injectStyle();
    build();
    paint();
    loadCache();
    loadRemote();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
