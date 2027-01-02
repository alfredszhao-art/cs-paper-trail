const {test} = require('node:test');
const assert = require('node:assert/strict');
const {countMatches} = require('../website/eth-sri.js');

// The two MCL submissions share one analysis but have different decisions.
const papers = [
  {status: 'Rejected', text: '#10215 fpy4nef0kd'},
  {status: 'Withdrawn', text: '#10213 ye0ymxxee0'}
];
const count = (words, status = '') => countMatches(papers, 'mcl 并行投稿结果重复', words, status);

test('SRI counts the matching submissions within a shared analysis', () => {
  assert.equal(count([]), 2);
  assert.equal(count(['mcl']), 2);
  assert.equal(count(['并行投稿'], 'Withdrawn'), 1);
  assert.equal(count(['mcl', '#10213'], 'Withdrawn'), 1);
  assert.equal(count(['fpy4nef0kd']), 1);
});

test('SRI cannot borrow the status or ID of a different submission', () => {
  assert.equal(count(['#10215'], 'Withdrawn'), 0);
  assert.equal(count(['#10213', 'fpy4nef0kd']), 0);
  assert.equal(count([], 'Withdrawn*'), 0);
});
