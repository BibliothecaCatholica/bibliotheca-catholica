/* Isidore Index subjects (P1, November 29, 2026). The isidore.co catalog carries about 3,400 raw subject tags as
   supplied (Catechism and Catechisms, four spellings of Thomas Aquinas, "Saint", "saints", "Saints & Sainthood"...).
   The Index shows them as a short list of canonical subjects named after the reading room's shelves, and moves tags
   that describe a file's source or format (DeepL translation, Google, CCEL, Sample Book) out of the subject list.
   Display only: data/books.js and the CC0 open-data export keep every raw tag unchanged, and a raw tag still works
   as a search term or a #/isidore/tag=<raw tag> link. First matching rule wins; tags are compared without accents. */
(function(root){
'use strict';
// [kind, label, pattern]: kind 'source' or 'format' is shown as file metadata, 'drop' is shown nowhere (catalog noise)
var META=[
 ['format','Machine translation (DeepL)',/deepl|machine[- ]translat/],
 ['format','Sample or preview',/^sample book$|^sample$/],
 ['format','Open access',/^open access$/],
 ['format','Dissertation',/^dissertation$|^thesis$|doctoral/],
 ['source','Google Books scan',/^google$|google books/],
 ['source','CCEL',/^ccel$|christian classics ethereal library/],
 ['source','Most Holy Trinity Seminary curriculum',/most holy trinity seminary|\bmhts\b/],
 ['drop','',/^general$|amazon\.com|^\d+$|^e-?books?$|^open access publishing$|^creative commons$|^intellectual property$/]
];
// [label, pattern], in the order the Subject menu lists them when counts tie
var SUBJECTS=[
 ['Thomas Aquinas & Thomism',/aquin|thomis|^thomas\b|summa theolog/],
 ['Catechisms',/catechis|catechet/],
 ['Magisterium & councils',/vatican|council|concili|praeparatoria|encyclic|papal|papacy|\bpopes?\b|magister|canon law|trent/],
 ['Church Fathers',/patrist|church fathers|fathers of the church|^fathers\b|early works to 800/],
 ['Scripture',/\bbible|biblic|scriptur|testament|gospel|commentar|exegesis|psalm|corinthians|interlinear/],
 ['Liturgy & sacred music',/liturg|chant|missal|breviar|divine office|\bmass\b|music|hymn|vocal/],
 ['Saints & hagiography',/saint|hagiograph|martyr|^st\. /],
 ['Religious orders',/dominic|jesuit|franciscan|benedictin|carmel|monast|religious orders|clergy|vocation|priest|religious life|monks|nuns/],
 ['Spiritual life',/spiritual|prayer|mystic|devotion|christian life|christian living|ascetic|meditation|contemplat|rosary|sermon|friendship/],
 ['Moral theology & ethics',/ethic|moral|natural law|virtue|abortion|pro-life/],
 ['Marriage, family & chastity',/marriage|family|virgin|jungfraulich|celibacy|chastity|sexual|women/],
 ['Apologetics',/apologet|polemic/],
 ['Theology',/theolog|dogma|doctrin|ecclesiolog|christolog|trinity|grace|sacrament|eschatolog|mariolog|\bmary\b|analogy|jesus christ|ecumen|denomination/],
 ['Philosophy',/philosoph|metaphysic|\blogic|ontolog|epistemolog|scholastic|aristot|thought and thinking|semiotic|aesthetic|realism|modality/],
 ['Biography',/biograph|memoir|letters|correspondence/],
 ['History',/histor|medieval|middle ages|ancient|classical|europe|united states|centur|civilization|\bwar\b|\d{3,4}-\d{3,4}|feudal|renaissance|france|italy|germany|china|modernism/],
 ['Literature & poetry',/fiction|literat|poetry|poems|novel|drama|classics|literary|criticism|essays/],
 ['Languages & Latin',/latin|language|linguist|grammar|translation|direct method/],
 ['Politics, law & society',/politic|social|econom|\blaw\b|culture wars|sociolog|government|communism|business|finance|psychology|military|public policy|globali|anthropolog/],
 ['Science & mathematics',/scien|mathemat|physic|astronom|lie theory|lie group|differential|calculus|algebra|geometr|mechanic|electr|quantum|chemi|biolog|cosmolog|symmetry|thermodynam|relativity|medical|analysis|gravit|optics|group theory|satisfiab|^sat$|embryolog|^applied$|duhem/],
 ['Computing & technology',/comput|programming|software|technolog|engineering|internet|artificial intelligence|machine learning|security|linux|unix|bitcoin|crypto|e-commerce|\bweb\b|digital|open source|\bdata\b|operating systems|networking|^c$|amateur radio/],
 ['Art & architecture',/\bart\b|\barts\b|architect|painting|iconograph|sculpt/],
 ['Reference & education',/educat|reference|encyclop|dictionar|pedagog|school|curriculum|universit|study aids/],
 ['Health, food & home',/cook|vegan|nutrition|diet|health|fitness|garden|prepper|survival/],
 ['Catholic faith (general)',/religio|christian|catholic|church|faith|\bgod\b/]
];
var cache={};
function fold(t){return String(t||'').normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase().trim()}
/* classify(tag): {kind:'subject'|'source'|'format', label} or null (no canonical subject, or noise) */
function classify(tag){if(Object.prototype.hasOwnProperty.call(cache,tag))return cache[tag];var x=fold(tag),r=null,i;
 for(i=0;i<META.length&&!r;i++)if(META[i][2].test(x))r=META[i][0]==='drop'?false:{kind:META[i][0],label:META[i][1]};
 for(i=0;i<SUBJECTS.length&&r===null;i++)if(SUBJECTS[i][1].test(x))r={kind:'subject',label:SUBJECTS[i][0]};
 return (cache[tag]=r||null)}
/* of(tags): {subjects:[canonical labels, no repeats], meta:[{kind,label}, no repeats]} */
function of(tags){var s=[],m=[],seen={};(tags||[]).forEach(function(t){var c=classify(t);if(!c||seen[c.kind+':'+c.label])return;seen[c.kind+':'+c.label]=1;(c.kind==='subject'?s:m).push(c.kind==='subject'?c.label:c)});return {subjects:s,meta:m}}
root.BCIsoSubjects={list:SUBJECTS.map(function(x){return x[0]}),classify:classify,of:of};
})(typeof window!=='undefined'?window:globalThis);
