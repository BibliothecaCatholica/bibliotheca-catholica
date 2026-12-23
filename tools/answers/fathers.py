"""Answer pages built on the hosted Church Fathers: the Apostolic Fathers (Ante-Nicene Christian Library, volume I) and Augustine's Confessions
(tools/answer_pages.py describes the dict format). Every quotation is copied from the hosted text it cites; tests/test_answer_pages.py checks each one."""
AF = 'Bibliotheca Catholica edition of The Writings of the Apostolic Fathers (Ante-Nicene Christian Library, volume I)'
AF_NOTE = ('The Writings of the Apostolic Fathers, Ante-Nicene Christian Library, volume I (Edinburgh: T. & T. Clark, 1870), '
           'translated by Alexander Roberts and James Donaldson (the Shepherd of Hermas by F. Crombie).')
CF = 'Bibliotheca Catholica edition of the Confessions, translated by E. B. Pusey'
CF_NOTE = ('Text: the Confessions of St. Augustine, translated by E. B. Pusey, from our edition prepared from Project Gutenberg #3296 '
           'and checked against the printing (Oxford; London: John Henry Parker; J. G. and F. Rivington, 1838).')
AFW = 'The Writings of the Apostolic Fathers'
CW = 'Confessions'

PAGES_LIST = [
 {
  'slug': 'wherever-christ-jesus-is-there-is-the-catholic-church-ignatius',
  'title': 'Wherever Jesus Christ Is, There Is the Catholic Church: Ignatius',
  'description': 'Ignatius of Antioch on the catholic church and the Eucharist in his letter to the Smyrnaeans, quoted from our free English edition with context.',
  'question': 'What did Ignatius mean by “wherever Jesus Christ is, there is the catholic church”?',
  'eyebrow': 'Apostolic Fathers',
  'answer': ('In his letter to the Smyrnaeans, Ignatius of Antioch writes that the people should gather wherever the bishop appears, “even as, wherever Jesus Christ is, there is the catholic church.” '
             'In the same letter he says that nothing connected with the church should be done without the bishop, and he faults those who “confess not the Eucharist to be the flesh of our Saviour Jesus Christ.”'),
  'passages': [
   {'work': AFW, 'edition': AF, 'loc': 'Ignatius to the Smyrnaeans, chapter 8 (shorter recension)', 'url': '/work/apostolic-fathers/ch/12-ignatius-to-the-smyrnaeans/',
    'quote': 'Let no man do anything connected with the church without the bishop.'},
   {'work': AFW, 'edition': AF, 'loc': 'Ignatius to the Smyrnaeans, chapter 8 (shorter recension)', 'url': '/work/apostolic-fathers/ch/12-ignatius-to-the-smyrnaeans/',
    'quote': 'Wherever the bishop shall appear, there let the multitude [of the people] also be; even as, wherever Jesus Christ is, there is the catholic church.'},
   {'work': AFW, 'edition': AF, 'loc': 'Ignatius to the Smyrnaeans, chapter 7 (shorter recension)', 'url': '/work/apostolic-fathers/ch/12-ignatius-to-the-smyrnaeans/',
    'quote': 'They abstain from the Eucharist and from prayer,'},
   {'work': AFW, 'edition': AF, 'loc': 'Ignatius to the Smyrnaeans, chapter 7 (shorter recension)', 'url': '/work/apostolic-fathers/ch/12-ignatius-to-the-smyrnaeans/',
    'quote': 'because they confess not the Eucharist to be the flesh of our Saviour Jesus Christ, which suffered for our sins, and which the Father, of His goodness, raised up again.'},
  ],
  'context': [
   'The words come near the end of a short chapter on order in the local church. Ignatius tells the Smyrnaeans to follow the bishop, and the chapter adds that a Eucharist is to be deemed proper when it is administered by the bishop or by one to whom the bishop has entrusted it. He says it is not lawful without the bishop either to baptize or to celebrate a love-feast. He sets the gathering around the bishop beside the catholic church gathered where Jesus Christ is. The passage does not define the word “catholic,” and it does not say how the local church relates to other churches.',
   'Chapter 7 comes just before, and it is the source of the Eucharist lines. Ignatius describes people who abstain from the Eucharist and from prayer, and he gives their reason as a denial that the Eucharist is the flesh of Christ. He calls it “this gift of God.” This page quotes only what he says there. For the wider evidence of the first centuries, read the [guide to the Eucharist in the early church](/guides/eucharist-in-the-early-church/).',
   'This edition prints two forms of the letter, labeled Shorter and Longer, one after the other. The quotations above come from the shorter. In the longer, the sentence about the bishop ends differently: it compares the people gathering where the bishop appears with the heavenly host standing by where Christ is. The introductory notice to the Ignatian letters in the same volume sets out the controversy over the two forms, so read it before relying on a single wording.',
   'The same [introductory notice](/work/apostolic-fathers/ch/06-the-epistles-of-ignatius-introductory-notice/) says that Ignatius perished at Rome on the 20th of December 107, or, as some think, who deny a twofold expedition of Trajan against the Parthians, on the same day of the year A.D. 116.',
  ],
  'keep_reading': [
   {'label': 'Ignatius to the Smyrnaeans, full chapter pages in The Writings of the Apostolic Fathers', 'url': '/work/apostolic-fathers/ch/12-ignatius-to-the-smyrnaeans/'},
   {'label': 'Introductory notice to the Epistles of Ignatius', 'url': '/work/apostolic-fathers/ch/06-the-epistles-of-ignatius-introductory-notice/'},
   {'label': 'The Eucharist in the early church', 'url': '/guides/eucharist-in-the-early-church/'},
   {'label': 'Papacy and apostolic succession', 'url': '/guides/papacy-and-apostolic-succession/'},
   {'label': 'Misattributed quotations of St. Ignatius of Antioch', 'url': '/guides/misattributed-st-ignatius-of-antioch-quotes/'},
   {'label': 'Ignatius of Antioch: author page', 'url': '/author/ignatius-of-antioch/'},
   {'label': 'The Writings of the Apostolic Fathers: work page, editions, and downloads', 'url': '/work/apostolic-fathers/'},
  ],
  'edition_note': 'Text: ' + AF_NOTE,
 },
 {
  'slug': 'ignatius-letter-to-the-romans-wheat-of-god-martyrdom',
  'title': 'Ignatius to the Romans: “I Am the Wheat of God” in Context',
  'description': 'What Ignatius of Antioch asks of the Roman church in his letter to the Romans, with the words “I am the wheat of God” quoted from our free English edition.',
  'question': 'What does Ignatius ask of the Romans? “I am the wheat of God” explained',
  'eyebrow': 'Apostolic Fathers',
  'answer': ('In his letter to the Romans, Ignatius of Antioch writes to the churches that he will willingly die for God unless the Romans hinder him, and he asks them not to show an unseasonable good-will toward him. '
             'He writes, “I am the wheat of God, and let me be ground by the teeth of the wild beasts, that I may be found the pure bread of Christ.”'),
  'passages': [
   {'work': AFW, 'edition': AF, 'loc': 'Ignatius to the Romans, chapter 4 (shorter recension)', 'url': '/work/apostolic-fathers/ch/10-ignatius-to-the-romans/',
    'quote': 'I write to the churches, and impress on them all, that I shall willingly die for God, unless ye hinder me. I beseech of you not to show an unseasonable good-will towards me.'},
   {'work': AFW, 'edition': AF, 'loc': 'Ignatius to the Romans, chapter 4 (shorter recension)', 'url': '/work/apostolic-fathers/ch/10-ignatius-to-the-romans/',
    'quote': 'I am the wheat of God, and let me be ground by the teeth of the wild beasts, that I may be found the pure bread of Christ.'},
   {'work': AFW, 'edition': AF, 'loc': 'Ignatius to the Romans, chapter 4 (shorter recension)', 'url': '/work/apostolic-fathers/ch/10-ignatius-to-the-romans/',
    'quote': 'I do not, as Peter and Paul, issue commandments unto you. They were apostles; I am but a condemned man:'},
   {'work': AFW, 'edition': AF, 'loc': 'Ignatius to the Romans, chapter 4 (shorter recension)', 'url': '/work/apostolic-fathers/ch/10-ignatius-to-the-romans/',
    'quote': 'while I am, even until now, a servant.'},
  ],
  'context': [
   'The sentence comes from chapter 4 of a letter that Ignatius writes as a prisoner on his way to Rome. In the lines just before it he asks that the wild beasts become his tomb, so that he may be no trouble to anyone after death, and in the lines just after it he asks for prayer. The image of wheat and bread is Ignatius’s own picture of his death. This page does not describe how his sentence was carried out; the same volume prints a separate account, [the Martyrdom of Ignatius](/work/apostolic-fathers/ch/15-the-martyrdom-of-ignatius/).',
   'The third passage shows how he addresses the Romans. He says he does not issue commandments to them as Peter and Paul did, and he describes himself as a condemned man and a servant. The opening of the letter, which is addressed to the church “which presides in the place of the region of the Romans,” is printed on the same chapter page. This page draws no conclusion from that phrase beyond its words.',
   'This edition prints a shorter and a longer form of the letter. The lines above are from the shorter; in the longer, the same sentence ends “the pure bread of God.” The volume also prints a Syriac version, so check which form a quotation is taken from before citing it.',
  ],
  'keep_reading': [
   {'label': 'Ignatius to the Romans, chapter pages in The Writings of the Apostolic Fathers', 'url': '/work/apostolic-fathers/ch/10-ignatius-to-the-romans/'},
   {'label': 'The Martyrdom of Ignatius', 'url': '/work/apostolic-fathers/ch/15-the-martyrdom-of-ignatius/'},
   {'label': 'Epistle to the Romans, New Advent reading edition', 'url': '/work/ignatius-of-antioch-epistle-to-the-romans/'},
   {'label': 'Misattributed quotations of St. Ignatius of Antioch', 'url': '/guides/misattributed-st-ignatius-of-antioch-quotes/'},
   {'label': 'Church Fathers reading order', 'url': '/guides/church-fathers-reading-order/'},
   {'label': 'Ignatius of Antioch: author page', 'url': '/author/ignatius-of-antioch/'},
  ],
  'edition_note': 'Text: ' + AF_NOTE,
 },
 {
  'slug': 'clement-of-rome-apostolic-succession-1-clement-42-44',
  'title': 'Clement of Rome on Apostolic Succession: 1 Clement 42 and 44',
  'description': 'What Clement of Rome writes to the Corinthians about the apostles, bishops, and their successors in 1 Clement 42 and 44, quoted from our free English edition.',
  'question': 'What does Clement of Rome say about apostolic succession? 1 Clement 42 and 44',
  'eyebrow': 'Apostolic Fathers',
  'answer': ('In chapters 42 and 44 of his first epistle to the Corinthians, Clement of Rome writes that Christ was sent forth by God and the apostles by Christ, and that the apostles appointed ministers for those who should believe. '
             'He adds that the apostles gave instructions that, when these should fall asleep, other approved men should succeed them in their ministry.'),
  'passages': [
   {'work': AFW, 'edition': AF, 'loc': 'First Epistle of Clement, chapter 42', 'url': '/work/apostolic-fathers/ch/01-the-first-epistle-of-clement/',
    'quote': 'Christ therefore was sent forth by God, and the apostles by Christ.'},
   {'work': AFW, 'edition': AF, 'loc': 'First Epistle of Clement, chapter 42', 'url': '/work/apostolic-fathers/ch/01-the-first-epistle-of-clement/',
    'quote': 'And thus preaching through countries and cities, they appointed the first fruits [of their labours], having first proved them by the Spirit,'},
   {'work': AFW, 'edition': AF, 'loc': 'First Epistle of Clement, chapter 42', 'url': '/work/apostolic-fathers/ch/01-the-first-epistle-of-clement/',
    'quote': 'to be bishops and deacons of those who should afterwards believe.'},
   {'work': AFW, 'edition': AF, 'loc': 'First Epistle of Clement, chapter 44', 'url': '/work/apostolic-fathers/ch/01-the-first-epistle-of-clement/',
    'quote': 'Our apostles also knew, through our Lord Jesus Christ, that there would be strife on account of the office'},
   {'work': AFW, 'edition': AF, 'loc': 'First Epistle of Clement, chapter 44', 'url': '/work/apostolic-fathers/ch/01-the-first-epistle-of-clement/',
    'quote': 'they appointed those [ministers] already mentioned, and afterwards gave instructions,'},
   {'work': AFW, 'edition': AF, 'loc': 'First Epistle of Clement, chapter 44', 'url': '/work/apostolic-fathers/ch/01-the-first-epistle-of-clement/',
    'quote': 'that when these should fall asleep, other approved men should succeed them in their ministry.'},
  ],
  'context': [
   'Chapter 42 is headed in this edition “The order of ministers in the church,” and chapter 44 “The ordinances of the apostles, that there might be no contention respecting the priestly office.” The letter is written to the church at Corinth, where, as Clement says at the end of chapter 44, some men of excellent behavior had been removed from the ministry. The passages are an argument for order in that dispute, and they are the reason Clement gives for not dismissing such men.',
   'The text says that the apostles appointed ministers and gave instructions about their successors. It does not name any bishop of Rome or of any other see, and it does not set out a list of successors. Clement says that those appointed by the apostles, “or afterwards by other eminent men, with the consent of the whole church,” who have served blamelessly, cannot be justly dismissed from the ministry. How later writers used the argument is a separate question; see the [guide to the papacy and apostolic succession](/guides/papacy-and-apostolic-succession/) and [Irenaeus, Against Heresies](/work/irenaeus-against-heresies/), both hosted here.',
   'The introductory notice to the letter in the same volume discusses the manuscript and the authorship of the epistle, and the footnotes on the chapter page record variant readings and renderings. Read the chapter page itself for those notes.',
  ],
  'keep_reading': [
   {'label': 'The First Epistle of Clement, full chapter pages', 'url': '/work/apostolic-fathers/ch/01-the-first-epistle-of-clement/'},
   {'label': 'Papacy and apostolic succession', 'url': '/guides/papacy-and-apostolic-succession/'},
   {'label': 'Scripture and Tradition', 'url': '/guides/scripture-and-tradition/'},
   {'label': 'Irenaeus, Against Heresies', 'url': '/work/irenaeus-against-heresies/'},
   {'label': 'Church Fathers reading order', 'url': '/guides/church-fathers-reading-order/'},
   {'label': 'Clement of Rome: author page', 'url': '/author/clement-of-rome/'},
  ],
  'edition_note': 'Text: ' + AF_NOTE,
 },
 {
  'slug': 'late-have-i-loved-thee-augustine-confessions-x-27',
  'title': '“Late Have I Loved Thee”: Confessions X.27, “Too Late Loved I Thee”',
  'description': 'Who wrote “Late have I loved thee”? Augustine, in Confessions X.27. Read the passage in E. B. Pusey’s free English translation, with context.',
  'question': 'Who wrote “Late have I loved thee”? Augustine’s Confessions X.27',
  'eyebrow': 'Augustine',
  'answer': ('The words come from Augustine of Hippo’s Confessions, Book X, chapter 27, which E. B. Pusey translates as “Too late loved I Thee, O Thou Beauty of ancient days, yet ever new!” '
             'Augustine says that God was within and he was abroad, searching among created things, and that God called, shouted, and broke through his deafness.'),
  'passages': [
   {'work': CW, 'edition': CF, 'loc': 'Book X, chapter 27', 'url': '/work/confessions/ch/10-book-x/',
    'quote': 'Too late loved I Thee, O Thou Beauty of ancient days, yet ever new! too late I loved Thee! And behold, Thou wert within, and I abroad, and there I searched for Thee; deformed I, plunging amid those fair forms which Thou hadst made.'},
   {'work': CW, 'edition': CF, 'loc': 'Book X, chapter 27', 'url': '/work/confessions/ch/10-book-x/',
    'quote': 'Thou wert with me, but I was not with Thee. Things held me far from Thee, which, unless they were in Thee, were not at all.'},
   {'work': CW, 'edition': CF, 'loc': 'Book X, chapter 27', 'url': '/work/confessions/ch/10-book-x/',
    'quote': 'Thou calledst, and shoutedst, and burstest my deafness. Thou flashedst, shonest, and scatteredst my blindness.'},
   {'work': CW, 'edition': CF, 'loc': 'Book X, chapter 27', 'url': '/work/confessions/ch/10-book-x/',
    'quote': 'Thou touchedst me, and I burned for Thy peace.'},
  ],
  'context': [
   'The popular wording “Late have I loved thee” is a different rendering. The Pusey translation hosted here reads “Too late loved I Thee,” and other English translations word the sentence differently, so a quotation should name the translation it comes from. Our guide to [free translations of Augustine’s Confessions](/guides/best-free-translations-of-augustine-confessions/) lists the options.',
   'The passage sits in Book X of the Confessions. The lines are a prayer, addressed to God, and the paragraph that follows them in this edition turns to Augustine’s present struggle, beginning “When I shall with my whole self cleave to Thee, I shall no where have sorrow or labour.” This page quotes only the first paragraph.',
   'Many quotations attributed to Augustine online are not in his works. For a check on a line you have met, see our guide to [misattributed quotations of St. Augustine](/guides/misattributed-st-augustine-quotes/).',
  ],
  'keep_reading': [
   {'label': 'Confessions, Book X (chapter page)', 'url': '/work/confessions/ch/10-book-x/'},
   {'label': 'Confessions: work page, editions, and downloads', 'url': '/work/confessions/'},
   {'label': 'Free translations of Augustine’s Confessions compared', 'url': '/guides/best-free-translations-of-augustine-confessions/'},
   {'label': 'Misattributed quotations of St. Augustine', 'url': '/guides/misattributed-st-augustine-quotes/'},
   {'label': 'What is time? Augustine, Confessions XI', 'url': '/guides/what-is-time-augustine-confessions-xi/'},
   {'label': 'Augustine of Hippo: author page', 'url': '/author/augustine-of-hippo/'},
  ],
  'edition_note': CF_NOTE,
 },
 {
  'slug': 'what-is-time-augustine-confessions-xi',
  'title': '“What Then Is Time?” Augustine, Confessions XI.14',
  'description': 'Augustine on time in Confessions XI.14: “If no one asks me, I know.” Read the passage in E. B. Pusey’s free English translation, with context.',
  'question': 'What is time? “If no one asks me, I know”: Augustine, Confessions XI.14',
  'eyebrow': 'Augustine',
  'answer': ('In Confessions, Book XI, chapter 14, Augustine asks “What then is time?” and answers that if no one asks him he knows, but if he wishes to explain it to one who asks, he does not. '
             'He argues that the past is no longer and the future is not yet, and that a present which never passed into the past would be eternity, not time.'),
  'passages': [
   {'work': CW, 'edition': CF, 'loc': 'Book XI, chapter 14', 'url': '/work/confessions/ch/11-book-xi/',
    'quote': 'At no time then hadst Thou not made any thing, because time itself Thou madest.'},
   {'work': CW, 'edition': CF, 'loc': 'Book XI, chapter 14', 'url': '/work/confessions/ch/11-book-xi/',
    'quote': 'For what is time? Who can readily and briefly explain this? Who can even in thought comprehend it, so as to utter a word about it?'},
   {'work': CW, 'edition': CF, 'loc': 'Book XI, chapter 14', 'url': '/work/confessions/ch/11-book-xi/',
    'quote': 'What then is time? If no one asks me, I know: if I wish to explain it to one that asketh, I know not:'},
   {'work': CW, 'edition': CF, 'loc': 'Book XI, chapter 14', 'url': '/work/confessions/ch/11-book-xi/',
    'quote': 'Those two times then, past and to come, how are they, seeing the past now is not, and that to come is not yet? But the present, should it always be present, and never pass into time past, verily it should not be time, but eternity.'},
  ],
  'context': [
   'The question is raised in a prayer. Augustine has just said that God made all things and that “no times are coeternal with Thee, because Thou abidest,” and the question follows from it: if God made time, what is it? He does not give a definition in this passage. He says that time is something we speak of familiarly and understand when we hear it, and that the difficulty appears when we try to explain it.',
   'The argument that follows in the same chapter is about how past and future can be said to be. He notes that we call a time long or short, but only of the past or the future, and that the past “is not now” and the future “is not yet.” This page quotes the opening of that argument and does not follow it to the end of the book. Read [Book XI](/work/confessions/ch/11-book-xi/) for the rest.',
   'The passage is often quoted as “What then is time? If no one asks me, I know; if I wish to explain it to one who asks, I know not.” The wording here is from the Pusey translation, and other translations differ.',
  ],
  'keep_reading': [
   {'label': 'Confessions, Book XI (chapter page)', 'url': '/work/confessions/ch/11-book-xi/'},
   {'label': 'Confessions: work page, editions, and downloads', 'url': '/work/confessions/'},
   {'label': '“Late have I loved thee”: Confessions X.27', 'url': '/guides/late-have-i-loved-thee-augustine-confessions-x-27/'},
   {'label': 'Free translations of Augustine’s Confessions compared', 'url': '/guides/best-free-translations-of-augustine-confessions/'},
   {'label': 'Augustine, The City of God', 'url': '/work/city-of-god/'},
   {'label': 'Augustine of Hippo: author page', 'url': '/author/augustine-of-hippo/'},
  ],
  'edition_note': CF_NOTE,
 },
 {
  'slug': 'our-heart-is-restless-until-it-rests-in-thee-augustine',
  'title': '“Our Heart Is Restless”: Augustine, Confessions I.1',
  'description': 'Who wrote “our heart is restless until it rests in thee”? Augustine, in Confessions I.1. Read the lines in E. B. Pusey’s free English translation.',
  'question': 'Who wrote “our heart is restless until it rests in thee”? Augustine’s Confessions',
  'eyebrow': 'Augustine',
  'answer': ('The line is from the opening of Augustine of Hippo’s Confessions, Book I, chapter 1. In E. B. Pusey’s translation, Augustine says to God, “Thou madest us for Thyself, and our heart is restless, until it repose in Thee.”'),
  'passages': [
   {'work': CW, 'edition': CF, 'loc': 'Book I, chapter 1', 'url': '/work/confessions/ch/01-book-i/',
    'quote': 'Great art Thou, O Lord, and greatly to be praised; great is Thy power, and Thy wisdom infinite.'},
   {'work': CW, 'edition': CF, 'loc': 'Book I, chapter 1', 'url': '/work/confessions/ch/01-book-i/',
    'quote': 'Thou awakest us to delight in Thy praise; for Thou madest us for Thyself, and our heart is restless, until it repose in Thee.'},
  ],
  'context': [
   'The popular wording, “our heart is restless until it rests in thee,” is a different rendering of the sentence. The Pusey translation hosted here reads “until it repose in Thee,” and other translations word it differently, so a quotation should name the translation it comes from. Our guide to [free translations of Augustine’s Confessions](/guides/best-free-translations-of-augustine-confessions/) lists the options.',
   'The lines are the beginning of the book, and they are addressed to God as praise. Augustine goes straight on to ask whether it is first to call on God or to praise him, and whether to know God or to call on him, since a person who does not know God may call on him as other than he is. This page quotes only the first sentences and does not summarize the rest of the Confessions.',
   'For a later passage that takes up the same theme of seeking God, read [Confessions X.27](/guides/late-have-i-loved-thee-augustine-confessions-x-27/). If you have met a line attributed to Augustine that you cannot find, see [misattributed quotations of St. Augustine](/guides/misattributed-st-augustine-quotes/).',
  ],
  'keep_reading': [
   {'label': 'Confessions, Book I (chapter page)', 'url': '/work/confessions/ch/01-book-i/'},
   {'label': 'Confessions: work page, editions, and downloads', 'url': '/work/confessions/'},
   {'label': 'Free translations of Augustine’s Confessions compared', 'url': '/guides/best-free-translations-of-augustine-confessions/'},
   {'label': '“Late have I loved thee”: Confessions X.27', 'url': '/guides/late-have-i-loved-thee-augustine-confessions-x-27/'},
   {'label': 'Misattributed quotations of St. Augustine', 'url': '/guides/misattributed-st-augustine-quotes/'},
   {'label': 'Augustine of Hippo: author page', 'url': '/author/augustine-of-hippo/'},
  ],
  'edition_note': CF_NOTE,
 },
]
