# Curated Catholic Substacks & newsletters. Each URL's /feed was fetched on 2026-10-21 (HTTP 200, recent posts).
FEATURED=dict(name='Chris Wettig',pub='Chris (childlikesanity)',author='Chris Wettig',url='https://childlikesanity.substack.com',
  feed='https://childlikesanity.substack.com/feed',
  desc='Essays in a Chestertonian key on work, nature, family, and the jolly sanity of the faith, and home of our upcoming Chesterton commentary column.',
  pick='https://childlikesanity.substack.com/p/a-defense-of-mans-place-in-nature')
S=[
# name, author, url, category, description
('Word & Song','Anthony Esolen','https://anthonyesolen.substack.com','Literature & Culture','Reclaiming the good, the beautiful, and the true: poetry, hymns, language, and culture from the translator of Dante.'),
('The Scandal of Reading','Jessica Hooten Wilson','https://jessicahootenwilson.substack.com','Literature & Culture','Reading as a holy vocation, from a leading scholar of Flannery O’Connor and the Catholic literary tradition.'),
('Haley Stewart’s Newsletter','Haley Stewart','https://haleystewart.substack.com','Literature & Culture','Imagination, faith, and good books, from the author of The Grace of Enough.'),
('Holly Ordway’s Newsletter','Holly Ordway','https://hollyordway.substack.com','Literature & Culture','Tolkien, imaginative apologetics, and the Inklings, from the author of Tolkien’s Faith.'),
('The Lamp','The Lamp','https://thelampmagazine.substack.com','Literature & Culture','The free newsletter of The Lamp, a print Catholic journal of literature, science, and the fine arts.'),
('Wide-Eyed with Wiseblood Books','Wiseblood Books','https://wisebloodbooks.substack.com','Literature & Culture','Essays, poetry, and fiction from a small Catholic literary press.'),
('The Tolkien Road','John Carswell','https://tolkienroad.substack.com','Literature & Culture','A long-running podcast and newsletter reading through Tolkien’s legendarium.'),
('The Rogation Dragon','Eve Tushnet','https://evetushnet.substack.com','Literature & Culture','Book notes and short posts on art, faith, and vocation from the author of Gay and Catholic.'),
('Tradition and Sanity','Peter Kwasniewski','https://www.traditionsanity.com','Liturgy & Tradition','Rite and reason, cultus and culture: essays on the traditional Latin liturgy, sacred music, and theology.'),
('Mere Tradition','Kennedy Hall','https://meretradition.substack.com','Liturgy & Tradition','Catholic tradition, no more, no less: essays and commentary from a traditionalist author.'),
('Gaudium et Spes 22','Larry Chapp','https://www.gaudiumetspes22.com','Theology & Philosophy','Theology in the key of Ratzinger, von Balthasar, and the Catholic Worker, from a retired theology professor.'),
('Investigations','The Thomistic Institute','https://thomisticinstitute.substack.com','Theology & Philosophy','Essays from the Dominican Thomistic Institute promoting Catholic truth in contemporary intellectual life.'),
('Matt Fradd’s Terrifying Ruminations','Matt Fradd','https://mattfradd.substack.com','Theology & Philosophy','Articles and short stories from the host of Pints with Aquinas.'),
('Postliberal Order','Pappin, Pecknold, Deneen, and Wolfe','https://postliberalorder.substack.com','Society & Politics','Philosophy, economy, law, and theology from the Catholic postliberal circle.'),
('Other Feminisms','Leah Libresco Sargeant','https://otherfeminisms.substack.com','Society & Politics','A culture that values interdependence over autonomy: family, work, and the vulnerable.'),
('Roundtable','Jerry Windley-Daoust','https://catholicworker.substack.com','Society & Politics','News and conversations from across the Catholic Worker movement.'),
('Matthew Schmitz','Matthew Schmitz','https://matthewschmitz.substack.com','Society & Politics','Essays on religion, politics, and culture from the former First Things editor.'),
('More Fan’s Notes','Matthew Walther','https://matthewwalther.substack.com','Society & Politics','Politics and culture from the editor of The Lamp.'),
('The Pillar','JD Flynn & Ed Condon','https://www.pillarcatholic.com','News & the Church','Serious Catholic news and investigative reporting from Catholics you trust.'),
('Pope Leo Weekly','Sarah Carter','https://popeleoweekly.substack.com','News & the Church','A five-minute Monday read on Pope Leo XIV: quotable moments and bite-sized theological analysis.'),
('Letters from Leo','Christopher Hale','https://lettersfromleo.substack.com','News & the Church','How Pope Leo XIV’s papacy intersects with American politics and public life.'),
('Mike Lewis Extra','Mike Lewis','https://mikelewis.substack.com','News & the Church','Extra writing and live shows from the founder of Where Peter Is.'),
('Catholic Culture','Thomas Mirus','https://catholicculture.substack.com','News & the Church','Selected articles and podcasts from CatholicCulture.org.'),
('The Catholic Observer','Gary Gately','https://thecatholicobserver.substack.com','News & the Church','Independent news and views on the Catholic Church from a veteran reporter.'),
('Third Space','Paul Fahey','https://www.catholicthirdspace.com','News & the Church','Honest conversation about the good and the ugly in the Church, including abuse and healing.'),
('Fr. Dwight Longenecker','Fr. Dwight Longenecker','https://dwightlongenecker.com','Spiritual Life','Essays, homilies, and commentary from the priest-author of “Standing on My Head.”'),
('Missio Dei Catholic','Missio Dei','https://www.missiodeicatholic.org','Spiritual Life','A nonprofit ministry for clear, intelligent Catholic catechesis.'),
('Roman Catholic Truth','Roman Catholic Truth','https://romancatholictruth.substack.com','Spiritual Life','Traditional writings, meditations, devotions, and prayers from faithful Catholic sources.'),
('Building Catholic Men','Building Catholic Men','https://buildingcatholicmen.substack.com','Spiritual Life','Helping Catholic men grow in prayer, virtue, and vocation.'),
('Single Catholic Writer','Jocelyn Soriano','https://singlecatholicwriter.substack.com','Spiritual Life','Daily reflections on drawing nearer to Jesus.'),
('The Catholic Traveler','Mountain Butorac','https://thecatholictraveler.substack.com','Spiritual Life','Updates from Rome and the Vatican and pilgrimage travel from “The Catholic Traveler.”'),
('Catholic Founders','Silas Mähner','https://www.catholicfounders.com','Spiritual Life','Running a business like a saint: Church teaching for entrepreneurs.'),
('Catholic Link','Catholic Link','https://catholiclink.substack.com','Spiritual Life','En español: everything a Catholic needs to connect faith with daily life.'),
]

# Our own newsletter (owner request 2026-11-09): shown first on /substacks/ ("Our newsletter"), in the static page and the
# app (GUIDE_DATA.own, written by tools/build_v3_data.py, also with --catalog-only). Plain links, no iframe on this page,
# no analytics attributes. Nothing is posted yet, so the text promises nothing that already exists.
OWN=dict(name='Bibliotheca Catholica',url='https://bibliothecacatholica.substack.com/',
  subscribe='https://bibliothecacatholica.substack.com/subscribe',
  desc='The library’s own free newsletter. This Advent it brings Advent with the Fathers, a short reading from the Church Fathers each day, Nov 29 to Dec 24, along with news of new texts, guides, and features.',
  # December 21, 2026: the Advent sentence and button are seasonal (tools/site_copy.py seasonal blocks, through December 24); from
  # December 25 to Ash Wednesday the Lent 2027 EPUB Pilot waitlist takes their place, beside the plain description.
  base='The library’s own free newsletter, with news of new texts, guides, and features.')
def own_html(o=OWN):
    import html
    import site_copy as S
    E=html.escape
    return ('<section class="featured own-substack" aria-label="Our newsletter"><div class="feat-l"><div class="eyebrow">Our newsletter</div>'
      '<h2><a href="'+E(o['url'])+'" target="_blank" rel="noopener">'+E(o['name'])+'</a></h2><div class="host">'+E(o['url'].split('//')[1].rstrip('/'))+'</div>'
      +S.seasonal('',S.ADVENT_UNTIL,'p','',E(o['desc']))
      +S.seasonal(S.LENT_FROM,'','p','',E(o['base']))
      +S.seasonal(S.LENT_FROM,S.LENT_UNTIL,'p','','Newsletter readers get the free Lent 2027 EPUB Pilot. Join before Ash Wednesday, February 10.')
      +'<div class="hero-cta"><a class="btn" href="'+E(o['subscribe'])+'" target="_blank" rel="noopener">Subscribe (free)</a>'
      +S.seasonal('',S.ADVENT_UNTIL,'span','','<a class="btn ghost" href="/reading/advent-2026/">Advent with the Fathers</a>')
      +S.seasonal(S.LENT_FROM,S.LENT_UNTIL,'span','',S.lent_link('Join the Lent EPUB waitlist','substacks','btn ghost','substacks_featured'))
      +'</div></div></section>')
