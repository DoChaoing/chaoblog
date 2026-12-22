const assert = require('node:assert/strict');
const bench = require('../source/lab/files/bench.js');
const steps = require('../source/lab/files/steps.json');
const retries = require('../source/lab/files/retries.json');

assert.equal(steps.length, 32);
for (const r of steps) {
  const actual = bench.agent(r.limit, r.width, r.finish);
  assert.deepEqual(actual, {events:r.events, lookups:r.lookups.length, state:r.state});
}
assert.equal(retries.length, 40);
for (const r of retries) {
  assert.deepEqual(bench.systems(r.attempts, r.retries, r.recover), r.groups);
}

const matrix = grouped => bench.queries.map((_, i) => bench.retrieval(i, 2, grouped));
for (const grouped of [false, true]) {
  const rows = matrix(grouped);
  assert.deepEqual(rows.map(r => r.hit), [1,1,1,1]);
  assert.deepEqual(rows.map(r => r.coverage), grouped ? [1,.5,1,1] : [.5,1,1,1]);
  assert.deepEqual(rows.map(r => r.rows.map(d => d.id).join(',')), [
    grouped ? 'A1,B1' : 'A1,A2', grouped ? 'C1,B1' : 'C1,C2', 'D1,E1', 'F1,G1'
  ]);
}
assert.deepEqual(bench.rank('超时 重试',false).map(r => r.score.toFixed(4)), ['3.0236','2.7347','2.1599']);
assert.deepEqual(bench.retrieval(1,3,true).missing,['C2']);
const mirror = bench.docs.find(d => d[0] === 'A2');
mirror[1] = 'mirror';
assert.deepEqual(matrix(true).map(r => r.coverage), [.5,.5,1,1]);
mirror[1] = 'api';

assert.deepEqual([32,8,1].map(h => bench.inference(8192,8,h).capacity), [2,8,64]);
assert.deepEqual(bench.inference(8191,8,8),bench.inference(8192,8,8));
assert.deepEqual(bench.inference(8193,8,8),{
  bytesPerToken:131072, allocated:8208, gib:8.015625, capacity:7
});
for (const h of [32,8,1]) {
  for (let k=1;k<=32;k++) {
    for (let n=1;n<=16;n++) {
      const {gib,capacity} = bench.inference(k*1024,n,h);
      assert.equal(gib <= 8, n <= capacity);
    }
  }
}
console.log('OK: 32 agent runs, 40 SDK traces, retrieval rankings, page boundaries and 1536 KV configurations.');
