# La red Atlas en España

Atlas Network es una fundación de Arlington (Virginia, Estados Unidos) que conecta y financia a cientos de think tanks liberales y libertarios en todo el mundo. Esta aplicación es un mapa de esa red y, sobre todo, de su parte española: qué organizaciones de aquí han sido socias de Atlas, quién se sienta en sus patronatos, qué dinero ha circulado y por dónde pasan los puentes hacia los partidos.

Se puede consultar en [red-atlas-espana.streamlit.app](https://red-atlas-espana.streamlit.app) y tiene tres vistas.

El visor interactivo dibuja dos grafos. El de España tiene 114 nodos (16 socios españoles de Atlas, 68 personas, partidos, eventos y otras entidades) y 249 relaciones, clasificadas por tipo: cargos, eventos, política, pertenencia a la red, dinero, firmas de manifiestos y premios. El global reúne a los 724 socios que figuraban en el directorio público de Atlas entre 2015 y 2021, de 170 países, y une a dos organizaciones cuando Atlas las cita juntas en sus propios artículos. Son 3.365 conexiones de ese tipo, más las 724 que unen a cada socio con Atlas, y el grosor de cada línea indica cuántos artículos comparten.

En las vistas «Datos España» y «Datos red global» están las mismas relaciones en forma de tabla. Se pueden filtrar por tipo, por estado, por país o por una persona o entidad concreta, y descargar completas en CSV o en GEXF, el formato que abre Gephi.

## Cómo leer las relaciones

Cada relación de la red española lleva su fuente y un estado. La C (confirmado) quiere decir que hay un documento primario o dos fuentes que lo respaldan, y son 238. La I (indicio) marca las 11 que se apoyan en una sola fuente secundaria. Un indicio es eso, un indicio, y conviene leerlo así.

Que dos personas o entidades estén unidas en el grafo significa lo que dice la relación (un cargo, un acto compartido, una subvención), y nada más. El mapa no atribuye intenciones a nadie.

## Fuentes

El directorio de socios y las fichas de cada organización salen de las copias de atlasnetwork.org que guarda el [Internet Archive](https://web.archive.org/web/2021*/atlasnetwork.org/partners*). Las relaciones españolas se apoyan en webs y memorias de las propias fundaciones, registros oficiales, formularios 990 del fisco estadounidense y prensa, y cada fila cita la suya.

## Ejecutarla en local

Hace falta Python 3.10 o superior.

```
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Errores y correcciones

Si encuentran un dato equivocado o una relación que falta, abran una *issue* en este repositorio con la fuente que lo respalde.

## Licencia

Los datos, el visor y el código se publican con licencia [Creative Commons Atribución 4.0](https://creativecommons.org/licenses/by/4.0/deed.es). Pueden copiarlos, adaptarlos y reutilizarlos, también con fines comerciales, siempre que citen la fuente con un enlace a este repositorio o a la aplicación e indiquen si han hecho cambios.
