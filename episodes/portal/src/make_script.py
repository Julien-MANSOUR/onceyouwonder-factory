"""Script of 'The portal to 2002' (WHAT IF?): the Vice City portal easter egg in GTA 6, November 2026."""
import json
P = []
def p(id, text, gap, caps=None, say=None, map=None):
    d = {'id': id, 'sec': 'all', 'text': text, 'gap': gap}
    if caps: d['caps'] = caps
    if say: d['say'] = say; d['map'] = map
    P.append(d)
p('h1', 'What if a portal in GTA 6 sent you back to 2002?', 0.3, caps='What if a portal in GTA 6/sent you back to 2002?', say='What if a portal in GTA six sent you back to two thousand and two?', map=[1] * 11 + [4])
p('h2', 'A player just found one.', 0.45)
p('a1', 'It starts in a radio tower.', 0.25)
p('a2', 'A switch plays a sound from the old Vice City.', 0.45, caps='A switch plays a sound/from the old Vice City.')
p('b1', 'Then signs across the map spell a secret code:', 0.25, caps='Then signs across the map/spell a secret code:')
p('b2', 'Life is passing me by.', 0.3)
p('b3', 'A cheat code from 2002.', 0.45, say='A cheat code from two thousand and two.', map=[1, 1, 1, 1, 4])
p('c1', 'Type it, and a text arrives:', 0.25)
p('c2', 'Come to reactor two, at night.', 0.45)
p('d1', 'At the power station, a purple portal opens.', 0.45, caps='At the power station,/a purple portal opens.')
p('e1', 'Step in, and you are inside the original Vice City.', 0.4, caps='Step in, and you are inside/the original Vice City.')
p('e2', "You leave with Tommy Vercetti's shirt and his bike.", 0.45, caps="You leave with Tommy Vercetti's/shirt and his bike.")
p('f1', 'Would you walk in?', 0.45)
p('g1', 'Follow @onceyouwonder.', 0.3, say='Follow once you wonder.', map=[1, 3])
json.dump({'title': 'The portal to 2002', 'series': 'WHAT IF?', 'version': 1, 'voice': 'am_michael', 'phrases': P}, open('src/script.json', 'w'), indent=1)
print(len(P), sum(len(x.get('say', x['text']).split()) for x in P), 'spoken words')
