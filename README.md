# manuherran.com: archivo de entradas

Copia en Markdown de las entradas publicadas en https://manuherran.com. No incluye borradores, entradas privadas ni páginas estáticas.

El índice, de la entrada más reciente a la más antigua y con las versiones en cada idioma agrupadas como en https://manuherran.com/articles/, está en [INDICE.md](INDICE.md).

## Estructura

```
posts/
  AAAA/
    AAAA-MM-DD-slug/
      index.md      texto de la entrada con metadatos
      *.jpg, *.png  imágenes de la entrada
```

Cada `index.md` empieza con un bloque de metadatos YAML: título, fecha de publicación y de última modificación, slug, URL original, identificador de WordPress, autor, categorías, etiquetas, imagen destacada y extracto.

## Actualización

Una GitHub Action ([.github/workflows/actualizar.yml](.github/workflows/actualizar.yml)) se ejecuta cada lunes, lee la API REST pública de WordPress (`/wp-json/wp/v2/posts`) y guarda los cambios: entradas nuevas, entradas editadas y entradas que han dejado de estar publicadas, que se retiran del archivo. También puede lanzarse a mano desde la pestaña Actions con "Run workflow".

Para ejecutarla en local:

```
pip install -r requirements.txt
python scripts/export.py --site https://manuherran.com --out .
```

## Limitaciones

- Los vídeos y otros contenidos incrustados se conservan como enlace, no como reproductor.
- Solo se descargan las imágenes alojadas en el propio sitio (`/wp-content/uploads/`); las externas mantienen su URL original.
- Los bloques con maquetación compleja (columnas, galerías con estilos) pueden perder parte del formato al pasar a Markdown.
