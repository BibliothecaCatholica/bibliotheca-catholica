#!/usr/bin/env python3
"""Validate the chapter and story maps in tools/text_pages.py and write data/text-pages.json/.js.

For each hosted edition: the file's SHA-256 must equal the edition's `sha256` in data/library.json,
every heading must occur exactly once after `start_after`, in order, and each part's first and last
paragraphs must start and end with the words Research mapped. A part runs from its heading block to
the block before the next heading (a bare Roman numeral printed above a heading is left out); the
last part ends before the Project Gutenberg (or hosted-text) END marker. Part of `npm run build`.

    python3 tools/build_text_pages.py
"""
import hashlib,json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
import text_pages as TP
from reader_formatting import structure_for
SIZE=35  # reader section size (read() in scripts/library.js)
SLUG=re.compile(r'^\d\d-[a-z0-9]+(?:-[a-z0-9]+)*$')
def split_text(raw):
    """Same as splitText() in scripts/library.js: blank-line blocks, trimmed, empties dropped."""
    return [p.strip() for p in re.split(r'\n\s*\n',raw.replace('\r','')) if p.strip()]
def norm(s):return re.sub(r'\s+',' ',s).strip().casefold()
def words(s):return len(re.sub(r'[_\[\]]',' ',s).split())
# Part D, "Beautiful editions" (owner brief; Orthodoxy pilot, November 14-15, 2026): editions presented as designed
# books: a title-page work page (facts line, three choices, About this edition), chapter openers and endings.
PART_D={
    'disciplinary-decrees-of-the-general-councils':{'about':'Internet Archive scan transcription of H. J. Schroeder, Disciplinary Decrees of the General Councils (St. Louis: B. Herder Book Co., 1937). His English translation of the canons and decrees of the eighth to the eighteenth general councils, one section for each council, headed as the book prints it. His histories, commentary, and notes, and the Latin and Greek texts, are left out. The section titles are this site’s own. No words were changed.'},
    'seven-ecumenical-councils':{'about':'Internet Archive scan transcription of Henry R. Percival, The Seven Ecumenical Councils (1900; public domain). All seven ecumenical councils, from First Nicaea to Second Nicaea, with Percival’s notes and excursuses. The section titles are this site’s own. The Greek in the notes was checked against the page images by an AI model, not proofread by a person.'},
    'orthodoxy':{'about':'Project Gutenberg #130: the 1908 first edition text, with Chesterton’s Preface. The nine chapters and the title page follow Gutenberg’s own HTML for the same eBook, matched word for word with the hosted text; no words were changed.'},
    # Batch 1 (November 15, 2026). Each sentence restates the edition's own record in data/library.json and its map.
    'story-of-a-soul':{'about':'Project Gutenberg #16772: the Thomas N. Taylor translation, with the additional writings and sayings of his edition. The eleven chapters of the autobiography follow Gutenberg’s own HTML for the same eBook, matched with the hosted text; no words were changed.'},
    'innocence-father-brown':{'about':'Project Gutenberg #204: the first Father Brown collection, twelve stories. Story divisions follow the site’s map of the hosted text; no words were changed.'},
    'wisdom-father-brown':{'about':'Project Gutenberg #223: the second collection, first published in 1914 (London: Cassell), twelve stories. Story divisions follow the site’s map of the hosted text; no words were changed.'},
    'secret-father-brown':{'about':'Project Gutenberg #70175: first published in 1927 (London: Cassell and Company), eight stories between an opening and a closing frame story. Story divisions follow the site’s map of the hosted text; no words were changed.'},
    'incredulity-father-brown':{'about':'The Standard Ebooks text (CC0), corrected to the wording of the 1926 Cassell printings, eight stories. Each correction is listed in the edition’s provenance record. Story divisions follow the site’s map of the hosted text.'},
    # Batch 2 (November 15, 2026). Each sentence restates the edition's record in data/library.json and its map.
    'heretics':{'about':'Project Gutenberg #470: first published in 1905 (John Lane); the transcription follows the twelfth edition (John Lane Company, New York, 1919). Twenty chapters, divided as the hosted text heads them; no words were changed.'},
    'ball-and-cross':{'about':'Project Gutenberg #5265: first published in 1909 (New York: John Lane; London: Wells Gardner, Darton, 1910). Twenty chapters, divided as the hosted text heads them; no words were changed.'},
    'man-thursday':{'about':'Project Gutenberg #1695: The Man Who Was Thursday: A Nightmare. Fifteen chapters, divided as the hosted text heads them; no words were changed.'},
    'chesterton-francis':{'about':'Project Gutenberg #63084: St. Francis of Assisi. Ten chapters, divided as the hosted text heads them; the publisher’s list that follows stays in the reader. No words were changed.'},
    'grammar-assent':{'about':'Project Gutenberg #34022: ten chapters in two parts, divided as the hosted text heads them; the notes at the end stay with the last chapter. No words were changed.'},
    'development-doctrine':{'about':'Project Gutenberg #35110: twelve chapters in two parts, divided as the hosted text heads them; the introduction stays in the reader. No words were changed.'},
    'paradoxes-catholicism':{'about':'Project Gutenberg #16309: sermons preached in England, New York (Lent 1912), and Rome (Lent 1913), published in 1913 (London: Longmans, Green). Eleven chapters, divided as the hosted text heads them; the introduction stays in the reader. No words were changed.'},
    'life-of-teresa':{'about':'Project Gutenberg #8120: the autobiography in David Lewis’s translation. Forty chapters, divided as the hosted text heads them, each titled by the first line of its summary; the prologue and the Relations stay in the reader. No words were changed.'},
    'apologia':{'about':'Project Gutenberg #19690: seven parts, divided as the hosted text heads them; the Postscriptum stays in the reader. No words were changed.'},
    'virgin-saints-and-martyrs':{'about':'Project Gutenberg #53841: Gutenberg’s title page names Thomas Y. Crowell & Co., New York, 1901; illustrations by F. Anger. Eighteen lives, divided as the hosted text heads them; each plate caption stays in the reader. No words were changed.'},
    # Chesterton editions (November 15, 2026). Each sentence restates the edition's record and its map.
    'catholic-church-conversion':{'about':'Project Gutenberg #76305: the Macmillan, New York printing of 1927 in the Calvert Series. Six chapters, divided as the hosted text heads them; no words were changed.'},
    'ballad-white-horse':{'about':'Project Gutenberg #1719: first published in 1911 (London: Methuen). Eight books, divided as the hosted text heads them; the dedication stays in the reader. No words were changed.'},
    'whats-wrong-world':{'about':'Project Gutenberg #1717: first published in 1910. Forty-six chapters in five parts and three closing notes, divided as the hosted text heads them; the dedication stays in the reader. No words were changed.'},
    'manalive':{'about':'Project Gutenberg #1718: the Thomas Nelson and Sons text of 1912. Ten chapters in two parts, divided as the hosted text heads them; no words were changed.'},
    'club-queer-trades':{'about':'Project Gutenberg #1696: first published in 1905. Six stories, divided as the hosted text heads them; no words were changed.'},
    'short-history-england':{'about':'Project Gutenberg #20897: first published in 1917; transcribed from a Chatto & Windus, London printing. Eighteen chapters, divided as the hosted text heads them; no words were changed.'},
    'man-who-knew-too-much':{'about':'Project Gutenberg #1720: first published in 1922. Eight Horne Fisher stories, divided as the hosted text heads them; no words were changed.'},
    'flying-inn':{'about':'Project Gutenberg #59239: the John Lane Company, New York printing (copyright 1914). Twenty-five chapters, divided as the hosted text heads them; no words were changed.'},
    'trees-of-pride':{'about':'Project Gutenberg #1721: first published in 1922. Four chapters, divided as the hosted text heads them; no words were changed.'},
    # Orthodoxy flow batch 1 (November 19, 2026). Each sentence restates the edition's record and its map.
    'confessions':{'about':'Project Gutenberg #3296: the translation by E. B. Pusey. Thirteen books, divided as the hosted text heads them; no words were changed.'},
    'betrothed':{'about':'Project Gutenberg #35155: the English translation published in London by Richard Bentley in 1834 (Standard Novels). Thirty-seven chapters, divided as the hosted text heads them; the transcriber’s note stays in the reader. No words were changed.'},
    'revelations-divine-love':{'about':'Project Gutenberg #52958: Grace Warrack’s version (London: Methuen, 1901). Julian’s eighty-six chapters, divided as the hosted text heads them; Warrack’s introduction stays in the reader. No words were changed.'},
    # Orthodoxy flow batch 2 (November 19, 2026). Each sentence restates the edition's record and its map.
    'bede-ecclesiastical-history':{'about':'Project Gutenberg #38326: A. M. Sellar’s revised translation (London: George Bell and Sons, 1907). Five books, divided as the hosted text heads them; the preface, index, and footnotes stay in the reader. No words were changed.'},
    'consolation-philosophy':{'about':'Project Gutenberg #14328: H. R. James’s translation (London: Elliot Stock, 1897). Five books, each with its summary, songs, and prose, divided as the hosted text heads them; the introduction, epilogue, and notes stay in the reader. No words were changed.'},
    'abandonment':{'about':'Project Gutenberg #52057: Ella McMahon’s translation, edited by H. Ramière (New York: Benziger Brothers, 1887). Thirty-three chapters in three books, divided as the hosted text heads them; the appendix of prayers stays in the reader. No words were changed.'},
    # Orthodoxy flow batch 3 (November 20, 2026). Each sentence restates the edition's record and its map.
    'catherine-letters':{'about':'Project Gutenberg #7403: Vida D. Scudder’s translation and selection (1905). Sixty letters in the book’s sections, divided as the hosted text heads them, each with the editor’s note that introduces it; the introduction and tables stay in the reader. No words were changed.'},
    'apostolic-fathers':{'about':'Project Gutenberg #77576: the Ante-Nicene Christian Library, vol. I (Edinburgh: T. & T. Clark, 1870). Twenty-two parts, one for each writing as the volume heads it, with its introductory notice; the indexes stay in the reader. No words were changed.'},
    'europe-faith':{'about':'Project Gutenberg #8442: Hilaire Belloc’s Europe and the Faith. The Introduction and ten chapters, divided as the hosted text heads them; no words were changed.'},
    # Orthodoxy flow batch 4 (November 20, 2026). Each sentence restates the edition's record and its map.
    'idea-university':{'about':'Project Gutenberg #24526: Newman’s The Idea of a University. Nine discourses and ten lectures and essays, divided as the hosted text heads them; the preface, index, and notes stay in the reader. No words were changed.'},
    'aquinas-prayer-contemplative':{'about':'Project Gutenberg #22295: Hugh Pope’s translation (London: R. & T. Washbourne, 1914). Nine questions from the Summa, divided as the hosted text heads them; the introduction and indexes stay in the reader. No words were changed.'},
    'glories-of-mary':{'about':'Project Gutenberg #72411: the second American edition (New York: Edward Dunigan and Brother, 1852). Ten chapters on the Salve Regina, nine discourses, and the devotions that follow, divided as the hosted text heads them; the footnotes stay in the reader. No words were changed.'},
    # Councils Part 3 (November 20, 2026). The sentence restates the edition's record and its map.
    'council-of-trent':{'about':'J. Waterworth’s translation (London: C. Dolman, 1848), in the Hanover Historical Texts transcription served by Papal Encyclicals Online. The bull of indiction and the twenty-five sessions, each headed by its source page’s own title; the preface and the transcribers’ notes stay in the reader. No words were changed.'},
    # Chesterton polish batch 1 (November 21, 2026). Each sentence restates the edition's record and its map.
    'everlasting-man':{'about':"Project Gutenberg #65688: the Hodder and Stoughton, London text, printed by T. and A. Constable. The introduction, fourteen chapters in two parts, the conclusion, and two appendices, divided as the hosted text heads them; the prefatory note and the transcriber's note stay in the reader. No words were changed."},
    'tremendous-trifles':{'about':'Project Gutenberg #8092: first published in 1909. Thirty-nine essays, divided as the hosted text heads them; no words were changed.'},
    'new-jerusalem':{'about':'Project Gutenberg #13468: first published in 1920. Thirteen chapters and the conclusion, divided as the hosted text heads them; the preface stays in the reader. No words were changed.'},
    # Chesterton polish batch 2 (November 21, 2026). Each sentence restates the edition's record and its map.
    'charles-dickens-critical-study':{'about':'Project Gutenberg #68682: first published in 1906; the transcribed copy is the Dodd, Mead & Company, New York printing of 1911. Twelve chapters, divided as the hosted text heads them; no words were changed.'},
    'poet-and-lunatics':{'about':'Project Gutenberg Australia #0900711: first published in 1929. Eight stories of Gabriel Gale, divided as the hosted text heads them; no words were changed.'},
    'return-don-quixote':{'about':'Project Gutenberg Australia #0900401: first published in 1927. Nineteen chapters, divided as the hosted text heads them; no words were changed.'},
    # Chesterton polish batch 3 (November 21, 2026). Each sentence restates the edition's record and its map.
    'william-cobbett':{'about':'Project Gutenberg Australia #0900441: first published in 1925. Seven chapters, divided as the hosted text heads them; no words were changed.'},
    'robert-louis-stevenson-1927':{'about':'Project Gutenberg Australia #0900631: first published in 1927. Ten chapters, divided as the hosted text heads them; no words were changed.'},
    'irish-impressions':{'about':'Project Gutenberg #61758: first published in 1919; the transcribed copy is the second impression (Collins, London, January 1920). Nine chapters, divided as the hosted text heads them; no words were changed.'},
    # Chesterton polish batch 4 (November 21, 2026). Each sentence restates the edition's record and its map.
    'napoleon-notting-hill':{'about':'Project Gutenberg #20058: first published in 1904; the transcribed copy is the John Lane: The Bodley Head printing of 1904. Fifteen chapters in five books, divided as the hosted text heads them; the dedication and the list of illustrations stay in the reader. No words were changed.'},
    'victorian-age-literature':{'about':'Project Gutenberg #18639: first published in 1913; the transcribed copy is a Home University Library printing (New York and London). Four chapters, divided as the hosted text heads them; no words were changed.'},
    'four-faultless-felons':{'about':'Project Gutenberg Australia #0300781: first published in 1930. The prologue and four stories of six chapters each, divided as the hosted text heads them; no words were changed.'},
    # Chesterton polish batch 5 (November 21, 2026). Each sentence restates the edition's record and its map.
    'eugenics-other-evils':{'about':'Project Gutenberg #25308: first published in 1922; the transcribed copy is the Cassell and Company printing of 1922. Seventeen chapters in two parts, divided as the hosted text heads them; the note to the reader stays in the reader. No words were changed.'},
    'tales-long-bow':{'about':'Project Gutenberg #69185: first published in 1925; the transcribed copy is the Dodd, Mead and Company, New York printing. Eight tales, divided as the hosted text heads them; no words were changed.'},
    # Douay-Rheims Wisdom and Ecclesiasticus (November 21, 2026). Each sentence restates the edition's record and its map.
    'book-of-wisdom-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the nineteen chapters of the Book of Wisdom, each verse a paragraph with its number."},
    'ecclesiasticus-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the fifty-one chapters of Ecclesiasticus, each verse a paragraph with its number."},
    'prophecy-of-ezechiel-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the forty-eight chapters of The Prophecy of Ezechiel, each verse a paragraph with its number."},
    'galatians-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the six chapters of The Epistle of St. Paul to the Galatians, each verse a paragraph with its number."},
    'timothy-1-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the six chapters of The First Epistle of St. Paul to Timothy, each verse a paragraph with its number."},
    'philemon-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the one chapters of The Epistle of St. Paul to Philemon, each verse a paragraph with its number."},
    'peter-2-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the three chapters of The Second Epistle of St. Peter, each verse a paragraph with its number."},
    'john-2-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the one chapters of The Second Epistle of St. John, each verse a paragraph with its number."},
    'book-of-psalms-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the 150 chapters of The Book of Psalms, each verse a paragraph with its number."},
    'gospel-of-matthew-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the twenty-eight chapters of The Gospel According to St. Matthew, each verse a paragraph with its number."},
    'gospel-of-mark-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the sixteen chapters of The Gospel According to St. Mark, each verse a paragraph with its number."},
    'gospel-of-luke-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the twenty-four chapters of The Gospel According to St. Luke, each verse a paragraph with its number."},
    'gospel-of-john-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the twenty-one chapters of The Gospel According to St. John, each verse a paragraph with its number."},
    'acts-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the twenty-eight chapters of The Acts of the Apostles, each verse a paragraph with its number."},
    'romans-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the sixteen chapters of The Epistle of St. Paul to the Romans, each verse a paragraph with its number."},
    'corinthians-1-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the sixteen chapters of The First Epistle of St. Paul to the Corinthians, each verse a paragraph with its number."},
    'corinthians-2-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the thirteen chapters of The Second Epistle of St. Paul to the Corinthians, each verse a paragraph with its number."},
    'ephesians-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the six chapters of The Epistle of St. Paul to the Ephesians, each verse a paragraph with its number."},
    'philippians-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the four chapters of The Epistle of St. Paul to the Philippians, each verse a paragraph with its number."},
    'colossians-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the four chapters of The Epistle of St. Paul to the Colossians, each verse a paragraph with its number."},
    'thessalonians-1-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the five chapters of The First Epistle of St. Paul to the Thessalonians, each verse a paragraph with its number."},
    'thessalonians-2-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the three chapters of The Second Epistle of St. Paul to the Thessalonians, each verse a paragraph with its number."},
    'timothy-2-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the four chapters of The Second Epistle of St. Paul to Timothy, each verse a paragraph with its number."},
    'titus-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the three chapters of The Epistle of St. Paul to Titus, each verse a paragraph with its number."},
    'hebrews-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the thirteen chapters of The Epistle of St. Paul to the Hebrews, each verse a paragraph with its number."},
    'james-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the five chapters of The Catholic Epistle of St. James, each verse a paragraph with its number."},
    'peter-1-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the five chapters of The First Epistle of St. Peter, each verse a paragraph with its number."},
    'john-1-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the five chapters of The First Epistle of St. John, each verse a paragraph with its number."},
    'john-3-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the one chapters of The Third Epistle of St. John, each verse a paragraph with its number."},
    'jude-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the one chapters of The Catholic Epistle of St. Jude, each verse a paragraph with its number."},
    'apocalypse-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the twenty-two chapters of The Apocalypse of St. John, each verse a paragraph with its number."},
    'book-of-genesis-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the fifty chapters of The Book of Genesis, each verse a paragraph with its number."},
    'book-of-numbers-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the thirty-six chapters of The Book of Numbers, each verse a paragraph with its number."},
    'book-of-josue-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the twenty-four chapters of The Book of Josue, each verse a paragraph with its number."},
    'first-book-of-paralipomenon-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the twenty-nine chapters of The First Book of Paralipomenon, each verse a paragraph with its number."},
    'first-book-of-esdras-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the ten chapters of The First Book of Esdras, each verse a paragraph with its number."},
    'second-book-of-esdras-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the thirteen chapters of The Book of Nehemias (Second Esdras), each verse a paragraph with its number."},
    'first-book-of-kings-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the thirty-one chapters of The First Book of Kings, each verse a paragraph with its number."},
    'second-book-of-kings-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the twenty-four chapters of The Second Book of Kings, each verse a paragraph with its number."},
    'third-book-of-kings-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the twenty-two chapters of The Third Book of Kings, each verse a paragraph with its number."},
    'fourth-book-of-kings-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the twenty-five chapters of The Fourth Book of Kings, each verse a paragraph with its number."},
    'second-book-of-paralipomenon-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the thirty-six chapters of The Second Book of Paralipomenon, each verse a paragraph with its number."},
    'book-of-esther-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the sixteen chapters of The Book of Esther, each verse a paragraph with its number."},
    'first-book-of-machabees-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the sixteen chapters of The First Book of Machabees, each verse a paragraph with its number."},
    'second-book-of-machabees-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the fifteen chapters of The Second Book of Machabees, each verse a paragraph with its number."},
    'prophecy-of-isaias-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the sixty-six chapters of The Prophecy of Isaias, each verse a paragraph with its number."},
    'prophecy-of-jeremias-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the fifty-two chapters of The Prophecy of Jeremias, each verse a paragraph with its number."},
    'prophecy-of-baruch-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the six chapters of The Prophecy of Baruch, each verse a paragraph with its number."},
    'prophecy-of-osee-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the fourteen chapters of The Prophecy of Osee, each verse a paragraph with its number."},
    'prophecy-of-jonas-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the four chapters of The Prophecy of Jonas, each verse a paragraph with its number."},
    'prophecy-of-micheas-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the seven chapters of The Prophecy of Micheas, each verse a paragraph with its number."},
    'prophecy-of-aggeus-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the two chapters of The Prophecy of Aggeus, each verse a paragraph with its number."},
    'prophecy-of-zacharias-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the fourteen chapters of The Prophecy of Zacharias, each verse a paragraph with its number."},
    'lamentations-of-jeremias-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the five chapters of The Lamentations of Jeremias, each verse a paragraph with its number."},
    'prophecy-of-daniel-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the fourteen chapters of The Prophecy of Daniel, each verse a paragraph with its number."},
    'prophecy-of-joel-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the three chapters of The Prophecy of Joel, each verse a paragraph with its number."},
    'prophecy-of-amos-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the nine chapters of The Prophecy of Amos, each verse a paragraph with its number."},
    'prophecy-of-abdias-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the one chapters of The Prophecy of Abdias, each verse a paragraph with its number."},
    'prophecy-of-nahum-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the three chapters of The Prophecy of Nahum, each verse a paragraph with its number."},
    'prophecy-of-habacuc-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the three chapters of The Prophecy of Habacuc, each verse a paragraph with its number."},
    'prophecy-of-sophonias-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the three chapters of The Prophecy of Sophonias, each verse a paragraph with its number."},
    'prophecy-of-malachias-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the four chapters of The Prophecy of Malachias, each verse a paragraph with its number."},
    'book-of-exodus-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the forty chapters of The Book of Exodus, each verse a paragraph with its number."},
    'book-of-leviticus-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the twenty-seven chapters of The Book of Leviticus, each verse a paragraph with its number."},
    'book-of-deuteronomy-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the thirty-four chapters of The Book of Deuteronomy, each verse a paragraph with its number."},
    'book-of-judges-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the twenty-one chapters of The Book of Judges, each verse a paragraph with its number."},
    'book-of-ruth-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the four chapters of The Book of Ruth, each verse a paragraph with its number."},
    'book-of-tobias-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the fourteen chapters of The Book of Tobias, each verse a paragraph with its number."},
    'book-of-judith-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the sixteen chapters of The Book of Judith, each verse a paragraph with its number."},
    'book-of-job-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the forty-two chapters of The Book of Job, each verse a paragraph with its number."},
    'book-of-proverbs-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the thirty-one chapters of The Book of Proverbs, each verse a paragraph with its number."},
    'ecclesiastes-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the twelve chapters of Ecclesiastes, each verse a paragraph with its number."},
    'canticle-of-canticles-douay-rheims':{'about':"eBible.org's transcription of the Douay-Rheims American edition of 1899: the eight chapters of The Canticle of Canticles, each verse a paragraph with its number."},
    # Chesterton polish batch 6 (November 22, 2026). Each sentence restates the edition's record and its map.
    'robert-browning':{'about':'Project Gutenberg #13342: first published in 1903; the file does not name the printing it follows. Eight chapters; the index stays in the reader.'},
    'superstition-divorce':{'about':"Project Gutenberg #62680: first published in 1920; the transcribed copy is the John Lane Company, New York printing. Five chapters and a conclusion, as the book's contents lists them; the footnotes stay with the conclusion."},
    'the-defendant':{'about':'Project Gutenberg #12245: first published in 1901; the transcribed copy is the second edition (London: R. Brimley Johnson, 1902). The preface to the new edition, an introduction, and sixteen essays, each titled “A Defence of” something.'},
    # Chesterton polish batch 7 (November 23, 2026). Each sentence restates the edition's record and its map.
    'twelve-types':{'about':"Project Gutenberg #12491: first published in 1902 (London: Arthur L. Humphreys). Twelve essays on writers and historical figures, as the book's contents lists them."},
    'george-bernard-shaw':{'about':'Project Gutenberg #19535: first published in 1909; the transcribed copy is the John Lane Company, New York printing, copyright 1909. An introduction, a preface, and six chapters.'},
    'varied-types':{'about':'Project Gutenberg #14203: first published in 1903; the transcribed copy is the Dodd, Mead and Company, New York printing of September 1905. Twenty essays on writers and public figures, the twelve of Twelve Types among them.'},
    # Chesterton polish batch 8 (November 23, 2026). Each sentence restates the edition's record and its map.
    'all-things-considered':{'about':"Project Gutenberg #11505: first published in 1908; the transcribed copy is the ninth edition (November 1915). Thirty-five essays, as the book's contents lists them."},
    'alarms-discursions':{'about':"Project Gutenberg #9656: first published in 1910; the file does not name the printing it follows. Thirty-nine essays, the first an introductory essay on gargoyles, as the book's contents numbers them."},
    'miscellany-of-men':{'about':"Project Gutenberg #2015: first published in 1912; the file does not name the printing it follows. Thirty-eight essays, as the book's contents lists them."},
    # Chesterton polish batch 9 (November 23, 2026). Each sentence restates the edition's record and its map.
    'crimes-of-england':{'about':'Project Gutenberg #11554: first published in 1915; the file names MCMXVI (1916). Ten chapters, the first a letter to “Professor Whirlwind,” and a closing note on the word “English.”'},
    'uses-of-diversity':{'about':"Project Gutenberg #60057: first published in 1920; the transcribed copy is a Methuen & Co., London printing. Thirty-five essays, as the book's contents lists them; the publisher's catalogue at the end stays in the reader."},
    'fancies-versus-fads':{'about':"Project Gutenberg #60164: first published in 1923; the transcribed copy is a Methuen & Co., London printing. The author's introduction and thirty essays, as the book's contents lists them; a short closing passage the contents does not list stays with the last essay, and the publisher's catalogue at the end stays in the reader."},
    # Chesterton hand map: What I Saw in America (November 23, 2026). Each sentence restates the edition's record and its map.
    'what-i-saw-america':{'about':"Project Gutenberg #27250: first published in 1922; the transcribed copy is a Hodder and Stoughton, London printing. Nineteen chapters, as the book's contents lists them; the footnote stays with its chapter."},
    # Chapter maps batch 1 (December 10, 2026). Each sentence restates the edition's record and its map.
    'callista':{'about':'Project Gutenberg #30664: first published in 1855; the transcribed copy is a Longmans, Green and Co. new impression of 1904. Thirty-six chapters, divided as the hosted text heads them; the printer’s line and the footnotes that follow stay in the reader. No words were changed.'},
    'barbarism-of-berlin':{'about':'Project Gutenberg #11560: first published in 1914. An introduction, “The Facts of the Case,” and four chapters, divided as the hosted text heads them. No words were changed.'},
    'jesuit-martyrs-of-canada':{'about':'Faded Page #20240310: first published in 1925 (Toronto: Canadian Messenger); the transcription is accepted at 93.9% agreement with the scan, as its record notes. Ten chapters, divided as the hosted text heads them; the portrait captions that stand before each chapter stay in the reader. No words were changed.'},
    # Chapter maps batch 2 (December 10, 2026).
    'footsteps-at-the-lock':{'about':'Faded Page #20090501: first published in 1928 (London: Methuen). Twenty-five chapters, divided as the hosted text heads them; the transcriber’s notes at the end stay in the reader. No words were changed.'},
    'fabiola':{'about':'Project Gutenberg #62254: first published in 1854; the transcribed copy is the illustrated edition (Benziger Brothers, 1886). Fifty-six chapters in three parts, divided as the hosted text heads them; the prefaces stay in the reader. No words were changed.'},
    'appetite-of-tyranny':{'about':'Project Gutenberg #11605: first published in 1915. The introduction and four chapters, divided as the hosted text heads them; the “Letters to an Old Garibaldian” print no heading of their own and stay with the last chapter. No words were changed.'},
    # Chapter maps batch 3 (December 10, 2026).
    'walsh-worlds-debt-catholic-church':{'about':'Project Gutenberg Australia #1100451: first published in 1924 (Boston: The Stratford Company). Fifteen chapters, divided as the hosted text heads them; the preface and the notes at the end stay in the reader. No words were changed.'},
    'utopia-usurers':{'about':'Project Gutenberg #2134: first published in 1917. “A Song of Swords,” the nine essays of “Utopia of Usurers” as the book numbers them, and eighteen further essays, numbered here in the order the contents lists them. No words were changed.'},
    # Chapter maps batch 4 (December 11, 2026).
    'loss-and-gain':{'about':'Project Gutenberg #24574: first published anonymously in 1848; the transcribed copy is the eighth edition (Burns and Oates, London, 1881). Fifty chapters in three parts. The book numbers its chapters but does not title them, so each page is labelled by part and chapter number; no titles were added. The prefaces stay in the reader. No words were changed.'},
    'lord-world':{'about':'Project Gutenberg #14021: the file is dated Cambridge, 1907. A prologue and nineteen chapters in three books. The book numbers its chapters but does not title them, so each page is labelled by book and chapter number; no titles were added. No words were changed.'},
    'come-rack':{'about':'Project Gutenberg #15992: the author’s preface is dated 1912. Thirty-six chapters in four parts. The book numbers its chapters but does not title them, so each page is labelled by part and chapter number; no titles were added. The preface stays in the reader. No words were changed.'},
    'the-coward':{'about':'Faded Page #20170322: first published in 1912 (St. Louis: B. Herder). Twenty-six chapters in three parts. The book numbers its chapters but does not title them, so each page is labelled by part and chapter number; no titles were added. No words were changed.'},
    'cassidy-molders-of-the-medieval-mind':{'about':'Internet Archive scan transcription of the 1944 Herder printing (public domain, copyright not renewed). Six chapters, each headed as the book prints it. The introduction, bibliography, and index stay in the reader. No words were changed.'},
    'fichter-james-laynez':{'about':'Internet Archive scan transcription of the 1944 Herder printing (public domain, copyright not renewed). Twenty chapters and the appendixes, each headed as the book prints it. The appendix headed IV holds the letter on advice to a military leader, and the book prints no heading numbered V. The preface stays in the reader. No words were changed.'},
    'walsh-high-points-medieval-culture':{'about':'Internet Archive scan transcription of the 1937 Bruce printing (public domain, copyright not renewed), the corrected edition. Eighteen chapters, each headed as the book prints it. The general editor\'s preface stays in the reader. No words were changed.'},
    'furfey-mystery-of-iniquity':{'about':'Internet Archive scan transcription of the 1944 Bruce printing (public domain, copyright not renewed). Twelve chapters, each headed as the book prints it. The footnotes, which the book prints together at the end, and the index stay in the reader. No words were changed.'},
    'outline-of-sanity':{'about':'Internet Archive scan transcription of the 1927 Dodd, Mead printing (first published 1926; public domain). Six chapters. The scan prints the chapter numerals only in the contents, so each page takes its numeral from the contents list; the titles are the book\'s own. No words were changed.'},
    # Chapter maps batch 6 (December 13, 2026).
    'sabatier-francis':{'about':'Project Gutenberg #18787: Sabatier\'s French original appeared in 1894; the transcribed copy is Louise Seymour Houghton\'s English translation (Hodder and Stoughton, London, 1919). Twenty chapters of the life, each headed as the book prints it. The chapter printed a second time as XVII is shown as XVIII, after the order of the book\'s own contents. The preface and introduction, and the critical study of the sources that follows the life, stay in the reader. No words were changed.'},
    'life-legends-francis':{'about':'Project Gutenberg #6367: Hilarion Duerk\'s revised Jubilee Edition of the Life and Legends of St. Francis of Assisi, first written in French by Chalippe in 1727. Five books, each headed as the book prints it. The prefatory matter stays in the reader. No words were changed.'},
    # Chapter maps batch 7 (December 14, 2026).
    'legends-of-the-madonna':{'about':'Project Gutenberg #12047: first published in 1852; the transcribed copy is the corrected and enlarged edition (Houghton, Mifflin and Company, Boston, 1881). Ten sections: the four chapters of the introduction, then the devotional subjects in two parts and the historical subjects in four parts, each headed as the book prints it and labelled by its part. The prefaces stay in the reader. No words were changed.'},
    'spiritual-exercises-adapted':{'about':'Project Gutenberg #70790, our edition: Charles Coppens adapts the Exercises of Ignatius to an eight-day retreat and six triduums (St. Louis: B. Herder, 1916). A preparatory consideration, the eight days, and Triduums A to F, each its own page. A retreat manual for Jesuits, not an unabridged text of Ignatius. No words were changed.'},
    'sacred-legendary-art':{'about':'Project Gutenberg #69581: volume one of Anna Jameson’s Sacred and Legendary Art (first published 1848; Gutenberg’s title page reads sixth edition, London: Longmans, Green, and Co., 1870). An introduction, then the angels and archangels, the four Evangelists, the twelve Apostles and Barnabas, the Doctors of the Church, and Mary Magdalene, Martha, and Mary of Egypt, each in its own section under the book’s own headings. Volume two is a separate scan edition. No words were changed.'},
    'baring-gould-lives-january':{'about':'Project Gutenberg, our edition: volume 1 (January) of Baring-Gould’s Lives of the Saints, “New Edition in 16 Volumes” (London: John C. Nimmo, 1897). Each saint is its own page, with one page for each day’s list of saints and feasts, under the book’s own headings. Baring-Gould was an Anglican priest. No words were changed.'},
    'baring-gould-lives-february':{'about':'Project Gutenberg, our edition: volume 2 (February) of Baring-Gould’s Lives of the Saints, “New Edition in 16 Volumes” (London: John C. Nimmo, 1897). Each saint is its own page, with one page for each day’s list of saints and feasts, under the book’s own headings. Baring-Gould was an Anglican priest. No words were changed.'},
    'baring-gould-lives-march':{'about':'Project Gutenberg, our edition: volume 3 (March) of Baring-Gould’s Lives of the Saints, “New Edition in 16 Volumes” (London: John C. Nimmo, 1897). Each saint is its own page, with one page for each day’s list of saints and feasts, under the book’s own headings. Baring-Gould was an Anglican priest. No words were changed.'},
    'interior-castle':{'about':'Teresa of Avila\'s account of the soul as a castle of seven mansions, in the Benedictine translation printed in London in 1921. Seven pages, one for each set of mansions. No words were changed.'},
    'catholic-church-history':{'about':'Hilaire Belloc\'s 1926 essay on the Church and the writing of history. Five sections, each its own page, under the headings the book prints. No words were changed.'},
    'ancient-lives-saint-patrick':{'about':'Our edition of the 1883 collection of the oldest lives and writings of Saint Patrick, edited by James O\'Leary. Each work and each chapter of Jocelin\'s life is its own page. No words were changed.'},
    'child-book-of-saints':{'about':'William Canton\'s twenty stories of the saints for children, from the 1907 printing. Each story is its own page. No words were changed.'},
    'trial-of-john-jasper':{'about':'The 1914 mock trial of John Jasper for the murder of Edwin Drood, with Chesterton presiding. Eighteen parts, each its own page, under the headings the book prints. No words were changed.'},
    'anselm-proslogium-monologium-cur-deus-homo':{'about':'Anselm\'s four works in the Open Court translation of 1903. Six pages: the Proslogium, the Monologium, the reply on behalf of the fool, the apologetic, and the two books of Cur Deus Homo. No words were changed.'},
    # Chapter maps batch 13 (December 18, 2026).
    'gkc-as-mc':{'about':'Internet Archive scan transcription of the 1929 Methuen printing: thirty-five of the introductions Chesterton wrote for other writers\' books, chosen and edited by J. P. de Fonseka. Each is its own page, under the title the book prints. The letter to a child stays with the piece it follows, and the piece on William Cobbett stays with the one on Belloc, where the book prints no separate heading. The dedication, preface, and bibliography stay in the reader. The scan prints some headings with stray marks, which we left as printed. No words were changed.'},
    'grant-john-england':{'about':'Internet Archive scan transcription of the 1949 Bruce Publishing Company printing. An introduction, eleven chapters, and the bibliography. The book numbers its chapters but does not title them, so each page carries its number only; no titles were added. The chronology and front matter stay in the reader. No words were changed.'},
    'meyer-ancient-irish-poetry':{'about':'Internet Archive scan transcription of the 1911 Dutton issue of Kuno Meyer\'s translations. Seven groups of poems, each headed as the book prints it, then the Instructions of King Cormac. The Triads, which the book prints without a heading of their own, stay with the quatrains. The introduction and the notes stay in the reader. No words were changed.'},
    'samuel-johnson-meynell':{'about':'Internet Archive scan transcription of the 1911 Regent Library printing (London: Herbert and Daniel): selections from Johnson chosen by Alice Meynell, with an introduction by G. K. Chesterton. Eighteen sections, each headed as the book prints it. The calendar of events and the contents stay in the reader. No words were changed.'},
    'simplicity-and-tolstoy':{'about':'Internet Archive scan transcription of the 1912 Humphreys printing: four essays by Chesterton, each its own page. The scan prints each essay title twice, and both lines stay. No words were changed.'},
    'butler-eulalia-merida':{'about':'Alban Butler\'s life of the virgin martyr Eulalia of Merida, from the 1846 Derby printing of his Lives of the Saints (first published 1756 to 1759). One page, with the footnotes where the book prints them. A short life, so it is a single section. No words were changed.'},
    # Chapter maps batch 14 (December 18, 2026).
    'servile-state':{'about':'Project Gutenberg #64882: Hilaire Belloc\'s 1912 essay (London and Edinburgh: T. N. Foulis). The introduction, nine sections, the appendix on buying out, and the endnotes, each headed as the book prints it. The synopsis stays in the reader. No words were changed.'},
    'dickens-appreciations-criticisms':{'about':'Project Gutenberg #22362: Chesterton\'s introductions to the works of Dickens, gathered in one volume (London: J. M. Dent and Sons; New York: E. P. Dutton). An introduction, then one chapter for each work, in the order the book prints them. No words were changed.'},
    'legends-of-saint-patrick':{'about':'Our edition of Aubrey de Vere\'s Legends of Saint Patrick (Cassell and Company, 1889). The introduction and author\'s preface, thirteen poems, the epilogue, and the notes, each its own page. No words were changed.'},
    'poems-1915':{'about':'Project Gutenberg #31184: Chesterton\'s Poems (New York: John Lane Company). Seven groups, each headed as the book prints it: the three dedications, war poems, love poems, religious poems, rhymes for the times, miscellaneous poems, and ballades. The poems inside each group stay together. No words were changed.'},
    'wild-knight':{'about':'Project Gutenberg #12037: The Wild Knight and Other Poems. Each poem is its own page, under the title the book prints. The title poem is printed in two pieces, shown as I and II. No words were changed.'},
    'ballad-st-barbara':{'about':'Project Gutenberg #32167: The Ballad of St. Barbara and Other Verses. Each poem is its own page, with the four poems For Four Guilds together on one page and the six Songs of Education together on another. No words were changed.'},
    'wine-water-song':{'about':'Project Gutenberg #35115: Wine, Water, and Song, sixteen poems, each its own page under the title the book prints. No words were changed.'},
    'greybeards-at-play':{'about':'Project Gutenberg #14706: Greybeards at Play, rhymes and sketches by Chesterton. Three poems and the envoy, each headed as the book prints it. The dedication stays in the reader. The scan\'s encoding damage in one title is left as it is. No words were changed.'},
    'magic-fantastic-comedy':{'about':'Project Gutenberg #19094: Chesterton\'s play Magic, first printed in New York by the Knickerbocker Press in 1913. The prelude, Act II, and Act III, each its own page. No words were changed.'},
    'lord-kitchener':{'about':'Project Gutenberg #25795: Chesterton\'s short life of Lord Kitchener, one page. No words were changed.'},
    'divorce-versus-democracy':{'about':'Project Gutenberg #62467: Chesterton\'s pamphlet reprinted from Nash\'s Magazine. The preface and the essay, each its own page. No words were changed.'},
    'london-chesterton':{'about':'Project Gutenberg #62048: Chesterton\'s essay London, from the 1914 privately printed book with ten photographs by Alvin Langdon Coburn. One page; the list of plates stays in the reader. No words were changed.'},
    'do-we-agree':{'about':'Internet Archive scan transcription of the 1928 Cecil Palmer printing: the debate between Chesterton and Bernard Shaw, with Hilaire Belloc in the chair. A prefatory note and the debate, each its own page. No words were changed.'},
    # Chapter maps batch 16 (December 18, 2026).
    'butler-lives-january-march':{'about':'Project Gutenberg #20450: volume one of Alban Butler\'s Lives of the Saints (New York, 1895 edition), January to March. The advertisement, the two prefaces, the introductory discourse, the contents, and then one page for each day of the three months, with that day\'s saints and feasts together. Butler was an English Catholic priest of the eighteenth century. No words were changed.'},
    'butler-lives-july':{'about':'Project Gutenberg #49604: the July volume of Alban Butler\'s Lives of the Saints. One page for each day of July, with that day\'s saints and feasts together, then the footnotes and the transcriber\'s notes. No words were changed.'},
    'on-christian-doctrine':{'about':'Shaw translation (Nicene and Post-Nicene Fathers, series one, volume two): Augustine\'s four books, each chapter its own page under the title the translation prints. A few chapter headings are missing in the source text, and those chapters stay inside the page before them. The preface and the book headings stay with their pages, and the volume index is left in the reader. No words were changed.'},
    'baring-c':{'about':'Project Gutenberg Australia #0500731: Maurice Baring\'s novel C (1924), in two volumes. Walter Wright\'s introduction, then one page for each chapter the text prints a heading for, and the appendix. A few chapters whose headings the text does not carry stay inside the page before them. No words were changed.'},
    'catholic-encyclopedia-advent':{'about':'Francis Mershman\'s article Advent from the Catholic Encyclopedia (New York: Robert Appleton Company, 1907, volume 1, pages 165 to 166). One page. The title line was added at the top so the article could have a page of its own; no other words were changed.'},
    'catholic-encyclopedia-o-antiphons':{'about':'H. T. Henry\'s article O Antiphons from the Catholic Encyclopedia (New York: Robert Appleton Company, 1911, volume 11, page 173). One page. The title line was added at the top so the article could have a page of its own; no other words were changed.'},
    'chesterton-robert-louis-stevenson':{'about':'Internet Archive scan transcription of the Bookman Booklet on Stevenson (first published 1902; this printing New York: James Pott and Company). Chesterton and Nicoll\'s essays on one page, and the biographical note on another. The title line over the essays was added so they could have a page; no other words were changed.'},
    'william-blake':{'about':'Project Gutenberg #67639: Chesterton\'s William Blake (The Popular Library of Art, London: Duckworth and Company). One page. The title line was added at the top of the text so the essay could have a page of its own; no other words were changed. The list of illustrations and the publishers\' advertisements stay in the reader.'},
    'g-f-watts':{'about':'Project Gutenberg #64074: Chesterton\'s G. F. Watts (London: Duckworth and Company). One page. The title line was added at the top of the text so the essay could have a page of its own; no other words were changed. The list of photogravures stays in the reader.'},
    # Chapter maps batch 15 (December 18, 2026).
    'charles-dickens-bookman':{'about':'Project Gutenberg #61760: the Bookman Booklet on Dickens. Chesterton\'s essay, F. G. Kitton\'s biographical sketch, the notes on the illustrations, and the note on portraits, each its own page. No words were changed.'},
    'thomas-carlyle-bookman':{'about':'Project Gutenberg #71159: the Bookman Booklet on Carlyle. Chesterton\'s essay, the biographical note, and the note on portraits, each its own page. The publishers\' advertisements stay in the reader. No words were changed.'},
    'leo-tolstoy-bookman':{'about':'Project Gutenberg #62045: the Bookman Booklet on Tolstoy. Chesterton\'s essay, the two essays that follow it, and the biographical note, each its own page. No words were changed.'},
    'thackeray-bookman':{'about':'Project Gutenberg #62086: the Bookman Booklet on Thackeray. Chesterton\'s essay, the guide to the characters and places, Lewis Melville\'s biographical note, and the notes on portraits, each its own page. No words were changed.'},
    'tennyson-bookman':{'about':'Project Gutenberg #61764: the Bookman Booklet on Tennyson (New York: James Pott and Company; London: Hodder and Stoughton). Chesterton\'s essay, Richard Garnett\'s essay, and the biographical note, each its own page. No words were changed.'},
    'chesterton-calendar':{'about':'Project Gutenberg #45811: A Chesterton Calendar, a day-by-day book of passages from Chesterton (Kegan Paul, Trench, Trubner and Company). Twelve pages, one for each month, each running through every day of the month. The prefatory note stays in the reader. No words were changed.'},
    'superstitions-of-the-sceptic':{'about':'Internet Archive scan transcription of the 1925 Heffer printing (Cambridge: W. Heffer and Sons): Chesterton\'s address, with the editor\'s preface and the correspondence between the author and G. G. Coulton. Three pages. No words were changed.'},
    'queen-of-seven-swords':{'about':'Faded Page #20200364: the 1926 Sheed and Ward first edition of Chesterton\'s verse, with the dedicatory poem for J.S.P. Each of the twenty-five poems has its own page, including the seven poems on the Champions of Christendom. No words were changed.'},
    'sword-of-wood':{'about':'Project Gutenberg Australia #0900731: Chesterton\'s Christmas story, first published in 1928 as the first volume of the Woburn Series (London: Elkin Mathews and Marrot). One page. No words were changed.'},
    'discourses-to-mixed-congregations':{'about':'Our edition, transcribed from the scan of the 1849 London printing (Longman, Brown, Green, and Longmans) of Newman\'s sermons to Catholic congregations. Eighteen discourses, each its own page; the dedication, contents, and errata stay in the reader. The publisher\'s catalogue at the back is left out of the map. No words were changed.'},
    'friendship-of-christ':{'about':'Our edition, transcribed from the scan of the 1913 Longmans printing (fourth impression) of Robert Hugh Benson\'s sermons. Thirteen sermons in three parts: Christ in the interior soul, Christ in the exterior, and Christ in his historical life. The publisher\'s advertisements at the back are left out of the map. No words were changed.'},
    'of-the-love-of-god':{'about':'Our edition, transcribed from the scan of the 1888 Rivingtons printing of H. L. Sidney Lear\'s translation of St. Francis de Sales, read a second time so that the printed chapter headings are restored. Twelve books, each with its chapters, 188 chapters in all. The headings were placed by machine from the page images and a few may stand a paragraph early or late. No words were changed.'},
    'spiritual-combat':{'about':'Our edition, transcribed from the scan of the 1875 Rivingtons printing of Lorenzo Scupoli\'s Spiritual Combat, read a second time so that the printed chapter headings are restored. Three books: the Combat in 66 chapters, its Supplement in 38, and the Path of Paradise in 16. The publisher\'s list at the back is left out of the map. No words were changed.'},
    'hopkins-poems':{'about':'Project Gutenberg #22403: Robert Bridges\'s first edition of the poems (London: Humphrey Milford, 1918). Seventy-two poems in the book\'s three groups, each its own page under the number the book prints; a poem the book leaves untitled is labelled by its opening words. The file numbers poem 58 as 53. The author\'s preface and the editor\'s notes stay in the reader. No words were changed.'},
    'prudentius-eulalia':{'about':'Our edition, transcribed from the scan of F. St. J. Thackeray\'s Translations from Prudentius (London: George Bell and Sons, 1890): the ten stanzas he selected from the hymn to St. Eulalia, the Latin and his English verse in the order the book prints them. One page. No words were changed.'},
    'the-thing':{'about':'Our edition, transcribed from the scan of the 1930 Dodd, Mead printing (New York), read a second time so that the printed chapter headings are restored. Thirty-four essays, numbered II to XXXV as the book numbers them; the Introduction, which the book counts as chapter I, stays in the reader. No words were changed.'},
    'resurrection-of-rome':{'about':'Our edition, transcribed from the scan of the 1930 Dodd, Mead printing, read a second time so that the printed chapter headings are restored. Six chapters. No words were changed.'},
    'introduction-to-the-devout-life':{'about':"Our edition, transcribed from the scan of the undated F. Pustet printing (about 1900), read a second time so that the printed chapter headings are restored. One hundred and nineteen chapters, grouped under the five parts of the book. The author's preface and the closing conference stay in the reader. No words were changed."},
    'on-the-priesthood':{'about':"Our edition, transcribed from the scan of the 1866 Williams and Norgate printing of B. Harris Cowper's translation, read a second time so that the printed chapter headings are restored. Sixty-five chapters, grouped under the six books, each with the title its book's summary gives it. No words were changed."},
    'moore-prayer':{'about':'Our edition, transcribed from the scan of the 1931 B. Herder printing, read a second time so that the printed chapter headings are restored. Fifteen chapters; the preface and the index stay in the reader. No words were changed.'},
    'way-of-perfection':{'about':"Our edition, transcribed from the scan of the 1919 Thomas Baker printing (second edition) of the Stanbrook Benedictines' translation, read a second time so that the printed chapter headings are restored. Forty-two chapters, each titled from the first sentence of its printed heading. The editor's introduction and the saint's own stay in the reader. No words were changed."},
    'haas-rights-and-wrongs-in-industry':{'about':'Our edition, transcribed from the scan of the 1933 Paulist Press pamphlet, read a second time so that the three printed chapter headings are restored. No words were changed.'},
    'dialogues-of-saint-gregory':{'about':"Our edition, transcribed from the scan of the 1911 Philip Lee Warner printing (the 1608 English translation, edited by Edmund G. Gardner), read a second time so that the chapter headings, printed in black letter, are restored from the page images. One hundred and forty-eight chapters grouped under the four books, with the prologue of each of the first three books. The editor's introduction and notes stay in the reader. No words were changed."},
    'mirror-of-perfection':{'about':'Our edition, transcribed from the scan of the Burns and Oates printing of Constance, Countess De La Warr\'s translation, with Father Cuthbert\'s introduction. Thirteen chapters. The preface, translator\'s note, and contents stay in the reader. No words were changed.'},
    'minor-works-of-st-teresa':{'about':'Our edition, transcribed from the scan of the 1913 Thomas Baker printing of the Stanbrook Benedictines\' translation. The poems, the sixteen exclamations, and the conceptions of the love of God, each piece with its own page. The maxims, the papers from her breviary, the account of her last days, and the canonisation stay in the reader after the last page. No words were changed.'},
    'confessions-of-a-convert':{'about':'Our edition, transcribed from the scan of the 1913 Longmans printing (new impression) of Robert Hugh Benson\'s account of his conversion. The book numbers its sections but prints no chapter titles, so the eight pages are labelled by chapter number: each opens where the numbering of sections starts again. A blank line was added after the section sign that opens chapters two to eight, so that it can serve as a heading; no words were changed.'},
    'fenelon-letters-to-women':{'about':'Our edition, transcribed from the scan of the 1877 Rivingtons printing of the letters of Archbishop Fénelon to women, in the translation published by Rivingtons. 138 letters, each its own page, numbered as the book numbers them. Where the scan has lost a numeral, the letter keeps its place in the order. No words were changed.'},
    'generally-speaking':{'about':'Our edition, transcribed from the scan of the 1929 American printing (New York: Dodd, Mead and Company) of the 1928 collection. Forty-two essays, each its own page, under the numbers and titles the book prints. Not a manual proofread. No words were changed.'},
    'von-hugel-essays-addresses':{'about':'Faded Page #20241220: first published in 1921 (London: J. M. Dent). Three parts, the three groups of papers the book prints: religion in general and theism; the teaching of Jesus and Christianity in general; and the Church and Catholicism. Each paper stays inside its part, in the order the book prints. No words were changed.'},
    # Chapter maps batch 8 (December 17, 2026).
    'ayscough-faustula':{'about':'Internet Archive scan transcription of the 1912 Benziger printing (public domain). Forty-seven chapters in three parts. The book numbers its chapters but does not title them, so each page is labelled by part and chapter number; no titles were added. The part divisions stay in the reader. No words were changed.'},
    'catechism-of-the-council-of-trent':{'about':'Internet Archive scan transcription of the Donovan translation (Baltimore: Lucas Brothers). Four parts, each headed as the book prints it: the Creed, the Sacraments, the Decalogue, and Prayer. The articles, chapters, and questions inside each part stay in the reader. No words were changed.'},
    'irenaeus-against-heresies':{'about':'Internet Archive scan transcription of John Keble\'s translation (Oxford and London: James Parker and Co., 1872). Books II to V, each headed as the book prints it. The first book and the introductory matter stay in the reader, and so do the fragments printed at the end. No words were changed.'},
    'bernard-on-the-love-of-god':{'about':'Internet Archive scan transcription of the Patmore translation (London: Burns and Oates, 1884, second edition). The eleven chapters of the treatise, then the fragments and the three rosaries printed after it, each headed as the book prints it. The prefatory note stays in the reader. No words were changed.'},
    'ascent-of-mount-carmel':{'about':'Internet Archive scan transcription of David Lewis\'s translation (London: Thomas Baker, fourth impression, 1922). The three books, each headed as the book prints it. The prefatory essay, argument, and prologue stay in the reader. No words were changed.'},
    'dark-night-of-the-soul':{'about':'Internet Archive scan transcription of David Lewis\'s translation (London: Thomas Baker, 1908). The two books, each headed as the book prints it. The introductory essay stays in the reader. No words were changed.'},
}
def part_d(wid,d):
    """Facts for the title page: total words of the parts (rounded to the thousand) and reading time at 230 words a minute."""
    wc=sum(x['words'] for x in d['items'])
    return dict(PART_D[wid],words=wc,minutes=round(wc/230))
END_MARK=re.compile(r'\*\*\* ?END OF (THE |THIS )?(PROJECT GUTENBERG|HOSTED TEXT|TRANSCRIPTION)',re.I)
def text_end(B):
    """The block where the book ends: the source's own end marker, or the end of the file when it prints none."""
    return next((i for i,b in enumerate(B) if END_MARK.search(b)),len(B))
def items_for(wid,spec,B):
    """The parts of one mapped work: heading, body range, and words (also used by tools/structure_text.py map mode).

    A heading is one block, or a tuple of consecutive blocks (a numeral line and a title line); the whole tuple must occur
    once, unless it is given as {'text': heading, 'occurrence': n}: the n-th time that heading occurs after
    `start_after`, for a book that prints the same heading more than once ("TO GREGORY XI" in Catherine's letters). `divisions` (optional) are exact texts of headings that stand between parts ("PART II.", a plate caption printed
    before the next chapter): they are left out of the part before them, recorded as that next part's `before` blocks,
    and kept in the reader and the EPUB."""
    end=text_end(B)
    at=next(i for i,b in enumerate(B) if norm(b)==norm(spec['start_after']))
    # back matter after the last part: the first match after start_after (a contents list may print the same words earlier)
    if spec.get('end_before'):end=next(i for i in range(at+1,len(B)) if norm(B[i])==norm(spec['end_before']))
    div={norm(x) for x in spec.get('divisions',())}
    heads=[]
    for slug,num,title,head,first,last in spec['parts']:
        assert SLUG.match(slug) and len(slug)<=60,slug  # page paths keep each segment under 80 characters
        nth=None
        if isinstance(head,dict):head,nth=head['text'],head['occurrence']  # a heading the book prints more than once
        hs=head if isinstance(head,tuple) else (head,)
        hits=[i for i in range(at+1,end) if all(i+j<end and norm(B[i+j])==norm(x) for j,x in enumerate(hs))]
        if nth is None:assert len(hits)==1,(wid,slug,'heading must occur once',hits)
        else:assert nth>=1 and len(hits)>=nth,(wid,slug,'occurrence',nth,hits);hits=[hits[nth-1]]
        assert not heads or hits[0]>heads[-1][0],(wid,slug,'out of order')
        heads.append((hits[0],len(hs)))
    bk=dict(spec.get('books',()))  # (first part's slug, label) for each book, part or volume the work prints; shown in the chapter map
    assert all(k in {p[0] for p in spec['parts']} for k in bk),(wid,'books name a part that is not mapped')
    items=[];prev_end=None
    for k,(slug,num,title,head,first,last) in enumerate(spec['parts']):
        h,n=heads[k];stop=(heads[k+1][0] if k+1<len(heads) else end)-1
        while stop>h and (re.fullmatch(r'[IVXLC]+\.?',B[stop]) or norm(B[stop]) in div):stop-=1  # a numeral or a division printed above the next heading
        body=list(range(h+n,stop+1))
        assert body,(wid,slug,'empty part')
        assert norm(B[body[0]]).startswith(norm(first)),(wid,slug,'first words do not match',B[body[0]][:80])
        assert norm(B[body[-1]]).endswith(norm(last)),(wid,slug,'last words do not match',B[body[-1]][-80:])
        before=[i for i in range(prev_end+1,h) if norm(B[i]) in div] if prev_end is not None and div else []
        items.append(dict(slug=slug,num=num,title=title,**({'group':bk[slug]} if slug in bk else {}),heading=h,start=body[0],end=body[-1],section=h//SIZE,
                          words=sum(words(B[i]) for i in body),firstWords=' '.join(re.sub(r'[_]','',B[body[0]]).split()[:12]),
                          **({'titleBlocks':list(range(h+1,h+n))} if n>1 else {}),**({'before':before} if before else {})))
        prev_end=body[-1]
    return items
def build():
    lib=json.loads((ROOT/'data/library.json').read_text());works={w['id']:w for w in lib['works']}
    flags=json.loads((ROOT/'data/editorial-flags.json').read_text())
    out={}
    for wid,spec in TP.WORKS.items():
        w=works[wid];e=next(x for x in w['editions'] if x['id']==spec['edition'])
        assert e.get('text') and e.get('sha256'),(wid,'not a hosted edition')
        src=json.loads((ROOT/('data/sources/'+e['id']+'.json')).read_text())
        # Gutenberg editions, or (2026-11-09, The Incredulity of Father Brown) a public-domain text with a provenance record
        # 2026-12-11 (owner decision): hosted scan transcriptions that passed the 99.5% read gate (kind ocr-transcription) get chapter pages too
        assert 'gutenberg.org' in e['source'] or src.get('kind') in ('public-domain-text','ocr-transcription'),(wid,'chapter pages need a Gutenberg or provenance-checked edition')
        assert not w.get('authorId') or w['authorId'] not in flags.get('hubAuthors',[]),wid
        raw=(ROOT/e['text']).read_bytes();assert hashlib.sha256(raw).hexdigest()==e['sha256'],(wid,'text changed')
        B=split_text(raw.decode('utf-8'))
        items=items_for(wid,spec,B)
        assert len({i['slug'] for i in items})==len(items),wid
        st=structure_for(e)  # structured-text pilot (tools/structure_text.py): roles, only for this exact TXT
        if st:
            S=json.loads((ROOT/st['source']).read_text())
            assert [(c['heading'],c['start'],c['end']) for c in S['chapters']]==[(x['heading'],x['start'],x['end']) for x in items],(wid,'structure and chapter map disagree')
        out[wid]=dict(**({'partD':part_d(wid,{'items':items})} if wid in PART_D else {}),edition=e['id'],kind=spec['kind'],editionLine=spec.get('edition_line',''),noun=spec['noun'],nouns=spec['nouns'],sha256=e['sha256'],blocks=len(B),items=items,**({'structure':st} if st else {}))
    return out
def main():
    data=build()
    (ROOT/'data/text-pages.json').write_text(json.dumps({'note':'Generated by tools/build_text_pages.py from tools/text_pages.py; block indexes are splitText() blocks of the hosted file.','works':data},ensure_ascii=False,indent=1)+'\n')
    slim={wid:dict({'edition':d['edition'],'k':d['kind'],'n':d['nouns'],'i':[[x['slug'],x['num'],x['title'],x['heading']]+([x['end']] if d.get('partD') else []) for x in d['items']]},**({'d':d['partD']} if d.get('partD') else {}),**({'g':{x['slug']:x['group'] for x in d['items'] if x.get('group')}} if any(x.get('group') for x in d['items']) else {}),**({'s':dict({'sha256':d['structure']['sha256'],'r':d['structure']['roles']},**({'f':d['structure']['front']} if d['structure'].get('front') else {}))} if d.get('structure') else {})) for wid,d in data.items()}
    (ROOT/'data/text-pages.js').write_text('window.TEXT_PAGES='+json.dumps(slim,ensure_ascii=False,separators=(',',':'))+';\n')
    print('text pages:',', '.join('%s %d'%(k,len(v['items'])) for k,v in data.items()))
if __name__=='__main__':main()
