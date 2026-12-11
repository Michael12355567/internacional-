# UNT · Observatorio de Internacionalización

Tablero de consulta institucional, rediseñado con Streamlit y Plotly. Contiene resumen ejecutivo, convenios nacionales, convenios internacionales, movilidad académica y ficha técnica de calidad.

## Publicar o reemplazar en GitHub

1. Descomprime el ZIP. Entra a la carpeta `dashboard_unt_ordenado`.
2. Sube **su contenido** a la carpeta `dashboard_unt_nuevo` del repositorio existente. Reemplaza `app.py` y `requirements.txt`, incluye la carpeta `data` con sus tres CSV y, opcionalmente, `.streamlit/config.toml` en la raíz del repositorio. Confirma con Commit changes. Si cargas a un repositorio nuevo, usa la raíz y selecciona `app.py` en Streamlit.
3. En Streamlit Community Cloud usa el repositorio `Michael12355567/internacional-`, la rama `main` y el archivo principal `dashboard_unt_nuevo/app.py` (si mantuviste esa carpeta). Si ya tienes la aplicación publicada con esa ruta, el commit actualiza la versión; si es necesario, reinicia la aplicación desde sus opciones de administración.
4. Si no tienes una app publicada, elige Deploy y un subdominio disponible.

Los datos se leen usando la ruta relativa al propio `app.py`; no depende de un directorio de trabajo específico. No requiere claves ni servicios de datos externos. Los mapas de Plotly pueden necesitar conexión del navegador a los recursos cartográficos de Plotly.

## Ejecutar localmente

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Fuentes y tratamiento

- `CONVENIOS_NACIONALES_.xlsx`: 119 registros. Se omiten responsables y objetivos narrativos en la copia de publicación.
- `CONVENIOS_INTERNACIONALES.xlsx`, hoja Convenios: 97 registros.
- `MOVILIDAD_ACADEMICA.xlsx`, hoja Movilidad: 808 filas y 808 participaciones.
- Se usan copias CSV de las columnas necesarias; los Excel originales no se alteran. Se normaliza «Méxcio» en el análisis; 8 participaciones con territorio «DERECHO» permanecen en el total, sin geolocalizarse. No se eliminan filas repetidas ni se presume identidad individual. No se incluye una tasa de matrícula por falta de la fuente correspondiente.
- La vigencia usa una fecha de corte configurable. Los próximos a vencer se cuentan dentro de la vigencia acreditable. Las fechas abiertas o faltantes no se presumen vigentes.
- Revise la autorización de publicación y los posibles riesgos de identificación indirecta antes de compartir las bases en un repositorio público. Si los archivos antiguos contienen datos no autorizados, eliminarlos en un commit no los retira del historial de GitHub.

## Diseño de esta versión

Tarjetas con cuadrícula adaptable (4, 2 o 1 columnas), espaciado uniforme, tipografía y encabezados independientes de los gráficos, filtros agrupados y panel lateral claro. Las bases y los criterios estadísticos de la versión previa se conservan.

## Verificación

Esta versión se verifica por compilación Python y pruebas de construcción de módulos con las bases proporcionadas. No se ha verificado en un servidor Streamlit real ni en el despliegue remoto.
