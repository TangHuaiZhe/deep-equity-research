/* 个人复盘功能的所有者身份校验。
 *
 * 静态站点没有服务端会话：这里只能证明「当前浏览器持有所有者的 GitHub token」，
 * 用于决定是否拉取/展示个人筛选 UI，不是真正的数据授权边界。reviews.json 若仍在
 * 公开仓库中，知道文件地址的人依然可以直接读取。
 */
(function (root, factory) {
  'use strict';

  var api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  if (root) root.DERReviewAuth = api;
})(typeof window !== 'undefined' ? window : globalThis, function () {
  'use strict';

  var OWNER_LOGIN = 'TangHuaiZhe';
  var TOKEN_KEY = 'derReviewToken';
  var USER_KEY = 'derReviewUser';
  var USER_API = 'https://api.github.com/user';

  function storage() {
    try {
      if (typeof window !== 'undefined' && window.localStorage) return window.localStorage;
    } catch (error) {}
    return null;
  }

  function read(key) {
    var store = storage();
    if (!store) return '';
    try { return store.getItem(key) || ''; } catch (error) { return ''; }
  }

  function write(key, value) {
    var store = storage();
    if (!store) return;
    try {
      if (value) store.setItem(key, value);
      else store.removeItem(key);
    } catch (error) {}
  }

  function isOwnerLogin(login) {
    return String(login || '').trim().toLowerCase() === OWNER_LOGIN.toLowerCase();
  }

  function verifyToken(token) {
    return fetch(USER_API, {
      headers: {
        Accept: 'application/vnd.github+json',
        Authorization: 'Bearer ' + token,
        'X-GitHub-Api-Version': '2022-11-28'
      },
      cache: 'no-store'
    }).then(function (response) {
      if (response.status === 401 || response.status === 403) {
        var authError = new Error('GitHub 令牌无效、过期或权限不足');
        authError.code = 'AUTH';
        throw authError;
      }
      if (!response.ok) {
        var httpError = new Error('GitHub 身份校验失败（HTTP ' + response.status + '）');
        httpError.code = 'HTTP';
        throw httpError;
      }
      return response.json();
    }).then(function (user) {
      if (!isOwnerLogin(user && user.login)) {
        var ownerError = new Error('令牌对应的 GitHub 账号不是站点所有者');
        ownerError.code = 'NOT_OWNER';
        throw ownerError;
      }
      return user;
    });
  }

  return {
    OWNER_LOGIN: OWNER_LOGIN,
    TOKEN_KEY: TOKEN_KEY,
    USER_KEY: USER_KEY,
    getToken: function () { return read(TOKEN_KEY); },
    getStoredUser: function () { return read(USER_KEY); },
    saveSession: function (token, user) {
      write(TOKEN_KEY, token || '');
      write(USER_KEY, (user && user.login) || '');
    },
    clearSession: function () {
      write(TOKEN_KEY, '');
      write(USER_KEY, '');
    },
    isOwnerLogin: isOwnerLogin,
    verifyToken: verifyToken
  };
});
