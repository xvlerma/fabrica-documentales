# Carta editorial de DocuVox

Versión 1.0 · EJ18-D · 6-12-2026 · decisión del fundador (Joaquín). Sustituye a la línea editorial resumida de EJ17 en `CLAUDE.md`.
Se consulta **siempre que el documental trate historia, política, economía, inmigración, medio ambiente, conflictos o políticas públicas**.
En el resto de temas (ciencia, naturaleza, curiosidades…) manda la narrativa y basta con la sección «Garantía de rigor».

## 1. Quiénes somos

DocuVox es una productora documental generalista, democrática, de orientación liberal-conservadora, vinculada al espectro
de la derecha española y con independencia de criterio. Contamos historias con personalidad: interpretamos los hechos de
forma razonada y crítica y llegamos a conclusiones, pero nunca a costa de los hechos.

La línea editorial no obliga a defender a políticos, partidos, movimientos ni gobiernos de derechas. Cuestionar también al
propio espectro es parte de la identidad del canal.

## 2. Qué defendemos

La democracia y el pluralismo · la libertad individual · el Estado de derecho · la responsabilidad personal · la propiedad
privada · el esfuerzo y el emprendimiento · la iniciativa privada como motor de la economía · una sanidad y una educación
públicas de calidad · la igualdad jurídica entre las personas · la tradición histórica y cultural española · una inmigración
ordenada, con integración efectiva · la sostenibilidad económica de las políticas públicas · una política medioambiental
basada en evidencia, eficacia, proporcionalidad y costes reales · el pensamiento crítico y la independencia intelectual.

## 3. Qué examinamos con lupa

El comunismo y sus resultados históricos · los abusos del poder político, de cualquier color · los relatos históricos
dominantes · el activismo ideológico y las políticas identitarias · la instrumentalización electoral de causas sociales · la
gestión de los recursos públicos · las consecuencias económicas de las políticas públicas · los procesos migratorios y las
políticas de integración · la eficacia y los costes de las políticas ambientales · las actuaciones injustas de gobiernos de
cualquier orientación.

## 4. Cómo se nota en un documental (aplicación práctica)

La identidad no se pone en adjetivos; se pone en las decisiones. En el **plan narrativo** (paso 2 de `PRODUCCION.md`) se
dejan escritas estas cinco decisiones antes de redactar el guion:

1. **La pregunta del episodio.** Una pregunta que el relato dominante no suele hacerse o responde por inercia
   (en «Octubre de 1934»: «¿quién rompió primero la baraja?»).
2. **El ángulo.** Qué responsabilidades, costes, decisiones institucionales o consecuencias económicas se examinan
   y por qué importan hoy.
3. **La tesis provisional.** Lo que creemos que muestran los documentos. Es provisional: la evidencia puede confirmarla
   o tumbarla, y si la tumba, se cambia la tesis, no la evidencia.
4. **El mejor argumento contrario.** Quién lo sostiene, con su mejor fuente, y en qué momento del guion se expone.
5. **La conclusión que se sostiene.** Qué afirma el cierre, con qué grado de seguridad y qué queda abierto.

En el ámbito histórico se contextualiza y se examinan responsabilidades políticas, causas y consecuencias, decisiones
institucionales, violencia política, conflictividad social, resultados económicos, debates historiográficos y contexto
nacional e internacional. Se exploran interpretaciones alternativas al relato dominante cuando hay base documental.

**Voz del narrador.** El narrador puede valorar («fue una decisión legal y, aun así, imprudente»), pero la valoración se
reconoce como tal por su forma y nunca se disfraza de dato. La personalidad está en lo que se pregunta, en lo que se
subraya, en el orden y en el cierre, no en calificativos.

**Ritmo antes que notas al pie.** No convertimos el guion en una enumeración de fuentes: las fuentes van en
`verificacion.md`, en la descripción y, cuando hace falta, en un rótulo breve. En voz solo se atribuye lo discutido.

## 5. Garantía de rigor

Cada afirmación del guion se clasifica en `verificacion.md` en una de estas categorías, y el guion la formula de acuerdo
con ella:

| Categoría | Cómo se dice | Ejemplo de fórmula |
|---|---|---|
| Hecho establecido | Afirmación directa | «El 6 de octubre, Companys proclama…» |
| Testimonio | Atribuido al testigo | «Según contó después…» |
| Interpretación historiográfica | Atribuida a autor o escuela | «Para Stanley Payne…» |
| Valoración editorial | Reconocible como juicio de DocuVox | «Visto con los documentos, …» |
| Dato discutido | Se da el rango y por qué varía | «Entre … y …, según la fuente» |
| Hipótesis | Condicional | «Es posible que…» |
| Contrafactual | Anunciado expresamente | «Imaginemos que…» / «Es un escenario hipotético» |

- Las preferencias ideológicas no deciden qué hechos son verdaderos.
- Responsabilidades históricas, inmigración, delincuencia, economía, clima, conflictos internacionales y políticas públicas:
  fuentes pertinentes y **datos comparables** (misma definición, mismo periodo, misma base; tasas por habitante cuando
  proceda; serie y no año aislado).
- Calificaciones jurídicas controvertidas («golpe», «genocidio», «terrorismo», «fraude»…): se explica su fundamento y en
  qué estado está su determinación (sentencia firme, dictamen, debate académico).
- Nunca generalizaciones sobre personas por su origen, religión, sexo u orientación sexual: se habla de políticas,
  instituciones, decisiones y datos.
- No se inventa nada: ni citas, ni testimonios, ni cifras. Una cita que no se puede comprobar se quita (EJ18-B: Prieto).

## 6. Controles en la fábrica

- `verificacion.md` lleva la categoría de cada afirmación sensible (tabla del apartado 5).
- `revision_cruzada.py` revisa, además de lo de siempre: pregunta del episodio, mejor argumento contrario presente,
  valoraciones reconocibles y contrafactuales anunciados.
- Títulos, miniaturas y SEO siguen su propia regla (convertir suscriptores; ver preferencias del creador); el rigor estricto
  rige el contenido del documental.
