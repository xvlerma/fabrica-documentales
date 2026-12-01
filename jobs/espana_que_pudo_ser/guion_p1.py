# -*- coding: utf-8 -*-
# Guion de «¿Y si la República hubiera ganado la Guerra Civil?» · parte 1: apertura y capítulos 1-3
from lib import *

# ---------------- APERTURA ----------------
B('tension')
N("[serious] Primero de abril de mil novecientos treinta y nueve. Franco firma el último parte de la Guerra Civil española. La República ha perdido. [short pause] Pero imagina por un momento que no. Que aquella primavera la bandera tricolor sigue ondeando sobre Madrid.",
  ph('Madrid 1939 Spanish Civil War end', src='commons', at='Primero de abril', lt=['Madrid', '1 de abril de 1939', 'real']),
  ph('Spanish Second Republic flag tricolor', src='commons', at='la bandera tricolor'))
NW("[softly] ¿Habría sido una España mejor? ¿Peor? ¿O habría pasado algo que casi nadie cuenta: que la guerra no terminaba ahí?",
   ph('Spanish Republic 1936 Madrid street crowd', src='commons', at='Habría sido'))
N("[serious] Hoy vamos a comparar dos Españas. La que fue, con datos. Y la que pudo ser, con lo que los historiadores consideran plausible. Sin héroes de cartón y sin paraísos perdidos.",
  cd(dict(type='versus', title='Dos Españas', left=dict(name='La España real', color=RE, lines=['lo que pasó', 'con datos verificados']),
          right=dict(name='La España que pudo ser', color=PO, lines=['lo que pudo pasar', 'según los historiadores'])), at='comparar dos Españas'))
NW("Tres preguntas. ¿Cómo habría ganado la República? ¿Qué habría pasado con los vencidos? [pause] Y la última, la que casi nadie hace: ¿quién habría ganado la paz?",
   ph('Spanish Civil War Ebro 1938 soldiers', src='commons', at='Cómo habría ganado'),
   ph('Spanish Civil War prisoners 1939', src='commons', at='los vencidos'),
   ph('Casado Madrid 1939', src='commons', at='quién habría ganado la paz'))
T('¿Y si la República hubiera ganado la Guerra Civil?', 'La España real frente a la que pudo ser', secs=5.5, sting='tema',
  text='[dramatically] ¿Y si la República hubiera ganado la Guerra Civil?', chapter=False)

# ---------------- CAPÍTULO 1 · QUÉ SE JUEGA EN 1939 ----------------
B('tema')
T('Capítulo 1', 'Lo que se jugaba en 1939', secs=4.0, sting='tema')
N("Para entender el «y si», hay que saber desde dónde se juega la partida. Julio de mil novecientos treinta y seis: parte del Ejército se subleva contra el Gobierno de la Segunda República. El golpe fracasa en media España, y lo que debía ser un golpe de Estado se convierte en una guerra civil.",
  ph('Spanish Civil War July 1936 militia', src='commons', at='Julio de mil', lt=['La sublevación', 'julio de 1936', 'real']),
  ph('Spanish Civil War map 1936 zones', src='commons', at='media España'))
NW("Una guerra con dos bandos y muchas Españas dentro. En el lado republicano convivían republicanos liberales, socialistas, comunistas, anarquistas y nacionalistas catalanes y vascos. Querían cosas muy distintas, y a veces opuestas.",
   ph('CNT FAI militia Barcelona 1936', src='commons', at='anarquistas'),
   ph('Manuel Azana 1936', src='commons', at='republicanos liberales', lt=['Manuel Azaña', 'Presidente de la República', 'posible']))
N("Fíjate en la lista. No era un frente único. Era una coalición de fuerzas con proyectos incompatibles entre sí, unidas por un enemigo común.",
  cd(dict(type='recap', title='Dentro del bando republicano', items=['Republicanos liberales', 'Socialistas', 'Comunistas', 'Anarquistas', 'Nacionalistas catalanes y vascos'])))
N("En mayo de mil novecientos treinta y siete, el socialista Juan Negrín se convirtió en jefe del Gobierno. Era un médico y fisiólogo formado en Alemania, y tenía una idea fija: resistir. No porque la guerra se pudiera ganar en el frente, sino por lo que podía pasar fuera de España.",
  ph('Juan Negrin 1938', src='commons', at='Juan Negrín', lt=['Juan Negrín', 'Jefe del Gobierno · 1937-1939', 'posible']),
  ph('Spanish Civil War Valencia government 1937', src='commons', at='resistir'))
NW("[serious] Negrín pensaba que la guerra de España acabaría fundiéndose con la guerra de Europa. Si Hitler y Mussolini chocaban con Francia y Gran Bretaña, las democracias tendrían que ayudar a la República. Resistir era ganar tiempo hasta ese momento.",
   ph('Hitler Mussolini 1937', src='commons', at='Hitler y Mussolini'),
   ph('Chamberlain Munich 1938', src='commons', at='Francia y Gran Bretaña'))
N("El treinta de abril de mil novecientos treinta y ocho, su Consejo de Ministros aprobó un programa de trece puntos. Era su carta de presentación al mundo.",
  ph('Spanish Civil War Barcelona 1938', src='commons', at='treinta de abril', lt=['Barcelona', '30 de abril de 1938', 'posible']),
  cd(dict(type='list', header='Los Trece Puntos de Negrín (30-4-1938)', items=['Independencia de España', 'Salida de las tropas extranjeras', 'República democrática', 'Plebiscito sobre el futuro del Estado',
        'Libertad de conciencia', 'Protección de la propiedad legítima', 'Amnistía para quien quiera reconstruir el país']), at='trece puntos'))
R('DOC', "Plebiscito para que el pueblo decida la estructura jurídica y social de la República. Libertad de conciencia. Garantía de la propiedad legítima. Y una amplia amnistía para todos los españoles que quieran colaborar en la reconstrucción de España.",
  cd(dict(type='quote', text='Una amplia amnistía para quienes quieran contribuir a reconstruir el país.', attrib='Trece Puntos del Gobierno de la República, 30 de abril de 1938'), at='Plebiscito'))
N("[serious] ¿Era sincero? ¿Era un escaparate para ganar apoyos extranjeros? Los historiadores no se ponen de acuerdo. Los defensores de Negrín lo ven como un programa de reconciliación. Sus críticos, como el socialista Indalecio Prieto, que había salido de su Gobierno aquella misma primavera, discrepaban de la política de resistir.",
  ph('Indalecio Prieto 1936', src='commons', at='Indalecio Prieto', lt=['Indalecio Prieto', 'Socialista · ministro hasta abril de 1938', 'real']),
  ph('Negrin Azana Barcelona 1938', src='commons', at='Los historiadores'))
NW("[softly] Y aquí está el primer punto del marcador. La apuesta de Negrín tiene lógica estratégica. Pero depende de algo que no controla: que Europa estalle a tiempo. [short pause] ¿Estalló?",
   ph('Europe 1939 map outbreak war', src='commons', at='Europa estalle'))
N("Estalló. El primero de septiembre de mil novecientos treinta y nueve, Alemania invadió Polonia. Cinco meses después de que la República cayera. Cinco meses.",
  ph('Germany invasion of Poland 1939', src='commons', at='primero de septiembre', lt=['Polonia', '1 de septiembre de 1939', 'real']),
  cd(dict(type='counter', to=5, label='meses entre el final de la guerra y la guerra mundial'), at='Cinco meses'))

# ---------------- CAPÍTULO 2 · CÓMO SE GANA ----------------
M('tension', 6)
T('Capítulo 2', 'Cómo se gana una guerra que se iba perdiendo', secs=4.0, sting='tema')
N("[serious] Para que la República ganara, o al menos no perdiera, tenían que alinearse varias cosas a la vez. Y ninguna dependía solo de ella.",
  ph('Spanish Civil War Teruel 1937 winter', src='commons', at='tenían que alinearse'))
NW("Primera: que la guerra europea empezara antes. Segunda: que Francia y Gran Bretaña dejaran de aplicar la política de no intervención, que impedía vender armas a la República mientras Alemania e Italia seguían ayudando a Franco. Tercera: que el Ejército republicano aguantara hasta entonces.",
   ph('Non-Intervention Committee London 1936', src='commons', at='no intervención', lt=['Comité de No Intervención', 'Londres · 1936', 'posible']),
   ph('Condor Legion Spain 1937', src='commons', at='Alemania e Italia'))
N("En el verano de mil novecientos treinta y ocho parecía que podía pasar. El veinticinco de julio, el Ejército Popular de la República cruzó el río Ebro. Era la mayor ofensiva republicana de la guerra.",
  ph('Ebro river 1938 Spanish Civil War crossing', src='commons', at='veinticinco de julio', lt=['Batalla del Ebro', '25 de julio de 1938', 'real']),
  cd(dict(type='map', title='La batalla del Ebro · julio-noviembre de 1938', bbox=[-3, 39, 3, 43], points=[dict(name='Ebro', lon=0.6, lat=41.1, at=0.3, pulse=1, big=1)]), at='río Ebro'))
NW("[serious] Durante cuatro meses, la República resistió allí. Si en ese tiempo hubiera estallado una crisis europea, la historia habría podido ser otra. Y en septiembre, de hecho, estuvo a punto. Alemania exigía los Sudetes a Checoslovaquia y Europa contuvo la respiración.",
   ph('Sudetenland crisis 1938 Hitler', src='commons', at='Sudetes'))
N("Pero se firmó el Acuerdo de Múnich. Francia y Gran Bretaña cedieron. Y la apuesta de Negrín, justo cuando parecía a punto de ganarse, se hundió. [pause] La República se quedó sola.",
  ph('Munich Agreement 1938 Daladier Chamberlain', src='commons', at='Acuerdo de Múnich', lt=['Acuerdo de Múnich', '30 de septiembre de 1938', 'real']),
  ph('Spanish republican soldiers 1938 retreat', src='commons', at='se quedó sola'))
N("El quince de noviembre de mil novecientos treinta y ocho terminó la batalla del Ebro. Había sido la más larga y una de las más duras de la guerra. Y el ejército republicano salió de ella agotado.",
  ph('Ebro 1938 battlefield', src='commons', at='quince de noviembre'))
N("En octubre de aquel año, la República había retirado de sus filas a las Brigadas Internacionales, los voluntarios extranjeros que luchaban a su lado. Era un gesto para demostrar que cumplía las reglas de la no intervención. El bando de Franco, en cambio, no licenció de verdad a sus tropas extranjeras.",
  ph('International Brigades farewell parade Barcelona 1938', src='commons', at='Brigadas Internacionales', lt=['Las Brigadas Internacionales', 'octubre de 1938', 'real']),
  ph('Italian Corpo Truppe Volontarie Spain 1937', src='commons', at='tropas extranjeras'))
NW("A finales de diciembre de mil novecientos treinta y ocho, el representante británico en Barcelona, el señor Stevenson, escribía a Londres que al Gobierno español le resultaría difícil resistir a las presiones para hacer la paz, siempre que Franco ofreciera condiciones razonables. [short pause] Condiciones razonables.",
   ph('Barcelona December 1938 British diplomat', src='commons', at='representante británico', lt=['Barcelona', 'diciembre de 1938', 'real']))
N("Esas dos palabras importan. Porque si Franco hubiera ofrecido condiciones razonables, la guerra habría terminado por negociación y no por rendición. Pero esa oferta no llegó. Franco exigía la rendición sin condiciones, y eso reforzó la idea de Negrín de que solo cabía resistir.",
  ph('Franco Burgos 1938 headquarters', src='commons', at='Franco exigía'))
NW("[serious] Los críticos de Negrín replicaban con una pregunta incómoda: ¿y si Europa no estallaba nunca? Resistir significaba más bombardeos, más hambre y más muertos, sin ninguna garantía de que el mundo acudiera en su ayuda. Esa pregunta es seria. Y tiene una respuesta que solo se conoció después.",
   ph('Barcelona bombing 1938 civilians', src='commons', at='más bombardeos'))
NW("[serious] No es la primera vez que alguien se imagina otra España. En mil novecientos setenta y seis, un año después de la muerte de Franco, se publicaron dos libros que imaginaban una victoria republicana: «El desfile de la Victoria», de Fernando Díaz-Plaja, y «En el día de hoy», de Jesús Torbado.",
   ph('Spain 1976 books publishing transition', src='commons', at='mil novecientos setenta y seis', lt=['Dos novelas', '1976', 'real']))
NW("[softly] En dos mil cuatro, varios historiadores españoles publicaron un libro de historia virtual con esta clase de preguntas. Según una reseña académica, la hipótesis de una victoria republicana apunta a una probable política de compromiso. Y advierte de que su éxito no estaba garantizado.",
   cd(dict(type='quote', text='Una probable política de compromiso cuyo éxito no estaba garantizado.', attrib='Reseña de «Historia virtual de España (1870-2004)», Taurus, 2004'), at='historia virtual'))
N("Esa palabra, «compromiso», es la clave de todo lo que viene. Porque una cosa es ganar la guerra. Y otra, muy distinta, es ponerse de acuerdo después entre los que la ganaron.",
  ph('Spanish Civil War Republican leaders 1938 council', src='commons', at='ponerse de acuerdo'))

# ---------------- CAPÍTULO 3 · LA GUERRA DE LOS VENCEDORES ----------------
M('tema', 6)
T('Capítulo 3', 'La guerra de los vencedores', secs=4.0, sting='tema')
N("Hay un episodio que sirve de aviso. No lo escribe nadie en un libro de historia virtual: ocurrió de verdad. Mayo de mil novecientos treinta y siete, Barcelona. En plena guerra, dentro del bando republicano, las fuerzas del Gobierno se enfrentan a anarquistas y marxistas del POUM durante varios días.",
  ph('Barcelona May 1937 barricades', src='commons', at='Mayo de mil', lt=['Barcelona', 'mayo de 1937', 'real']),
  ph('POUM CNT Barcelona 1937', src='commons', at='anarquistas'))
NW("[serious] Esos enfrentamientos no los provocó Franco. Los provocó la pregunta de qué había que hacer primero: ¿ganar la guerra o hacer la revolución? [short pause] Y esa pregunta seguía sin respuesta en el último día de la guerra.",
   ph('Spanish revolution Barcelona 1936 collectivization', src='commons', at='hacer la revolución'))
N("Antes del Ebro, la República ya había sufrido un golpe duro. En abril de mil novecientos treinta y ocho, las tropas de Franco llegaron al Mediterráneo y partieron en dos el territorio republicano. Cataluña quedó aislada de Valencia y de Madrid.",
  cd(dict(type='map', title='El territorio republicano partido en dos · abril de 1938', bbox=[-3, 37, 3.5, 42.5], points=[dict(name='Barcelona', lon=2.17, lat=41.39, at=0.2, pulse=1, big=1), dict(name='Valencia', lon=-0.38, lat=39.47, at=0.4), dict(name='Madrid', lon=-3.7, lat=40.42, at=0.6)]), at='partieron en dos'))
N("Fíjate en el calendario. Febrero de mil novecientos treinta y nueve: Cataluña ha caído. Una parte del Ejército republicano está convencida de que la guerra está perdida. Y el coronel Segismundo Casado, jefe del Ejército del Centro, decide actuar por su cuenta.",
  ph('Fall of Barcelona January 1939', src='commons', at='Cataluña ha caído', lt=['Barcelona', 'enero de 1939', 'real']),
  ph('Segismundo Casado', src='commons', at='Segismundo Casado', lt=['Segismundo Casado', 'Coronel · Ejército del Centro', 'real']))
N("[dramatically] En la noche del cinco de marzo de mil novecientos treinta y nueve, Casado se sublevó contra el Gobierno de Negrín. Contaba con el apoyo del Ejército y de los partidos y sindicatos republicanos. Menos los comunistas.",
  ph('Madrid March 1939 Casado coup', src='commons', at='cinco de marzo', lt=['El golpe de Casado', '5 de marzo de 1939', 'real']),
  cd(dict(type='timeline', header='Marzo de 1939', events=[['5-6 mar', 'Golpe de Casado'], ['7 mar', 'Negrín sale de España'], ['8-12 mar', 'Combates en Madrid'], ['26 mar', 'Ofensiva final'], ['1 abr', 'Fin de la guerra']]), at='cinco de marzo'))
N("El Consejo Nacional de Defensa, con el socialista Julián Besteiro entre sus figuras, anunció que tomaba el poder. Negrín y varios ministros, junto a los principales dirigentes comunistas, volaron desde un aeródromo de Monóvar, en Alicante.",
  ph('Julian Besteiro', src='commons', at='Julián Besteiro', lt=['Julián Besteiro', 'Consejo Nacional de Defensa', 'real']),
  ph('Monovar airfield 1939 Negrin leaves Spain', src='commons', at='Monóvar'))
NW("Durante varios días, soldados que habían defendido juntos Madrid se dispararon entre sí. Comunistas contra anarquistas, socialistas y republicanos, en las calles de la capital. Una guerra civil dentro de la guerra civil.",
   ph('Madrid 1939 fighting Casado communists', src='commons', at='dispararon entre sí'))
NW("Los partidarios de Casado sostenían que la guerra estaba perdida y que cada semana más solo significaba más muertos. Los partidarios de Negrín sostenían que cada semana ganada acercaba la guerra europea, y que Franco no iba a ser generoso. [short pause] Los dos bandos republicanos tenían argumentos. Y la historia ha dado la razón, en parte, a cada uno.",
   ph('Spanish Civil War Madrid trench 1939', src='commons', at='Los partidarios de Casado'))
N("[serious] Casado creía que Franco sería generoso. Pensaba que los militares de los dos bandos podían abrazarse y poner fin a la guerra con una paz honrosa. El veintitrés de marzo, sus enviados se reunieron con los de Franco. Y la respuesta fue la rendición sin condiciones.",
  ph('Burgos Franco 1939 headquarters', src='commons', at='veintitrés de marzo', lt=['Los últimos días', 'marzo de 1939', 'real']),
  ph('Spanish Civil War surrender Alicante port 1939', src='commons', at='rendición'))
NW("[softly] Este es el dato que cambia el «y si». Cuando la República tuvo que decidir si resistir o negociar, no hubo consenso. Se dividió y se disparó a sí misma. ¿Habría sido distinta una República vencedora, con el enemigo común ya derrotado? [pause] Es la gran incógnita.",
   ph('Spanish Republican exiles 1939 Pyrenees', src='commons', at='enemigo común'))
NW("Ahora piensa en esto como piensan los historiadores. Si el enemigo común era Franco, y desaparece, ¿qué mantiene unidos a un liberal, a un anarquista y a un comunista? La victoria suele ser el momento en que las alianzas de guerra dejan de tener sentido. Y eso pasó muchas veces en el siglo veinte.",
   ph('Spanish Republic coalition Popular Front 1936 rally', src='commons', at='enemigo común'))
N("Y aquí aparece el segundo punto del marcador. No es una opinión, es un hecho medible: en marzo de mil novecientos treinta y nueve, la unidad de la República ya se había roto. Un contrafactual honesto tiene que contar con eso.",
  cd(dict(type='versus', title='Primer marcador', left=dict(name='La España real', color=RE, lines=['La República se divide', 'y negocia con Franco']),
          right=dict(name='La España que pudo ser', color=PO, lines=['¿Unidad tras la victoria?', 'No hay datos que lo prueben'])), at='segundo punto'))
