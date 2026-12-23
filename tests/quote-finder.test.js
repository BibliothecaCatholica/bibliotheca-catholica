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

test('older spelling is the same words, labeled; a different word is not',()=>{
  const p=Q.parse('You have made us for yourself and our heart is restless until it rests in you',['and','it','in','is','us']);
  assert.strictEqual(Q.judge(p,'Thou hast made us for Thyself, and our heart is restless, until it rests in Thee').kind,'exact');
  assert.strictEqual(Q.judge(p,'Thou hast made us for Thyself, and our heart is restless, until it rests in Thee').old,true);
  assert.notStrictEqual((Q.judge(p,'Thou madest us for Thyself, and our heart is restless, until it repose in Thee')||{}).kind,'exact');
});
test('a missing one-letter word is not an exact match',()=>{
  const j=Q.judge(P('To be deep in history is to cease to be Protestant'),'To be deep in history is to cease to be a Protestant.');
  assert.notStrictEqual(j&&j.kind,'exact');
});
test('words scattered across a long paragraph are not close',()=>{
  const para=('pray '+'filler '.repeat(60)+'though '+'filler '.repeat(60)+'everything '+'filler '.repeat(60)+'depended god work you').trim();
  assert.strictEqual(Q.judge(P('Pray as though everything depended on God work as though everything depended on you'),para),null);
});
test('a pasted line is split into sentences and matched to known sayings',()=>{
  assert.deepStrictEqual(Q.sentences('The madman is not the man. Imagination does not breed insanity. Ok.'),['The madman is not the man.','Imagination does not breed insanity.']);
  assert.ok(Q.sameSaying(Q.W('Grace does not destroy nature but perfects it'),{saying:'Grace does not destroy nature but perfects it.'}));
  assert.ok(!Q.sameSaying(Q.W('Completely different words about harvests'),{saying:'Grace does not destroy nature but perfects it.'}));
});
