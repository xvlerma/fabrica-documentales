# -*- coding: utf-8 -*-
# Guion de «¿Y si la República hubiera ganado la Guerra Civil?» · parte 2: capítulos 4-6, veredicto y cierre
from lib import *

# ---------------- CAPÍTULO 4 · LA PAZ: REPRESIÓN Y JUSTICIA ----------------
M('tension', 6)
T('Capítulo 4', 'Qué pasa con los vencidos', secs=4.0, sting='tema')
N("[serious] Ahora, la pregunta más delicada. En una guerra civil, quien gana decide qué pasa con quien pierde. Y eso, en España, sí se puede medir. Con una advertencia: las cifras siguen en revisión.",
  ph('Spanish Civil War prisoners 1939 camp', src='commons', at='quien gana'))
N("Según los investigadores más recientes, la represión durante la guerra causó unas ciento cincuenta mil víctimas mortales. Unas cien mil en la zona controlada por los sublevados, y algo menos de cincuenta mil en la zona republicana. [short pause] Son cifras aproximadas, y seguirán cambiando.",
  cd(dict(type='counter', to=150000, label='víctimas de la represión durante la guerra (cifra aproximada)'), at='ciento cincuenta mil'),
  cd(dict(type='versus', title='La represión en la retaguardia', left=dict(name='Zona sublevada', color=RE, lines=['≈ 100.000 víctimas', 'cifra aproximada']),
          right=dict(name='Zona republicana', color=PO, lines=['< 50.000 víctimas', 'cifra aproximada'])), at='Unas cien mil'))
N("Contar víctimas es difícil. En la zona republicana, la mayoría de los muertos quedaron inscritos en el Registro Civil, y eso facilitó su recuento: el historiador José Luis Ledesma, uno de los mayores especialistas, cifra el total en unas cuarenta y nueve mil. En la zona sublevada, muchas víctimas no quedaron registradas, o se inscribieron décadas después.",
  ph('Spain civil registry book 1939', src='commons', at='Registro Civil'),
  ph('Spain mass grave exhumation', src='commons', at='décadas después', lt=['Fosas', 'hoy', 'real']))
NW("El historiador Paul Preston distingue entre dos tipos de violencia. La de los sublevados fue organizada desde arriba. La republicana, sobre todo en los primeros meses, fue más espontánea. Otros historiadores matizan o discrepan, y el debate sigue abierto.",
   ph('Spanish Civil War 1936 rearguard', src='commons', at='sobre todo en los primeros meses'))
N("Y después de la guerra, la violencia no paró. Los investigadores calculan unas cincuenta mil ejecuciones más una vez terminada la guerra, además de cárceles, campos de trabajo y exilio. Esto no es contrafactual. Esto pasó.",
  ph('Spanish prisoners 1939 Franco prison', src='commons', at='después de la guerra', lt=['Posguerra', '1939-1945', 'real']),
  ph('Spanish republican refugees France 1939', src='commons', at='exilio', lt=['El exilio', 'febrero de 1939', 'real']),
  cd(dict(type='counter', to=50000, label='ejecuciones tras la guerra (cifra aproximada)'), at='cincuenta mil ejecuciones'))
NW("[serious] ¿Y si hubiera ganado la República? Aquí no hay datos, porque no pasó. Hay una promesa: los Trece Puntos hablaban de una amplia amnistía para quien quisiera reconstruir el país. Pero entre una promesa escrita en plena guerra y lo que realmente se hace tras ganarla, hay un largo trecho.",
   ph('Spanish republican government 1938 meeting', src='commons', at='una promesa'),
   cd(dict(type='quote', text='Una amplia amnistía para quienes quieran contribuir a reconstruir el país.', attrib='Trece Puntos, 30 de abril de 1938'), at='una amplia amnistía'))
N("La propia guerra enseña por qué hay que desconfiar de las promesas. En el verano del treinta y seis, en la zona republicana hubo miles de ejecuciones extrajudiciales, que el Gobierno no controlaba del todo. Después se fue imponiendo un cierto orden, pero la violencia ya se había cobrado muchas vidas.",
  ph('Spanish Civil War Republican tribunals 1937', src='commons', at='ejecuciones extrajudiciales'))
N("En agosto de mil novecientos treinta y seis, la República creó los tribunales populares, para sustituir los asesinatos incontrolados por juicios. Fue un intento de recuperar el control de la justicia. Con muchos defectos, pero un intento.",
  ph('Spanish Popular Tribunal 1936 court', src='commons', at='tribunales populares'))
NW("[softly] Por eso nadie puede afirmar con rigor qué habría pasado con los vencidos. Dependía de quién mandara tras la victoria, y de si se imponía la legalidad republicana o la venganza. No lo sabemos. Y es mejor decirlo que inventarlo.",
   ph('Spanish Cortes 1938 Barcelona session', src='commons', at='Estado de derecho'))
N("Segundo punto del marcador, esta vez con datos: la España real tuvo una posguerra de represión y miedo medida en decenas de miles de víctimas. La España que pudo ser, no podemos medirla. [short pause] Y esa es la diferencia entre un dato y una hipótesis.",
  cd(dict(type='versus', title='Marcador · Capítulo 4', left=dict(name='La España real', color=RE, lines=['≈ 50.000 ejecuciones', 'después de la guerra']),
          right=dict(name='La España que pudo ser', color=PO, lines=['Sin datos', 'solo hipótesis'])), at='Segundo punto'))

# ---------------- CAPÍTULO 5 · CASOS REALES ----------------
M('tema', 6)
T('Capítulo 5', 'Lo que pasó en otros países', secs=4.0, sting='tema')
NW("Los historiadores llaman a esto método comparado. Si no puedes repetir el experimento, miras otros experimentos. Y en los casos que vamos a ver aparece un patrón poco romántico: la guerra la decide quien tiene el ejército, pero la paz la decide quien controla el Estado y cuenta con apoyo exterior.",
   ph('Europe civil wars twentieth century map', src='commons', at='método comparado'))
N("[serious] Cuando no hay datos de un país, los historiadores miran a otros. No para copiar, sino para ver qué suele pasar. Primer caso: Checoslovaquia. Un país que, curiosamente, ayudó a la República española durante la guerra.",
  ph('Prague 1948 Czechoslovakia', src='commons', at='Checoslovaquia', lt=['Checoslovaquia', 'Praga', 'real']))
NW("En mil novecientos cuarenta y seis, Checoslovaquia celebró elecciones libres. El Partido Comunista sacó el treinta y ocho por ciento de los votos, el mejor resultado de un partido comunista en unas elecciones libres de Europa. El presidente, Edvard Beneš, formó un gobierno de coalición con el líder comunista, Klement Gottwald, como primer ministro.",
   ph('Klement Gottwald 1946', src='commons', at='Klement Gottwald', lt=['Klement Gottwald', 'Primer ministro · 1946-1948', 'real']),
   cd(dict(type='counter', to=38, prefix='', label='% de los votos para el Partido Comunista en 1946'), at='treinta y ocho por ciento'))
N("[dramatically] Pero en febrero de mil novecientos cuarenta y ocho, tras meses de tensión, los comunistas dieron un golpe de Estado, con el respaldo directo de la Unión Soviética. En cuatro días, entre el veintiuno y el veinticinco de febrero, un país con tradición democrática dejó de serlo. Beneš, temiendo una guerra civil y la intervención soviética, capituló.",
  ph('Prague coup 1948 Gottwald Beneš', src='commons', at='febrero de mil', lt=['El golpe de Praga', '21-25 de febrero de 1948', 'real']),
  ph('Edvard Benes', src='commons', at='Beneš', lt=['Edvard Beneš', 'Presidente de Checoslovaquia', 'real']))
N("Hubo un detalle más. En el verano de mil novecientos cuarenta y siete, el Gobierno checoslovaco había aceptado la invitación para participar en el Plan Marshall, la ayuda económica estadounidense para reconstruir Europa. Moscú le exigió que rechazara la oferta.",
  ph('Marshall Plan 1947 Europe poster', src='commons', at='Plan Marshall', lt=['El Plan Marshall', 'julio de 1947', 'real']))
NW("[serious] Stalin convocó en Moscú al presidente Gottwald y al ministro de Exteriores, Jan Masaryk, y les dio unas horas para rechazar la oferta. Masaryk dijo a su regreso que había ido a Moscú como ministro de un Estado libre y volvía como un esclavo de Stalin.",
   ph('Jan Masaryk', src='commons', at='Jan Masaryk', lt=['Jan Masaryk', 'Ministro de Exteriores de Checoslovaquia', 'real']))
NW("Fíjate en lo que no pasó. No hubo una batalla decisiva. Ganó quien tenía el control del Estado y el respaldo de una gran potencia. La democracia checoslovaca no cayó en el frente: cayó en los despachos.",
   ph('Prague 1948 demonstration', src='commons', at='despachos'))
N("Segundo caso: Grecia. Entre mil novecientos cuarenta y seis y cuarenta y nueve, otra guerra civil enfrentó a los comunistas con el Gobierno. Aquí ganó el Gobierno, con ayuda exterior de Occidente. Y de nuevo, el resultado lo marcó un contexto internacional: el comienzo de la Guerra Fría.",
  ph('Greek Civil War 1947', src='commons', at='Grecia', lt=['Grecia', '1946-1949', 'real']))
NW("[serious] ¿Qué enseñan estos casos? Que ganar una guerra no es lo mismo que ganar el poder. Y que, tras las guerras, el reparto de fuerzas internacionales pesa tanto como el reparto de fuerzas interiores. Una España republicana vencedora en mil novecientos treinta y nueve habría tenido que sobrevivir a una guerra mundial y entrar después en la Guerra Fría.",
   ph('Europe 1945 Yalta map', src='commons', at='guerra mundial'))
N("¿Habría acabado como Checoslovaquia? ¿Como una democracia liberal? ¿Como algo distinto? [short pause] Sin datos, nadie puede responder con rigor. Pero hay algo que sí consta: la cuestión de quién iba a mandar después de ganar no estaba resuelta, como demuestra el golpe de Casado.",
  ph('Spanish Republic exile Mexico 1939', src='commons', at='quién iba a mandar'))
NW("Tercer punto del marcador. En la España real, el poder lo tuvo uno solo, el vencedor. En la España posible, el poder lo habrían disputado varios. Y las disputas de poder tras una guerra pueden ser pacíficas o terminar en otra guerra. No lo sabemos.",
   cd(dict(type='versus', title='Marcador · Capítulo 5', left=dict(name='La España real', color=RE, lines=['Un solo vencedor', 'sin oposición política']),
           right=dict(name='La España que pudo ser', color=PO, lines=['Varios vencedores', 'riesgo de otra disputa'])), at='Tercer punto'))

# ---------------- CAPÍTULO 6 · ECONOMÍA Y MUNDO ----------------
M('tension', 6)
T('Capítulo 6', 'El precio de cada España', secs=4.0, sting='tema')
N("Hay un terreno donde sí hay números: la economía. El historiador económico Leandro Prados de la Escosura y su colega Jorge Sanz calculan que el producto por habitante cayó con la guerra a un ritmo del tres coma cuatro por ciento anual, y que el nivel de antes de la guerra no se recuperó hasta mil novecientos cincuenta y cuatro.",
  ph('Spain 1940s ration card posguerra', src='commons', at='Leandro Prados de la Escosura', lt=['La posguerra', 'años cuarenta', 'real']),
  cd(dict(type='title', title='1954', sub='Año en que se recupera la renta por habitante de antes de la guerra'), at='mil novecientos cincuenta y cuatro'))
NW("[softly] Otra forma de medirlo: antes de la guerra, España tenía una renta por habitante de alrededor del sesenta y siete por ciento de la de Europa occidental. En mil novecientos cuarenta había caído al cincuenta por ciento. Y no recuperó esa distancia hasta mil novecientos setenta y dos. Treinta y siete años perdidos.",
   cd(dict(type='timeline', header='Renta por habitante de España respecto a Europa occidental', events=[['1935', '67 %'], ['1938', '43 %'], ['1940', '50 %'], ['1972', '68 %']]), at='sesenta y siete por ciento'))
N("Estos números tienen una parte de guerra y otra de posguerra. La guerra destruyó una parte enorme de la economía, con independencia de quién ganara. Pero los economistas Pablo Martín Aceña y Joan Rosés señalan que la política de aislamiento de los años cuarenta, la autarquía, fue una política elegida, y dañina.",
  ph('Spain autarky 1940s industry INI', src='commons', at='la autarquía'),
  ph('Spain 1950s modernization Plan Estabilizacion', src='commons', at='dañina'))
N("Una advertencia sobre estos datos. El historiador económico Jordi Catalán recuerda que las cifras oficiales de contabilidad nacional empiezan en mil novecientos cincuenta y cuatro, y que los cálculos anteriores son hipotéticos. Los economistas trabajan con estimaciones, no con certezas.",
  ph('Spain economic statistics 1950s INE', src='commons', at='Jordi Catalán'))
NW("Prados de la Escosura y Sanz añaden otro dato: durante los años cuarenta, la renta por habitante casi no creció, a un ritmo del cero coma dos por ciento anual. En los cincuenta, el crecimiento por habitante fue mucho más sustancial, a medida que se relajaba el aislamiento. Y la gran aceleración llegó tras la reforma de mil novecientos cincuenta y nueve.",
   cd(dict(type='timeline', header='Renta por habitante en España', events=[['1940-49', 'Casi estancada'], ['1950-58', 'Crece al relajarse el aislamiento'], ['1959', 'Gran reforma económica']]), at='años cuarenta'))
NW("Hay otro factor del que casi nadie habla. Una República vencedora en mil novecientos treinta y nueve habría tenido como enemigos recientes a la Alemania nazi y a la Italia fascista, que habían ayudado a Franco. Y como vecinos prudentes a una Francia y una Gran Bretaña que no la habían ayudado. Es un punto de partida muy difícil para entrar en una guerra mundial.",
   ph('Spain 1939 Pyrenees border France refugees', src='commons', at='enemigos recientes'))
N("Y hay un contraste con el caso checoslovaco. Checoslovaquia no recibió la ayuda del Plan Marshall porque se lo impidió Moscú. España tampoco recibió ayuda del Plan Marshall, porque quedó aislada de los países que la repartieron. Dos países distintos, dos razones distintas, y un mismo resultado: reconstruirse sin ese dinero.",
  ph('Spain 1948 Franco isolation United Nations', src='commons', at='tampoco recibió'))
NW("[serious] ¿Y una España republicana? Aquí hay que ser honestos: no hay forma de medirlo. Habría salido de la guerra igual de destruida. Habría tenido que sobrevivir a una guerra mundial. Y no sabemos si habría escogido la apertura o la intervención del Estado.",
   ph('Ruins Spain 1939 city destruction', src='commons', at='igual de destruida'))
N("Cuarto punto del marcador. Lo que sabemos de la España real es un coste medido. De la España posible solo sabemos que habría pagado también el coste de la guerra, y que nadie puede decirnos el resto. Es un empate de incertidumbre, con una pérdida medida de un lado y ninguna prueba del otro.",
  cd(dict(type='versus', title='Marcador · Capítulo 6', left=dict(name='La España real', color=RE, lines=['37 años de retraso', 'medidos por los economistas']),
          right=dict(name='La España que pudo ser', color=PO, lines=['Sin medir', 'depende de lo que hubiera elegido'])), at='Cuarto punto'))

# ---------------- VEREDICTO ----------------
M('tema', 6)
T('El veredicto', 'Quién habría ganado la paz', secs=4.0, sting='tema')
NW("[softly] Y aquí es donde necesito pedirte algo. Esto que estás viendo es el primer capítulo de una serie que se llama «La España que pudo ser», donde comparamos con rigor lo que pasó con lo que pudo pasar. Si quieres ver la siguiente entrega, suscríbete: el próximo vídeo pregunta qué habría pasado si Indalecio Prieto hubiera aceptado gobernar en mayo de mil novecientos treinta y seis.",
   ph('Indalecio Prieto portrait 1936', src='commons', at='Indalecio Prieto'),
   ph('Spain May 1936 Cortes', src='commons', at='mayo de mil'))
N("[serious] Volvemos a la pregunta con la que empezamos. ¿Quién habría ganado la paz? [pause] La respuesta honesta es que no lo sabemos. Pero sí sabemos tres cosas.",
  ph('Spain 1939 Madrid after war', src='commons', at='Quién habría ganado la paz'))
NW("Primera. La victoria militar no habría resuelto quién mandaba. La República llegó a marzo de mil novecientos treinta y nueve dividida, y una República vencedora habría tenido que decidir cuestiones que la guerra aplazó. Segunda. Lo que pasó de verdad tuvo un coste medido: decenas de miles de ejecuciones y casi cuatro décadas de retraso. Tercera. No se puede probar que lo otro habría sido mejor.",
   cd(dict(type='recap', title='Tres cosas que sabemos', items=['La República llegó dividida a marzo de 1939', 'La España real tuvo un coste medido', 'Lo otro no se puede probar'])))
NW("Piensa en lo que el propio Negrín intentó hacer. Si el tiempo hubiera jugado a su favor, habría llegado a la paz con un país destrozado, con una guerra mundial a punto de empezar o ya empezada, y con la tarea de reconstruir una España entera. No era un camino fácil. Era un camino distinto.",
   ph('Spanish republican exile Mexico 1939 ship', src='commons', at='exiliados', lt=['El exilio', '1939', 'real']))
N("Y hay una cosa más. Si este ejercicio se hace con cuidado, el resultado no es una España feliz ni una España destruida, sino una España que tenía que resolver, por fin, lo que no había resuelto en la década anterior. Quién manda, quién decide y cómo se convive.",
  ph('Spanish Cortes Madrid 1931 constituent', src='commons', at='década anterior'))
NW("[softly] Durante décadas, cada bando contó la historia con sus propios héroes y villanos. El régimen de Franco la contó como una cruzada. El exilio republicano la contó como una traición de Europa. Los dos relatos tenían una parte de verdad, y los dos dejaban fuera lo que no les convenía.",
   ph('Spanish exile publications Mexico Paris 1940s', src='commons', at='cada bando'))
N("Quiero decirte qué mide este marcador y qué no. Mide hechos: cifras, fechas, golpes de Estado, ejecuciones. No mide a las personas, que sufrieron en los dos bandos, ni decide quién tenía razón. Eso corresponde a cada espectador, con los datos delante.",
  ph('Spanish Civil War memorial victims', src='commons', at='No mide a las personas'))
N("El marcador final no tiene ganador. Tiene una conclusión: la comparación entre las dos Españas no se resuelve con una frase de bar, ni con un dato. Se resuelve mirando qué pasó cuando otros países se hicieron la misma pregunta.",
  cd(dict(type='versus', title='Marcador final', left=dict(name='La España real', color=RE, lines=['Costes medidos', 'por los historiadores']),
          right=dict(name='La España que pudo ser', color=PO, lines=['Riesgos reales', 'y ninguna prueba'])), at='marcador final'))
NW("[softly] «Resistir es vencer», decía Negrín. Quizá la pregunta que deja este vídeo es la otra: vencer, ¿para qué? ¿Y con quién? [pause] Cuéntamelo en los comentarios: ¿qué España habrías elegido?",
   ph('Juan Negrin Resistir es vencer', src='commons', at='Resistir es vencer'),
   K('¿QUÉ ESPAÑA?', 'Spain 1936 Madrid', at='¿Qué España'))
NW("Esta serie intentará hacer siempre lo mismo: comparar lo que pasó con lo que pudo pasar, usar datos cuando los hay y decir «no lo sabemos» cuando no los hay. Sin héroes de cartón y sin paraísos perdidos.",
   ph('Spain 1939 Madrid library historians', src='commons', at='Esta serie'))
N("En la pantalla tienes el episodio que cuenta cómo empezó todo: el pucherazo del treinta y seis. Y el recomendado para ti. Hasta la próxima entrega de «La España que pudo ser».",
  ph('Spain 1936 elections ballot box', src='commons', at='pucherazo del treinta y seis'))
M('tema', 10, end=True)
