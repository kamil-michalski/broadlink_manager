const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const cardPath = path.join(
  __dirname,
  '..',
  'custom_components',
  'broadlink_manager',
  'www',
  'broadlink-manager-card.js',
);
const source = fs.readFileSync(cardPath, 'utf8');
const context = {
  HTMLElement: class HTMLElement {},
  customElements: { define() {} },
  window: {},
  console,
};
vm.createContext(context);
vm.runInContext(
  `${source}\nglobalThis.testCard = BroadlinkManagerCard; globalThis.testEscapeHTML = escapeHTML;`,
  context,
);

test('escapes HTML-significant characters in untrusted values', () => {
  assert.equal(
    context.testEscapeHTML(`<img src=x onerror="alert('x')">&`),
    '&lt;img src=x onerror=&quot;alert(&#39;x&#39;)&quot;&gt;&amp;',
  );
});

test('renders storage names as text instead of executable HTML', () => {
  const card = Object.create(context.testCard.prototype);
  Object.assign(card, {
    _loading: false,
    _loadError: null,
    _searchQuery: '',
    _remoteFilter: 'all',
    _openRemotes: new Set(['AA:BB:CC:DD:EE:FF']),
    _openDevices: new Set(),
    _data: [{
      mac: 'AA:BB:CC:DD:EE:FF',
      friendly_name: '<img src=x onerror=alert(1)>',
      device_count: 1,
      devices: [{
        name: '<script>alert(1)</script>',
        command_count: 1,
        commands: ['power"><svg onload=alert(1)>'],
      }],
    }],
  });

  const html = card._renderRemotes();

  assert.doesNotMatch(html, /<img src=x/);
  assert.doesNotMatch(html, /<script>alert/);
  assert.match(html, /&lt;img src=x/);
  assert.match(html, /&lt;script&gt;alert/);
});

test('search filters devices and commands and state filters select empty remotes', () => {
  const card = Object.create(context.testCard.prototype);
  Object.assign(card, {
    _searchQuery: 'volume',
    _remoteFilter: 'all',
    _data: [
      {
        mac: 'AA:BB:CC:DD:EE:FF',
        devices: [{
          name: 'Telewizor',
          command_count: 2,
          commands: ['power', 'volume_up'],
        }],
      },
      { mac: '11:22:33:44:55:66', devices: [] },
    ],
  });

  const matching = card._getVisibleRemotes();
  assert.equal(matching.length, 1);
  assert.deepEqual(Array.from(matching[0].devices[0].commands), ['volume_up']);

  card._searchQuery = '';
  card._remoteFilter = 'empty';
  assert.equal(card._getVisibleRemotes().length, 1);
  assert.equal(card._getVisibleRemotes()[0].mac, '11:22:33:44:55:66');
});
