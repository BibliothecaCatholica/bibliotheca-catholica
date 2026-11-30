// Prototype: build a Pagefind index of corpus passages from records written by tools/ingest/search_prototype.py.
//
//   python3 tools/ingest/search_prototype.py .ingest/catholiccorpus/public --pagefind .ingest/pagefind-records.json
//   node tools/ingest/build_corpus_index.mjs .ingest/pagefind-records.json .ingest/pagefind-corpus
//
// Writes to the output directory only (default .ingest/pagefind-corpus, gitignored); the site's own pagefind/ index,
// built by tools/build_study.mjs, is untouched. Records carry normalized_text as content and language "und", so
// Pagefind uses its unknown-language index (no stemmer) and normalized terms match as the reader types them; a query
// in double quotes runs Pagefind's exact-phrase search. See docs/architecture/hybrid-search.md.
import {readFileSync} from 'node:fs';
import {createIndex, close} from 'pagefind';

const [input = '.ingest/pagefind-records.json', outputPath = '.ingest/pagefind-corpus'] = process.argv.slice(2);
const records = JSON.parse(readFileSync(input, 'utf8'));
const {index, errors} = await createIndex({forceLanguage: 'und'});
if (errors.length) throw new Error(errors.join('\n'));
let added = 0;
for (const r of records) {
  const {errors: e} = await index.addCustomRecord(r);
  if (e.length) throw new Error(`${r.url}: ${e.join('; ')}`);
  added++;
}
const {errors: writeErrors} = await index.writeFiles({outputPath});
if (writeErrors.length) throw new Error(writeErrors.join('\n'));
await close();
console.log(`indexed ${added} passages into ${outputPath}`);
