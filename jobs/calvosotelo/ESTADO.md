# ESTADO · EJ20-B · Calvo Sotelo · en producción
- Render 1 (ejecución 47701792079, sha cf03fe2e…): VÁLIDO técnicamente, pero la revisión de sincronia_NN.jpg encontró un defecto propio:
  las 9 tarjetas «ficha» salieron SIN NOMBRE (regresión introducida en EJ20-B en cards.f_ficha_v3 al añadir la revisión sin motor)
  y el cargo largo se salía del cuadro; además dos comillas dobles («««Miss Canarias»»», ««Señor…»).
- Corregido en fabrica/cards.py (f_ficha_v3 vuelve a f_ficha; f_ficha parte el cargo en líneas) y en build.py.
- Render 2 autorizado por la regla de segundo render: "permitir_rerender" con motivo en job.json (nota también en el informe EJ20-B).
