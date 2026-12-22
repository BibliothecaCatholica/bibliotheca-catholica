// The quote finder's matching (scripts/quote-finder.js): exact, close, and none, and nothing in between.
const test=require('node:test'),assert=require('node:assert'),Q=require('../scripts/quote-finder.js'),T=require('../scripts/text-search.js');
const P=q=>Q.parse(q,['the','of','and','is','to','in']);
test('a pasted line loses its quotation marks and a trailing attribution',()=>{
  assert.strictEqual(Q.clean('\u201cYou have made us for yourself, O Lord.\u201d \u2014 Augustine'),'You have made us for yourself, O Lord.');
  assert.strictEqual(Q.clean('"Late have I loved you"'),'Late have I loved you');
});
test('an exact run ignores case, accents, and punctuation but not wording',()=>{
  const p=P('Our heart is restless until it rests in you');
  assert.strictEqual(Q.judge(p,'And so, our HEART is restless, until it rests in You, O Lord.').kind,'exact');
  assert.notStrictEqual((Q.judge(p,'Our heart is restless until it finds rest in you')||{}).kind,'exact');
});
test('a changed word is a close match, never an exact one',()=>{
  const j=Q.judge(P('Our heart is restless until it rests in you'),'Our heart is restless until it finds rest in you, as we read.');
  assert.strictEqual(j.kind,'close');assert.ok(j.score>=Q.CLOSE_MIN&&j.score<1);
});
test('an unrelated paragraph is neither',()=>{
  assert.strictEqual(Q.judge(P('Our heart is restless until it rests in you'),'The harvest was gathered before the first frost came to the valley.'),null);
});
test('words out of order do not count as close',()=>{
  assert.strictEqual(Q.judge(P('one two three four five six'),'six five four three two one'),null);
});
test('the highlighted passage marks only matched words and escapes markup',()=>{
  const j=Q.judge(P('rests in you always'),'Heart <b>rests</b> in you always, then.');
  assert.ok(Q.show('Heart <b>rests</b> in you always, then.',null,j).indexOf('<b>')<0);
  assert.match(Q.show('Heart rests in you always, then.',null,Q.judge(P('rests in you always'),'Heart rests in you always, then.')),/<mark>rests in you always<\/mark>/);
});
test('too many look-up words are cut to the longest ten',()=>{
  assert.strictEqual(P('alpha bravo charlie delta echo foxtrot golf hotel india juliet kilo lima mike').look.length,10);
});
test('it uses the search index folding',()=>{assert.strictEqual(T.norm('Æther'),'aether')});
