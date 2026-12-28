'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');

const auth = require('../../site/assets/review-auth.js');

function response(status, body) {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: async () => body
  };
}

test('owner login comparison is case-insensitive', () => {
  assert.equal(auth.isOwnerLogin('tanghuaizhe'), true);
  assert.equal(auth.isOwnerLogin('TangHuaiZhe'), true);
  assert.equal(auth.isOwnerLogin('someone-else'), false);
});

test('verifyToken accepts only the configured owner and sends bearer token', async () => {
  const calls = [];
  globalThis.fetch = async (url, options) => {
    calls.push({ url, options });
    return response(200, { id: 1, login: 'TangHuaiZhe' });
  };

  const user = await auth.verifyToken('secret-token');
  assert.equal(user.login, 'TangHuaiZhe');
  assert.equal(calls[0].url, 'https://api.github.com/user');
  assert.equal(calls[0].options.headers.Authorization, 'Bearer secret-token');
});

test('verifyToken rejects another GitHub account without treating it as owner', async () => {
  globalThis.fetch = async () => response(200, { login: 'visitor' });

  await assert.rejects(
    () => auth.verifyToken('visitor-token'),
    (error) => error.code === 'NOT_OWNER'
  );
});

test('verifyToken maps expired or forbidden tokens to AUTH', async () => {
  globalThis.fetch = async () => response(401, { message: 'Bad credentials' });

  await assert.rejects(
    () => auth.verifyToken('bad-token'),
    (error) => error.code === 'AUTH'
  );
});
