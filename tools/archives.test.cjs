const {test} = require('node:test');
const assert = require('node:assert/strict');
const {filterRecords, exportRows} = require('../website/archives.js');
const sources = new Map([['irregular', {name: '独立数值调查', credit: 'Irregular Numbers'}]]);
const rows = [
  {collection: 'irregular', id: 'p8559', title: 'CompVID', trail: 'L-1', state: '随机序列匹配', locator: 'seed 2026'},
  {collection: 'irregular', id: 'p2362', title: 'OmniOPD', state: '表格异常 · 较弱', detail: 'AIME'}
];
function select(params) { return filterRecords(rows, new URLSearchParams(params), sources); }

test('archive search combines status, catalog links, record ID and text across fields', () => {
  assert.deepEqual(select({q: 'compvid ２０２６ SEED'}), [rows[0]]);
  assert.deepEqual(select({q: 'irregular numbers'}), rows);
  assert.deepEqual(select({source: 'irregular', id: 'p2362'}), [rows[1]]);
  assert.deepEqual(select({trail: 'L-1'}), [rows[0]]);
  assert.deepEqual(select({q: 'aime', state: '随机序列匹配'}), []);
  assert.deepEqual(select({source: 'unrelated'}), []);
});
test('filtered CSV retains credit, escapes quotes, and treats formulas as text', () => {
  const csv = exportRows([{...rows[0], title: ' =1+2', detail: 'A,"B"'}], sources);
  assert.ok(csv.includes('Irregular Numbers'));
  assert.ok(csv.includes("\u0027 =1+2"));
  assert.ok(csv.includes('"A,""B"""'));
});

test('an item number identifies one answer key, not every number with the same prefix', () => {
  const records = ['1', '12', '100'].map(number => ({...rows[0], title: 'ABench-Physics · 题号 ' + number}));
  const result = filterRecords(records, new URLSearchParams({q: 'ABench-Physics 题号 1'}), sources);
  assert.deepEqual(result, [records[0]]);
});
