"""Red Atlas Network y España.

Visor interactivo de la red y tablas de nodos y aristas con filtros y descargas.
Todos los datos son ficheros estáticos de data/: la app no escribe nada ni pide datos al usuario
salvo los filtros, así que todo lo pesado se lee una vez por proceso y se comparte entre sesiones.
"""
from pathlib import Path

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

DATA = Path(__file__).parent / "data"
MAX_BUSQUEDA = 80          # caracteres; evita filtrados absurdamente largos
MAX_FILAS = 5000           # techo de filas que se mandan al navegador en una tabla

st.set_page_config(page_title="Red Atlas Network en España", page_icon=":material/hub:", layout="wide",
                   initial_sidebar_state="collapsed")

# Menos margen alrededor del contenido: el visor necesita todo el ancho posible.
st.html("<style>header[data-testid=stHeader]{display:none}"
        ".block-container{padding:.6rem 1rem 0 1rem;max-width:100%}</style>")


# ---------------------------------------------------------------- lectura (una vez por proceso)
# cache_resource: un solo objeto compartido por todas las sesiones, sin copias por visita.
# Nadie modifica estos objetos en sitio (los filtros crean DataFrames nuevos).
# La fecha de modificación forma parte de la clave de caché: si un fichero de data/ cambia
# (por ejemplo, tras un git pull en el servidor), se vuelve a leer sin reiniciar la app.
def version(nombre: str) -> float:
    return (DATA / nombre).stat().st_mtime


@st.cache_resource(show_spinner=False, max_entries=4)
def _leer_html(mtime: float) -> str:
    return (DATA / "atlas_red.html").read_text(encoding="utf-8")


def leer_html() -> str:
    return _leer_html(version("atlas_red.html"))


def leer_csv(nombre: str) -> pd.DataFrame:
    return _leer_csv(nombre, version(nombre))


@st.cache_resource(show_spinner=False, max_entries=16)
def _leer_csv(nombre: str, mtime: float) -> pd.DataFrame:
    df = pd.read_csv(DATA / nombre, encoding="utf-8-sig", dtype=str, keep_default_na=False)
    # Columna auxiliar en minúsculas para buscar rápido sin recalcular en cada tecla.
    df["_texto"] = df.astype(str).agg(" ".join, axis=1).str.lower()
    return df


def leer_bytes(nombre: str) -> bytes:
    return _leer_bytes(nombre, version(nombre))


@st.cache_resource(show_spinner=False, max_entries=16)
def _leer_bytes(nombre: str, mtime: float) -> bytes:
    return (DATA / nombre).read_bytes()


# ---------------------------------------------------------------- utilidades
def descargas(prefijo: str) -> None:
    st.caption("Descargar los datos completos")
    cols = st.columns(3)
    for col, (nombre, mime) in zip(cols, [(f"{prefijo}.gexf", "application/xml"),
                                          (f"{prefijo}_nodos.csv", "text/csv"),
                                          (f"{prefijo}_aristas.csv", "text/csv")]):
        col.download_button(nombre, leer_bytes(nombre), file_name=nombre, mime=mime,
                            width="stretch", on_click="ignore")


def filtro_texto(df: pd.DataFrame, clave: str) -> pd.DataFrame:
    q = st.text_input("Buscar", key=clave, max_chars=MAX_BUSQUEDA,
                      placeholder="Texto en cualquier columna").strip().lower()
    if q:
        df = df[df["_texto"].str.contains(q, regex=False)]
    return df


def tabla(df: pd.DataFrame, **kw) -> None:
    df = df.drop(columns="_texto", errors="ignore")
    if len(df) > MAX_FILAS:
        st.caption(f"Se muestran las primeras {MAX_FILAS:,} filas de {len(df):,}. "
                   "Afina los filtros o descarga el fichero completo.".replace(",", "."))
        df = df.head(MAX_FILAS)
    st.dataframe(df, hide_index=True, width="stretch", **kw)


# ---------------------------------------------------------------- interfaz
c_vista, c_alto = st.columns([4, 1], vertical_alignment="center")
vista = c_vista.segmented_control("Vista", ["Visor interactivo", "Datos España", "Datos red global"],
                                  default="Visor interactivo", label_visibility="collapsed") or "Visor interactivo"
alto = None
if vista == "Visor interactivo":
    with c_alto.popover("Alto del visor", width="stretch"):
        alto = st.slider("Alto (px)", 600, 1600, 820, 20)
else:
    c_alto.caption("C = confirmado · I = indicio")

try:
    if vista == "Visor interactivo":
        components.html(leer_html(), height=alto, scrolling=False)

    elif vista == "Datos España":
        nodos, aristas = leer_csv("atlas_espana_nodos.csv"), leer_csv("atlas_espana_aristas.csv")
        st.subheader(f"Red España: {len(nodos)} nodos, {len(aristas)} relaciones")
        etiqueta = dict(zip(nodos["Id"], nodos["Label"]))
        c1, c2, c3 = st.columns(3)
        fam = c1.multiselect("Tipo de relación", sorted(aristas["familia"].unique()))
        estados = sorted(aristas["estado"].unique())
        est = c2.multiselect("Estado", estados, default=[x for x in estados if x in ("C", "I")])
        ids = sorted(etiqueta, key=lambda i: etiqueta[i].lower())
        nid = c3.selectbox("Entidad o persona", [None] + ids,
                           format_func=lambda i: "(todas)" if i is None else etiqueta[i])
        a = aristas
        if fam:
            a = a[a["familia"].isin(fam)]
        if est:
            a = a[a["estado"].isin(est)]
        if nid is not None:
            a = a[(a["Source"] == nid) | (a["Target"] == nid)]
        a = filtro_texto(a, "q_es_a")
        a = a.assign(Origen=a["Source"].map(etiqueta), Destino=a["Target"].map(etiqueta))
        tabla(a[["Origen", "Destino", "relacion", "familia", "estado", "fecha", "fuente"]])
        with st.expander("Nodos"):
            n = nodos.assign(grado=pd.to_numeric(nodos["grado"], errors="coerce")).sort_values("grado", ascending=False)
            tabla(n)
        descargas("atlas_espana")

    else:
        nodos, aristas = leer_csv("atlas_global_nodos.csv"), leer_csv("atlas_global_aristas.csv")
        st.subheader(f"Red global: {len(nodos)} organizaciones, {len(aristas)} relaciones")
        c1, c2 = st.columns(2)
        pais = c1.multiselect("País", sorted(p for p in nodos["pais"].unique() if p))
        solo_es = c2.toggle("Solo socios españoles")
        n = nodos
        if pais:
            n = n[n["pais"].isin(pais)]
        if solo_es:
            n = n[n["espana"] == "sí"]
        n = filtro_texto(n, "q_gl_n")
        tabla(n, column_config={"web": st.column_config.LinkColumn("web")})
        with st.expander("Relaciones (organizaciones que Atlas cita juntas en sus artículos)"):
            ids = set(n["Id"])
            tabla(aristas[aristas["Source"].isin(ids) | aristas["Target"].isin(ids)])
        descargas("atlas_global")
except Exception:  # noqa: BLE001 — al público, un aviso; el detalle queda en los logs del servidor
    import logging
    logging.exception("Error en la vista %s", vista)
    st.error("No se han podido cargar los datos. Prueba a recargar la página dentro de un rato.")
