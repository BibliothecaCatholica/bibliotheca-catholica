"""Answer pages built on the hosted Summa Theologiae (tools/answer_pages.py describes the dict format).
Every quotation is copied from the hosted text it cites; tests/test_answer_pages.py checks each one."""
ED = 'Bibliotheca Catholica edition of the English Dominican translation (Burns Oates & Washbourne)'
P2 = 'Second Part of the Second Part, Burns Oates & Washbourne, 1920 to 1929'
P1 = 'First Part, R. & T. Washbourne and Burns Oates & Washbourne, 1922'
W = 'Summa Theologiae'

PAGES_LIST = [
 {
  'slug': 'is-killing-in-self-defense-lawful-aquinas',
  'title': 'Is It Lawful to Kill in Self-Defense? What Aquinas Answers',
  'description': 'Aquinas on killing in self-defense, in his own words: Summa Theologiae II-II, q. 64, a. 7, quoted from our free English edition, with the limits he sets.',
  'question': 'Is it lawful to kill in self-defense? What Aquinas answers',
  'eyebrow': 'Summa Theologiae',
  'answer': ('In Summa Theologiae II-II, q. 64, a. 7, Thomas Aquinas answers that the act of self-defense is not unlawful when its intention is to save one’s own life, even if the attacker is killed. '
             'He sets limits: force beyond what is necessary makes the act unlawful, and it is not lawful to intend to kill a man in self-defense except for those who have public authority.'),
  'passages': [
   {'work': W, 'edition': ED, 'loc': 'II-II, q. 64, a. 7', 'url': '/summa/2-2/q64/a7/',
    'quote': 'Accordingly the act of self-defense may have two effects, one is the saving of one\'s life, the other is the slaying of the aggressor. Therefore this act, since one\'s intention is to save one\'s own life, is not unlawful'},
   {'work': W, 'edition': ED, 'loc': 'II-II, q. 64, a. 7', 'url': '/summa/2-2/q64/a7/',
    'quote': 'Wherefore if a man, in self-defense, uses more than necessary violence, it will be unlawful: whereas if he repel force with moderation his defense will be lawful'},
   {'work': W, 'edition': ED, 'loc': 'II-II, q. 64, a. 7', 'url': '/summa/2-2/q64/a7/',
    'quote': 'it is not lawful for a man to intend killing a man in self-defense, except for such as have public authority'},
   {'work': W, 'edition': ED, 'loc': 'II-II, q. 64, a. 7', 'url': '/summa/2-2/q64/a7/',
    'quote': 'although even these sin if they be moved by private animosity.'},
  ],
  'context': [
   'The article is a disputation. Five objections argue that nobody may lawfully kill a man in self-defense, drawing on two passages of Augustine, a decretal quoted under the name of Pope Nicolas, a comparison with fornication and adultery, and Romans 12:19. Aquinas begins his own reply, under “On the contrary,” with Exodus 22:2, the case of a thief found breaking into a house.',
   'The answer turns on intention. Aquinas says that moral acts take their species from what is intended, and that an act with two effects, one intended and one beside the intention, is judged by the intended one. The last sentence of the passage applies the same rule to soldiers and to the judge’s ministers: they may intend to kill in self-defense only as they refer it to the public good, and they still sin if moved by private animosity.',
   'The replies read the objections in this light. The reply to the first objection says that the words quoted from Augustine refer to the case when one man intends to kill another to save himself from death. The reply to the fifth says that the defense forbidden in Romans 12:19 is that which comes from revengeful spite.',
   'This page quotes one article and does not summarize later teaching of the Church. For what Aquinas says of killing in other circumstances, read the neighboring articles of the same question, such as [whether a private individual may kill a man who has sinned](/summa/2-2/q64/a3/) and [whether it is lawful to kill the innocent](/summa/2-2/q64/a6/).',
  ],
  'keep_reading': [
   {'label': 'Summa Theologiae II-II, q. 64: Of Murder (all articles)', 'url': '/summa/2-2/q64/'},
   {'label': 'Summa Theologiae II-II, q. 40: Is war always sinful? Aquinas on just war', 'url': '/guides/what-makes-a-war-just-aquinas/'},
   {'label': 'St. Thomas Aquinas on Natural Law (I-II, q. 90 and q. 94)', 'url': '/guides/aquinas-on-natural-law/'},
   {'label': 'Thomas Aquinas: author page', 'url': '/author/thomas-aquinas/'},
   {'label': 'Summa Theologiae: work page, editions, and downloads', 'url': '/work/summa-theologiae/'},
  ],
  'edition_note': 'Text: ' + W + ', ' + P2 + ', translated by the Fathers of the English Dominican Province.',
 },
 {
  'slug': 'what-makes-a-war-just-aquinas',
  'title': 'What Makes a War Just? Aquinas’s Three Conditions',
  'description': 'What Aquinas says makes a war just: Summa Theologiae II-II, q. 40, a. 1, quoted from our free English edition, with his three conditions in his own words.',
  'question': 'What makes a war just? Aquinas’s three conditions',
  'eyebrow': 'Summa Theologiae',
  'answer': ('In Summa Theologiae II-II, q. 40, a. 1, Thomas Aquinas answers that war is not always sinful. For a war to be just, he says, three things are necessary: the authority of the sovereign by whose command the war is waged, a just cause, and a rightful intention on the part of those who wage it. '
             'He adds that a war declared by legitimate authority and for a just cause can still be rendered unlawful through a wicked intention.'),
  'passages': [
   {'work': W, 'edition': ED, 'loc': 'II-II, q. 40, a. 1', 'url': '/summa/2-2/q40/a1/',
    'quote': 'If the Christian Religion forbade war altogether, those who sought salutary advice in the Gospel would rather have been counselled to cast aside their arms, and to give up soldiering altogether.'},
   {'work': W, 'edition': ED, 'loc': 'II-II, q. 40, a. 1', 'url': '/summa/2-2/q40/a1/',
    'quote': 'In order for a war to be just, three things are necessary. First, the authority of the sovereign by whose command the war is to be waged. For it is not the business of a private individual to declare war, because he can seek for redress of his rights from the tribunal of his superior.'},
   {'work': W, 'edition': ED, 'loc': 'II-II, q. 40, a. 1', 'url': '/summa/2-2/q40/a1/',
    'quote': 'Secondly, a just cause is required, namely that those who are attacked, should be attacked because they deserve it on account of some fault.'},
   {'work': W, 'edition': ED, 'loc': 'II-II, q. 40, a. 1', 'url': '/summa/2-2/q40/a1/',
    'quote': 'Thirdly, it is necessary that the belligerents should have a rightful intention, so that they intend the advancement of good, or the avoidance of evil.'},
   {'work': W, 'edition': ED, 'loc': 'II-II, q. 40, a. 1', 'url': '/summa/2-2/q40/a1/',
    'quote': 'For it may happen that the war is declared by the legitimate authority, and for a just cause, and yet be rendered unlawful through a wicked intention.'},
  ],
  'context': [
   'The article asks “Whether it is always sinful to wage war?” and answers in the disputed form of the Summa. Four objections argue that it is: the words of Our Lord in Matthew 26:52, the precepts of Matthew 5:39 and Romans 12:19, the opposition of war to peace, and the Church’s prohibition of tournaments. The first passage above is the “On the contrary,” where Aquinas quotes Augustine on soldiers who came to the Gospel for advice.',
   'The three conditions are given in the “I answer that.” Aquinas argues for the first from the care of the common weal, which belongs to those in authority, and he quotes Augustine for each of the three. The replies then read the objections in this light: the reply to the first says that to “take the sword” is to arm oneself without the command or permission of lawful authority, and the reply to the third says that those who wage war justly aim at peace.',
   'This page quotes one article. It does not give the later development of the question, and it does not apply the conditions to any present case. For what Aquinas says of fighting by clerics, of ambushes, and of fighting on holy days, read the other articles of the same question, and for his teaching on killing in self-defense, [the article on self-defense](/summa/2-2/q64/a7/).',
  ],
  'keep_reading': [
   {'label': 'Summa Theologiae II-II, q. 40: Of War (all articles)', 'url': '/summa/2-2/q40/'},
   {'label': 'Is it lawful to kill in self-defense? What Aquinas answers (II-II, q. 64, a. 7)', 'url': '/guides/is-killing-in-self-defense-lawful-aquinas/'},
   {'label': 'St. Thomas Aquinas on Natural Law (I-II, q. 90 and q. 94)', 'url': '/guides/aquinas-on-natural-law/'},
   {'label': 'Thomas Aquinas: author page', 'url': '/author/thomas-aquinas/'},
   {'label': 'Summa Theologiae: work page, editions, and downloads', 'url': '/work/summa-theologiae/'},
  ],
  'edition_note': 'Text: ' + W + ', ' + P2 + ', translated by the Fathers of the English Dominican Province.',
 },
 {
  'slug': 'is-god-simple-aquinas-divine-simplicity',
  'title': 'Is God Simple? What Aquinas Means by Divine Simplicity',
  'description': 'What Aquinas means by the simplicity of God: Summa Theologiae I, q. 3, a. 7, quoted from our free English edition, with the reasons he gives in his own words.',
  'question': 'Is God simple? What Aquinas means by the simplicity of God',
  'eyebrow': 'Summa Theologiae',
  'answer': ('In Summa Theologiae I, q. 3, a. 7, Thomas Aquinas answers that God is altogether simple, which means that God is in no way composite. '
             'He reasons from the earlier articles of the question, which exclude quantitative parts, matter and form, and the composition of essence and existence, and he adds further arguments, among them that every composite is posterior to its component parts while God is the first being.'),
  'passages': [
   {'work': W, 'edition': ED, 'loc': 'I, q. 3, a. 7', 'url': '/summa/1/q3/a7/',
    'quote': 'God is truly and absolutely simple.'},
   {'work': W, 'edition': ED, 'loc': 'I, q. 3, a. 7', 'url': '/summa/1/q3/a7/',
    'quote': 'The absolute simplicity of God may be shown in many ways. First, from the previous articles of this question. For there is neither composition of quantitative parts in God, since He is not a body; nor composition of matter and form;'},
   {'work': W, 'edition': ED, 'loc': 'I, q. 3, a. 7', 'url': '/summa/1/q3/a7/',
    'quote': 'Therefore, it is clear that God is nowise composite, but is altogether simple. Secondly, because every composite is posterior to its component parts, and is dependent on them; but God is the first being, as shown above (Q. 2, A. 3).'},
   {'work': W, 'edition': ED, 'loc': 'I, q. 3, a. 7', 'url': '/summa/1/q3/a7/',
    'quote': 'And so, since God is absolute form, or rather absolute being, He can be in no way composite.'},
  ],
  'context': [
   'The article asks “Whether God is altogether simple?” Two objections argue that He is not: whatever is from God must imitate Him, yet nothing God has made is altogether simple, and with us the composite is better than the simple. The first passage above is the “On the contrary,” a sentence of Augustine quoted from De Trinitate.',
   'The “I answer that” gives five arguments in order. The first collects the results of the earlier articles of the question, including [whether God is a body](/summa/1/q3/a1/) and [whether essence and existence are the same in God](/summa/1/q3/a4/). The others argue from God’s being the first being, from God’s being uncaused, from the presence of potentiality and actuality in every composite, and from what can be predicated of a thing and its parts. The last passage above is the conclusion of the fifth.',
   'The replies answer the objections by distinguishing God from what He causes. The reply to the first objection says that whatever is from God imitates Him as caused things imitate the first cause, and that it belongs to the essence of a created thing to be in some sort composite, because at least its existence differs from its essence.',
   'This page quotes one article and does not explain the terms Aquinas uses in the arguments; the earlier articles of the question do. For the argument that God is the first efficient cause, to which the article refers, see [the Five Ways](/guides/aquinas-five-ways/).',
  ],
  'keep_reading': [
   {'label': 'Summa Theologiae I, q. 3: On the Simplicity of God (all articles)', 'url': '/summa/1/q3/'},
   {'label': 'Whether essence and existence are the same in God (I, q. 3, a. 4)', 'url': '/summa/1/q3/a4/'},
   {'label': 'The Five Ways of St. Thomas Aquinas: a guided reading of Summa I, q. 2', 'url': '/guides/aquinas-five-ways/'},
   {'label': 'How to read the Summa Theologiae free online', 'url': '/guides/how-to-read-summa-theologiae-free-online/'},
   {'label': 'Thomas Aquinas: author page', 'url': '/author/thomas-aquinas/'},
  ],
  'edition_note': 'Text: ' + W + ', ' + P1 + ', translated by the Fathers of the English Dominican Province.',
 },
]
