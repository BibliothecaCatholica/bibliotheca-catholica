"""HTML for the help guides under /guides/ (steering C, 2026-11-03). One source for the app (data/guides.js,
written by tools/build_guides.py) and the static pages (tools/build_static.py).

Rules for this file (tests/test_epub_guide.py checks them):
- Every step is checked against the vendor's own help page, and each section cites that page. Do not invent menu
  names: if a vendor page does not name a button, describe the step without one.
- No shopping or affiliate links of any kind. Amazon links are allowed only to Amazon help pages and the Send to
  Kindle pages (amazon.com/gp/help/... and amazon.com/sendtokindle...); never a product page.
- No em-dashes, Oxford commas, no analytics attributes (data-support, data-ga, onclick).
- No in-page #anchor links: the app reads any hash as a route.
- Do not favor EPUB over the reading room: the guide opens by saying the reading room needs no download.
CHECKED is the date the vendor pages were last read."""
from html import escape as E
from site_copy import pd_year_copy
import json as _json
from pathlib import Path as _Path

def _work_count():
    # Rounded down to the nearest 50 ("more than 250"), so the generated data/guides.js does not change with every hosted book.
    n=len(_json.load(open(_Path(__file__).resolve().parent.parent/'data'/'library.json'))['works'])
    return 'more than %d'%(n//50*50)
CHECKED='2026-11-03'
SOURCES={
 'stk':('Amazon Help: Send PDF, EPUB and Other Files to Your Kindle','https://www.amazon.com/gp/help/customer/display.html?nodeId=G5WYD9SAF7PGXRNA'),
 'stk_email_help':('Amazon Help: Send to Kindle by email','https://www.amazon.com/gp/help/customer/display.html?nodeId=G7NECT4B4ZWHQ8WV'),
 'stk_email':('Amazon: Send to Kindle by email','https://www.amazon.com/sendtokindle/email'),
 'stk_ios':('Amazon: Send to Kindle from iPhone and iPad','https://www.amazon.com/sendtokindle/ios'),
 'stk_android':('Amazon: Send to Kindle from Android','https://www.amazon.com/sendtokindle/android'),
 'kindle_usb':('Amazon Help: Connect, Browse, and Transfer Files on E-Reader','https://www.amazon.com/gp/help/customer/display.html?nodeId=TCUBEdEkbIhK07ysFu'),
 'kobo':('Kobo Help: Add eBooks to your Kobo eReader using your computer','https://help.kobo.com/hc/en-us/articles/360024775093'),
 'apple_mac':('Apple Books User Guide: Import books, audiobooks, or PDFs in Books on Mac','https://support.apple.com/guide/books/import-books-audiobooks-or-pdfs-ibkseed72068/mac'),
 'apple_iphone':('iPhone User Guide: Read PDF documents in the Books app on iPhone','https://support.apple.com/guide/iphone/iphab2193d5/ios'),
 'play_books':('Google Play Books Help: Upload files to Google Play Books','https://support.google.com/googleplay/answer/11012086'),
 'moon':('Moon+ Reader on Google Play','https://play.google.com/store/apps/details?id=com.flyersoft.moonreader'),
 'calibre':('calibre User Manual: The graphical user interface','https://manual.calibre-ebook.com/gui.html'),
}
def src(*keys):
    return '<p class="small guide-source">Checked '+CHECKED+' against '+', '.join('<a href="'+E(SOURCES[k][1])+'" target="_blank" rel="noopener">'+E(SOURCES[k][0])+'</a>' for k in keys)+'.</p>'
def ol(*steps):return '<ol>'+''.join('<li>'+s+'</li>' for s in steps)+'</ol>'
def epub_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides</div><h1>Read an EPUB on your device</h1>'
     '<p class="lede">How to put a free EPUB file from this library on a Kindle, a Kobo, an iPhone or iPad, an Android phone or tablet, or a computer, in plain steps.</p></div>'
     '<section class="panel policy">'
     '<p class="notice"><b>You may not need a download at all.</b> Every text in the <a href="/library/">reading room</a> opens right in your web browser, on any phone, tablet, or computer, with nothing to install. Use an EPUB when you want the book on an e-reader or offline.</p>'
     '<p>EPUB is a common ebook format. The EPUB files linked from this library come from the original digital libraries, such as Project Gutenberg, and are offered only for books that are in the public domain in the United States. These steps are for files without copy protection (DRM). Download the file first, then follow the steps for your device.</p>'
     '<p class="small">Sections: Kindle, Kobo, Apple Books on Mac, iPhone, and iPad, Android phones and tablets, reading apps with a catalog, Calibre on a computer, and PDF.</p>'
     '<h2 id="kindle">Kindle</h2>'
     '<p>Amazon’s Send to Kindle service accepts EPUB files and adds them to your Kindle library, where they open on your Kindle e-reader and in the Kindle app. Choose one of these ways.</p>'
     '<h3>By email</h3>'+ol(
       'Find your Send to Kindle email address. Amazon lists it under Manage Your Content and Devices, then Preferences, then Personal Document Settings.',
       'In the same place, add the email address you will send from to your Approved Personal Document Email List.',
       'Email the EPUB to your Send to Kindle address as an attachment. You do not need a subject line.',
       'Wait for the book to arrive in your Kindle library, then open it on your Kindle or in the Kindle app.')+
     '<p class="small">Amazon’s limits: up to 25 attachments and 50 MB per email, and up to 15 approved email addresses.</p>'
     '<h3>In a web browser</h3>'+ol(
       'Go to <a href="https://www.amazon.com/sendtokindle" target="_blank" rel="noopener">amazon.com/sendtokindle</a> and sign in with your Amazon account.',
       'Drag the EPUB onto the page, or select it from your computer. Files can be up to 200 MB.',
       'Make sure “Add to your library” is turned on so the book stays in your Kindle library, then send it.')+
     '<h3>From the Kindle app on a phone or tablet</h3>'+ol(
       'Install or update the Kindle app on your iPhone, iPad, or Android device.',
       'Open the downloaded EPUB file and tap the Share icon.',
       'Choose Kindle from the sharing options.')+
     '<h3>From a computer app</h3><p>Amazon also offers a Send to Kindle app for Mac and for Windows that sends files to your Kindle library.</p>'
     '<h3>With a USB cable</h3>'
     '<p>Amazon recommends sending files wirelessly with Send to Kindle, and that is the way to use for an EPUB, because Send to Kindle prepares the file for your Kindle. A cable is handy for a PDF:</p>'+ol(
       'Connect the Kindle to your computer with a USB cable. On Windows it appears in File Explorer as a drive named Kindle.',
       'Copy the file into the Kindle’s “Documents” folder, then eject the Kindle before unplugging it.')+
     '<p class="small">On a Mac, Amazon says Kindle Scribe and Kindle models released in 2024 or later need the Send to Kindle app for Mac to move files by cable; its Tools menu has a USB File Manager.</p>'
     +src('stk','stk_email_help','stk_email','stk_ios','stk_android','kindle_usb')+
     '<h2 id="kobo">Kobo</h2>'+ol(
       'Connect your Kobo eReader to your computer with a USB cable, and tap Connect on the eReader.',
       'On your computer, open the drive named KOBOeReader.',
       'Drag the EPUB file onto the KOBOeReader drive.',
       'Eject the eReader from your computer, then unplug the cable. The Kobo shows “Importing content” and then the book appears in your library.')+
     '<p class="small">Kobo also explains how to add files from Google Drive or Dropbox. Books added this way appear only on that eReader.</p>'
     +src('kobo')+
     '<h2 id="apple">Apple Books on Mac, iPhone, and iPad</h2>'
     '<h3>On a Mac</h3>'+ol(
       'Open the Books app.',
       'Choose File, then Import.',
       'Select the EPUB file, then click Import. You can also drag the file into your Books library.')+
     '<p class="small">Apple says Books can import many EPUB books. With iCloud for Books turned on, books you import can also appear on your other Apple devices.</p>'
     '<h3>On an iPhone or iPad</h3>'+ol(
       'Open the downloaded file, for example from the Files app or from an email.',
       'Tap the Share button, then tap Books.')+
     '<p class="small">Apple’s iPhone guide describes these steps for PDFs you receive in Mail, Messages, or other apps; an EPUB file is opened in Books from the Share button in the same way.</p>'
     +src('apple_mac','apple_iphone')+
     '<h2 id="android">Android phones and tablets</h2>'
     '<h3>Google Play Books</h3>'+ol(
       'Open the downloaded EPUB from your Downloads or Files app.',
       'Choose to open it with Play Books, or upload it to Play Books.',
       'Find the book in the Play Books app under Library, then Uploads.')+
     '<p>You can also upload from a computer: open Play Books in a web browser, go to Your books, select Upload files, and choose the EPUB. Uploaded books appear under Uploads.</p>'
     +src('play_books')+
     '<h3>Moon+ Reader</h3>'
     '<p>Moon+ Reader is an Android reading app that opens EPUB and PDF files. Install it from Google Play, then use its file browser to open the EPUB from your Downloads folder, or add the file to its bookshelf. Its Google Play listing notes that it contains ads and in-app purchases. We are not affiliated with it.</p>'
     +src('moon')+
     '<h2 id="catalog">Reading apps with a catalog</h2>'
     '<p>Some reading apps, such as KOReader and Thorium Reader, can browse a library and download its books from inside the app. The feature is usually called an OPDS catalog. Add this address as a new catalog: <code>https://bibliothecacatholica.com/opds.xml</code>. Every EPUB in the reading room is listed there. We are not affiliated with these apps.</p>'
     '<h2 id="calibre">Calibre on a computer</h2>'
     '<p>Calibre is a free ebook manager for Windows, Mac, and Linux. It can keep your EPUB files in one library, convert them, and copy them to many e-readers.</p>'+ol(
       'Click Add books and choose the EPUB file.',
       'To use the book on a reader that needs another format, select it and click Convert books.',
       'Connect your e-reader with a USB cable, select the book, and click Send to device. Eject the device in Calibre before unplugging it.')+
     '<p class="small">Calibre does not convert books with copy protection (DRM).</p>'
     +src('calibre')+
     '<h2 id="pdf">Prefer a PDF?</h2>'
     '<p>A PDF keeps the printed page layout, opens on almost any phone, tablet, or computer, and can be printed; an EPUB reflows its text to fit small screens. Some hosted works also have a PDF edition, listed beside the EPUB on the work’s page. You can always read a hosted text in the <a href="/library/">reading room</a> with no download.</p>'
     '<p class="small">These steps come from each company’s own help pages, checked on '+CHECKED+'. Menus change from time to time; if a step does not match what you see, follow the linked help page. Bibliotheca Catholica is not affiliated with Amazon, Kobo, Apple, Google, Moon+ Reader, or calibre.</p>'
     '</section></div>')
def _mag_url():
    import study_partner
    return study_partner.partner()[1]
def _mag_discl():
    import study_partner
    return study_partner.disclosure_line()
def _mag_link(text, pos, variant):
    return ('<a class="study-partner-link" href="'+E(_mag_url())+'" target="_blank" rel="noopener sponsored" '
            'data-magisterium-cta="" data-cta-position="'+E(pos)+'" data-cta-variant="'+E(variant)+'">'+E(text)+'</a>')
def magisterium_vs_chatgpt_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides</div>'
     '<h1>Magisterium AI vs. ChatGPT for Catholic Research</h1>'
     '<p class="lede">The short answer: use Magisterium AI to find what the Church has taught and where, use a general assistant for drafting and language help, and check every citation against the text itself.</p>'
     +_mag_discl()+'</div>'
     '<section class="panel policy">'
     '<h2>Which tool should you use for Catholic theology and Church documents?</h2>'
     '<p>For finding what the Church has taught, start with '+_mag_link('Magisterium AI','guide_inline','vs_chatgpt_top')+'. It is built to answer from a library of Church documents, including encyclicals, council texts, the Catechism, and canon law, and it shows the passages behind each answer. A general assistant such as ChatGPT draws on broad training data, so it can be a good helper for outlines and wording, but nothing ties its answer to a particular Church document. Either way, an AI answer is a lead, not a source.</p>'
     '<h2>How do they compare side by side?</h2>'
     '<table><thead><tr><th>Feature</th><th>Magisterium AI</th><th>ChatGPT (general)</th></tr></thead><tbody>'
     '<tr><td>Built for</td><td>Questions about Catholic teaching, answered from Church documents</td><td>General conversation, writing, and analysis</td></tr>'
     '<tr><td>Citations</td><td>Shows the sources behind an answer</td><td>Depends on the request; references can be wrong, so check each one</td></tr>'
     '<tr><td>Good for</td><td>Finding where the Church taught on a subject, and which documents to read</td><td>Drafting outlines, summaries, and language help</td></tr>'
     '<tr><td>Cost</td><td>Free to start; a Pro subscription is available, and readers using our link get 25% off their first invoice (annual plans save the most)</td><td>Free tier and paid plans</td></tr>'
     '<tr><td>Try it</td><td>'+_mag_link('Magisterium AI','comparison_table','vs_chatgpt_table')+'</td><td>From OpenAI</td></tr>'
     '</tbody></table>'
     '<h2>Can an AI tool get a Summa or council citation wrong?</h2>'
     '<p>Yes. Any AI tool can misquote a passage or give a wrong article number or canon, and general-purpose assistants are especially prone to this when asked for exact references from memory. Open the passage in our <a href="/summa/">Summa Theologiae</a> reader or the <a href="/councils/">Ecumenical Councils</a> collection and read it before you quote it.</p>'
     '<h2>Where should you start your study workflow?</h2>'
     '<p>Start with primary texts in Bibliotheca Catholica, such as <a href="/summa/">Summa Theologiae</a>, the <a href="/councils/">councils</a>, or our <a href="/authors/">Catholic authors</a> index. Use an AI tool to locate cross-references, then confirm every passage in the full original work. To trace a quotation, see <a href="/guides/verify-church-father-quotes-with-ai/">How to Verify Church Father Quotes with AI</a>.</p>'
     '<p class="small muted">Bibliotheca Catholica is an independent project and is not endorsed by Magisterium AI, OpenAI, or the Catholic Church. <a href="/about/magisterium-ai/">Why we use Magisterium AI</a>.</p>'
     '</section></div>')
def verify_quotes_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides</div>'
     '<h1>How to Verify Church Father Quotes with AI</h1>'
     '<p class="lede">A practical workflow pairing Bibliotheca Catholica’s public-domain primary texts with Magisterium AI so you never cite a misattributed or fabricated quote.</p>'
     +_mag_discl()+'</div>'
     '<section class="panel policy">'
     '<h2>Why do AI tools misquote the Church Fathers?</h2>'
     '<p>AI tools misquote the Church Fathers because popular blogs, social media posts, and unverified quote collections repeat paraphrases and false attributions across the web. When a language model predicts words from that noisy data, it often blends real Patristic ideas with invented wording or wrong treatise titles.</p>'
     '<h2>What is the fastest workflow to verify a Patristic quote?</h2>'
     '<p>The fastest workflow combines a citation-grounded AI search with direct inspection of a public-domain translation. First use '+_mag_link('Magisterium AI','guide_inline','verify_quotes_top')+' to identify the probable Father, work, and chapter, then open that exact work in Bibliotheca Catholica’s <a href="/library/">reading room</a>, or search inside the texts with <a href="/search-texts/">Search the Texts</a>, to confirm the wording in context.</p>'
     '<table><thead><tr><th>Step</th><th>Tool to Use</th><th>What to Check</th></tr></thead><tbody>'
     '<tr><td>1. Locate the source</td><td>'+_mag_link('Magisterium AI','comparison_table','verify_workflow_table')+'</td><td>Ask for the exact author, treatise title, book, and chapter</td></tr>'
     '<tr><td>2. Open the primary text</td><td><a href="/library/">Bibliotheca Catholica reading room</a></td><td>Find the hosted public-domain English edition</td></tr>'
     '<tr><td>3. Search exact phrasing</td><td><a href="/search/">Library Search</a> and <a href="/search-texts/">Search the Texts</a></td><td>Confirm the sentence appears in the original work</td></tr>'
     '<tr><td>4. Read surrounding context</td><td><a href="/authors/">Author pages</a> and <a href="/reading/advent-2026/">Advent with the Fathers</a></td><td>Verify the Father’s argument is not taken out of context</td></tr>'
     '</tbody></table>'
     '<h2>How should you use Bibliotheca Catholica and Magisterium AI together?</h2>'
     '<p>Treat Bibliotheca Catholica as your primary-source library and Magisterium AI as your research layer on top of it. Use our <a href="/search-texts/">passage search</a> to find hosted passages and the <a href="/cite/">citation tool</a> to cite them, and use <a href="/summa/">Summa Theologiae</a> or <a href="/doctors/">Doctors of the Church</a> pages to trace how later theology cites earlier Fathers.</p>'
     '<h2>What should you do if a quote cannot be found in the original work?</h2>'
     '<p>If a quote does not appear in a reliable public-domain translation or critical edition, do not publish or attribute it to that Father. Mark it as unverified, look in the <a href="/editions/">edition guides</a> for alternate translations, and cite only passages whose book and chapter you have read directly.</p>'
     '<p class="small muted">Bibliotheca Catholica is an independent project and is not endorsed by Magisterium AI or the Catholic Church. <a href="/about/magisterium-ai/">Why we use Magisterium AI</a>.</p>'
     '</section></div>')
def misattributed_augustine_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · Verification</div>'
     '<h1>Did St. Augustine Really Say That? Checking Famous Quotes Against Primary Texts</h1>'
     '<p class="lede">How to separate real passages from St. Augustine’s works from viral social media paraphrases and AI hallucinations, using free public-domain translations.</p></div>'
     '<section class="panel policy">'
     '<p class="notice"><b>Verify before sharing:</b> Never attribute a quote to a Church Father solely because it appears on a graphic, a blog post, or an AI chat answer. Always confirm the work, book, chapter, and wording in a primary text.</p>'
     '<h2>Commonly misattributed or unverified quotes</h2>'
     '<table><thead><tr><th>Popular Line</th><th>Status</th><th>How to Check It</th></tr></thead><tbody>'
     '<tr><td>“Pray as though everything depended on God; work as though everything depended on you.”</td><td>Not found in Augustine’s known writings (often linked to Ignatian tradition)</td><td>Check <a href="/work/confessions/">Confessions</a> and <a href="/guides/verify-church-father-quotes-with-ai/">our AI verification guide</a></td></tr>'
     '<tr><td>“The Bible is not a textbook of science.” (modern wording)</td><td>Paraphrase of his principle on Scripture and natural knowledge, not a verbatim quote</td><td>Compare against primary editions via the <a href="/library/">reading room</a> and <a href="/search-texts/">Search the Texts</a></td></tr>'
     '<tr><td>“To fall in love with God is the greatest romance.”</td><td>Widely misattributed; unverified in Augustine’s corpus</td><td>Search hosted works via <a href="/search/">Library Search</a> before citing</td></tr>'
     '<tr><td>“In essentials unity, in non-essentials liberty, in all things charity.”</td><td>Traced to seventeenth-century writers, not Augustine</td><td>Check edition dates and provenance in <a href="/credits/">Sources and credits</a></td></tr>'
     '</tbody></table>'
     '<h2>Three verified places to start reading St. Augustine directly</h2>'
     '<ul>'
     '<li><a href="/work/confessions/">Confessions</a> (with optional parallel Latin in the browser reader, including Book I’s “our heart is restless until it rests in Thee”).</li>'
     '<li><a href="/author/augustine-of-hippo/">Augustine of Hippo</a> author page for linked primary works, dates, and related editions.</li>'
     '<li><a href="/guides/verify-church-father-quotes-with-ai/">How to Verify Church Father Quotes with AI</a> for checking any quote directly.</li>'
     '</ul>'
     '<h2>Our three-step quote check</h2>'
     '<ol>'
     '<li>Search for the exact phrase inside the <a href="/library/">reading room</a> or <a href="/search/">Library Search</a>.</li>'
     '<li>Confirm the surrounding paragraph so a Father’s objection or rhetorical question is not mistaken for his conclusion.</li>'
     '<li>Cite the translator, edition, and chapter using our <a href="/cite/">citation tool</a> and verify source records in <a href="/credits/">Sources and credits</a>.</li>'
     '</ol>'
     '</section></div>')
def aquinas_eucharist_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · Summa Theologiae</div>'
     '<h1>St. Thomas Aquinas on the Eucharist: A Guided Summa Reading</h1>'
     '<p class="lede">A clear, mobile-friendly roadmap into St. Thomas Aquinas’s questions on the Real Presence and the Sacrament of the Eucharist.</p></div>'
     '<section class="panel policy">'
     '<p>In the Third Part of the <a href="/summa/">Summa Theologiae</a>, St. Thomas Aquinas turns from Christ’s life and Passion to the sacraments that communicate His grace. His treatise on the Eucharist is one of the clearest, most revered explanations of Catholic Eucharistic faith ever written.</p>'
     '<h2>Recommended reading order</h2>'
     '<ol>'
     '<li><strong><a href="/summa/3/q73/">III, q. 73: On the Sacrament of the Eucharist</a></strong> (the sacrament itself, its necessity, its unity, and why Christ instituted it).</li>'
     '<li><strong><a href="/summa/3/q75/">III, q. 75: On the Change of Bread and Wine into the Body and Blood of Christ</a></strong> (the heart of Aquinas’s teaching on the Real Presence and substantial change).</li>'
     '</ol>'
     '<h2>Read alongside the Early Church</h2>'
     '<ul>'
     '<li><a href="/work/apostolic-fathers/ch/07-ignatius-to-the-ephesians/">St. Ignatius of Antioch to the Ephesians</a> (early second-century witness to the Eucharist as the “medicine of immortality”).</li>'
     '<li><a href="/councils/">The 21 Ecumenical Councils</a> for the historic conciliar definitions on the sacraments and Real Presence.</li>'
     '<li><a href="/prayers/">Prayers and Devotions</a> and the <a href="/summa/">Summa Theologiae</a> index.</li>'
     '</ul>'
     '</section></div>')
def aquinas_natural_law_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · Summa Theologiae</div>'
     '<h1>St. Thomas Aquinas on Natural Law: A Guided Summa Reading</h1>'
     '<p class="lede">An approachable entry into St. Thomas Aquinas’s famous Treatise on Law in the Summa Theologiae, free to read on any phone or computer.</p></div>'
     '<section class="panel policy">'
     '<p>Aquinas defines law not as raw willpower, but as an ordinance of reason for the common good, promulgated by the one who has care of the community. Because every human being participates in God’s eternal wisdom through reason, Catholic moral thought begins with intelligibility rather than arbitrary rules.</p>'
     '<h2>Core questions to read first</h2>'
     '<ol>'
     '<li><strong><a href="/summa/1-2/q90/">I-II, q. 90: Of the Essence of Law</a></strong> (the four parts of Aquinas’s classic definition of law).</li>'
     '<li><strong><a href="/summa/1-2/q94/">I-II, q. 94: Of the Natural Law</a></strong> (how human reason grasps the first principles of practical action: good is to be done and pursued, and evil avoided).</li>'
     '</ol>'
     '<h2>Continue exploring</h2>'
     '<ul>'
     '<li><a href="/summa/1-2/q71/">I-II, q. 71: Vice and Sin Considered in Themselves</a> and <a href="/summa/1-2/q88/">I-II, q. 88: Venial and Mortal Sin</a>.</li>'
     '<li><a href="/timeline/">Timeline of Saints and Writers</a> and <a href="/library/">reading room</a>.</li>'
     '</ul>'
     '</section></div>')
def aquinas_prayer_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · Summa Theologiae</div>'
     '<h1>St. Thomas Aquinas on Prayer: A Guided Summa Reading</h1>'
     '<p class="lede">Why Catholics pray if God already knows everything, how Aquinas defines prayer as an act of reason and love, and where to read next.</p></div>'
     '<section class="panel policy">'
     '<p>When people ask why Christians pray to an all-knowing, unchanging God, St. Thomas Aquinas answers with remarkable calm: we do not pray to inform God or to bend His will, but to dispose ourselves rightly to receive what He has eternally willed to give through our prayers.</p>'
     '<h2>Start here</h2>'
     '<ul>'
     '<li><strong><a href="/summa/2-2/q83/">II-II, q. 83: Of Prayer</a></strong> (seventeen crisp articles on whether prayer is fitting, whether we should pray for specific things, perseverance, and the Our Father).</li>'
     '<li><strong><a href="/summa/1-2/q109/">I-II, q. 109: On the Necessity of Grace</a></strong> (why daily prayer depends on God’s help from start to finish).</li>'
     '</ul>'
     '<h2>Pair Aquinas with practical classics</h2>'
     '<ul>'
     '<li><a href="/work/introduction-to-the-devout-life/">Introduction to the Devout Life</a> by St. Francis de Sales.</li>'
     '<li><a href="/work/imitation-of-christ/">The Imitation of Christ</a> by Thomas a Kempis.</li>'
     '<li><a href="/prayers/">Prayers and Devotions</a> (traditional Catholic prayers with Latin toggles).</li>'
     '</ul>'
     '</section></div>')
def ocia_sin_grace_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · OCIA</div>'
     '<h1>OCIA Study Guide: Sin, Grace, Repentance, and Confession</h1>'
     '<p class="lede">A calm, source-grounded study sheet for Lenten OCIA sessions on sin, grace, and the Sacrament of Penance, ready to read on a phone or print for a parish class.</p><p class="guide-actions"><button type="button" class="btn ghost guide-print" onclick="window.print()">Print or save as PDF</button></p></div>'
     '<section class="panel policy">'
     '<p class="notice"><b>Free parish handout:</b> Use your browser’s Print command (File, Print, Save as PDF) to print clean copies for any OCIA class, small group, or personal review. Every reading linked below is free, ad-free, and requires no account.</p>'
     '<h2>1. What sin is (and is not)</h2>'
     '<p>In Catholic teaching, sin is not simply breaking an arbitrary rule. St. Augustine describes sin as a word, deed, or desire contrary to the eternal law, and St. Thomas Aquinas explains it as turning the heart away from God toward a smaller, created good in a disordered way (<a href="/summa/1-2/q71/">Summa Theologiae I-II, q. 71</a>). Every sin wounds our friendship with God, weakens interior freedom, and affects the Body of Christ.</p>'
     '<table><thead><tr><th>Kind of Sin</th><th>Conditions</th><th>Effect on the Soul</th></tr></thead><tbody>'
     '<tr><td><strong>Mortal sin</strong></td><td>All three at once: grave matter, full knowledge, and deliberate consent</td><td>Breaks friendship with God (sanctifying grace) and calls for sacramental Confession</td></tr>'
     '<tr><td><strong>Venial sin</strong></td><td>Lesser matter, or grave matter without full knowledge or deliberate consent</td><td>Wounds love and forms bad habits without destroying sanctifying grace; remitted by sorrow, prayer, Eucharist, and Confession</td></tr>'
     '</tbody></table>'
     '<h2>2. Grace: God’s remedy and gift</h2>'
     '<p>Catholic faith begins with <strong>grace</strong>, not self-improvement. Aquinas teaches that grace both heals a nature wounded by sin and elevates us to share in God’s divine life (<a href="/summa/1-2/q109/">I-II, q. 109</a> and <a href="/summa/1-2/q113/">I-II, q. 113</a>). Even the desire to repent begins with God’s grace moving our hearts first.</p>'
     '<h2>3. The three parts of Penance</h2>'
     '<ol>'
     '<li><strong>Contrition:</strong> genuine sorrow for sin and a firm purpose not to repeat it (<a href="/summa/supp/q1/">Supplement, q. 1</a>).</li>'
     '<li><strong>Confession:</strong> speaking our sins plainly and concretely to Christ through His priest, naming mortal sins in kind and approximate number (<a href="/summa/supp/q6/">Supplement, q. 6</a>).</li>'
     '<li><strong>Satisfaction:</strong> completing the penance given by the priest to begin repairing the disorder caused by sin.</li>'
     '</ol>'
     '<p>See also Aquinas’s overview of the sacrament in <a href="/summa/3/q84/">III, q. 84</a> and <a href="/summa/3/q90/">III, q. 90</a>. The Seal of Confession is absolute: a priest may never reveal anything heard in Confession for any reason (<a href="/summa/supp/q11/">Supplement, q. 11</a>).</p>'
     '<h2>4. Four classic primary-source readings</h2>'
     '<ul>'
     '<li><a href="/work/confessions/">Confessions</a> by St. Augustine: Book II (the pear tree) and Book VIII (conversion), showing how small disordered desires pull us from God and how grace breaks the stalemate.</li>'
     '<li><a href="/summa/1-2/q88/">Summa Theologiae I-II, q. 88</a> by St. Thomas Aquinas: clear distinctions between mortal and venial sin, alongside <a href="/summa/1-2/q109/">q. 109</a> (necessity of grace) and <a href="/summa/supp/q6/">Supplement, q. 6</a> (confession).</li>'
     '<li><a href="/work/introduction-to-the-devout-life/">Introduction to the Devout Life</a> by St. Francis de Sales: Part I on turning from sin gently and practically inside ordinary lay life.</li>'
     '<li><a href="/work/imitation-of-christ/">The Imitation of Christ</a> by Thomas a Kempis: Book I, short evening reflections on compunction and amendment.</li>'
     '</ul>'
     '<h2>5. Brief examination of conscience</h2>'
     '<ul>'
     '<li>Have I placed work, comfort, approval, money, or screens ahead of God, or neglected daily prayer and Sunday Mass?</li>'
     '<li>Have I used God’s name carelessly or spoken irreverently of sacred things?</li>'
     '<li>Have I failed in patience, honesty, forgiveness, or care toward family, friends, or coworkers?</li>'
     '<li>Have I held onto anger, gossip, envy, lust, or impurity in thought, speech, media, or action?</li>'
     '</ul>'
     '<h2>6. First Confession walkthrough</h2>'
     '<p class="small"><em>Note for unbaptized catechumens:</em> Baptism washes away all original and personal sin; you do not go to Confession before Baptism. Baptized candidates typically celebrate their first Confession during Lent before Easter.</p>'
     '<ol>'
     '<li>Enter behind the screen or face-to-face, make the Sign of the Cross, and say: “Bless me, Father, for I have sinned. It has been [time] since my last confession” (or “This is my first confession”).</li>'
     '<li>Name each sin plainly and honestly without excuses or long stories. If you forget a sin unintentionally, it is still forgiven.</li>'
     '<li>Listen to the priest’s counsel and receive your penance.</li>'
     '<li>Pray the Act of Contrition: “My God, I am sorry for my sins with all my heart. In choosing to do wrong and failing to do good, I have sinned against You whom I should love above all things. I firmly intend, with Your help, to do penance, to sin no more, and to avoid whatever leads me to sin. Our Savior Jesus Christ suffered and died for us. In His name, my God, have mercy. Amen.”</li>'
     '<li>Receive absolution, answer “Amen,” give thanks, and complete your penance promptly.</li>'
     '</ol>'
     '<h2>7. Small-group discussion questions</h2>'
     '<ol>'
     '<li>Where does modern culture shrink the word sin down to guilt feelings, or treat it as hopeless?</li>'
     '<li>St. Augustine prayed to be made good, “but not yet.” What makes us hesitate to surrender a stubborn habit?</li>'
     '<li>How does viewing grace as medicine rather than a scoreboard change how you approach Confession?</li>'
     '<li>Which part of Penance feels most reassuring, and which raises the most questions?</li>'
     '</ol>'
     '<p>Continue with the <a href="/guides/ocia-primary-source-starter-packet/">OCIA Primary-Source Reading Guide</a>, <a href="/prayers/">Prayers and Devotions</a>, and the <a href="/library/">reading room</a>.</p>'
     '</section></div>')
def ocia_starter_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · OCIA</div>'
     '<h1>OCIA Primary-Source Reading Guide</h1>'
     '<p class="lede">A four-stage, twelve-week roadmap into classic Catholic books, all free to read in your browser or download as EPUBs for an e-reader.</p><p class="guide-actions"><button type="button" class="btn ghost guide-print" onclick="window.print()">Print or save as PDF</button></p></div>'
     '<section class="panel policy">'
     '<p class="notice"><b>Start with ten minutes a day.</b> Entering the Church is not only learning summaries; it is meeting the saints, martyrs, and thinkers in their own voice. Every link below opens a free, ad-free page in Bibliotheca Catholica.</p>'
     '<table><thead><tr><th>Stage</th><th>Core Primary Sources</th><th>What You Will Discover</th></tr></thead><tbody>'
     '<tr><td><strong>Stage 1 (Weeks 1 to 3)</strong><br>Foundations</td><td><a href="/work/orthodoxy/">Orthodoxy</a> (Chesterton) or <a href="/work/apologia/">Apologia pro vita sua</a> (Newman)</td><td>Why Christian orthodoxy illuminates wonder, sanity, conscience, and conversion</td></tr>'
     '<tr><td><strong>Stage 2 (Weeks 4 to 6)</strong><br>Early Church</td><td><a href="/work/apostolic-fathers/">The Writings of the Apostolic Fathers</a>, including <a href="/work/apostolic-fathers/ch/07-ignatius-to-the-ephesians/">St. Ignatius to the Ephesians</a></td><td>Witnesses who knew the Apostles: the earliest testimony to the Eucharist, the bishop, and the Catholic Church</td></tr>'
     '<tr><td><strong>Stage 3 (Weeks 7 to 9)</strong><br>Sin, Grace, and Prayer</td><td><a href="/work/confessions/">Confessions</a> (Augustine), <a href="/work/introduction-to-the-devout-life/">Introduction to the Devout Life</a> (Francis de Sales), and <a href="/work/imitation-of-christ/">The Imitation of Christ</a> (Thomas a Kempis)</td><td>How grace heals a restless heart and how ordinary laypeople cultivate daily holiness</td></tr>'
     '<tr><td><strong>Stage 4 (Weeks 10 to 12)</strong><br>Councils and Depth</td><td><a href="/councils/">The 21 Ecumenical Councils</a>, <a href="/summa/">Summa Theologiae</a> selections, and <a href="/work/interior-castle/">The Interior Castle</a> (Teresa of Avila)</td><td>How the Church defined the truth about Christ, Aquinas’s clear questions and answers, and contemplative prayer</td></tr>'
     '</tbody></table>'
     '<h2>Preparing for Lenten and March OCIA classes</h2>'
     '<p>When your class covers sin, grace, and Confession, use our printable <a href="/guides/ocia-sin-grace-and-confession/">OCIA Study Guide: Sin, Grace, Repentance, and Confession</a>. For seasonal daily readings, see <a href="/reading/advent-2026/">Advent with the Fathers</a> and our <a href="/library/">reading room shelves</a>.</p>'
     '<h2>How to read anywhere and verify quotes</h2>'
     '<ul>'
     '<li>Open any hosted book on your phone from the <a href="/library/">reading room</a> and tap Aa for text size, spacing, or parallel Latin where available.</li>'
     '<li>Put public-domain books on a Kindle or Kobo using <a href="/guides/epub-on-your-device/">Read an EPUB on your device</a>.</li>'
     '<li>Check quotes found on social media or AI tools with <a href="/guides/verify-church-father-quotes-with-ai/">How to Verify Church Father Quotes with AI</a>.</li>'
     '</ul>'
     '</section></div>')
def homeschool_companion_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · Education</div>'
     '<h1>Classical Catholic Homeschool Reading Companion</h1>'
     '<p class="lede">A free primary-source index organizing classic Catholic texts commonly assigned in classical curricula such as Kolbe Academy, Mother of Divine Grace, Seton Home Study, and TAN Academy.</p><p class="guide-actions"><button type="button" class="btn ghost guide-print" onclick="window.print()">Print or save as PDF</button></p></div>'
     '<section class="panel policy">'
     '<p class="notice"><b>Independent companion:</b> Bibliotheca Catholica is not affiliated with or endorsed by any homeschool academy. This index simply pairs classic public-domain works with clean, ad-free browser editions, EPUBs, and reference tools.</p>'
     '<h2>Ancient and Patristic era</h2>'
     '<ul>'
     '<li><a href="/work/apostolic-fathers/">The Writings of the Apostolic Fathers</a>, including <a href="/author/ignatius-of-antioch/">St. Ignatius of Antioch</a> (<a href="/work/apostolic-fathers/ch/07-ignatius-to-the-ephesians/">Epistle to the Ephesians</a>).</li>'
     '<li><a href="/work/confessions/">Confessions</a> by St. Augustine of Hippo (with optional parallel Latin in the browser reader).</li>'
     '<li><a href="/councils/">The 21 Ecumenical Councils</a> for Nicaea, Ephesus, Chalcedon, and early Christological definitions.</li>'
     '</ul>'
     '<h2>Medieval and Scholastic era</h2>'
     '<ul>'
     '<li><a href="/summa/">Summa Theologiae</a> by St. Thomas Aquinas, indexed across all five parts (questions on God, virtue, law, sin in <a href="/summa/1-2/q71/">I-II, q. 71</a>, grace in <a href="/summa/1-2/q109/">I-II, q. 109</a>, and the sacraments).</li>'
     '<li><a href="/work/imitation-of-christ/">The Imitation of Christ</a> by Thomas a Kempis.</li>'
     '</ul>'
     '<h2>Early Modern spiritual classics and Counter-Reformation</h2>'
     '<ul>'
     '<li><a href="/work/interior-castle/">The Interior Castle</a> by St. Teresa of Avila.</li>'
     '<li><a href="/work/introduction-to-the-devout-life/">Introduction to the Devout Life</a> by St. Francis de Sales.</li>'
     '</ul>'
     '<h2>Modern apologetics and literature</h2>'
     '<ul>'
     '<li><a href="/work/orthodoxy/">Orthodoxy</a> by G. K. Chesterton.</li>'
     '<li><a href="/work/apologia/">Apologia pro vita sua</a> by St. John Henry Newman.</li>'
     '</ul>'
     '<h2>Helpful tools for parents and students</h2>'
     '<ul>'
     '<li>Browse writers chronologically on the <a href="/timeline/">Timeline of Saints and Writers</a>.</li>'
     '<li>Look up other editions in the <a href="/editions/">edition guides</a>, each with its rights badge on the work’s page.</li>'
     '<li>Generate citations and check provenance records with our <a href="/cite/">citation tool</a> and <a href="/credits/">Sources and credits</a>.</li>'
     '<li>Move EPUBs onto family e-readers with <a href="/guides/epub-on-your-device/">Read an EPUB on your device</a>.</li>'
     '</ul>'
     '</section></div>')
def church_fathers_order_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · Patristics</div>'
     '<h1>How to Read the Church Fathers: A Practical Primary-Source Order</h1>'
     '<p class="lede">Where to start reading the early Christian writers without getting lost in multi-volume anthologies, using free, mobile-friendly editions.</p></div>'
     '<section class="panel policy">'
     '<p>Trying to read the Ante-Nicene and Nicene Fathers cover to cover stops most readers inside the first week. A better path follows four clear steps from short apostolic letters to the great Doctors and Councils.</p>'
     '<h2>Step 1: Start with the Apostolic Fathers (AD 90 to 150)</h2>'
     '<p>Begin with the bishops who knew the Apostles personally. Their letters are short, direct, and vivid, showing the Eucharist, the bishop, and the Church right after the New Testament. Open <a href="/work/apostolic-fathers/">The Writings of the Apostolic Fathers</a>, and start with <a href="/work/apostolic-fathers/ch/07-ignatius-to-the-ephesians/">St. Ignatius of Antioch to the Ephesians</a> or browse his author page at <a href="/author/ignatius-of-antioch/">Ignatius of Antioch</a>.</p>'
     '<h2>Step 2: Read St. Augustine’s Confessions</h2>'
     '<p>Before tackling long doctrinal treatises, read <a href="/work/confessions/">Confessions</a>. It is simultaneously autobiography, prayer, and philosophy, and our browser reader includes a parallel Latin toggle for students who want to inspect the original wording.</p>'
     '<h2>Step 3: Anchor debates in the Ecumenical Councils</h2>'
     '<p>As you read later fourth- and fifth-century Fathers, keep <a href="/councils/">The 21 Ecumenical Councils</a> open beside you so the terms settled at Nicaea (325), Ephesus (431), and Chalcedon (451) stay clear in context.</p>'
     '<h2>Step 4: Read alongside the liturgical year and Aquinas</h2>'
     '<ul>'
     '<li>Pair short patristic readings with the seasons through <a href="/reading/advent-2026/">Advent with the Fathers</a> and our <a href="/library/">reading room shelves</a>.</li>'
     '<li>Trace how medieval theology synthesizes the Fathers in the <a href="/summa/">Summa Theologiae</a>.</li>'
     '<li>Always verify viral or AI-generated quotes against the hosted text using <a href="/guides/verify-church-father-quotes-with-ai/">How to Verify Church Father Quotes with AI</a>.</li>'
     '</ul>'
     '<p>Explore more authors and editions in the <a href="/library/">reading room</a>, on the <a href="/timeline/">Timeline</a>, and in the <a href="/editions/">edition guides</a>.</p>'
     '</section></div>')

def eucharist_early_church_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · Patristics</div>'
     '<h1>The Eucharist in the Early Church: Church Fathers, Councils, and Aquinas</h1>'
     '<p class="lede">From the first-century Apostolic Fathers to St. Thomas Aquinas and the Council of Trent, Catholic primary sources consistently treat the Eucharist as the real Body and Blood of Christ. This hub links directly to verified, free public-domain texts on the Real Presence, Eucharistic worship, and the sacrifice of the Mass.</p></div>'
     '<section class="guide-section">'
     '<h2>1. Apostolic and Early Patristic Witness</h2>'
     '<ul>'
     '<li><a href="/work/apostolic-fathers/">The Writings of the Apostolic Fathers</a>: Read <a href="/author/ignatius-of-antioch/">St. Ignatius of Antioch</a> (Epistle to the Smyrnaeans, ch. 6 to 7; Ephesians, ch. 20) and the Didache on the early Christian Eucharist and the unity of the Church around the bishop.</li>'
     '<li><a href="/work/irenaeus-against-heresies/">Against Heresies</a> by <a href="/author/irenaeus-of-lyons/">St. Irenaeus of Lyons</a>: Book IV, ch. 18 and Book V, ch. 2 present the Eucharist as a true sacrifice and link it directly to the resurrection of the body.</li>'
     '<li><a href="/work/city-of-god/">The City of God</a> by <a href="/author/augustine-of-hippo/">St. Augustine of Hippo</a>: Book X discusses the sacrifice of Christ and the Church in the Eucharist.</li>'
     '<li><a href="/work/on-the-priesthood/">On the Priesthood</a> by <a href="/author/john-chrysostom/">St. John Chrysostom</a>: Book III reflects with awe on the priest’s ministry at the Eucharistic altar.</li>'
     '</ul>'
     '<h2>2. Conciliar Definitions and Catechism</h2>'
     '<ul>'
     '<li><a href="/work/council-of-trent/">Canons and Decrees of the Council of Trent</a>: Session XIII defines the Real Presence and transubstantiation; Session XXII teaches on the sacrifice of the Mass.</li>'
     '<li><a href="/work/catechism-of-the-council-of-trent/">The Catechism of the Council of Trent</a>: Provides a clear pastoral exposition of the sacrament of the Eucharist, its institution, effects, and proper reception.</li>'
     '<li><a href="/councils/">Ecumenical Councils Hub</a>: Browse all 21 ecumenical councils chronologically, linking to hosted decrees where available.</li>'
     '</ul>'
     '<h2>3. Aquinas and Gospel Commentaries</h2>'
     '<ul>'
     '<li><a href="/summa/3/q73/">Summa Theologiae III, q. 73</a> and <a href="/summa/3/q75/">q. 75</a> by <a href="/author/thomas-aquinas/">St. Thomas Aquinas</a>: Explore the institution, necessity, and substantial change of the bread and wine.</li>'
     '<li><a href="/guides/aquinas-on-the-eucharist/">St. Thomas Aquinas on the Eucharist: A Guided Summa Reading</a>: Our step-by-step guide through III, q. 73 and q. 75.</li>'
     '<li><a href="/work/catena-aurea-john-part-1/">Catena Aurea on St. John (Part I)</a>: Patristic commentary gathered by Aquinas on John 6 and the Bread of Life discourse.</li>'
     '</ul>'
     '<h2>Continue Reading</h2>'
     '<ul>'
     '<li><a href="/guides/church-fathers-reading-order/">How to Read the Church Fathers: A Practical Primary-Source Order</a></li>'
     '<li><a href="/guides/verify-church-father-quotes-with-ai/">How to Verify Church Father Quotes with AI</a></li>'
     '</ul>'
     '</section></div>')

def baptism_church_fathers_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · Patristics</div>'
     '<h1>Baptism in the Church Fathers: Primary Texts on Regeneration and Grace</h1>'
     '<p class="lede">Early Christian writers viewed baptism as the sacrament of spiritual rebirth, entry into the Church, and the forgiveness of sins. This topic hub connects you directly to free public-domain texts from the Apostolic Fathers, St. Augustine, St. Thomas Aquinas, and the Council of Trent on baptismal grace and practice.</p></div>'
     '<section class="guide-section">'
     '<h2>1. Early Patristic Witness</h2>'
     '<ul>'
     '<li><a href="/work/apostolic-fathers/">The Writings of the Apostolic Fathers</a>: Includes the Didache (ch. 7) on baptismal form and preparation, plus the Epistle of Barnabas and the Shepherd of Hermas on cleansing from sin.</li>'
     '<li><a href="/work/irenaeus-against-heresies/">Against Heresies</a> by <a href="/author/irenaeus-of-lyons/">St. Irenaeus of Lyons</a>: Book I, ch. 21 and Book II, ch. 22 witness to baptism as regeneration and the inclusion of infants and children in the saving work of Christ.</li>'
     '<li><a href="/work/confessions/">Confessions</a> by <a href="/author/augustine-of-hippo/">St. Augustine of Hippo</a>: Book I recounts his childhood illness and deferred baptism, while Book IX narrates his own baptism at Milan by St. Ambrose.</li>'
     '<li><a href="/work/on-christian-doctrine/">On Christian Doctrine</a> by <a href="/author/augustine-of-hippo/">St. Augustine of Hippo</a>: Explains sacramental signs in the context of Christian teaching and Scripture.</li>'
     '</ul>'
     '<h2>2. Conciliar and Catechetical Sources</h2>'
     '<ul>'
     '<li><a href="/work/seven-ecumenical-councils/">The Seven Ecumenical Councils</a>: Contains the Nicene-Constantinopolitan Creed confessing “one baptism for the remission of sins” and related early disciplinary canons.</li>'
     '<li><a href="/work/council-of-trent/">Canons and Decrees of the Council of Trent</a>: Session VII sets forth the Church’s canons on the sacraments in general and baptism in particular.</li>'
     '<li><a href="/work/catechism-of-the-council-of-trent/">The Catechism of the Council of Trent</a>: Offers detailed instruction on the matter, form, minister, and effects of baptism.</li>'
     '</ul>'
     '<h2>3. Aquinas on Baptism</h2>'
     '<ul>'
     '<li><a href="/summa/3/q66/">Summa Theologiae III, q. 66</a>: The sacrament of baptism itself, including water, Trinitarian form, and necessity.</li>'
     '<li><a href="/summa/3/q68/">Summa Theologiae III, q. 68</a>: Those who receive baptism, including the question of infant baptism and baptism of desire.</li>'
     '<li><a href="/summa/3/q69/">Summa Theologiae III, q. 69</a>: The effects of baptism, including the remission of sin and incorporation into Christ.</li>'
     '</ul>'
     '<h2>Continue Reading</h2>'
     '<ul>'
     '<li><a href="/guides/ocia-sin-grace-and-confession/">OCIA Study Guide: Sin, Grace, Repentance, and Confession</a></li>'
     '<li><a href="/guides/ocia-primary-source-starter-packet/">OCIA Primary-Source Reading Guide</a></li>'
     '</ul>'
     '</section></div>')

def mary_early_church_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · Patristics</div>'
     '<h1>Mary in the Early Church: Theotokos, Virginity, and Patristic Witness</h1>'
     '<p class="lede">Catholic devotion and doctrine concerning Mary rest on early Patristic typology of the New Eve, the Christological confession of Mary as Theotokos (Mother of God) at Ephesus, and centuries of reflection by Doctors of the Church. Explore verified public-domain primary texts on Marian doctrine below.</p></div>'
     '<section class="guide-section">'
     '<h2>1. Early Fathers: The New Eve and the Incarnation</h2>'
     '<ul>'
     '<li><a href="/work/apostolic-fathers/">The Writings of the Apostolic Fathers</a>: <a href="/author/ignatius-of-antioch/">St. Ignatius of Antioch</a> (Ephesians, ch. 18 to 19) explicitly names Mary in confessing the virginal conception and true birth of Jesus Christ.</li>'
     '<li><a href="/work/irenaeus-against-heresies/">Against Heresies</a> by <a href="/author/irenaeus-of-lyons/">St. Irenaeus of Lyons</a>: Book III, ch. 22 and Book V, ch. 19 present the famous parallel contrasting Eve’s disobedience with Mary’s obedient “fiat” as the untying of the knot.</li>'
     '<li><a href="/work/city-of-god/">The City of God</a> by <a href="/author/augustine-of-hippo/">St. Augustine of Hippo</a>: Reflects on the virgin birth within salvation history and the fulfilment of prophecy.</li>'
     '</ul>'
     '<h2>2. Ephesus and the Title Theotokos</h2>'
     '<ul>'
     '<li><a href="/work/seven-ecumenical-councils/">The Seven Ecumenical Councils</a>: Read the acts and dogmatic letters of the Third Ecumenical Council (Ephesus, 431) and Chalcedon (451), affirming that Mary is truly Mother of God because her Son is one divine Person in two natures.</li>'
     '<li><a href="/councils/">Ecumenical Councils Hub</a>: Survey the historical context from Nicaea (325) through Constantinople II (553) and beyond.</li>'
     '</ul>'
     '<h2>3. Aquinas, Newman, and St. Alphonsus</h2>'
     '<ul>'
     '<li><a href="/summa/3/q27/">Summa Theologiae III, q. 27</a> and <a href="/summa/3/q28/">q. 28</a>: <a href="/author/thomas-aquinas/">St. Thomas Aquinas</a> examines the sanctification and perpetual virginity of the Mother of God, followed by Christ’s birth in <a href="/summa/3/q35/">q. 35</a>.</li>'
     '<li><a href="/work/development-doctrine/">An Essay on the Development of Christian Doctrine</a> by <a href="/author/john-henry-newman/">St. John Henry Newman</a>: Explores how early Patristic seeds of Christology and Marian reverence matured coherently in Church teaching.</li>'
     '<li><a href="/work/glories-of-mary/">The Glories of Mary</a> by <a href="/author/alphonsus-liguori/">St. Alphonsus Liguori</a>: A classic devotional treatise drawing heavily on Patristic and medieval sermons.</li>'
     '</ul>'
     '<h2>Continue Reading</h2>'
     '<ul>'
     '<li><a href="/guides/church-fathers-reading-order/">How to Read the Church Fathers: A Practical Primary-Source Order</a></li>'
     '<li><a href="/guides/verify-church-father-quotes-with-ai/">How to Verify Church Father Quotes with AI</a></li>'
     '</ul>'
     '</section></div>')

def papacy_succession_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · Patristics</div>'
     '<h1>The Papacy and Apostolic Succession in the Early Church</h1>'
     '<p class="lede">From the late first century, Christian bishops looked to apostolic succession and the church at Rome as concrete safeguards of authentic teaching and visible unity. This guide links directly to free primary texts from Clement of Rome, Ignatius of Antioch, Irenaeus, the Ecumenical Councils, and Vatican I.</p></div>'
     '<section class="guide-section">'
     '<h2>1. Apostolic Fathers and Early Succession Lists</h2>'
     '<ul>'
     '<li><a href="/work/apostolic-fathers/">The Writings of the Apostolic Fathers</a>: Read <a href="/author/clement-of-rome/">St. Clement of Rome</a> (First Epistle to the Corinthians, ch. 42 to 44) on the apostles appointing successors, and <a href="/author/ignatius-of-antioch/">St. Ignatius of Antioch</a> (Romans, greeting) addressing the Roman church as presiding in love.</li>'
     '<li><a href="/work/irenaeus-against-heresies/">Against Heresies</a> by <a href="/author/irenaeus-of-lyons/">St. Irenaeus of Lyons</a>: Book III, ch. 3 lists the bishops of Rome from Peter and Paul down to his own day as the benchmark for apostolic faith against Gnostic innovation.</li>'
     '<li><a href="/work/dialogues-of-saint-gregory/">The Dialogues of Saint Gregory</a> by <a href="/author/gregory-the-great/">St. Gregory the Great</a>: Sixth-century pastoral witness from the Bishop of Rome on sanctity, church life, and doctrine.</li>'
     '</ul>'
     '<h2>2. Councils and Papal Definitions</h2>'
     '<ul>'
     '<li><a href="/work/seven-ecumenical-councils/">The Seven Ecumenical Councils</a>: Includes the Tome of Pope St. Leo the Great at Chalcedon (451), the decrees of Constantinople III (680 to 681), and Nicaea II (787) showing Rome’s role in resolving doctrinal disputes.</li>'
     '<li><a href="/work/dogmatic-constitutions-of-the-first-vatican-council/">The Dogmatic Constitutions of the First Vatican Council</a>: Read <em>Pastor Aeternus</em> (1870) on the primacy and infallibility of the Roman Pontiff.</li>'
     '<li><a href="/work/great-encyclical-letters-leo-xiii/">The Great Encyclical Letters of Pope Leo XIII</a>: Nineteenth-century teaching on the unity of the Church, Scripture, and Christian society.</li>'
     '</ul>'
     '<h2>3. Historical Development and Faith</h2>'
     '<ul>'
     '<li><a href="/work/development-doctrine/">An Essay on the Development of Christian Doctrine</a> by <a href="/author/john-henry-newman/">St. John Henry Newman</a>: Traces the continuity of the early episcopate and Roman primacy across the first centuries.</li>'
     '<li><a href="/summa/2-2/q1/">Summa Theologiae II-II, q. 1</a>: <a href="/author/thomas-aquinas/">St. Thomas Aquinas</a> discusses the role of the Supreme Pontiff in drawing up and guarding the articles of faith.</li>'
     '</ul>'
     '<h2>Continue Reading</h2>'
     '<ul>'
     '<li><a href="/guides/eucharist-in-the-early-church/">The Eucharist in the Early Church</a></li>'
     '<li><a href="/guides/scripture-and-tradition/">Scripture and Tradition in the Church Fathers and Councils</a></li>'
     '</ul>'
     '</section></div>')

def scripture_tradition_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · Patristics</div>'
     '<h1>Scripture and Tradition in the Church Fathers and Councils</h1>'
     '<p class="lede">For the Early Church Fathers, sacred Scripture was never read in isolation from the living rule of faith handed down through the apostles and discerned by the Church. This hub links directly to primary texts by Irenaeus, Jerome, Augustine, Aquinas, and the Councils of Trent and Vatican I.</p></div>'
     '<section class="guide-section">'
     '<h2>1. Early Fathers on the Rule of Faith and Interpretation</h2>'
     '<ul>'
     '<li><a href="/work/irenaeus-against-heresies/">Against Heresies</a> by <a href="/author/irenaeus-of-lyons/">St. Irenaeus of Lyons</a>: Books I to III appeal to the apostolic rule of truth and the canon of the four Gospels as a unified defense against private misinterpretation.</li>'
     '<li><a href="/work/on-christian-doctrine/">On Christian Doctrine</a> by <a href="/author/augustine-of-hippo/">St. Augustine of Hippo</a>: Augustine’s foundational treatise on interpreting Scripture, distinguishing literal and figurative senses, and reading every passage in the light of charity and the Church’s rule of faith.</li>'
     '<li><a href="/work/jerome-isaiah-prologue/">Commentary on Isaiah, Prologue</a> by <a href="/author/jerome/">St. Jerome</a>: Includes the classic maxim “ignorance of the Scriptures is ignorance of Christ” in parallel Latin and English.</li>'
     '</ul>'
     '<h2>2. Conciliar Decrees on Scripture and Tradition</h2>'
     '<ul>'
     '<li><a href="/work/council-of-trent/">Canons and Decrees of the Council of Trent</a>: Session IV defines the canon of sacred Scripture and affirms that the Gospel is handed down in both written books and unwritten apostolic traditions.</li>'
     '<li><a href="/work/dogmatic-constitutions-of-the-first-vatican-council/">The Dogmatic Constitutions of the First Vatican Council</a>: Read <em>Dei Filius</em> (1870) on divine revelation, Scripture, faith, and reason.</li>'
     '<li><a href="/councils/">Ecumenical Councils Hub</a>: Chronological index to all 21 ecumenical councils.</li>'
     '</ul>'
     '<h2>3. Aquinas on Sacred Doctrine and the Fathers</h2>'
     '<ul>'
     '<li><a href="/summa/1/q1/">Summa Theologiae I, q. 1</a>: <a href="/author/thomas-aquinas/">St. Thomas Aquinas</a> opens the Summa by explaining sacred doctrine, the authority of Scripture, and the multiple senses of the biblical text.</li>'
     '<li><a href="/work/catena-aurea-luke/">Catena Aurea on St. Luke (Part I)</a> and <a href="/work/catena-aurea-john-part-2/">St. John (Part II)</a>: Verse-by-verse Patristic commentaries showing how the Fathers read the Gospels together.</li>'
     '<li><a href="/summa/2-2/q11/">Summa Theologiae II-II, q. 11</a>: Clarifies how the Church guards the deposit of faith from heresy.</li>'
     '</ul>'
     '<h2>Continue Reading</h2>'
     '<ul>'
     '<li><a href="/guides/church-fathers-reading-order/">How to Read the Church Fathers: A Practical Primary-Source Order</a></li>'
     '<li><a href="/guides/misattributed-st-augustine-quotes/">Did St. Augustine Really Say That? Checking Famous Quotes Against Primary Texts</a></li>'
     '</ul>'
     '</section></div>')

def verified_edition_standard_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · Verification</div>'
     '<h1>The Verified Edition Standard: What We Check in Our Editions</h1>'
     '<p class="lede">Every hosted edition is held to recorded checks before publication: an edition-specific US public-domain rights basis, a named printing, a published SHA-256 checksum, and a provenance record. Texts we transcribe ourselves also get a read score. The checks are not the same for every edition, and none of them is a proofreading.</p></div>'
     '<section class="guide-section">'
     '<h2>1. Public-Domain Rights Check</h2>'
     '<p>We never host a text because it appears on another website. Each edition carries its own recorded rights basis: first published in the United States in '+pd_year_copy()+' or earlier (the threshold moves each January 1), or supported by explicit written evidence of no copyright renewal, a defective notice, an open license, or permission. When we cannot confirm a book’s rights, we do not host it. Read our <a href="/rights/">Rights badges and rules</a> and <a href="/policy/">Fidelity and Editorial Policy</a>.</p>'
     '<h2>2. The Read Score for Texts We Transcribe</h2>'
     '<p>For an edition we transcribe from a page scan, OCR engines read the pages and the text must reach a read score of 99.5% to be hosted. The score is the share of words that are known words, or that were checked against the page image. Misreadings are corrected against the page image and recorded in the edition’s source record, and a local vision model may propose readings from page crops that are kept only if the image shows them. A sample of the kept readings is then spot-checked. Some passages cannot be settled from the scan, and those carry an editor’s footnote saying so.</p>'
     '<p>The score is a floor, not a proofreading: it cannot see a misreading that spells another real word. Editions that Bibliotheca Catholica prepared from another text, such as a Project Gutenberg file, have no read score. Where their credit says “checked against” a printing, the text was compared word by word with a dated scan of that printing and agreed at 95% or better. Machine-assisted translations are labelled as drafts that no person has reviewed.</p>'
     '<h2>3. SHA-256 Checksums and Provenance Records</h2>'
     '<p>Every hosted edition publishes its SHA-256 checksum, source URL, translator credits, and rights basis on the <a href="/credits/">Sources and credits</a> page, inside the reader colophon, and as machine-readable provenance JSON under <code>https://texts.bibliothecacatholica.com/provenance/</code>. If a byte ever changes, the checksum catches it immediately.</p>'
     '<h2>4. Open Bibliographic Data (CC0)</h2>'
     '<p>Our catalog metadata, author links, and verification records are released under CC0 1.0 on the <a href="/data/">Open Data hub</a> so scholars, developers, parishes, and AI search engines can cite stable URLs and audit every edition independently.</p>'
     '<h2>Continue Reading</h2>'
     '<ul>'
     '<li><a href="/credits/">Sources and credits (every hosted edition and checksum)</a></li>'
     '<li><a href="/guides/verify-church-father-quotes-with-ai/">How to Verify Church Father Quotes with AI</a></li>'
     '<li><a href="/data/">Open Data (CC0 1.0)</a></li>'
     '</ul>'
     '</section></div>')

def misattributed_aquinas_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · Verification</div>'
     '<h1>Did St. Thomas Aquinas Really Say That? Checking Famous Quotes Against the Summa</h1>'
     '<p class="lede">Many viral quotes attributed to St. Thomas Aquinas online are modern paraphrases, loose summaries, or lines he never wrote. This audit checks three widely shared Aquinas quotes against our verified public-domain edition of the Summa Theologiae and explains how to cite the exact question and article.</p></div>'
     '<section class="guide-section">'
     '<h2>1. “To one who has faith, no explanation is necessary...”</h2>'
     '<p><strong>Verdict: Misattributed paraphrase.</strong> This sentence does not appear in the <em>Summa Theologiae</em> or Aquinas’s major treatises. Aquinas did not dismiss rational inquiry for believers; on the contrary, he opens the Summa by defending sacred doctrine as a true science that engages reason (<a href="/summa/1/q1/">Summa Theologiae I, q. 1</a>) and harmonizes faith and reason throughout <a href="/summa/2-2/q1/">II-II, q. 1</a>.</p>'
     '<h2>2. “Beware the man of a single book.” (<em>Timeo hominem unius libri</em>)</h2>'
     '<p><strong>Verdict: Unverified later attribution.</strong> Although widely credited to Aquinas, this Latin aphorism has not been found in his authentic surviving works. It is first attached to him in the 17th century (by the English bishop Jeremy Taylor, who gave no source). It reflects a later reputation for Aquinas’s deep mastery of Aristotle and Scripture, not a verbatim citation you should attribute to a specific Summa article.</p>'
     '<h2>3. “Three things are necessary for the salvation of man...”</h2>'
     '<p><strong>Verdict: Close to his words, but from a different work.</strong> The summary (“to know what he ought to believe, to know what he ought to desire, and to know what he ought to do”) is a faithful paraphrase of the opening line of the prologue to Aquinas’s Lenten sermons on the Ten Commandments and the two precepts of charity (<em>Collationes in decem praeceptis</em>, c. 1273), where he goes on to say the three kinds of knowledge are taught by the Creed, the Our Father, and the Law. Modern memes frequently drop the context or cite the wrong work.</p>'
     '<h2>How to Verify Any Aquinas Quote</h2>'
     '<ul>'
     '<li>Check the exact question and article directly in our <a href="/summa/">Summa Theologiae index</a> or on the <a href="/work/summa-theologiae/">work page</a>.</li>'
     '<li>Compare Gospel citations in the <a href="/work/catena-aurea-luke/">Catena Aurea on St. Luke</a> and <a href="/work/catena-aurea-john-part-1/">St. John (Part I)</a>.</li>'
     '<li>Follow our <a href="/guides/verify-church-father-quotes-with-ai/">quote-verification workflow</a> and always demand a book, question, and article number before sharing.</li>'
     '</ul>'
     '<h2>Continue Reading</h2>'
     '<ul>'
     '<li><a href="/guides/misattributed-st-augustine-quotes/">Did St. Augustine Really Say That?</a></li>'
     '<li><a href="/guides/aquinas-on-the-eucharist/">St. Thomas Aquinas on the Eucharist</a></li>'
     '<li><a href="/guides/aquinas-on-prayer/">St. Thomas Aquinas on Prayer</a></li>'
     '</ul>'
     '</section></div>')

def misattributed_chesterton_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · Verification</div>'
     '<h1>Did G. K. Chesterton Really Say That? Checking Famous Quotes Against Primary Texts</h1>'
     '<p class="lede">G. K. Chesterton is one of the most misquoted Catholic writers on social media, often credited with crisp one-liners he paraphrased, reworked, or never wrote. This verification guide checks three famous Chesterton attributions directly against our hosted public-domain editions of his books.</p></div>'
     '<section class="guide-section">'
     '<h2>1. “When men choose not to believe in God, they do not thereafter believe in nothing...”</h2>'
     '<p><strong>Verdict: Unverified attribution.</strong> This famous sentence (“they then become capable of believing in anything”) is commonly credited to Chesterton, yet it does not appear verbatim in his major books such as <a href="/work/orthodoxy/">Orthodoxy</a> or <a href="/work/heretics/">Heretics</a>. It appears to be a later summary distilled from a similar line by Belgian writer Émile Cammaerts in his 1937 biography of Chesterton.</p>'
     '<h2>2. “Christianity has not been tried and found wanting...”</h2>'
     '<p><strong>Verdict: Authentic, from <em>What’s Wrong with the World</em>.</strong> The genuine line reads: “The Christian ideal has not been tried and found wanting. It has been found difficult; and left untried.” You can verify it directly in our hosted edition of <a href="/work/whats-wrong-world/">What’s Wrong with the World</a> (Part I, Chapter V).</p>'
     '<h2>3. “Fairy tales do not tell children the dragons exist...”</h2>'
     '<p><strong>Verdict: Authentic paraphrase of <em>Tremendous Trifles</em>.</strong> The exact phrasing often shared online slightly condenses Chesterton’s essay “The Red Angel” in <em>Tremendous Trifles</em> (1909), where he writes that fairy tales do not give the child the idea of the bogey, but give the child the first clear idea of the possible defeat of the bogey. Compare Chesterton’s full argument in <a href="/work/orthodoxy/">Orthodoxy</a> and <a href="/work/everlasting-man/">The Everlasting Man</a>.</p>'
     '<h2>Browse Verified Chesterton Editions</h2>'
     '<ul>'
     '<li><a href="/author/g-k-chesterton/">G. K. Chesterton author page</a> (hosted books, dates, and sources)</li>'
     '<li><a href="/work/orthodoxy/">Orthodoxy</a> (free online and EPUB)</li>'
     '<li><a href="/work/whats-wrong-world/">What’s Wrong with the World</a> (free online)</li>'
     '<li><a href="/work/everlasting-man/">The Everlasting Man</a> (free online and EPUB)</li>'
     '</ul>'
     '</section></div>')

def misattributed_francis_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · Verification</div>'
     '<h1>Did St. Francis of Assisi Really Say That? Checking the Peace Prayer and Famous Quotes</h1>'
     '<p class="lede">Two of the most beloved quotations linked to St. Francis of Assisi, the “Peace Prayer” and “Preach the Gospel at all times,” do not come from his surviving medieval writings. This guide records their real historical status and points you to authentic Franciscan primary sources hosted free online.</p></div>'
     '<section class="guide-section">'
     '<h2>1. “Lord, make me an instrument of your peace...” (The Prayer of St. Francis)</h2>'
     '<p><strong>Verdict: Not written by St. Francis.</strong> The prayer is deeply Catholic and spiritually rich, but it first appeared anonymously in French in 1912 in the devotional magazine <em>La Clochette</em>, seven centuries after St. Francis’s death. It was attributed to him only later, and by the 1920s the attribution was common.</p>'
     '<h2>2. “Preach the Gospel at all times; if necessary, use words.”</h2>'
     '<p><strong>Verdict: Not in St. Francis’s writings.</strong> We have found no medieval source that attributes this exact sentence to St. Francis. It is a modern paraphrase inspired by Chapter XVII of the <em>Earlier Rule</em> (1221), where St. Francis urges the friars to preach by their deeds and example while still honoring the spoken proclamation of the Gospel.</p>'
     '<h2>Where to Read Authentic Franciscan Sources</h2>'
     '<ul>'
     '<li><a href="/work/mirror-of-perfection/">The Mirror of Perfection</a> (ascribed to Brother Leo of Assisi): Early companion memoir of St. Francis’s life and sayings, hosted free online.</li>'
     '<li><a href="/work/chesterton-francis/">Saint Francis of Assisi</a> by <a href="/author/g-k-chesterton/">G. K. Chesterton</a>: A classic 1923 biography free to read online.</li>'
     '<li><a href="/guides/verify-church-father-quotes-with-ai/">How to Verify Church Father Quotes with AI</a>: Step-by-step workflow for checking viral religious quotes.</li>'
     '</ul>'
     '</section></div>')

def confession_penance_early_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · Apologetics</div>'
     '<h1>Confession and Penance in the Early Church: Fathers, Councils, and Aquinas</h1>'
     '<p class="lede">From the first-century Apostolic Fathers through St. John Chrysostom, St. Thomas Aquinas, and the Council of Trent, Catholic primary sources treat confession of sins and priestly absolution as Christ’s gift for restoring baptismal grace. This hub links directly to verified public-domain texts on penance and reconciliation.</p></div>'
     '<section class="guide-section">'
     '<h2>1. Early Patristic Witness</h2>'
     '<ul>'
     '<li><a href="/work/apostolic-fathers/">The Writings of the Apostolic Fathers</a>: Read the Didache (ch. 4 and 14) on confessing transgressions before breaking bread, and <a href="/author/ignatius-of-antioch/">St. Ignatius of Antioch</a> (Philadelphians, ch. 8) on forgiveness for all who repent in union with the bishop.</li>'
     '<li><a href="/work/on-the-priesthood/">On the Priesthood</a> by <a href="/author/john-chrysostom/">St. John Chrysostom</a>: Book III speaks directly of the authority Christ entrusted to priests to remit sins and heal the soul.</li>'
     '<li><a href="/work/confessions/">Confessions</a> by <a href="/author/augustine-of-hippo/">St. Augustine of Hippo</a>: A classic personal model of honest confession, contrition, and reliance on God’s mercy.</li>'
     '</ul>'
     '<h2>2. Conciliar Teaching and Catechism</h2>'
     '<ul>'
     '<li><a href="/work/council-of-trent/">Canons and Decrees of the Council of Trent</a>: Session XIV sets out the Church’s teaching on the sacrament of Penance, contrition, confession, satisfaction, and absolution.</li>'
     '<li><a href="/work/catechism-of-the-council-of-trent/">The Catechism of the Council of Trent</a>: Clear pastoral instruction on how to make a good confession and examine one’s conscience.</li>'
     '</ul>'
     '<h2>3. Aquinas on Penance</h2>'
     '<ul>'
     '<li><a href="/summa/3/q84/">Summa Theologiae III, q. 84</a>: Explains why Penance is a true sacrament instituted by Christ for sins committed after baptism.</li>'
     '<li><a href="/summa/3/q86/">Summa Theologiae III, q. 86</a>: Examines the effect of Penance in forgiving mortal sin and restoring grace.</li>'
     '</ul>'
     '<h2>Continue Reading</h2>'
     '<ul>'
     '<li><a href="/guides/ocia-sin-grace-and-confession/">OCIA Study Guide: Sin, Grace, Repentance, and Confession</a></li>'
     '<li><a href="/guides/baptism-in-the-church-fathers/">Baptism in the Church Fathers</a></li>'
     '</ul>'
     '</section></div>')

def purgatory_praying_dead_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · Apologetics</div>'
     '<h1>Purgatory and Praying for the Dead in the Church Fathers</h1>'
     '<p class="lede">Early Christians prayed at the altar for their departed loved ones in the hope of God’s purifying mercy. This topic hub connects you directly to verified public-domain passages from St. Augustine, St. Gregory the Great, St. Thomas Aquinas, and the Council of Trent on purgatory and prayer for the dead.</p></div>'
     '<section class="guide-section">'
     '<h2>1. Patristic Witness</h2>'
     '<ul>'
     '<li><a href="/work/confessions/">Confessions</a> by <a href="/author/augustine-of-hippo/">St. Augustine of Hippo</a>: In Book IX, ch. 11 to 13, St. Monica asks Augustine to remember her at the altar of the Lord, and Augustine pours out prayers for her soul after her death.</li>'
     '<li><a href="/work/city-of-god/">The City of God</a> by <a href="/author/augustine-of-hippo/">St. Augustine of Hippo</a>: Book XXI, ch. 13 and 24 discuss purifying pains after death and why the Church prays for some of the faithful departed.</li>'
     '<li><a href="/work/dialogues-of-saint-gregory/">The Dialogues of Saint Gregory</a> by <a href="/author/gregory-the-great/">St. Gregory the Great</a>: Book IV reflects on the cleansing fire after death and the offering of the Mass for departed souls.</li>'
     '</ul>'
     '<h2>2. Councils and Scholastic Synthesis</h2>'
     '<ul>'
     '<li><a href="/work/council-of-trent/">Canons and Decrees of the Council of Trent</a>: Session XXV issues the concise Decree on Purgatory affirming that there is a purgatory and that the souls detained there are helped by the prayers of the faithful, especially the sacrifice of the Mass.</li>'
     '<li><a href="/summa/supp/q71/">Summa Theologiae, Supplement q. 71</a>: <a href="/author/thomas-aquinas/">St. Thomas Aquinas</a> carefully explains how prayers, alms, and Masses assist the souls of the faithful departed.</li>'
     '<li><a href="/councils/">Ecumenical Councils Hub</a>: Survey the doctrinal timeline of all 21 ecumenical councils.</li>'
     '</ul>'
     '<h2>Continue Reading</h2>'
     '<ul>'
     '<li><a href="/guides/intercession-of-the-saints-in-the-early-church/">The Intercession of the Saints in the Early Church</a></li>'
     '<li><a href="/guides/eucharist-in-the-early-church/">The Eucharist in the Early Church</a></li>'
     '</ul>'
     '</section></div>')

def faith_works_grace_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · Apologetics</div>'
     '<h1>Faith, Works, and Grace: Augustine, Aquinas, and the Council of Trent</h1>'
     '<p class="lede">Catholic teaching holds that salvation is wholly a free gift of God’s grace, never earned by unaided human effort, yet genuine faith works through love in cooperation with grace. Read the primary texts from St. Augustine, St. Thomas Aquinas, and the Council of Trent on justification below.</p></div>'
     '<section class="guide-section">'
     '<h2>1. St. Augustine on Grace and Healing</h2>'
     '<ul>'
     '<li><a href="/work/confessions/">Confessions</a> by <a href="/author/augustine-of-hippo/">St. Augustine of Hippo</a>: Book X contains the classic prayer, “Give what You command, and command what You will,” framing Christian obedience entirely inside God’s prior grace.</li>'
     '<li><a href="/work/on-christian-doctrine/">On Christian Doctrine</a> by <a href="/author/augustine-of-hippo/">St. Augustine of Hippo</a>: Shows how faith, hope, and charity form the heart of all biblical teaching and Christian action.</li>'
     '</ul>'
     '<h2>2. St. Thomas Aquinas on Grace and Justification</h2>'
     '<ul>'
     '<li><a href="/summa/1-2/q109/">Summa Theologiae I-II, q. 109</a>: Explains why fallen human nature needs grace to know and do the good.</li>'
     '<li><a href="/summa/1-2/q110/">Summa Theologiae I-II, q. 110</a>: Examines the essence of grace as a gift infused into the soul.</li>'
     '<li><a href="/summa/1-2/q113/">Summa Theologiae I-II, q. 113</a>: Details the justification of the ungodly as the free work of God’s mercy transforming the sinner from within.</li>'
     '</ul>'
     '<h2>3. The Council of Trent on Justification</h2>'
     '<ul>'
     '<li><a href="/work/council-of-trent/">Canons and Decrees of the Council of Trent</a>: Session VI presents the Church’s full Decree on Justification, balancing the utter gratuity of grace with real interior renewal and cooperation.</li>'
     '<li><a href="/work/catechism-of-the-council-of-trent/">The Catechism of the Council of Trent</a>: Applies these teachings directly to Christian faith, hope, charity, and the sacraments.</li>'
     '</ul>'
     '<h2>Continue Reading</h2>'
     '<ul>'
     '<li><a href="/guides/confession-and-penance-in-the-early-church/">Confession and Penance in the Early Church</a></li>'
     '<li><a href="/guides/scripture-and-tradition/">Scripture and Tradition in the Church Fathers and Councils</a></li>'
     '</ul>'
     '</section></div>')

def intercession_saints_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · Apologetics</div>'
     '<h1>The Intercession of the Saints in the Early Church</h1>'
     '<p class="lede">From the earliest martyr narratives to St. Augustine and the Seventh Ecumenical Council, Christians honored the saints and asked for their prayers while reserving divine worship (latria) for God alone. Explore verified primary texts on the communion and intercession of the saints below.</p></div>'
     '<section class="guide-section">'
     '<h2>1. Early Fathers and Martyrs</h2>'
     '<ul>'
     '<li><a href="/work/apostolic-fathers/">The Writings of the Apostolic Fathers</a>: The Martyrdom of Polycarp (ch. 17 to 18) carefully distinguishes divine worship offered to Christ from the love and reverence shown to martyrs.</li>'
     '<li><a href="/work/city-of-god/">The City of God</a> by <a href="/author/augustine-of-hippo/">St. Augustine of Hippo</a>: Book VIII, ch. 27 and Book XXII, ch. 10 explain that Christians do not offer sacrifice to martyrs, but to God at their memorials, honoring them as friends of Christ.</li>'
     '</ul>'
     '<h2>2. Councils and Scholastic Theology</h2>'
     '<ul>'
     '<li><a href="/work/seven-ecumenical-councils/">The Seven Ecumenical Councils</a>: The decrees of Nicaea II (787) distinguish the veneration shown to icons and saints from the adoration due to God alone.</li>'
     '<li><a href="/work/council-of-trent/">Canons and Decrees of the Council of Trent</a>: Session XXV reaffirms the invocation of the saints and the proper honor paid to their relics and images.</li>'
     '<li><a href="/summa/supp/q72/">Summa Theologiae, Supplement q. 72</a>: <a href="/author/thomas-aquinas/">St. Thomas Aquinas</a> answers objections about whether the saints know our prayers and how their intercession fits within Christ’s one mediation.</li>'
     '</ul>'
     '<h2>Explore the Saints</h2>'
     '<ul>'
     '<li><a href="/saints/">Saints and Hagiography Guide</a>: Feast days, sourced profiles, and links to saints’ own writings.</li>'
     '<li><a href="/guides/mary-in-the-early-church/">Mary in the Early Church</a></li>'
     '<li><a href="/guides/purgatory-and-praying-for-the-dead/">Purgatory and Praying for the Dead in the Church Fathers</a></li>'
     '</ul>'
     '</section></div>')

def aquinas_five_ways_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · Summa Theologiae</div>'
     '<h1>The Five Ways of St. Thomas Aquinas: A Guided Reading of Summa I, q. 2</h1>'
     '<p class="lede">In Question 2, Article 3 of the First Part of the Summa Theologiae, St. Thomas Aquinas offers five concise philosophical proofs for the existence of God. This guided reading helps you navigate each argument directly inside our free, mobile-friendly edition of the Summa.</p></div>'
     '<section class="guide-section">'
     '<h2>Read the Primary Text First</h2>'
     '<p>Open <a href="/summa/1/q2/">Summa Theologiae I, q. 2</a> directly in your browser. Start with Articles 1 and 2 (whether God’s existence is self-evident and whether it can be demonstrated), then read Article 3 alongside the two classic objections Aquinas answers at the end.</p>'
     '<h2>Overview of the Five Ways</h2>'
     '<ol>'
     '<li><strong>The First Way (Motion / Change):</strong> Things change from potential to actual; there cannot be an infinite regress of moved movers, so there must be a First Unmoved Mover.</li>'
     '<li><strong>The Second Way (Efficient Causality):</strong> Nothing causes itself to exist in an ordered series of causes; there must be a First Efficient Cause.</li>'
     '<li><strong>The Third Way (Contingency and Necessity):</strong> Contingent things can exist or not exist; there must be a Necessary Being whose existence does not depend on another.</li>'
     '<li><strong>The Fourth Way (Degrees of Perfection):</strong> Gradations of goodness, truth, and nobility imply a maximum standard that causes all lower degrees.</li>'
     '<li><strong>The Fifth Way (Finality / Governance):</strong> Unintelligent natural bodies consistently act toward ends, pointing to an Intelligent Orderer directing all things.</li>'
     '</ol>'
     '<h2>Continue Reading in the Summa</h2>'
     '<ul>'
     '<li><a href="/work/summa-theologiae/">Summa Theologiae work page</a> (all parts, downloads, and provenance)</li>'
     '<li><a href="/guides/aquinas-on-natural-law/">St. Thomas Aquinas on Natural Law (I-II, q. 90 and q. 94)</a></li>'
     '<li><a href="/guides/aquinas-on-prayer/">St. Thomas Aquinas on Prayer (II-II, q. 83)</a></li>'
     '<li><a href="/guides/aquinas-on-the-eucharist/">St. Thomas Aquinas on the Eucharist (III, q. 73 and q. 75)</a></li>'
     '</ul>'
     '</section></div>')

def confessions_translations_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · Editions</div>'
     '<h1>Best Free Translations of St. Augustine’s Confessions (Compared)</h1>'
     '<p class="lede">Looking for a readable, trustworthy English translation of St. Augustine’s Confessions without paying for a new paperback or fighting cluttered scans? This guide compares the best free public-domain translations, explains why our hosted E. B. Pusey edition is the cleanest place to read, and points to modern print options.</p></div>'
     '<section class="guide-section">'
     '<h2>1. Read E. B. Pusey (1838) Free Here</h2>'
     '<p>Our hosted edition of <a href="/work/confessions/">Confessions</a> uses Edward Bouverie Pusey’s classic 1838 Oxford translation. Pusey keeps closely to Augustine’s Latin cadence and Scripture echoes, which makes it ideal for study, prayer, and quotation verification. Every edition includes a recorded rights basis, SHA-256 checksum, and clean mobile formatting.</p>'
     '<h2>2. How Free Public-Domain Translations Compare</h2>'
     '<ul>'
     '<li><strong>E. B. Pusey (1838):</strong> Close to the Latin, slightly elevated English, widely quoted in theology and liturgy. Best for free reading online with stable paragraph links.</li>'
     '<li><strong>J. G. Pilkington (1876, NPNF Series I, Vol. I):</strong> Clear Victorian prose with helpful historical notes, often encountered on older reference websites.</li>'
     '<li><strong>William Watts (1631):</strong> Vivid early modern prose; rewarding for literary readers, though less suited to first-time study.</li>'
     '</ul>'
     '<h2>3. When to Consider a Modern Print Translation</h2>'
     '<p>If you prefer contemporary English idiom in print, compare our recommended modern editions on the <a href="/editions/confessions/">Confessions Edition Guide</a>. Otherwise, read the complete thirteen books free right now in your browser.</p>'
     '<h2>Continue Reading</h2>'
     '<ul>'
     '<li><a href="/work/confessions/">Confessions by St. Augustine of Hippo</a> (free online and EPUB)</li>'
     '<li><a href="/author/augustine-of-hippo/">St. Augustine of Hippo author page</a></li>'
     '<li><a href="/guides/verified-edition-standard/">The Verified Edition Standard</a></li>'
     '</ul>'
     '</section></div>')

def kindle_kobo_epubs_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · EPUB</div>'
     '<h1>Free Catholic Classics for Kindle and Kobo (Clean Public-Domain EPUBs)</h1>'
     '<p class="lede">Many free Catholic e-books on the web suffer from broken line wraps, missing chapters, and garbled OCR. Bibliotheca Catholica builds clean, EPUBCheck-validated EPUBs from verified public-domain editions so you can load classic Catholic books onto Kindle, Kobo, Apple Books, or Android in minutes.</p></div>'
     '<section class="guide-section">'
     '<h2>1. Start with These Hosted Classics</h2>'
     '<ul>'
     '<li><a href="/work/confessions/">Confessions</a> by St. Augustine of Hippo</li>'
     '<li><a href="/work/city-of-god/">The City of God</a> by St. Augustine of Hippo</li>'
     '<li><a href="/work/imitation-of-christ/">The Imitation of Christ</a> by Thomas a Kempis</li>'
     '<li><a href="/work/story-of-a-soul/">Story of a Soul</a> by St. Therese of Lisieux</li>'
     '<li><a href="/work/orthodoxy/">Orthodoxy</a> and <a href="/work/everlasting-man/">The Everlasting Man</a> by G. K. Chesterton</li>'
     '<li><a href="/work/summa-theologiae/">Summa Theologiae</a> by St. Thomas Aquinas (one clean book per part)</li>'
     '</ul>'
     '<h2>2. How to Send Any EPUB to Your Device</h2>'
     '<p>Download the EPUB from any hosted work page, then follow our step-by-step setup instructions in <a href="/guides/epub-on-your-device/">Read an EPUB on your device</a> covering Kindle, Kobo, iPhone, iPad, Android, and desktop computers.</p>'
     '<h2>3. Why These Files Are Cleaner Than Raw Scans</h2>'
     '<p>Every EPUB we publish is checked with EPUBCheck 5.1.0, carries a recorded public-domain rights basis, and includes clear edition and translator credits. Browse the full catalog in the <a href="/library/">reading room</a> or inspect our pipeline in <a href="/guides/verified-edition-standard/">The Verified Edition Standard</a>.</p>'
     '</section></div>')

def read_summa_online_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · Summa Theologiae</div>'
     '<h1>How to Read the Summa Theologiae Free Online (Mobile and Study Guide)</h1>'
     '<p class="lede">The Summa Theologiae looks intimidating on legacy desktop sites built in the 1990s. Bibliotheca Catholica gives every question and article its own clean, mobile-friendly page so you can read St. Thomas Aquinas smoothly on your phone, cite any article directly, and follow guided topic paths.</p></div>'
     '<section class="guide-section">'
     '<h2>1. How Every Summa Article Works</h2>'
     '<ol>'
     '<li><strong>Question:</strong> The overarching topic (for example, “The Existence of God” in I, q. 2).</li>'
     '<li><strong>Objections:</strong> Arguments against the position Aquinas is about to defend.</li>'
     '<li><strong>On the contrary (Sed contra):</strong> A short authority, usually Scripture or a Church Father, framing the traditional view.</li>'
     '<li><strong>I answer that (Respondeo):</strong> Aquinas’s core teaching and reasoning.</li>'
     '<li><strong>Replies to the objections:</strong> How each initial objection is resolved in light of the Respondeo.</li>'
     '</ol>'
     '<h2>2. Four Best Starting Points</h2>'
     '<ul>'
     '<li><a href="/guides/aquinas-five-ways/">The Five Ways (I, q. 2)</a>: Proofs for the existence of God.</li>'
     '<li><a href="/guides/aquinas-on-natural-law/">Natural Law (I-II, q. 90 and q. 94)</a>: The essence of law and moral order.</li>'
     '<li><a href="/guides/aquinas-on-prayer/">Prayer (II-II, q. 83)</a>: Why we pray and how prayer aligns us with grace.</li>'
     '<li><a href="/guides/aquinas-on-the-eucharist/">The Eucharist (III, q. 73 and q. 75)</a>: The Sacrament and the Real Presence.</li>'
     '</ul>'
     '<h2>3. Open the Full Index</h2>'
     '<p>Browse every part, treatise, question, and article in the <a href="/summa/">Summa Theologiae index</a>, or download parts as EPUB and plain text from the <a href="/work/summa-theologiae/">work page</a>.</p>'
     '</section></div>')

def obsidian_study_workflow_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · Study Tools</div>'
     '<h1>Free Catholic Study Workflow: Browser Reader, Parallel Latin, and Obsidian Notes</h1>'
     '<p class="lede">You do not need an expensive subscription or desktop lock-in to study Catholic primary sources seriously. Bibliotheca Catholica combines a distraction-free browser reader, parallel Latin on supported texts, full-text search, PNG quote cards, and one-click Obsidian Markdown export with zero account and zero cloud.</p></div>'
     '<section class="guide-section">'
     '<h2>1. Read, Highlight, and Keep Notes Locally</h2>'
     '<p>Open any hosted book in the <a href="/library/">reading room</a>. Select any passage to highlight it in color or attach a study note. Everything stays inside your browser’s local storage: no sign-up, no tracking, no sync subscription.</p>'
     '<h2>2. Export Clean Cited Markdown Straight to Obsidian</h2>'
     '<p>Open <strong>My notes</strong> inside the reader and choose <strong>Obsidian Markdown</strong>. You get a clean <code>.md</code> file with YAML frontmatter (title, author, edition, source URL, export date, and tags), <code>&gt; [!quote]</code> callouts, your notes, and direct section links ready to drop straight into your Obsidian vault.</p>'
     '<h2>3. Verify Quotes, Search Texts, and Share Cards</h2>'
     '<ul>'
     '<li>Click the small paragraph button next to any passage to copy a deep link, Chicago or MLA citation, verified quote, or a clean parchment <strong>PNG quote card</strong>.</li>'
     '<li>Search words or exact phrases across every hosted edition in <a href="/search-texts/">Search inside the texts</a>.</li>'
     '<li>Compare parallel Latin and English on supported works such as <a href="/work/jerome-isaiah-prologue/">St. Jerome’s Commentary on Isaiah, Prologue</a>.</li>'
     '<li>Reuse our CC0 bibliographic catalogs from the <a href="/data/">Open Data hub</a>, or pair primary texts with our <a href="/search-texts/">passage search</a>.</li>'
     '</ul>'
     '</section></div>')

def misattributed_teresa_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · Verification</div>'
     '<h1>Did St. Teresa of Ávila Really Say That? Checking Famous Quotes Against Primary Texts</h1>'
     '<p class="lede">Several of the most shared prayers attributed to St. Teresa of Ávila online do not appear in her surviving Spanish works, while others are authentic lines lifted from her breviary notes. This audit checks two famous Teresa attributions and links to her verified writings hosted free online.</p></div>'
     '<section class="guide-section">'
     '<h2>1. “Christ has no body now on earth but yours...”</h2>'
     '<p><strong>Verdict: Not written by St. Teresa of Ávila.</strong> Despite appearing on countless posters and bulletins, this moving reflection does not occur anywhere in St. Teresa’s authenticated writings (such as <a href="/work/life-of-teresa/">The Life of Saint Teresa of Jesus</a> or <em>The Interior Castle</em>). No scholarly source traces it to her; it circulates widely from the 20th century onward without a citation to any work of hers.</p>'
     '<h2>2. “Let nothing disturb you, let nothing frighten you...” (<em>Nada te turbe</em>)</h2>'
     '<p><strong>Verdict: Authentic bookmark poem.</strong> This short poem was discovered in St. Teresa’s breviary after her death in 1582 and is widely recognized as her personal prayer of trust: “Whoever has God lacks nothing; God alone suffices.”</p>'
     '<h2>Read Authentic Works of St. Teresa</h2>'
     '<ul>'
     '<li><a href="/work/life-of-teresa/">The Life of Saint Teresa of Jesus</a> (free online)</li>'
     '<li><a href="/author/teresa-of-avila/">St. Teresa of Ávila author page</a> (biography, sources, and more works)</li>'
     '<li><a href="/guides/catholic-quote-verification-hub/">Catholic Quote Verification Hub</a> (all 7 saint and Father audits)</li>'
     '</ul>'
     '</section></div>')

def misattributed_jerome_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · Verification</div>'
     '<h1>Did St. Jerome Really Say That? Checking Famous Quotes Against Primary Texts</h1>'
     '<p class="lede">St. Jerome is rightly famous for his love of sacred Scripture, yet modern quote graphics mix his authentic Latin lines with English sayings he never wrote. This audit verifies two popular attributions and links straight to our parallel Latin and English edition of his Isaiah Prologue.</p></div>'
     '<section class="guide-section">'
     '<h2>1. “Ignorance of Scripture is ignorance of Christ.”</h2>'
     '<p><strong>Verdict: Authentic!</strong> The Latin reads <em lang="la">ignoratio Scripturarum, ignoratio Christi est</em>, from the prologue to St. Jerome’s <em>Commentary on Isaiah</em>. Read it in full context on our dedicated page <a href="/work/jerome-isaiah-prologue/ignoratio-scripturarum/">ignoratio Scripturarum, ignoratio Christi est</a> or inside the <a href="/work/jerome-isaiah-prologue/">Commentary on Isaiah, Prologue</a> (parallel Latin and English).</p>'
     '<h2>2. “Good, better, best. Never let it rest...”</h2>'
     '<p><strong>Verdict: Not written by St. Jerome.</strong> This English rhyme is not found in Jerome’s Latin works and cannot be dated to the 4th-century Church Father. It is a popular saying whose true origin is unclear, and quote aggregators attach Jerome’s name to it without a citation.</p>'
     '<h2>Continue Reading</h2>'
     '<ul>'
     '<li><a href="/author/jerome/">St. Jerome author page</a></li>'
     '<li><a href="/guides/scripture-and-tradition/">Scripture and Tradition in the Church Fathers and Councils</a></li>'
     '<li><a href="/guides/catholic-quote-verification-hub/">Catholic Quote Verification Hub</a></li>'
     '</ul>'
     '</section></div>')

def misattributed_ignatius_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · Verification</div>'
     '<h1>Did St. Ignatius of Antioch Really Say That? Checking Early Church Quotes Against Primary Texts</h1>'
     '<p class="lede">St. Ignatius of Antioch wrote seven authentic letters around AD 107 while being marched to Rome for martyrdom. Because those letters are short and frequently quoted in debates on the Eucharist and the bishop, viral graphics often paraphrase them loosely. Check his real words directly against our hosted text below.</p></div>'
     '<section class="guide-section">'
     '<h2>1. “Wherever Jesus Christ is, there is the Catholic Church.”</h2>'
     '<p><strong>Verdict: Authentic!</strong> Found in <em>Epistle to the Smyrnaeans</em>, ch. 8, which is widely regarded as the earliest surviving written use of the phrase “Catholic Church.” Read it directly in our hosted <a href="/work/apostolic-fathers/">Writings of the Apostolic Fathers</a>.</p>'
     '<h2>2. “The medicine of immortality” (Eucharist)</h2>'
     '<p><strong>Verdict: Authentic!</strong> In <em>Epistle to the Ephesians</em>, ch. 20, Ignatius describes breaking one bread as “the medicine of immortality, and the antidote which prevents us from dying, but a cleansing remedy driving away evil, [which causes] that we should live in God through Jesus Christ.” That is the wording of the translation hosted here; other translations word it differently.</p>'
     '<h2>3. Always Check Spurious vs. Authentic Letters</h2>'
     '<p>Several further letters circulate under Ignatius’s name (the “spurious epistles”), and the seven genuine letters also survive in an expanded, interpolated “longer recension”; both are later additions, not the work of Ignatius himself. When verifying any Ignatius quotation, confirm that it comes from one of the seven authentic letters (Ephesians, Magnesians, Trallians, Romans, Philadelphians, Smyrnaeans, or Polycarp) inside our <a href="/work/apostolic-fathers/">Writings of the Apostolic Fathers</a>.</p>'
     '<h2>Continue Reading</h2>'
     '<ul>'
     '<li><a href="/author/ignatius-of-antioch/">St. Ignatius of Antioch author page</a></li>'
     '<li><a href="/guides/eucharist-in-the-early-church/">The Eucharist in the Early Church</a></li>'
     '<li><a href="/guides/catholic-quote-verification-hub/">Catholic Quote Verification Hub</a></li>'
     '</ul>'
     '</section></div>')

def quote_verification_hub_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · Verification</div>'
     '<h1>Catholic Quote Verification Hub: Checking Viral Saint and Father Quotes</h1>'
     '<p class="lede">Quote-aggregator websites and AI chatbots regularly fabricate or misattribute lines to Catholic saints and Church Fathers. This master verification hub brings together all seven of our primary-source quote audits, our AI verification workflow, and our full-text search so you can check any viral quote in seconds.</p></div>'
     '<section class="guide-section">'
     '<h2>All Seven Quote Audits</h2>'
     '<ul>'
     '<li><a href="/guides/misattributed-st-augustine-quotes/">Did St. Augustine Really Say That?</a></li>'
     '<li><a href="/guides/misattributed-thomas-aquinas-quotes/">Did St. Thomas Aquinas Really Say That?</a></li>'
     '<li><a href="/guides/misattributed-chesterton-quotes/">Did G. K. Chesterton Really Say That?</a></li>'
     '<li><a href="/guides/misattributed-st-francis-quotes/">Did St. Francis of Assisi Really Say That?</a></li>'
     '<li><a href="/guides/misattributed-st-teresa-of-avila-quotes/">Did St. Teresa of Ávila Really Say That?</a></li>'
     '<li><a href="/guides/misattributed-st-jerome-quotes/">Did St. Jerome Really Say That?</a></li>'
     '<li><a href="/guides/misattributed-st-ignatius-of-antioch-quotes/">Did St. Ignatius of Antioch Really Say That?</a></li>'
     '</ul>'
     '<h2>Tools and Verification Standards</h2>'
     '<ul>'
     '<li><a href="/cite/">Citation and quote card generator</a>: Generate free Chicago, MLA, and Turabian citations plus 1200x675 parchment PNG quote cards for any hosted edition.</li>'
     '<li><a href="/quote-finder/">Quote finder</a>: Paste a line to see whether it appears word for word in our hosted texts, with the edition and a link to the paragraph.</li>'
     '<li><a href="/quotes/">Quotations checked</a>: Well-known sayings and what our hosted books show for each, with a link to the passage.</li>'
     '<li><a href="/guides/verify-church-father-quotes-with-ai/">How to Verify Church Father Quotes with AI</a>: Step-by-step workflow to catch hallucinations before you cite.</li>'
     '<li><a href="/guides/verified-edition-standard/">The Verified Edition Standard</a>: Rights checks, checks on scanned text, checksums, and source records.</li>'
     '<li><a href="/search-texts/">Search inside the texts</a>: Search words and exact phrases across every hosted edition free in your browser.</li>'
     '</ul>'
     '</section></div>')

def parish_ocia_kit_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · Parishes &amp; Educators</div>'
     '<h1>Parish, OCIA, and Educator Resource Kit: Free Catholic Primary Sources</h1>'
     '<p class="lede">Cost: $0, free for all parishes, Newman Centers, schools, and homeschool co-ops, with no accounts, ads, or paywalls (checked December 2026). This kit gathers our printable 1-page OCIA and homeschool handouts alongside ready-to-copy HTML and Markdown links so webmasters can share verified Catholic primary sources in 30 seconds.</p>'
     '<p class="guide-actions"><button type="button" class="btn ghost guide-print" onclick="window.print()">Print or save as PDF</button></p></div>'
     '<section class="guide-section">'
     '<h2>1. Printable 1-Page Handouts</h2>'
     '<ul>'
     '<li><a href="/guides/ocia-primary-source-starter-packet/">OCIA Primary-Source Reading Guide</a>: Twelve-week roadmap into classic Catholic texts, free online and EPUB.</li>'
     '<li><a href="/guides/ocia-sin-grace-and-confession/">OCIA Study Guide: Sin, Grace, Repentance, and Confession</a>: Printable class sheet with examination of conscience.</li>'
     '<li><a href="/guides/classical-catholic-homeschool-reading-companion/">Classical Catholic Homeschool Reading Companion</a>: Maps commonly assigned texts to ad-free browser editions.</li>'
     '<li><a href="/guides/church-fathers-reading-order/">How to Read the Church Fathers: A Practical Primary-Source Order</a>: Four-step entry point for study groups.</li>'
     '</ul>'
     '<h2>2. Ready-to-Copy HTML Link Snippet</h2>'
     '<pre><code>&lt;li&gt;&lt;a href="https://bibliothecacatholica.com/guides/ocia-primary-source-starter-packet/"&gt;Bibliotheca Catholica: Free OCIA Primary-Source Reading Guide&lt;/a&gt; (ad-free Catholic classics, Church Fathers, Summa Theologiae, and EPUB downloads)&lt;/li&gt;</code></pre>'
     '<h2>3. Ready-to-Copy Markdown Link Snippet</h2>'
     '<pre><code>- [Bibliotheca Catholica: Free Catholic reading room and primary sources](https://bibliothecacatholica.com/) ($0, ad-free, '+str(_work_count())+' verified public-domain texts, EPUBs, and printable OCIA guides)</code></pre>'
     '<h2>4. Free Embeddable Saint of the Day Widget and Citation Tool</h2>'
     '<p>Add today\'s liturgical feast directly to your parish, school, Newman Center, or blog sidebar with zero ads or tracking. Paste this snippet anywhere HTML is accepted:</p>'
     '<pre><code>&lt;iframe src="https://bibliothecacatholica.com/widgets/saint-of-the-day/" title="Saint of the Day by Bibliotheca Catholica" width="100%" height="290" style="max-width:460px;border:0;border-radius:10px;overflow:hidden" loading="lazy"&gt;&lt;/iframe&gt;</code></pre>'
     '<p>Preview the live widget at <a href="/widgets/saint-of-the-day/">/widgets/saint-of-the-day/</a>. Need formatted Chicago, MLA, or Turabian citations or a parchment PNG quote card for bulletins and slides? Use our free <a href="/cite/">Catholic Citation and Quote Card Generator</a>.</p>'
     '<h2>5. Why Librarians and Pastors Trust These Editions</h2>'
     '<p>Every hosted text follows our <a href="/guides/verified-edition-standard/">Verified Edition Standard</a>: recorded US public-domain rights basis, SHA-256 checksums, and open CC0 bibliographic data on <a href="/data/">/data/</a>. Independent project; not officially affiliated with any diocese or the Vatican.</p>'
     '</section></div>')

def best_church_fathers_sites_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · Comparison</div>'
     '<h1>Best Free Websites to Read the Church Fathers Online (2026 Comparison)</h1>'
     '<p class="lede">All four sites compared below cost $0 (free, no login required, checked December 2026). This comparison breaks down mobile readability, EPUB downloads, edition transparency, and parallel Latin across Bibliotheca Catholica, New Advent, CCEL, and ChurchFathers.org so you can pick the best free reader for patristic study.</p></div>'
     '<section class="guide-section">'
     '<h2>Quick Comparison (Checked December 2026)</h2>'
     '<ul>'
     '<li><strong>Bibliotheca Catholica ($0, no ads, no account):</strong> Mobile-first reader hosting '+str(_work_count())+' verified public-domain texts including <a href="/work/apostolic-fathers/">The Writings of the Apostolic Fathers</a>, <a href="/work/irenaeus-against-heresies/">Against Heresies</a>, and <a href="/work/confessions/">Confessions</a>. Includes EPUBCheck-validated EPUBs, parallel Latin on supported works, Obsidian Markdown export, PNG quote cards, and SHA-256 provenance JSON.</li>'
     '<li><strong>New Advent ($0):</strong> Long-running online archive including the Church Fathers series and the Catholic Encyclopedia.</li>'
     '<li><strong>CCEL ($0):</strong> Broad Christian digital library spanning Catholic and Protestant classics, with multiple download formats.</li>'
     '<li><strong>ChurchFathers.org ($0):</strong> Topic-organized excerpts from the Church Fathers.</li>'
     '</ul>'
     '<h2>Start Reading Now</h2>'
     '<ul>'
     '<li><a href="/guides/church-fathers-reading-order/">How to Read the Church Fathers: A Practical Primary-Source Order</a></li>'
     '<li><a href="/guides/eucharist-in-the-early-church/">The Eucharist in the Early Church</a></li>'
     '<li><a href="/guides/catholic-quote-verification-hub/">Catholic Quote Verification Hub</a></li>'
     '</ul>'
     '</section></div>')

def new_advent_alternatives_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · Comparison</div>'
     '<h1>Best New Advent Alternatives for Reading the Summa and Church Fathers on Mobile</h1>'
     '<p class="lede">Every alternative listed here is $0 (free online, no account required, checked December 2026). If you use New Advent for primary sources and also want mobile-first typography, EPUB downloads, or citation tools for the Summa Theologiae and Church Fathers, here are other free options.</p></div>'
     '<section class="guide-section">'
     '<h2>Top Free Alternatives (Checked December 2026)</h2>'
     '<ul>'
     '<li><strong>Bibliotheca Catholica ($0, ad-free, mobile-first):</strong> Dedicated clean page for every question and article in the <a href="/summa/">Summa Theologiae</a>, full-text search across '+str(_work_count())+' works, local browser highlights, Obsidian Markdown export, one-click Chicago/MLA citations, and parchment PNG quote cards.</li>'
     '<li><strong>Aquinas.cc ($0, bilingual Latin/English):</strong> Parallel Latin and English layout for works of St. Thomas Aquinas.</li>'
     '<li><strong>Corpus Thomisticum ($0, Latin scholarly archive):</strong> Scholarly portal for the Latin texts and index tools of St. Thomas Aquinas.</li>'
     '<li><strong>CCEL ($0, multi-format):</strong> Large archive of public-domain theological classics.</li>'
     '</ul>'
     '<h2>Recommended Next Steps</h2>'
     '<ul>'
     '<li><a href="/guides/how-to-read-summa-theologiae-free-online/">How to Read the Summa Theologiae Free Online (Mobile and Study Guide)</a></li>'
     '<li><a href="/guides/aquinas-five-ways/">The Five Ways of St. Thomas Aquinas (Summa I, q. 2)</a></li>'
     '<li><a href="/guides/free-catholic-study-workflow-obsidian/">Free Catholic Study Workflow: Browser Reader, Parallel Latin, and Obsidian Notes</a></li>'
     '</ul>'
     '</section></div>')

def best_catholic_ebooks_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · Comparison</div>'
     '<h1>Best Free Catholic Ebooks and Clean EPUBs Online (2026 Guide)</h1>'
     '<p class="lede">Every library compared here costs $0 (free downloads, no paywall, checked December 2026). Many raw scans online suffer from broken formatting and garbled OCR; this guide highlights the cleanest free sources for verified Catholic EPUBs ready for Kindle, Kobo, Apple Books, and Android e-readers.</p></div>'
     '<section class="guide-section">'
     '<h2>Best Free Catholic Ebook Libraries (Checked December 2026)</h2>'
     '<ul>'
     '<li><strong>Bibliotheca Catholica ($0, EPUBCheck 5.1.0 validated):</strong> Curated Catholic reading room with '+str(_work_count())+' verified public-domain works, clean EPUBs for major classics, recorded US rights bases, and SHA-256 checksums. Start in the <a href="/library/">reading room</a> or our <a href="/guides/free-catholic-classics-for-kindle-and-kobo/">Kindle and Kobo EPUB guide</a>.</li>'
     '<li><strong>Standard Ebooks ($0, painstaking typography):</strong> Small catalog of immaculately typeset public-domain literature including several classic Catholic novels and essays.</li>'
     '<li><strong>Catholic eBooks Project ($0, curated blog):</strong> Long-running, faithful Catholic curation of free ebooks and reliable external repositories.</li>'
     '<li><strong>Project Gutenberg &amp; Internet Archive ($0, massive raw archives):</strong> Huge breadth of scans and plain-text books, though formatting quality varies widely and requires manual verification.</li>'
     '</ul>'
     '<h2>Setup Help</h2>'
     '<ul>'
     '<li><a href="/guides/epub-on-your-device/">Read an EPUB on your device</a> (Kindle, Kobo, iPhone, iPad, Android, desktop)</li>'
     '<li><a href="/guides/verified-edition-standard/">The Verified Edition Standard</a> (how we check OCR and rights)</li>'
     '</ul>'
     '</section></div>')
def aquinas_curiosity_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · Aquinas &amp; Moral Life</div>'
     '<h1>Aquinas on Curiosity and Studiousness: Summa Theologiae II-II, q. 166 and 167</h1>'
     '<p class="lede">St. Thomas Aquinas treats truth itself as good, yet teaches that the desire to know must be governed by the virtue of studiousness (<em>studiositas</em>). When inquiry becomes restless, prideful, or pulls us away from our duties, it slides into the vice of curiosity (<em>curiositas</em>). Read both questions free in our mobile-friendly Summa reader.</p></div>'
     '<section class="guide-section">'
     '<h2>Short Answer: Studiositas vs. Curiositas</h2>'
     '<p>Modern habits like doomscrolling, gossip feeds, and compulsive checking match what Aquinas describes in <em>Summa Theologiae</em> II-II, q. 167: an immoderate appetite for novelty or knowledge that leaves the mind scattered. The Catholic remedy is not anti-intellectualism, but <strong>studiousness</strong> (II-II, q. 166), which orders attention toward truth worth knowing, at the right time, and for the right end.</p>'
     '<h2>Read the Primary Texts Free Online</h2>'
     '<ul>'
     '<li><a href="/summa/2-2/q166/a1/">Summa Theologiae II-II, q. 166, a. 1</a>: Whether the proper matter of studiousness is knowledge?</li>'
     '<li><a href="/summa/2-2/q166/a2/">Summa Theologiae II-II, q. 166, a. 2</a>: Whether studiousness is a part of temperance?</li>'
     '<li><a href="/summa/2-2/q167/a1/">Summa Theologiae II-II, q. 167, a. 1</a>: Whether curiosity can be about intellective knowledge?</li>'
     '<li><a href="/summa/2-2/q167/a2/">Summa Theologiae II-II, q. 167, a. 2</a>: Whether the vice of curiosity is about sensitive knowledge?</li>'
     '</ul>'
     '<h2>Four Ways Curiosity Goes Wrong</h2>'
     '<ul>'
     '<li><strong>Pride:</strong> Seeking knowledge chiefly to feel superior or appear clever rather than to love truth.</li>'
     '<li><strong>Distraction from duty:</strong> Consuming endless trivia or sensation instead of attending to one\'s vocation and neighbor.</li>'
     '<li><strong>Unordered depth:</strong> Striving to grasp matters above human capacity without reverence or proper study.</li>'
     '<li><strong>Harmful fixation:</strong> Seeking out knowledge of evil or forbidden practices out of restless fascination.</li>'
     '</ul>'
     '<h2>Continue Reading</h2>'
     '<ul>'
     '<li><a href="/guides/how-to-read-summa-theologiae-free-online/">How to Read the Summa Theologiae Free Online</a></li>'
     '<li><a href="/guides/aquinas-on-acedia-and-spiritual-sloth/">Aquinas on Acedia and Spiritual Sloth (II-II, q. 35)</a></li>'
     '<li><a href="/cite/">Free Catholic Citation and Quote Card Generator</a></li>'
     '</ul>'
     '</section></div>')
def aquinas_acedia_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · Aquinas &amp; Spiritual Life</div>'
     '<h1>Aquinas on Acedia and Spiritual Sloth: Summa Theologiae II-II, q. 35</h1>'
     '<p class="lede">In <em>Summa Theologiae</em> II-II, q. 35, St. Thomas Aquinas does not define sloth (<em>acedia</em>) as mere physical laziness. He defines it as sorrow about spiritual good: a sluggish resistance to prayer, grace, and friendship with God. Read all four articles free online without ads or accounts.</p></div>'
     '<section class="guide-section">'
     '<h2>Short Answer: What Acedia Actually Is</h2>'
     '<p>A busy, exhausted, or high-achieving person can still suffer from acedia. Whenever prayer feels like an unbearable chore, or when we fill every quiet minute with noise and distraction to avoid stillness before God, the spiritual tradition diagnoses sorrow over the divine good. Aquinas classifies acedia as opposed to the joy that flows directly from charity.</p>'
     '<h2>Read the Primary Texts Free Online</h2>'
     '<ul>'
     '<li><a href="/summa/2-2/q35/a1/">Summa Theologiae II-II, q. 35, a. 1</a>: Whether sloth is a sin?</li>'
     '<li><a href="/summa/2-2/q35/a2/">Summa Theologiae II-II, q. 35, a. 2</a>: Whether sloth is a special vice?</li>'
     '<li><a href="/summa/2-2/q35/a3/">Summa Theologiae II-II, q. 35, a. 3</a>: Whether sloth is a mortal sin?</li>'
     '<li><a href="/summa/2-2/q35/a4/">Summa Theologiae II-II, q. 35, a. 4</a>: Whether sloth should be accounted a capital vice?</li>'
     '</ul>'
     '<h2>Practical Companions in the Library</h2>'
     '<ul>'
     '<li><a href="/work/imitation-of-christ/">The Imitation of Christ</a> by Thomas à Kempis: classic counsel on dryness, perseverance, and quiet fidelity.</li>'
     '<li><a href="/guides/aquinas-on-curiosity-and-studiousness/">Aquinas on Curiosity and Studiousness (II-II, q. 166 and 167)</a>: how restless distraction feeds acedia.</li>'
     '<li><a href="/guides/aquinas-on-prayer/">St. Thomas Aquinas on Prayer (II-II, q. 83)</a></li>'
     '<li><a href="/cite/">Free Catholic Citation and Quote Card Generator</a></li>'
     '</ul>'
     '</section></div>')
def ignatius_eucharist_flesh_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · Early Church</div>'
     '<h1>Who First Called the Eucharist the Flesh of Christ? St. Ignatius of Antioch</h1>'
     '<p class="lede">The earliest surviving post-biblical Christian writer to explicitly call the Eucharist the flesh of Christ is <strong>St. Ignatius of Antioch</strong> (c. A.D. 107). Writing while being taken to Rome for martyrdom, he taught in his <em>Epistle to the Smyrnaeans</em> (ch. 8) that the Eucharist is "the flesh of our Savior Jesus Christ," echoing the Gospels and 1 Corinthians.</p></div>'
     '<section class="guide-section">'
     '<h2>Short Answer and Timeline</h2>'
     '<p>After the New Testament accounts of the Last Supper and St. Paul\'s First Epistle to the Corinthians, two early witnesses stand out clearly in surviving Greek literature:</p>'
     '<ul>'
     '<li><strong>St. Ignatius of Antioch (c. A.D. 107):</strong> In his <em>Epistle to the Smyrnaeans</em>, ch. 8, Ignatius warns against early Docetists who abstain from the Eucharist and from prayer because they refuse to confess that it is the flesh of our Savior Jesus Christ. In his <em>Epistle to the Ephesians</em>, ch. 20, he calls the Eucharist "the medicine of immortality, and the antidote which prevents us from dying."</li>'
     '<li><strong>St. Justin Martyr (c. A.D. 150):</strong> One generation later, in his <em>First Apology</em>, Justin describes the consecrated bread and wine as the flesh and blood of that incarnate Jesus who was made flesh.</li>'
     '</ul>'
     '<h2>Read the Primary Texts Free Online</h2>'
     '<ul>'
     '<li><a href="/work/apostolic-fathers/">The Writings of the Apostolic Fathers</a>: read Ignatius\'s epistles to the Smyrnaeans and the Ephesians in full.</li>'
     '<li><a href="/guides/eucharist-in-the-early-church/">The Eucharist in the Early Church</a>: full hub covering Ignatius, Irenaeus, Augustine, Chrysostom, Aquinas, and Trent.</li>'
     '<li><a href="/guides/misattributed-st-ignatius-of-antioch-quotes/">Did St. Ignatius of Antioch Really Say That?</a>: quote-by-quote verification audit.</li>'
     '<li><a href="/summa/3/q75/a1/">Summa Theologiae III, q. 75, a. 1</a>: Whether the body of Christ be in this sacrament in very truth, or merely as in a figure or sign?</li>'
     '</ul>'
     '</section></div>')
def augustine_free_will_grace_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · Church Fathers</div>'
     '<h1>What Did St. Augustine Teach About Free Will and Grace?</h1>'
     '<p class="lede">St. Augustine taught that human beings possess real free choice (<em>liberum arbitrium</em>), so moral evil comes from human will and never from God. At the same time, he held that because original sin wounds our will, fallen humanity cannot heal itself or turn freely to God without God\'s prevenient, healing grace (<em>libertas</em>).</p></div>'
     '<section class="guide-section">'
     '<h2>Free Choice vs. True Freedom</h2>'
     '<p>Confusion about Augustine usually happens when readers treat freedom as mere neutrality between good and evil. Augustine distinguishes two realities:</p>'
     '<ul>'
     '<li><strong>Free choice (<em>liberum arbitrium</em>):</strong> Our real capacity to choose and consent, never erased by the Fall or overridden by God.</li>'
     '<li><strong>True freedom (<em>libertas</em>):</strong> The healed liberty of a will set free by grace to love God and choose the good gladly rather than remaining bound to disordered desires.</li>'
     '</ul>'
     '<p>For Augustine, grace does not cancel human consent. Grace restores and liberates the will from within so that we can truly love what is good.</p>'
     '<h2>Read the Primary Texts Free Online</h2>'
     '<ul>'
     '<li><a href="/work/confessions/">Confessions</a>: Augustine\'s classic account of his divided will and conversion by grace.</li>'
     '<li><a href="/work/enchiridion-augustine/">The Enchiridion</a>: Augustine\'s concise handbook on faith, hope, charity, sin, and grace.</li>'
     '<li><a href="/guides/faith-works-and-grace/">Faith, Works, and Grace</a>: primary texts from Augustine, Aquinas, and the Council of Trent.</li>'
     '<li><a href="/guides/misattributed-st-augustine-quotes/">Did St. Augustine Really Say That?</a>: checking viral Augustine quotes against real editions.</li>'
     '</ul>'
     '</section></div>')
def fathers_sola_scriptura_html():
    return ('<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · Early Church</div>'
     '<h1>What Did the Early Church Fathers Teach About Sola Scriptura?</h1>'
     '<p class="lede">The early Church Fathers revered Sacred Scripture as the inspired, authoritative Word of God, yet they did not teach Scripture separated from the living Church. Whenever rival groups appealed to isolated Bible verses, writers like St. Irenaeus of Lyons answered by pointing to apostolic Tradition and the rule of faith guarded by the churches.</p></div>'
     '<section class="guide-section">'
     '<h2>Short Answer: Scripture Inside Apostolic Tradition</h2>'
     '<p>Early Christians did not view Scripture and Tradition as competing authorities. The New Testament itself emerged within the preaching and liturgical life of the apostolic churches. When teachers wanted to settle the meaning of difficult passages, they read Scripture inside the shared faith received from the apostles.</p>'
     '<h2>Read the Primary Texts Free Online</h2>'
     '<ul>'
     '<li><a href="/work/irenaeus-against-heresies/">Against Heresies</a> by St. Irenaeus of Lyons (c. A.D. 180): the classic patristic witness to Scripture, the rule of faith, and apostolic succession.</li>'
     '<li><a href="/work/on-christian-doctrine/">On Christian Doctrine</a> by St. Augustine: how to interpret Scripture faithfully within the faith and charity of the Church.</li>'
     '<li><a href="/work/apostolic-fathers/">The Writings of the Apostolic Fathers</a>: early letters written before the New Testament canon was formally listed in local councils.</li>'
     '<li><a href="/guides/scripture-and-tradition/">Scripture and Tradition</a>: our complete patristic and conciliar topic hub.</li>'
     '</ul>'
     '<h2>Verify Quotes Before You Share</h2>'
     '<p>Use our <a href="/guides/catholic-quote-verification-hub/">Catholic Quote Verification Hub</a> or <a href="/cite/">free Citation and Quote Card Generator</a> to double-check wording and link directly to the verified public-domain edition.</p>'
     '</section></div>')
def _article_ld(slug, title, desc):
    url='https://bibliothecacatholica.com/guides/'+slug+'/'
    return [
        {'@context':'https://schema.org','@type':'Article','headline':title[:110],'name':title,'description':desc,'url':url,'mainEntityOfPage':url,'inLanguage':'en','isAccessibleForFree':True,
         'author':{'@type':'Organization','name':'Bibliotheca Catholica','url':'https://bibliothecacatholica.com/','@id':'https://bibliothecacatholica.com/#organization'},
         'publisher':{'@id':'https://bibliothecacatholica.com/#organization'}},
    ]
def _article_faq_ld(slug, title, desc, faqs):
    url='https://bibliothecacatholica.com/guides/'+slug+'/'
    return [
        {'@context':'https://schema.org','@type':'Article','headline':title[:110],'name':title,'description':desc,'url':url,'mainEntityOfPage':url,'inLanguage':'en','isAccessibleForFree':True,
         'author':{'@type':'Organization','name':'Bibliotheca Catholica','url':'https://bibliothecacatholica.com/','@id':'https://bibliothecacatholica.com/#organization'},
         'publisher':{'@id':'https://bibliothecacatholica.com/#organization'}},
        {'@context':'https://schema.org','@type':'FAQPage','mainEntity':[{'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':a}} for q,a in faqs]},
    ]
PAGES={
 'epub-on-your-device':{'title':'Read an EPUB on your device','desc':'How to put a free EPUB from this library on a Kindle, Kobo, iPhone, iPad, Android device, or computer, with steps checked against each company’s help pages.','html':None},
 'magisterium-ai-vs-chatgpt-catholic-research':{
  'title':'Magisterium AI vs. ChatGPT for Catholic Research',
  'desc':'How Magisterium AI and ChatGPT differ for Catholic research, which to use for what, and why every citation still needs checking against the text.',
  'html':None,
  'jsonld':_article_faq_ld(
   'magisterium-ai-vs-chatgpt-catholic-research',
   'Magisterium AI vs. ChatGPT for Catholic Research',
   'How Magisterium AI and ChatGPT differ for Catholic research, which to use for what, and why every citation still needs checking against the text.',
   [
    ('Which tool should you use for Catholic theology and Church documents?','For finding what the Church has taught, start with Magisterium AI, which is built to answer from Church documents and shows the passages behind each answer. A general assistant such as ChatGPT can help with outlines and wording. Either way, an AI answer is a lead, not a source.'),
    ('Can an AI tool get a Summa or council citation wrong?','Yes. Any AI tool can misquote a passage or give a wrong article number or canon, especially general-purpose assistants asked for exact references from memory. Read the passage in the text before you quote it.'),
   ]
  ),
 },
 'verify-church-father-quotes-with-ai':{
  'title':'How to Verify Church Father Quotes with AI',
  'desc':'A practical workflow pairing Bibliotheca Catholica’s public-domain primary texts with Magisterium AI to verify Patristic quotes, chapters, and context.',
  'html':None,
  'jsonld':_article_faq_ld(
   'verify-church-father-quotes-with-ai',
   'How to Verify Church Father Quotes with AI',
   'A practical workflow pairing Bibliotheca Catholica’s public-domain primary texts with Magisterium AI to verify Patristic quotes, chapters, and context.',
   [
    ('Why do AI tools misquote the Church Fathers?','AI tools misquote the Church Fathers because popular blogs and quote collections repeat paraphrases and false attributions across the web, which general models reproduce.'),
    ('What is the fastest workflow to verify a Patristic quote?','Use Magisterium AI to identify the author, work, and chapter, then open the primary text in Bibliotheca Catholica’s reading room to confirm the exact wording in context.'),
   ]
  ),
 },
 'misattributed-st-augustine-quotes':{
  'title':'Did St. Augustine Really Say That? Checking Famous Quotes Against Primary Texts',
  'desc':'A practical guide checking commonly misattributed St. Augustine quotes against verified public-domain primary texts and provenance records.',
  'html':None,
  'jsonld':_article_ld(
   'misattributed-st-augustine-quotes',
   'Did St. Augustine Really Say That? Checking Famous Quotes Against Primary Texts',
   'A practical guide checking commonly misattributed St. Augustine quotes against verified public-domain primary texts and provenance records.'
  ),
 },
 'aquinas-on-the-eucharist':{
  'title':'St. Thomas Aquinas on the Eucharist: A Guided Summa Reading',
  'desc':'A guided reading path through Summa Theologiae III, q. 73 and q. 75 on the Sacrament of the Eucharist and the Real Presence of Christ.',
  'html':None,
  'jsonld':_article_ld(
   'aquinas-on-the-eucharist',
   'St. Thomas Aquinas on the Eucharist: A Guided Summa Reading',
   'A guided reading path through Summa Theologiae III, q. 73 and q. 75 on the Sacrament of the Eucharist and the Real Presence of Christ.'
  ),
 },
 'aquinas-on-natural-law':{
  'title':'St. Thomas Aquinas on Natural Law: A Guided Summa Reading',
  'desc':'A clear entry into St. Thomas Aquinas’s Treatise on Law in Summa Theologiae I-II, q. 90 and q. 94 on the essence of law and natural law.',
  'html':None,
  'jsonld':_article_ld(
   'aquinas-on-natural-law',
   'St. Thomas Aquinas on Natural Law: A Guided Summa Reading',
   'A clear entry into St. Thomas Aquinas’s Treatise on Law in Summa Theologiae I-II, q. 90 and q. 94 on the essence of law and natural law.'
  ),
 },
 'aquinas-on-prayer':{
  'title':'St. Thomas Aquinas on Prayer: A Guided Summa Reading',
  'desc':'A guided reading of Summa Theologiae II-II, q. 83 explaining why Christians pray and how prayer aligns us with God’s grace every day.',
  'html':None,
  'jsonld':_article_ld(
   'aquinas-on-prayer',
   'St. Thomas Aquinas on Prayer: A Guided Summa Reading',
   'A guided reading of Summa Theologiae II-II, q. 83 explaining why Christians pray and how prayer aligns us with God’s grace every day.'
  ),
 },
 'ocia-sin-grace-and-confession':{
  'title':'OCIA Study Guide: Sin, Grace, Repentance, and Confession',
  'desc':'A printable OCIA class handout on sin, mortal and venial distinctions, grace, Penance, examination of conscience, and Confession with primary sources.',
  'html':None,
  'jsonld':_article_ld(
   'ocia-sin-grace-and-confession',
   'OCIA Study Guide: Sin, Grace, Repentance, and Confession',
   'A printable OCIA class handout on sin, mortal and venial distinctions, grace, Penance, examination of conscience, and Confession with primary sources.'
  ),
 },
 'ocia-primary-source-starter-packet':{
  'title':'OCIA Primary-Source Reading Guide',
  'desc':'A four-stage, twelve-week OCIA reading roadmap into classic Catholic primary sources, free to read online or download as EPUBs for any e-reader.',
  'html':None,
  'jsonld':_article_ld(
   'ocia-primary-source-starter-packet',
   'OCIA Primary-Source Reading Guide',
   'A four-stage, twelve-week OCIA reading roadmap into classic Catholic primary sources, free to read online or download as EPUBs for any e-reader.'
  ),
 },
 'classical-catholic-homeschool-reading-companion':{
  'title':'Classical Catholic Homeschool Reading Companion',
  'desc':'A free index mapping classic Catholic primary sources commonly assigned in classical homeschool curricula to ad-free browser editions and EPUBs.',
  'html':None,
  'jsonld':_article_ld(
   'classical-catholic-homeschool-reading-companion',
   'Classical Catholic Homeschool Reading Companion',
   'A free index mapping classic Catholic primary sources commonly assigned in classical homeschool curricula to ad-free browser editions and EPUBs.'
  ),
 },
 'church-fathers-reading-order':{
  'title':'How to Read the Church Fathers: A Practical Primary-Source Order',
  'desc':'A four-step order for reading the Early Church Fathers from the Apostolic Fathers and St. Ignatius through St. Augustine and the Ecumenical Councils.',
  'html':None,
  'jsonld':_article_ld(
   'church-fathers-reading-order',
   'How to Read the Church Fathers: A Practical Primary-Source Order',
   'A four-step order for reading the Early Church Fathers from the Apostolic Fathers and St. Ignatius through St. Augustine and the Ecumenical Councils.'
  ),
 },
 'eucharist-in-the-early-church':{
  'title':'The Eucharist in the Early Church: Church Fathers, Councils, and Aquinas',
  'desc':'Primary texts on the Eucharist from Ignatius of Antioch, Irenaeus, Augustine, Chrysostom, Aquinas, and the Council of Trent, all free online.',
  'html':None,
  'jsonld':_article_ld(
   'eucharist-in-the-early-church',
   'The Eucharist in the Early Church: Church Fathers, Councils, and Aquinas',
   'Primary texts on the Eucharist from Ignatius of Antioch, Irenaeus, Augustine, Chrysostom, Aquinas, and the Council of Trent, all free online.'
  ),
 },
 'baptism-in-the-church-fathers':{
  'title':'Baptism in the Church Fathers: Primary Texts on Regeneration and Grace',
  'desc':'Read verified public-domain texts on baptism from the Apostolic Fathers, Irenaeus, Augustine, Aquinas, and the Council of Trent free online.',
  'html':None,
  'jsonld':_article_ld(
   'baptism-in-the-church-fathers',
   'Baptism in the Church Fathers: Primary Texts on Regeneration and Grace',
   'Read verified public-domain texts on baptism from the Apostolic Fathers, Irenaeus, Augustine, Aquinas, and the Council of Trent free online.'
  ),
 },
 'mary-in-the-early-church':{
  'title':'Mary in the Early Church: Theotokos, Virginity, and Patristic Witness',
  'desc':'Explore primary texts on Mary as New Eve and Theotokos from Ignatius, Irenaeus, Ephesus, Aquinas, Newman, and St. Alphonsus, all free online.',
  'html':None,
  'jsonld':_article_ld(
   'mary-in-the-early-church',
   'Mary in the Early Church: Theotokos, Virginity, and Patristic Witness',
   'Explore primary texts on Mary as New Eve and Theotokos from Ignatius, Irenaeus, Ephesus, Aquinas, Newman, and St. Alphonsus, all free online.'
  ),
 },
 'papacy-and-apostolic-succession':{
  'title':'The Papacy and Apostolic Succession in the Early Church',
  'desc':'Primary-source hub on the papacy and apostolic succession from Clement of Rome, Ignatius, Irenaeus, Chalcedon, Newman, and Vatican I, free online.',
  'html':None,
  'jsonld':_article_ld(
   'papacy-and-apostolic-succession',
   'The Papacy and Apostolic Succession in the Early Church',
   'Primary-source hub on the papacy and apostolic succession from Clement of Rome, Ignatius, Irenaeus, Chalcedon, Newman, and Vatican I, free online.'
  ),
 },
 'scripture-and-tradition':{
  'title':'Scripture and Tradition in the Church Fathers and Councils',
  'desc':'Read primary texts on Scripture, the rule of faith, and apostolic tradition from Irenaeus, Jerome, Augustine, Aquinas, Trent, and Vatican I.',
  'html':None,
  'jsonld':_article_ld(
   'scripture-and-tradition',
   'Scripture and Tradition in the Church Fathers and Councils',
   'Read primary texts on Scripture, the rule of faith, and apostolic tradition from Irenaeus, Jerome, Augustine, Aquinas, Trent, and Vatican I.'
  ),
 },
 'verified-edition-standard':{
  'title':'The Verified Edition Standard: What We Check in Our Editions',
  'desc':'What we check before hosting an edition: US public-domain rights, a named printing, a read score for our transcriptions, checksums, and what those do not prove.',
  'html':None,
  'jsonld':_article_ld(
   'verified-edition-standard',
   'The Verified Edition Standard: What We Check in Our Editions',
   'What we check before hosting an edition: US public-domain rights, a named printing, a read score for our transcriptions, checksums, and what those do not prove.'
  ),
 },
 'misattributed-thomas-aquinas-quotes':{
  'title':'Did St. Thomas Aquinas Really Say That? Checking Famous Quotes Against the Summa',
  'desc':'Audit three famous St. Thomas Aquinas quotes against the Summa Theologiae and learn how to verify any Thomistic citation by question and article.',
  'html':None,
  'jsonld':_article_ld(
   'misattributed-thomas-aquinas-quotes',
   'Did St. Thomas Aquinas Really Say That? Checking Famous Quotes Against the Summa',
   'Audit three famous St. Thomas Aquinas quotes against the Summa Theologiae and learn how to verify any Thomistic citation by question and article.'
  ),
 },
 'misattributed-chesterton-quotes':{
  'title':'Did G. K. Chesterton Really Say That? Checking Famous Quotes Against Primary Texts',
  'desc':'Check three viral G. K. Chesterton quotes against hosted public-domain editions of Orthodoxy, Heretics, and What’s Wrong with the World.',
  'html':None,
  'jsonld':_article_ld(
   'misattributed-chesterton-quotes',
   'Did G. K. Chesterton Really Say That? Checking Famous Quotes Against Primary Texts',
   'Check three viral G. K. Chesterton quotes against hosted public-domain editions of Orthodoxy, Heretics, and What’s Wrong with the World.'
  ),
 },
 'misattributed-st-francis-quotes':{
  'title':'Did St. Francis of Assisi Really Say That? Checking the Peace Prayer and Famous Quotes',
  'desc':'Check the origins of the Prayer of St. Francis and Preach the Gospel at all times against authentic early Franciscan primary texts hosted online.',
  'html':None,
  'jsonld':_article_ld(
   'misattributed-st-francis-quotes',
   'Did St. Francis of Assisi Really Say That? Checking the Peace Prayer and Famous Quotes',
   'Check the origins of the Prayer of St. Francis and Preach the Gospel at all times against authentic early Franciscan primary texts hosted online.'
  ),
 },
 'confession-and-penance-in-the-early-church':{
  'title':'Confession and Penance in the Early Church: Fathers, Councils, and Aquinas',
  'desc':'Read verified primary texts on confession and penance from the Apostolic Fathers, St. John Chrysostom, St. Thomas Aquinas, and the Council of Trent.',
  'html':None,
  'jsonld':_article_ld(
   'confession-and-penance-in-the-early-church',
   'Confession and Penance in the Early Church: Fathers, Councils, and Aquinas',
   'Read verified primary texts on confession and penance from the Apostolic Fathers, St. John Chrysostom, St. Thomas Aquinas, and the Council of Trent.'
  ),
 },
 'purgatory-and-praying-for-the-dead':{
  'title':'Purgatory and Praying for the Dead in the Church Fathers',
  'desc':'Explore primary texts on purgatory and praying for the dead from St. Augustine, St. Gregory the Great, St. Thomas Aquinas, and the Council of Trent.',
  'html':None,
  'jsonld':_article_ld(
   'purgatory-and-praying-for-the-dead',
   'Purgatory and Praying for the Dead in the Church Fathers',
   'Explore primary texts on purgatory and praying for the dead from St. Augustine, St. Gregory the Great, St. Thomas Aquinas, and the Council of Trent.'
  ),
 },
 'faith-works-and-grace':{
  'title':'Faith, Works, and Grace: Augustine, Aquinas, and the Council of Trent',
  'desc':'Primary-source hub on justification, faith, works, and grace drawing on St. Augustine, Summa Theologiae I-II, and the Council of Trent free online.',
  'html':None,
  'jsonld':_article_ld(
   'faith-works-and-grace',
   'Faith, Works, and Grace: Augustine, Aquinas, and the Council of Trent',
   'Primary-source hub on justification, faith, works, and grace drawing on St. Augustine, Summa Theologiae I-II, and the Council of Trent free online.'
  ),
 },
 'intercession-of-the-saints-in-the-early-church':{
  'title':'The Intercession of the Saints in the Early Church',
  'desc':'Read Early Church texts on the intercession of the saints from the Apostolic Fathers, Augustine, Nicaea II, Aquinas, and Trent, all free online.',
  'html':None,
  'jsonld':_article_ld(
   'intercession-of-the-saints-in-the-early-church',
   'The Intercession of the Saints in the Early Church',
   'Read Early Church texts on the intercession of the saints from the Apostolic Fathers, Augustine, Nicaea II, Aquinas, and Trent, all free online.'
  ),
 },
 'aquinas-five-ways':{
  'title':'The Five Ways of St. Thomas Aquinas: A Guided Reading of Summa I, q. 2',
  'desc':'A clear, mobile-friendly guide to St. Thomas Aquinas’s Five Ways for God’s existence in Summa Theologiae I, q. 2, with direct links to the text.',
  'html':None,
  'jsonld':_article_ld(
   'aquinas-five-ways',
   'The Five Ways of St. Thomas Aquinas: A Guided Reading of Summa I, q. 2',
   'A clear, mobile-friendly guide to St. Thomas Aquinas’s Five Ways for God’s existence in Summa Theologiae I, q. 2, with direct links to the text.'
  ),
 },
 'best-free-translations-of-augustine-confessions':{
  'title':'Best Free Translations of St. Augustine’s Confessions (Compared)',
  'desc':'Compare E. B. Pusey, Pilkington, and Watts translations of St. Augustine’s Confessions and read the cleanest verified public-domain edition free online.',
  'html':None,
  'jsonld':_article_ld(
   'best-free-translations-of-augustine-confessions',
   'Best Free Translations of St. Augustine’s Confessions (Compared)',
   'Compare E. B. Pusey, Pilkington, and Watts translations of St. Augustine’s Confessions and read the cleanest verified public-domain edition free online.'
  ),
 },
 'free-catholic-classics-for-kindle-and-kobo':{
  'title':'Free Catholic Classics for Kindle and Kobo (Clean Public-Domain EPUBs)',
  'desc':'Download EPUBCheck-validated Catholic classics for Kindle, Kobo, iPhone, and Android, including Augustine, Aquinas, Chesterton, and St. Therese.',
  'html':None,
  'jsonld':_article_ld(
   'free-catholic-classics-for-kindle-and-kobo',
   'Free Catholic Classics for Kindle and Kobo (Clean Public-Domain EPUBs)',
   'Download EPUBCheck-validated Catholic classics for Kindle, Kobo, iPhone, and Android, including Augustine, Aquinas, Chesterton, and St. Therese.'
  ),
 },
 'how-to-read-summa-theologiae-free-online':{
  'title':'How to Read the Summa Theologiae Free Online (Mobile and Study Guide)',
  'desc':'Learn how every Summa Theologiae article works and read St. Thomas Aquinas free on your phone with clean navigation, citations, and guided paths.',
  'html':None,
  'jsonld':_article_ld(
   'how-to-read-summa-theologiae-free-online',
   'How to Read the Summa Theologiae Free Online (Mobile and Study Guide)',
   'Learn how every Summa Theologiae article works and read St. Thomas Aquinas free on your phone with clean navigation, citations, and guided paths.'
  ),
 },
 'free-catholic-study-workflow-obsidian':{
  'title':'Free Catholic Study Workflow: Browser Reader, Parallel Latin, and Obsidian Notes',
  'desc':'Highlight Catholic classics in your browser, copy Chicago or MLA citations, download PNG quote cards, and export clean cited Markdown to Obsidian.',
  'html':None,
  'jsonld':_article_ld(
   'free-catholic-study-workflow-obsidian',
   'Free Catholic Study Workflow: Browser Reader, Parallel Latin, and Obsidian Notes',
   'Highlight Catholic classics in your browser, copy Chicago or MLA citations, download PNG quote cards, and export clean cited Markdown to Obsidian.'
  ),
 },
 'misattributed-st-teresa-of-avila-quotes':{
  'title':'Did St. Teresa of Ávila Really Say That? Checking Famous Quotes Against Primary Texts',
  'desc':'Audit viral St. Teresa of Ávila quotes, including Christ has no body and Nada te turbe, against verified primary texts hosted free online.',
  'html':None,
  'jsonld':_article_ld(
   'misattributed-st-teresa-of-avila-quotes',
   'Did St. Teresa of Ávila Really Say That? Checking Famous Quotes Against Primary Texts',
   'Audit viral St. Teresa of Ávila quotes, including Christ has no body and Nada te turbe, against verified primary texts hosted free online.'
  ),
 },
 'misattributed-st-jerome-quotes':{
  'title':'Did St. Jerome Really Say That? Checking Famous Quotes Against Primary Texts',
  'desc':'Check St. Jerome quotes including Ignorance of Scripture is ignorance of Christ directly against our parallel Latin and English Isaiah Prologue.',
  'html':None,
  'jsonld':_article_ld(
   'misattributed-st-jerome-quotes',
   'Did St. Jerome Really Say That? Checking Famous Quotes Against Primary Texts',
   'Check St. Jerome quotes including Ignorance of Scripture is ignorance of Christ directly against our parallel Latin and English Isaiah Prologue.'
  ),
 },
 'misattributed-st-ignatius-of-antioch-quotes':{
  'title':'Did St. Ignatius of Antioch Really Say That? Checking Early Church Quotes Against Primary Texts',
  'desc':'Verify authentic St. Ignatius of Antioch quotes on the Eucharist and the Catholic Church against our hosted Writings of the Apostolic Fathers.',
  'html':None,
  'jsonld':_article_ld(
   'misattributed-st-ignatius-of-antioch-quotes',
   'Did St. Ignatius of Antioch Really Say That? Checking Early Church Quotes Against Primary Texts',
   'Verify authentic St. Ignatius of Antioch quotes on the Eucharist and the Catholic Church against our hosted Writings of the Apostolic Fathers.'
  ),
 },
 'catholic-quote-verification-hub':{
  'title':'Catholic Quote Verification Hub: Checking Viral Saint and Father Quotes',
  'desc':'Master index of seven primary-source quote audits covering Augustine, Aquinas, Chesterton, Francis, Teresa of Ávila, Jerome, and Ignatius.',
  'html':None,
  'jsonld':_article_ld(
   'catholic-quote-verification-hub',
   'Catholic Quote Verification Hub: Checking Viral Saint and Father Quotes',
   'Master index of seven primary-source quote audits covering Augustine, Aquinas, Chesterton, Francis, Teresa of Ávila, Jerome, and Ignatius.'
  ),
 },
 'parish-ocia-and-educator-kit':{
  'title':'Parish, OCIA, and Educator Resource Kit: Free Catholic Primary Sources',
  'desc':'Free $0 resource kit for parishes, OCIA directors, Newman Centers, and homeschoolers with printable PDF handouts and copy-paste HTML/Markdown links.',
  'html':None,
  'jsonld':_article_ld(
   'parish-ocia-and-educator-kit',
   'Parish, OCIA, and Educator Resource Kit: Free Catholic Primary Sources',
   'Free $0 resource kit for parishes, OCIA directors, Newman Centers, and homeschoolers with printable PDF handouts and copy-paste HTML/Markdown links.'
  ),
 },
 'best-free-catholic-websites-to-read-church-fathers':{
  'title':'Best Free Websites to Read the Church Fathers Online (2026 Comparison)',
  'desc':'Compare the best $0 websites to read the Church Fathers online in 2026: Bibliotheca Catholica, New Advent, CCEL, and ChurchFathers.org.',
  'html':None,
  'jsonld':_article_ld(
   'best-free-catholic-websites-to-read-church-fathers',
   'Best Free Websites to Read the Church Fathers Online (2026 Comparison)',
   'Compare the best $0 websites to read the Church Fathers online in 2026: Bibliotheca Catholica, New Advent, CCEL, and ChurchFathers.org.'
  ),
 },
 'new-advent-alternatives-for-mobile-reading':{
  'title':'Best New Advent Alternatives for Reading the Summa and Church Fathers on Mobile',
  'desc':'Compare free $0 New Advent alternatives for mobile reading of the Summa Theologiae and Church Fathers, including EPUBs, citations, and Latin.',
  'html':None,
  'jsonld':_article_ld(
   'new-advent-alternatives-for-mobile-reading',
   'Best New Advent Alternatives for Reading the Summa and Church Fathers on Mobile',
   'Compare free $0 New Advent alternatives for mobile reading of the Summa Theologiae and Church Fathers, including EPUBs, citations, and Latin.'
  ),
 },
 'best-free-catholic-ebooks-and-epubs':{
  'title':'Best Free Catholic Ebooks and Clean EPUBs Online (2026 Guide)',
  'desc':'Compare the best $0 libraries for clean Catholic EPUBs in 2026: Bibliotheca Catholica, Standard Ebooks, Catholic eBooks Project, and Gutenberg.',
  'html':None,
  'jsonld':_article_ld(
   'best-free-catholic-ebooks-and-epubs',
   'Best Free Catholic Ebooks and Clean EPUBs Online (2026 Guide)',
   'Compare the best $0 libraries for clean Catholic EPUBs in 2026: Bibliotheca Catholica, Standard Ebooks, Catholic eBooks Project, and Gutenberg.'
  ),
 },
 'aquinas-on-curiosity-and-studiousness':{
  'title':'Aquinas on Curiosity and Studiousness: Summa Theologiae II-II, q. 166 and 167',
  'desc':'Compare studiositas and curiositas in St. Thomas Aquinas with direct links to Summa Theologiae II-II, q. 166 and q. 167 hosted free online.',
  'html':None,
  'jsonld':_article_ld(
   'aquinas-on-curiosity-and-studiousness',
   'Aquinas on Curiosity and Studiousness: Summa Theologiae II-II, q. 166 and 167',
   'Compare studiositas and curiositas in St. Thomas Aquinas with direct links to Summa Theologiae II-II, q. 166 and q. 167 hosted free online.'
  ),
 },
 'aquinas-on-acedia-and-spiritual-sloth':{
  'title':'Aquinas on Acedia and Spiritual Sloth: Summa Theologiae II-II, q. 35',
  'desc':'Learn what St. Thomas Aquinas meant by acedia (sloth) as sorrow about spiritual good, with direct links to Summa Theologiae II-II, q. 35.',
  'html':None,
  'jsonld':_article_ld(
   'aquinas-on-acedia-and-spiritual-sloth',
   'Aquinas on Acedia and Spiritual Sloth: Summa Theologiae II-II, q. 35',
   'Learn what St. Thomas Aquinas meant by acedia (sloth) as sorrow about spiritual good, with direct links to Summa Theologiae II-II, q. 35.'
  ),
 },
 'who-first-called-the-eucharist-the-flesh-of-christ':{
  'title':'Who First Called the Eucharist the Flesh of Christ? St. Ignatius of Antioch',
  'desc':'Verify the earliest post-biblical witness to the Eucharist as the flesh of Christ in St. Ignatius of Antioch and St. Justin Martyr, free online.',
  'html':None,
  'jsonld':_article_ld(
   'who-first-called-the-eucharist-the-flesh-of-christ',
   'Who First Called the Eucharist the Flesh of Christ? St. Ignatius of Antioch',
   'Verify the earliest post-biblical witness to the Eucharist as the flesh of Christ in St. Ignatius of Antioch and St. Justin Martyr, free online.'
  ),
 },
 'st-augustine-on-free-will-and-grace':{
  'title':'What Did St. Augustine Teach About Free Will and Grace?',
  'desc':'Understand how St. Augustine held together real free choice, original sin, and healing grace, with free primary texts in Confessions and Enchiridion.',
  'html':None,
  'jsonld':_article_ld(
   'st-augustine-on-free-will-and-grace',
   'What Did St. Augustine Teach About Free Will and Grace?',
   'Understand how St. Augustine held together real free choice, original sin, and healing grace, with free primary texts in Confessions and Enchiridion.'
  ),
 },
 'early-church-fathers-on-sola-scriptura':{
  'title':'What Did the Early Church Fathers Teach About Sola Scriptura?',
  'desc':'See how Irenaeus, Augustine, and the Apostolic Fathers honored Scripture within apostolic Tradition and the rule of faith, hosted free online.',
  'html':None,
  'jsonld':_article_ld(
   'early-church-fathers-on-sola-scriptura',
   'What Did the Early Church Fathers Teach About Sola Scriptura?',
   'See how Irenaeus, Augustine, and the Apostolic Fathers honored Scripture within apostolic Tradition and the rule of faith, hosted free online.'
  ),
 },
}
QUOTE_GUIDES=('misattributed-st-augustine-quotes','misattributed-thomas-aquinas-quotes','misattributed-chesterton-quotes','misattributed-st-francis-quotes',
              'misattributed-st-teresa-of-avila-quotes','misattributed-st-jerome-quotes','misattributed-st-ignatius-of-antioch-quotes','catholic-quote-verification-hub')
def _quote_help(slug):
    """A quiet note at the end of each quote-audit page (December 22, 2026): where a reader who has a quote to check wants a finding aid.
    One disclosure line, the independence line, and a link to the verification workflow; the referral link carries the click-tracking attributes."""
    # Off since December 30, 2026 (owner): Magisterium AI only on the quote finder, Resources and the home page.
    return ''
    return ('<aside class="notice quote-help" aria-label="Tracing a quote">'
     '<p><b>Have a different quote to check?</b> '+_mag_link('Magisterium AI','guide_end','quote_audit_'+slug)+' can suggest the author, work, and chapter a line may come from, with citations. '
     'Treat that as a lead, then confirm the wording in a text you can read, using <a href="/guides/verify-church-father-quotes-with-ai/">our verification steps</a> and <a href="/search-texts/">search inside the texts</a>.</p>'
     +_mag_discl()+
     '<p class="small muted">Bibliotheca Catholica is an independent project and is not endorsed by Magisterium AI or the Catholic Church. <a href="/about/magisterium-ai/">Why we use Magisterium AI</a>.</p>'
     '</aside>')
import answer_pages;answer_pages.register(PAGES)  # answer-first pages (tools/answers/*.py); also run at the end of pages(), because build_static reads PAGES without calling pages()
import editions_guide as _eg
PAGES[_eg.SLUG]={'title':_eg.TITLE,'desc':_eg.DESC,'html':None}
def guide_band(slug, html_):
    """Every guide opens on the shared oxblood band (styles.css, a plain band). A guide listed in data/guide-art.json also shows
    its small framed image at the right of the title, with the credit under it; the others have no picture (none is invented)."""
    art=_json.loads((_Path(__file__).resolve().parents[1]/'data/guide-art.json').read_text(encoding='utf-8'))['guides'].get(slug)
    fig=''
    if art:
        fig=('<figure class="page-art guide-frame"><img src="/'+art['file']+'" width="'+str(art['width'])+'" height="'+str(art['height'])+'" decoding="async" alt="'+E(art['alt'])+'">'
             '<figcaption class="art-credit">'+art['credit']+'</figcaption></figure>')
    return html_.replace('<div class="page-head">','<div class="page-head has-art plain-band">'+fig,1)
def pages():
    PAGES[_eg.SLUG]['html']=_eg.html()
    PAGES['epub-on-your-device']['html']=epub_html()
    PAGES['magisterium-ai-vs-chatgpt-catholic-research']['html']=magisterium_vs_chatgpt_html()
    PAGES['verify-church-father-quotes-with-ai']['html']=verify_quotes_html()
    PAGES['misattributed-st-augustine-quotes']['html']=misattributed_augustine_html()
    PAGES['aquinas-on-the-eucharist']['html']=aquinas_eucharist_html()
    PAGES['aquinas-on-natural-law']['html']=aquinas_natural_law_html()
    PAGES['aquinas-on-prayer']['html']=aquinas_prayer_html()
    PAGES['ocia-sin-grace-and-confession']['html']=ocia_sin_grace_html()
    PAGES['ocia-primary-source-starter-packet']['html']=ocia_starter_html()
    PAGES['classical-catholic-homeschool-reading-companion']['html']=homeschool_companion_html()
    PAGES['church-fathers-reading-order']['html']=church_fathers_order_html()
    PAGES['eucharist-in-the-early-church']['html']=eucharist_early_church_html()
    PAGES['baptism-in-the-church-fathers']['html']=baptism_church_fathers_html()
    PAGES['mary-in-the-early-church']['html']=mary_early_church_html()
    PAGES['papacy-and-apostolic-succession']['html']=papacy_succession_html()
    PAGES['scripture-and-tradition']['html']=scripture_tradition_html()
    PAGES['verified-edition-standard']['html']=verified_edition_standard_html()
    PAGES['misattributed-thomas-aquinas-quotes']['html']=misattributed_aquinas_html()
    PAGES['misattributed-chesterton-quotes']['html']=misattributed_chesterton_html()
    PAGES['misattributed-st-francis-quotes']['html']=misattributed_francis_html()
    PAGES['confession-and-penance-in-the-early-church']['html']=confession_penance_early_html()
    PAGES['purgatory-and-praying-for-the-dead']['html']=purgatory_praying_dead_html()
    PAGES['faith-works-and-grace']['html']=faith_works_grace_html()
    PAGES['intercession-of-the-saints-in-the-early-church']['html']=intercession_saints_html()
    PAGES['aquinas-five-ways']['html']=aquinas_five_ways_html()
    PAGES['best-free-translations-of-augustine-confessions']['html']=confessions_translations_html()
    PAGES['free-catholic-classics-for-kindle-and-kobo']['html']=kindle_kobo_epubs_html()
    PAGES['how-to-read-summa-theologiae-free-online']['html']=read_summa_online_html()
    PAGES['free-catholic-study-workflow-obsidian']['html']=obsidian_study_workflow_html()
    PAGES['misattributed-st-teresa-of-avila-quotes']['html']=misattributed_teresa_html()
    PAGES['misattributed-st-jerome-quotes']['html']=misattributed_jerome_html()
    PAGES['misattributed-st-ignatius-of-antioch-quotes']['html']=misattributed_ignatius_html()
    PAGES['catholic-quote-verification-hub']['html']=quote_verification_hub_html()
    PAGES['parish-ocia-and-educator-kit']['html']=parish_ocia_kit_html()
    PAGES['best-free-catholic-websites-to-read-church-fathers']['html']=best_church_fathers_sites_html()
    PAGES['new-advent-alternatives-for-mobile-reading']['html']=new_advent_alternatives_html()
    PAGES['best-free-catholic-ebooks-and-epubs']['html']=best_catholic_ebooks_html()
    PAGES['aquinas-on-curiosity-and-studiousness']['html']=aquinas_curiosity_html()
    PAGES['aquinas-on-acedia-and-spiritual-sloth']['html']=aquinas_acedia_html()
    PAGES['who-first-called-the-eucharist-the-flesh-of-christ']['html']=ignatius_eucharist_flesh_html()
    PAGES['st-augustine-on-free-will-and-grace']['html']=augustine_free_will_grace_html()
    PAGES['early-church-fathers-on-sola-scriptura']['html']=fathers_sola_scriptura_html()
    for slug in QUOTE_GUIDES:
        h=PAGES[slug]['html'];assert h.endswith('</section></div>'),slug
        PAGES[slug]['html']=h[:-len('</section></div>')]+_quote_help(slug)+'</section></div>'
    import answer_pages;answer_pages.register(PAGES)  # answer-first pages (tools/answers/*.py)
    for slug,g in PAGES.items():
        g['html']=guide_band(slug,g['html'])
    return PAGES
