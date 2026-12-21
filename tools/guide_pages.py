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
     '<p class="notice"><b>You may not need a download at all.</b> Every text in the <a href="/library/">Reading Room</a> opens right in your web browser, on any phone, tablet, or computer, with nothing to install. Use an EPUB when you want the book on an e-reader or offline.</p>'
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
     '<p>A PDF keeps the printed page layout, opens on almost any phone, tablet, or computer, and can be printed; an EPUB reflows its text to fit small screens. Some works also have a PDF edition: a work’s “Other formats” section points to the St. Isidore Library catalog in the <a href="/isidore/">Isidore Index</a>, and an Index record shows download buttons only when its rights badge allows them. You can always read a hosted text in the <a href="/library/">Reading Room</a> with no download.</p>'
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
     '<p class="lede">A head-to-head comparison of citation accuracy, conciliar and Patristic grounding, and hallucination risk for serious Catholic study.</p>'
     +_mag_discl()+'</div>'
     '<section class="panel policy">'
     '<h2>Which AI tool is more accurate for Catholic theology and Church documents?</h2>'
     '<p>Magisterium AI is more accurate for Catholic theology and Church documents because it retrieves answers from a curated corpus of encyclicals, councils, canon law, and the Catechism with inline citations. General ChatGPT relies on broad web training data, which frequently blends Catholic teaching with commentary or invents plausible-sounding citations.</p>'
     '<h2>How do Magisterium AI and ChatGPT compare side by side?</h2>'
     '<p>For quick brainstorming or grammar help, ChatGPT is flexible and free to start. For verifying what a council, pope, or Church Father actually wrote, Magisterium AI provides direct document references you can check against primary sources in our <a href="/library/">Reading Room</a> or <a href="/magisterium/">Church Documents</a> index.</p>'
     '<table><thead><tr><th>Feature</th><th>Magisterium AI</th><th>ChatGPT (General)</th></tr></thead><tbody>'
     '<tr><td>Primary source corpus</td><td>Curated Magisterial documents, Catechism, canon law, and Fathers</td><td>Broad internet crawl with mixed theological quality</td></tr>'
     '<tr><td>Inline document citations</td><td>Included with section and paragraph numbers</td><td>Inconsistent unless prompted; sometimes fabricated</td></tr>'
     '<tr><td>Risk of doctrinal drift</td><td>Low, grounded in official Catholic texts</td><td>Moderate to high on subtle distinctions</td></tr>'
     '<tr><td>Best role in study</td><td>Finding exact Church teachings and cross-references</td><td>Drafting outlines, summaries, or language help</td></tr>'
     '<tr><td>Access</td><td>'+_mag_link('Try Magisterium AI Pro','comparison_table','vs_chatgpt_table')+'</td><td>Free tier and paid plans</td></tr>'
     '</tbody></table>'
     '<h2>Can ChatGPT invent Summa Theologiae or council citations?</h2>'
     '<p>Yes, general-purpose models regularly fabricate article numbers, council canons, and exact Latin or English quotes when asked for specific references from memory. Always verify any citation against the actual text in our <a href="/summa/">Summa Theologiae</a> reader or <a href="/councils/">Ecumenical Councils</a> collection before quoting it.</p>'
     '<h2>Side-by-side prompt test results (add your own tests)</h2>'
     '<p>Use the structured slots below to record two or three real prompt tests comparing both tools on identical Catholic questions.</p>'
     '<div class="callout"><b>Prompt Test 1: [Paste question, e.g., Trent on justification]</b>'
     '<p><strong>Magisterium AI result:</strong> [Paste response summary, cited canon/chapter, and accuracy check].</p>'
     '<p><strong>ChatGPT result:</strong> [Paste response summary, cited sources, and any errors found].</p></div>'
     '<div class="callout"><b>Prompt Test 2: [Paste question, e.g., Aquinas on the Eucharist in ST III]</b>'
     '<p><strong>Magisterium AI result:</strong> [Paste response summary and Summa citation].</p>'
     '<p><strong>ChatGPT result:</strong> [Paste response summary and accuracy check].</p></div>'
     '<div class="callout"><b>Prompt Test 3: [Paste question, e.g., Patristic quote verification]</b>'
     '<p><strong>Magisterium AI result:</strong> [Paste response summary and source link].</p>'
     '<p><strong>ChatGPT result:</strong> [Paste response summary and accuracy check].</p></div>'
     '<h2>Where should you start your Catholic study workflow?</h2>'
     '<p>Start with primary texts in Bibliotheca Catholica, such as <a href="/reading/advent-2026/">Advent with the Fathers</a>, the <a href="/summa/">Summa Theologiae</a>, or our <a href="/authors/">Catholic authors</a> index. Use '+_mag_link('Magisterium AI','guide_inline','vs_chatgpt_bottom')+' to locate cross-references, then confirm every passage in the full original work.</p>'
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
     '<p>The fastest workflow combines a citation-grounded AI search with direct inspection of a public-domain translation. First use '+_mag_link('Magisterium AI','guide_inline','verify_quotes_top')+' to identify the probable Father, work, and chapter, then open that exact work in Bibliotheca Catholica’s <a href="/library/">Reading Room</a> or <a href="/isidore/">Isidore Index</a> to confirm the wording in context.</p>'
     '<table><thead><tr><th>Step</th><th>Tool to Use</th><th>What to Check</th></tr></thead><tbody>'
     '<tr><td>1. Locate the source</td><td>'+_mag_link('Magisterium AI','comparison_table','verify_workflow_table')+'</td><td>Ask for the exact author, treatise title, book, and chapter</td></tr>'
     '<tr><td>2. Open the primary text</td><td><a href="/library/">Bibliotheca Catholica Reading Room</a></td><td>Find the hosted public-domain English edition</td></tr>'
     '<tr><td>3. Search exact phrasing</td><td><a href="/search/">Library Search</a> and <a href="/isidore/">Isidore Index</a></td><td>Confirm the sentence appears in the original work</td></tr>'
     '<tr><td>4. Read surrounding context</td><td><a href="/authors/">Author pages</a> and <a href="/reading/advent-2026/">Advent with the Fathers</a></td><td>Verify the Father’s argument is not taken out of context</td></tr>'
     '</tbody></table>'
     '<h2>How should you use Bibliotheca Catholica and Magisterium AI together?</h2>'
     '<p>Treat Bibliotheca Catholica as your primary-source library and Magisterium AI as your research layer on top of it. Use our <a href="/study/">Study desk</a> to search hosted passages and generate citations, and use <a href="/summa/">Summa Theologiae</a> or <a href="/doctors/">Doctors of the Church</a> pages to trace how later theology cites earlier Fathers.</p>'
     '<h2>What should you do if a quote cannot be found in the original work?</h2>'
     '<p>If a quote does not appear in a reliable public-domain translation or critical edition, do not publish or attribute it to that Father. Mark it as unverified, search <a href="/isidore/">the Isidore Index</a> for alternate translations, and cite only passages whose book and chapter you have read directly.</p>'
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
     '<tr><td>“The Bible is not a textbook of science.” (modern wording)</td><td>Paraphrase of his principle on Scripture and natural knowledge, not a verbatim quote</td><td>Compare against primary editions via the <a href="/library/">Reading Room</a> and <a href="/isidore/">Isidore Index</a></td></tr>'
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
     '<li>Search for the exact phrase inside the <a href="/library/">Reading Room</a> or <a href="/search/">Library Search</a>.</li>'
     '<li>Confirm the surrounding paragraph so a Father’s objection or rhetorical question is not mistaken for his conclusion.</li>'
     '<li>Cite the translator, edition, and chapter using <a href="/study/">Study Desk</a> and verify source records in <a href="/credits/">Sources and credits</a>.</li>'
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
     '<li><a href="/timeline/">Timeline of Saints and Writers</a> and <a href="/library/">Reading Room</a>.</li>'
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
  'desc':'A head-to-head comparison of Magisterium AI and ChatGPT on citation accuracy, Patristic and conciliar grounding, and anti-hallucination for Catholic study.',
  'html':None,
  'jsonld':_article_faq_ld(
   'magisterium-ai-vs-chatgpt-catholic-research',
   'Magisterium AI vs. ChatGPT for Catholic Research',
   'A head-to-head comparison of Magisterium AI and ChatGPT on citation accuracy, Patristic and conciliar grounding, and anti-hallucination for Catholic study.',
   [
    ('Which AI tool is more accurate for Catholic theology and Church documents?','Magisterium AI is more accurate for Catholic theology and Church documents because it retrieves answers from a curated corpus of encyclicals, councils, canon law, and the Catechism with inline citations.'),
    ('Can ChatGPT invent Summa Theologiae or council citations?','Yes. General-purpose models regularly fabricate article numbers, council canons, and quotes when asked for specific references from memory. Always verify citations against primary texts.'),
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
    ('What is the fastest workflow to verify a Patristic quote?','Use Magisterium AI to identify the author, work, and chapter, then open the primary text in Bibliotheca Catholica’s Reading Room or Isidore Index to confirm the exact wording in context.'),
   ]
  ),
 },
 'misattributed-st-augustine-quotes':{
  'title':'Did St. Augustine Really Say That? Checking Famous Quotes Against Primary Texts',
  'desc':'A practical guide checking commonly misattributed St. Augustine quotes against verified public-domain primary texts and provenance records.',
  'html':None,
  'jsonld':_article_faq_ld(
   'misattributed-st-augustine-quotes',
   'Did St. Augustine Really Say That? Checking Famous Quotes Against Primary Texts',
   'A practical guide checking commonly misattributed St. Augustine quotes against verified public-domain primary texts and provenance records.',
   [
    ('How can I tell if a St. Augustine quote is genuine?','Search the exact wording in a primary text such as Confessions or our Reading Room, inspect the surrounding paragraph, and confirm the edition, translator, and chapter before sharing.'),
   ]
  ),
 },
 'aquinas-on-the-eucharist':{
  'title':'St. Thomas Aquinas on the Eucharist: A Guided Summa Reading',
  'desc':'A guided reading path through Summa Theologiae III, q. 73 and q. 75 on the Sacrament of the Eucharist and the Real Presence.',
  'html':None,
  'jsonld':_article_faq_ld(
   'aquinas-on-the-eucharist',
   'St. Thomas Aquinas on the Eucharist: A Guided Summa Reading',
   'A guided reading path through Summa Theologiae III, q. 73 and q. 75 on the Sacrament of the Eucharist and the Real Presence.',
   [
    ('Where does Aquinas explain the Real Presence in the Summa Theologiae?','Read Part III, question 73 on the sacrament in general and question 75 on the change of bread and wine into the Body and Blood of Christ.'),
   ]
  ),
 },
 'aquinas-on-natural-law':{
  'title':'St. Thomas Aquinas on Natural Law: A Guided Summa Reading',
  'desc':'A clear entry into Summa Theologiae I-II, q. 90 and q. 94 on the essence of law and natural law.',
  'html':None,
  'jsonld':_article_faq_ld(
   'aquinas-on-natural-law',
   'St. Thomas Aquinas on Natural Law: A Guided Summa Reading',
   'A clear entry into Summa Theologiae I-II, q. 90 and q. 94 on the essence of law and natural law.',
   [
    ('Where is St. Thomas Aquinas’s Treatise on Law in the Summa?','It begins in Part I-II, question 90 (essence of law), with natural law specifically covered in Part I-II, question 94.'),
   ]
  ),
 },
 'aquinas-on-prayer':{
  'title':'St. Thomas Aquinas on Prayer: A Guided Summa Reading',
  'desc':'A guided reading of Summa Theologiae II-II, q. 83 explaining why Christians pray and how prayer aligns us with God’s grace.',
  'html':None,
  'jsonld':_article_faq_ld(
   'aquinas-on-prayer',
   'St. Thomas Aquinas on Prayer: A Guided Summa Reading',
   'A guided reading of Summa Theologiae II-II, q. 83 explaining why Christians pray and how prayer aligns us with God’s grace.',
   [
    ('Why does Aquinas say we pray if God already knows what we need?','In Summa Theologiae II-II, q. 83, Aquinas explains that we do not pray to inform God or change His eternal plan, but to obtain through our cooperation what God has arranged to grant through prayer.'),
   ]
  ),
 },
}
def pages():
    PAGES['epub-on-your-device']['html']=epub_html()
    PAGES['magisterium-ai-vs-chatgpt-catholic-research']['html']=magisterium_vs_chatgpt_html()
    PAGES['verify-church-father-quotes-with-ai']['html']=verify_quotes_html()
    PAGES['misattributed-st-augustine-quotes']['html']=misattributed_augustine_html()
    PAGES['aquinas-on-the-eucharist']['html']=aquinas_eucharist_html()
    PAGES['aquinas-on-natural-law']['html']=aquinas_natural_law_html()
    PAGES['aquinas-on-prayer']['html']=aquinas_prayer_html()
    return PAGES
