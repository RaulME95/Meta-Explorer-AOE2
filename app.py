from pathlib import Path

import pandas as pd
import streamlit as st


# ---------------------------------------------------------
# 1. CONFIGURACIÓN GENERAL
# ---------------------------------------------------------

st.set_page_config(
    page_title="Meta Explorer AOE2",
    page_icon="🏰",
    layout="wide"
)


# ---------------------------------------------------------
# 2. RUTAS DE LOS ARCHIVOS
# ---------------------------------------------------------

# Carpeta donde se encuentra app.py
BASE_DIR = Path(__file__).resolve().parent

# Carpeta donde guardamos las salidas del modelo
DATA_DIR = BASE_DIR / "outputs_civdraft_ai"
ASSETS_DIR = BASE_DIR / "assets"

RUTA_LOGO = ASSETS_DIR / "empire_metrics_icon.png"

# Rutas completas de los cuatro archivos
RUTA_RANKED = DATA_DIR / "recomendaciones_ranked_v1.parquet"
RUTA_META = DATA_DIR / "meta_explorer_v1.parquet"
RUTA_DRAFT = DATA_DIR / "draft_planner_v1.parquet"
RUTA_DRAFT_SUMMARY = DATA_DIR / "draft_summary_civ_v1.parquet"


# ---------------------------------------------------------
# 3. FUNCIÓN PARA CARGAR LOS DATOS
# ---------------------------------------------------------

@st.cache_data(show_spinner=False)
def cargar_parquet(ruta: Path) -> pd.DataFrame:
    """
    Lee un archivo parquet y devuelve un DataFrame.
    El caché evita volver a cargarlo con cada interacción.
    """
    return pd.read_parquet(ruta)


# ---------------------------------------------------------
# 4. VALIDACIÓN DE LOS ARCHIVOS
# ---------------------------------------------------------

archivos_esperados = {
    "Recomendador Ranked": RUTA_RANKED,
    "Explorador de Meta": RUTA_META,
    "Draft Planner": RUTA_DRAFT,
    "Resumen por civilización": RUTA_DRAFT_SUMMARY
}

archivos_faltantes = [
    ruta.name
    for ruta in archivos_esperados.values()
    if not ruta.exists()
]

if archivos_faltantes:
    st.error("No fue posible encontrar todos los archivos de datos.")

    st.write("Archivos faltantes:")

    for archivo in archivos_faltantes:
        st.write(f"❌ `{archivo}`")

    st.info(
        "Verifica que los cuatro archivos estén dentro de "
        "la carpeta `outputs_civdraft_ai`."
    )

    st.stop()


# ---------------------------------------------------------
# 5. CARGA DE LOS CUATRO DATAFRAMES
# ---------------------------------------------------------

try:
    df_ranked = cargar_parquet(RUTA_RANKED)
    df_meta = cargar_parquet(RUTA_META)
    df_draft = cargar_parquet(RUTA_DRAFT)
    df_draft_summary = cargar_parquet(RUTA_DRAFT_SUMMARY)

except Exception as error:
    st.error("Los archivos existen, pero ocurrió un error al leerlos.")
    st.exception(error)
    st.stop()


# ---------------------------------------------------------
# 6. ESTILO VISUAL DE EMPIRE METRICS
# ---------------------------------------------------------

st.markdown(
    """
    <style>
        .stApp {
            background-color: #F8F9FB;
        }

        .brand-company {
            color: #C9A34E;
            font-size: 17px;
            font-weight: 600;
            letter-spacing: 1px;
            margin-bottom: 4px;
        }

        .brand-title {
            color: #1F2A44;
            font-size: 42px;
            font-weight: 800;
            margin-bottom: 4px;
        }

        .brand-subtitle {
            color: #6B7280;
            font-size: 19px;
            margin-bottom: 24px;
        }

        div[data-testid="stMetric"] {
            background-color: white;
            border: 1px solid #E5E7EB;
            border-radius: 12px;
            padding: 16px;
        }
    </style>
    """,
    unsafe_allow_html=True
)


# ---------------------------------------------------------
# 7. ENCABEZADO
# ---------------------------------------------------------

col_logo, col_marca = st.columns(
    [0.09, 0.91],
    vertical_alignment="center"
)

with col_logo:
    if RUTA_LOGO.exists():
        st.image(
            str(RUTA_LOGO),
            width=90
        )

with col_marca:
    st.markdown(
        '<div class="brand-company">EMPIRE METRICS</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="brand-title">Meta Explorer AOE2</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class="brand-subtitle">
            Explora el meta. Elige mejor.
        </div>
        """,
        unsafe_allow_html=True
    )

st.write(
    "Herramienta de analítica y recomendación estratégica para "
    "Age of Empires II competitivo."
)

st.divider()





# ---------------------------------------------------------
# 9. PESTAÑAS PRINCIPALES
# ---------------------------------------------------------

tab_ranked, tab_meta, tab_draft = st.tabs(
    [
        "🏆 Recomendador Ranked",
        "📊 Explorador de Meta",
        "🛡️ Draft Planner"
    ]
)


with tab_ranked:
    st.header("Recomendador Ranked")

    st.write(
        "Selecciona el grupo de mapa, el mapa específico y tu segmento Elo "
        "para conocer las cinco civilizaciones con mayor recomendación."
    )

    # -----------------------------------------------------
    # FUNCIÓN AUXILIAR PARA ORDENAR LOS SEGMENTOS ELO
    # -----------------------------------------------------

    def ordenar_segmento_elo(segmento):
        """
        Ordena los segmentos Elo utilizando el primer número
        encontrado en su nombre.
        """
        texto = str(segmento)

        try:
            return int(texto.split("_")[0])
        except ValueError:
            return 999999


    # -----------------------------------------------------
    # FILTROS
    # -----------------------------------------------------

    col_filtro_1, col_filtro_2, col_filtro_3 = st.columns(3)

    grupos_mapa = sorted(
        df_ranked["map_group"]
        .dropna()
        .unique()
        .tolist()
    )

    with col_filtro_1:
        grupo_seleccionado = st.selectbox(
            "Grupo de mapa",
            options=grupos_mapa,
            format_func=lambda valor: str(valor)
            .replace("_", " ")
            .title()
        )

    mapas_disponibles = sorted(
        df_ranked.loc[
            df_ranked["map_group"] == grupo_seleccionado,
            "map"
        ]
        .dropna()
        .unique()
        .tolist()
    )

    with col_filtro_2:
        mapa_seleccionado = st.selectbox(
            "Mapa",
            options=mapas_disponibles,
            format_func=lambda valor: str(valor)
            .replace("_", " ")
            .title()
        )

    segmentos_disponibles = sorted(
        df_ranked.loc[
            (
                (df_ranked["map_group"] == grupo_seleccionado)
                & (df_ranked["map"] == mapa_seleccionado)
            ),
            "segmento_elo_jugador"
        ]
        .dropna()
        .unique()
        .tolist(),
        key=ordenar_segmento_elo
    )

    with col_filtro_3:
        segmento_seleccionado = st.selectbox(
            "Segmento Elo",
            options=segmentos_disponibles,
            format_func=lambda valor: str(valor)
            .replace("_", " – ")
        )


    # -----------------------------------------------------
    # FILTRADO DE LAS RECOMENDACIONES
    # -----------------------------------------------------

    recomendaciones_filtradas = (
        df_ranked.loc[
            (
                (df_ranked["map_group"] == grupo_seleccionado)
                & (df_ranked["map"] == mapa_seleccionado)
                & (
                    df_ranked["segmento_elo_jugador"]
                    == segmento_seleccionado
                )
            )
        ]
        .sort_values("ranking_recomendacion")
        .head(5)
        .copy()
    )


    # -----------------------------------------------------
    # RESULTADOS
    # -----------------------------------------------------

    if recomendaciones_filtradas.empty:
        st.warning(
            "No se encontraron recomendaciones para esta combinación."
        )

    else:
        mejor_opcion = recomendaciones_filtradas.iloc[0]

        st.subheader("Recomendación principal")

        # -------------------------------------------------
        # RESUMEN DE LA RECOMENDACIÓN PRINCIPAL
        # -------------------------------------------------

        nombre_civilizacion = (
            str(mejor_opcion["civ"])
            .replace("_", " ")
            .title()
        )

        estilo_principal = (
            str(mejor_opcion["estilo_dominante"])
            .replace("_", " ")
            .title()
        )

        familia_viable = (
            str(mejor_opcion["familia_militar_mas_viable"])
            .replace("_", " ")
            .title()
        )

        familia_especializada = (
            str(mejor_opcion["familia_militar_mas_especializada"])
            .replace("_", " ")
            .title()
        )

        etapas_legibles = {
            "fortaleza_inicio": "el juego temprano",
            "potencia_castillos": "la Edad de los Castillos",
            "potencia_tardia": "el juego tardío"
        }

        etapa_principal = etapas_legibles.get(
            str(mejor_opcion["etapa_fuerte"]),
            str(mejor_opcion["etapa_fuerte"])
            .replace("_", " ")
            .lower()
        )


        col_resultado_1, col_resultado_2, col_resultado_3 = st.columns(3)

        col_resultado_1.metric(
            "Mejor civilización",
            nombre_civilizacion
        )

        col_resultado_2.metric(
            "Score de recomendación",
            f'{mejor_opcion["score_hibrido_final"]:.3f}'
        )

        col_resultado_3.metric(
            "Perfil dominante",
            estilo_principal
        )


        st.info(
            f"**{nombre_civilizacion}** es la opción principal para este "
            f"mapa y segmento Elo. Su perfil es "
            f"**{estilo_principal.lower()}**, tiene buena viabilidad con "
            f"**{familia_viable.lower()}** y se especializa principalmente "
            f"en **{familia_especializada.lower()}**. Su mejor momento se "
            f"encuentra en **{etapa_principal}**."
        )

        st.subheader("Top 5 de civilizaciones")

        tabla_top_5 = recomendaciones_filtradas[
            [
                "ranking_recomendacion",
                "civ",
                "score_hibrido_final",
                "familia_militar_mas_viable",
                "etapa_fuerte",
                "estilo_dominante"
            ]
        ].copy()

        tabla_top_5["civ"] = (
            tabla_top_5["civ"]
            .astype(str)
            .str.replace("_", " ")
            .str.title()
        )

        tabla_top_5["familia_militar_mas_viable"] = (
            tabla_top_5["familia_militar_mas_viable"]
            .astype(str)
            .str.replace("_", " ")
            .str.title()
        )

        tabla_top_5["etapa_fuerte"] = (
            tabla_top_5["etapa_fuerte"]
            .astype(str)
            .str.replace("_", " ")
            .str.title()
        )

        tabla_top_5["estilo_dominante"] = (
            tabla_top_5["estilo_dominante"]
            .astype(str)
            .str.replace("_", " ")
            .str.title()
        )

        tabla_top_5 = tabla_top_5.rename(
            columns={
                "ranking_recomendacion": "Ranking",
                "civ": "Civilización",
                "score_hibrido_final": "Score híbrido",
                "familia_militar_mas_viable": "Familia militar",
                "etapa_fuerte": "Etapa fuerte",
                "estilo_dominante": "Estilo dominante"
            }
        )

        st.dataframe(
            tabla_top_5,
            width="stretch",
            hide_index=True,
            column_config={
                "Ranking": st.column_config.NumberColumn(
                    format="%d"
                ),
                "Score híbrido": st.column_config.NumberColumn(
                    format="%.3f"
                )
            }
        )
        with st.expander("Acerca del modelo de recomendación"):

            st.write(
                "Las recomendaciones se generan mediante un modelo híbrido "
                "que combina dos enfoques complementarios:"
            )

            st.markdown(
                """
                - **50% baseline jerárquico:** aprovecha el desempeño histórico
                  de las civilizaciones en contextos similares.
                - **50% CatBoost combinado:** incorpora relaciones entre mapa,
                  segmento Elo, civilización y contexto competitivo.
                """
            )

            col_modelo_1, col_modelo_2 = st.columns(2)

            col_modelo_1.metric(
                "NDCG@5 en test",
                "0.9288"
            )

            col_modelo_2.metric(
                "Civilizaciones mostradas",
                "Top 5"
            )

            st.caption(
                "NDCG@5 evalúa si las mejores opciones aparecen en las "
                "primeras posiciones del ranking. Un valor más cercano a "
                "1 representa un mejor ordenamiento."
            )

with tab_meta:
    st.header("Explorador de Meta")

    st.write(
        "Analiza qué civilizaciones tienen mejor desempeño y cuáles "
        "son las más utilizadas según el mapa y el segmento Elo."
    )


    # -----------------------------------------------------
    # NIVEL DE ANÁLISIS
    # -----------------------------------------------------

    nivel_visual = st.radio(
        "Nivel de análisis",
        options=[
            "Mapa específico",
            "Grupo de mapas"
        ],
        horizontal=True
    )

    if nivel_visual == "Mapa específico":
        nivel_dato = "mapa_segmento"
    else:
        nivel_dato = "grupo_segmento"


    # Filtramos el DataFrame según el nivel seleccionado
    df_meta_nivel = df_meta.loc[
        df_meta["nivel_agregacion"] == nivel_dato
    ].copy()


    # -----------------------------------------------------
    # FILTROS
    # -----------------------------------------------------

    col_meta_1, col_meta_2, col_meta_3 = st.columns(3)

    grupos_meta = sorted(
        df_meta_nivel["map_group"]
        .dropna()
        .unique()
        .tolist()
    )

    with col_meta_1:
        grupo_meta_seleccionado = st.selectbox(
            "Grupo de mapa",
            options=grupos_meta,
            format_func=lambda valor: str(valor)
            .replace("_", " ")
            .title(),
            key="grupo_meta"
        )


    if nivel_dato == "mapa_segmento":

        mapas_meta = sorted(
            df_meta_nivel.loc[
                df_meta_nivel["map_group"]
                == grupo_meta_seleccionado,
                "map"
            ]
            .dropna()
            .unique()
            .tolist()
        )

        with col_meta_2:
            mapa_meta_seleccionado = st.selectbox(
                "Mapa",
                options=mapas_meta,
                format_func=lambda valor: str(valor)
                .replace("_", " ")
                .title(),
                key="mapa_meta"
            )

    else:

        mapa_meta_seleccionado = "Todos los mapas del grupo"

        with col_meta_2:
            st.text_input(
                "Mapa",
                value="Todos los mapas del grupo",
                disabled=True
            )


    # Creamos un filtro temporal para obtener los Elo disponibles
    filtro_segmentos_meta = df_meta_nivel.loc[
        df_meta_nivel["map_group"]
        == grupo_meta_seleccionado
    ].copy()

    if nivel_dato == "mapa_segmento":
        filtro_segmentos_meta = filtro_segmentos_meta.loc[
            filtro_segmentos_meta["map"]
            == mapa_meta_seleccionado
        ]


    segmentos_meta = sorted(
        filtro_segmentos_meta["segmento_elo_jugador"]
        .dropna()
        .unique()
        .tolist(),
        key=ordenar_segmento_elo
    )

    with col_meta_3:
        segmento_meta_seleccionado = st.selectbox(
            "Segmento Elo",
            options=segmentos_meta,
            format_func=lambda valor: str(valor)
            .replace("_", " – "),
            key="segmento_meta"
        )


    # -----------------------------------------------------
    # FILTRADO DEL CONTEXTO SELECCIONADO
    # -----------------------------------------------------

    contexto_meta = df_meta_nivel.loc[
        (
            (
                df_meta_nivel["map_group"]
                == grupo_meta_seleccionado
            )
            & (
                df_meta_nivel["segmento_elo_jugador"]
                == segmento_meta_seleccionado
            )
        )
    ].copy()

    if nivel_dato == "mapa_segmento":
        contexto_meta = contexto_meta.loc[
            contexto_meta["map"]
            == mapa_meta_seleccionado
        ]


    # -----------------------------------------------------
    # RESULTADOS
    # -----------------------------------------------------

    if contexto_meta.empty:
        st.warning(
            "No se encontraron resultados para esta combinación."
        )

    else:

        lider_win_rate = (
            contexto_meta
            .sort_values("ranking_win_rate")
            .iloc[0]
        )

        lider_popularidad = (
            contexto_meta
            .sort_values("ranking_popularidad")
            .iloc[0]
        )


        # -------------------------------------------------
        # INDICADORES PRINCIPALES
        # -------------------------------------------------

        st.subheader("Panorama del meta")

        col_ind_1, col_ind_2, col_ind_3, col_ind_4 = st.columns(4)

        col_ind_1.metric(
            "Mejor win rate",
            str(lider_win_rate["civ"])
            .replace("_", " ")
            .title()
        )

        col_ind_2.metric(
            "Tasa de victoria ajustada",
            f'{lider_win_rate["win_rate_suavizado"]:.1%}'
        )

        col_ind_3.metric(
            "Civilización más popular",
            str(lider_popularidad["civ"])
            .replace("_", " ")
            .title()
        )

        col_ind_4.metric(
            "Popularidad",
            f'{lider_popularidad["popularidad"]:.1%}'
        )
        # -------------------------------------------------
        # INTERPRETACIÓN AUTOMÁTICA DEL META
        # -------------------------------------------------

        nombre_lider_rendimiento = (
            str(lider_win_rate["civ"])
            .replace("_", " ")
            .title()
        )

        nombre_lider_popularidad = (
            str(lider_popularidad["civ"])
            .replace("_", " ")
            .title()
        )

        win_rate_lider = float(
            lider_win_rate["win_rate_suavizado"]
        )

        win_rate_popular = float(
            lider_popularidad["win_rate_suavizado"]
        )

        diferencia_win_rate = (
            win_rate_lider - win_rate_popular
        ) * 100


        if nombre_lider_rendimiento == nombre_lider_popularidad:

            st.success(
                f"**{nombre_lider_rendimiento}** domina este contexto: "
                f"es la civilización con mejor rendimiento y también "
                f"la más utilizada por los jugadores."
            )

        else:

            st.info(
                f"**{nombre_lider_rendimiento}** presenta el mejor rendimiento, "
                f"mientras que **{nombre_lider_popularidad}** es la opción más "
                f"utilizada. La diferencia entre sus tasas de victoria ajustadas "
                f"es de **{diferencia_win_rate:.1f} puntos porcentuales**. "
                f"Esto muestra que la civilización más popular no siempre es "
                f"la que obtiene mejores resultados."
            )

        usos_contexto = int(
            contexto_meta["usos_contexto"].iloc[0]
        )

        st.caption(
            f"Contexto analizado: {usos_contexto:,} selecciones "
            f"registradas · Patch "
            f"{contexto_meta['patch'].iloc[0]}"
        )
        with st.expander("¿Cómo interpretar estas métricas?"):

            st.markdown(
                """
                - **Tasa de victoria observada:** porcentaje real de victorias
                  registrado en los datos.
                - **Tasa de victoria ajustada:** corrige resultados extremos
                  cuando una civilización tiene pocas partidas.
                - **Popularidad:** proporción de selecciones que corresponde
                  a cada civilización dentro del contexto analizado.
                """
            )

            st.caption(
                "Para comparar rendimiento se utiliza principalmente la tasa "
                "de victoria ajustada, ya que ofrece una medición más estable."
            )

        # -------------------------------------------------
        # TOP 10 POR WIN RATE
        # -------------------------------------------------

        tabla_win_rate = (
            contexto_meta
            .sort_values("ranking_win_rate")
            .head(10)
            [
                [
                    "ranking_win_rate",
                    "civ",
                    "win_rate_suavizado",
                    "win_rate_observado",
                    "usos_civ",
                    "popularidad"
                ]
            ]
            .copy()
        )

        tabla_win_rate["civ"] = (
            tabla_win_rate["civ"]
            .astype(str)
            .str.replace("_", " ")
            .str.title()
        )

        tabla_win_rate["win_rate_suavizado"] *= 100
        tabla_win_rate["win_rate_observado"] *= 100
        tabla_win_rate["popularidad"] *= 100

        tabla_win_rate = tabla_win_rate.rename(
            columns={
                "ranking_win_rate": "Ranking",
                "civ": "Civilización",
                "win_rate_suavizado": "Win rate suavizado",
                "win_rate_observado": "Win rate observado",
                "usos_civ": "Selecciones",
                "popularidad": "Popularidad"
            }
        )


        # -------------------------------------------------
        # TOP 10 POR POPULARIDAD
        # -------------------------------------------------

        tabla_popularidad = (
            contexto_meta
            .sort_values("ranking_popularidad")
            .head(10)
            [
                [
                    "ranking_popularidad",
                    "civ",
                    "popularidad",
                    "usos_civ",
                    "win_rate_suavizado"
                ]
            ]
            .copy()
        )

        tabla_popularidad["civ"] = (
            tabla_popularidad["civ"]
            .astype(str)
            .str.replace("_", " ")
            .str.title()
        )

        tabla_popularidad["popularidad"] *= 100
        tabla_popularidad["win_rate_suavizado"] *= 100

        tabla_popularidad = tabla_popularidad.rename(
            columns={
                "ranking_popularidad": "Ranking",
                "civ": "Civilización",
                "popularidad": "Popularidad",
                "usos_civ": "Selecciones",
                "win_rate_suavizado": "Win rate suavizado"
            }
        )


        # -------------------------------------------------
        # PRESENTACIÓN DE LAS DOS TABLAS
        # -------------------------------------------------

        col_tabla_1, col_tabla_2 = st.columns(2)

        with col_tabla_1:
            st.subheader("Top 10 por win rate")

            st.dataframe(
                tabla_win_rate,
                width="stretch",
                hide_index=True,
                column_config={
                    "Ranking": st.column_config.NumberColumn(
                        format="%d"
                    ),
                    "Win rate suavizado":
                        st.column_config.NumberColumn(
                            format="%.1f%%"
                        ),
                    "Win rate observado":
                        st.column_config.NumberColumn(
                            format="%.1f%%"
                        ),
                    "Popularidad":
                        st.column_config.NumberColumn(
                            format="%.1f%%"
                        ),
                    "Selecciones":
                        st.column_config.NumberColumn(
                            format="%d"
                        )
                }
            )

        with col_tabla_2:
            st.subheader("Top 10 por popularidad")

            st.dataframe(
                tabla_popularidad,
                width="stretch",
                hide_index=True,
                column_config={
                    "Ranking": st.column_config.NumberColumn(
                        format="%d"
                    ),
                    "Popularidad":
                        st.column_config.NumberColumn(
                            format="%.1f%%"
                        ),
                    "Selecciones":
                        st.column_config.NumberColumn(
                            format="%d"
                        ),
                    "Win rate suavizado":
                        st.column_config.NumberColumn(
                            format="%.1f%%"
                        )
                }
            )

with tab_draft:
    st.header("Draft Planner")

    st.write(
        "Construye un pool de civilizaciones para varios mapas. "
        "La propuesta equilibra rendimiento, consistencia, flexibilidad "
        "y diversidad estratégica."
    )


    # -----------------------------------------------------
    # FUNCIONES AUXILIARES
    # -----------------------------------------------------

    def formatear_texto(valor):
        """
        Convierte nombres internos en etiquetas presentables.
        Ejemplo: potencia_castillos -> Potencia Castillos
        """
        return (
            str(valor)
            .replace("_", " ")
            .title()
        )


    def valor_mas_frecuente(serie):
        """
        Obtiene el valor más frecuente de una columna.
        """
        valores = serie.dropna()

        if valores.empty:
            return "sin_dato"

        moda = valores.mode()

        if moda.empty:
            return str(valores.iloc[0])

        return str(moda.iloc[0])


    def normalizar_serie(serie):
        """
        Lleva una serie numérica a una escala entre 0 y 1.
        """
        minimo = serie.min()
        maximo = serie.max()

        if maximo == minimo:
            return pd.Series(
                1.0,
                index=serie.index
            )

        return (serie - minimo) / (maximo - minimo)


    # -----------------------------------------------------
    # CONFIGURACIÓN DEL DRAFT
    # -----------------------------------------------------

    segmentos_pool = sorted(
        df_draft["segmento_elo_jugador"]
        .dropna()
        .unique()
        .tolist(),
        key=ordenar_segmento_elo
    )

    col_config_1, col_config_2, col_config_3, col_config_4 = st.columns(
        [1.1, 1.1, 2.2, 1]
    )


    with col_config_1:
        segmento_pool = st.selectbox(
            "Segmento Elo",
            options=segmentos_pool,
            format_func=lambda valor: str(valor)
            .replace("_", " – "),
            key="segmento_pool"
        )


    grupos_disponibles_pool = sorted(
        df_draft.loc[
            df_draft["segmento_elo_jugador"] == segmento_pool,
            "map_group"
        ]
        .dropna()
        .unique()
        .tolist()
    )

    opciones_grupo_pool = ["Todos"] + grupos_disponibles_pool


    with col_config_2:
        grupo_pool = st.selectbox(
            "Grupo de mapas",
            options=opciones_grupo_pool,
            format_func=lambda valor: (
                "Todos los grupos"
                if valor == "Todos"
                else formatear_texto(valor)
            ),
            key="grupo_pool"
        )


    df_mapas_pool = df_draft.loc[
        df_draft["segmento_elo_jugador"] == segmento_pool
    ].copy()

    if grupo_pool != "Todos":
        df_mapas_pool = df_mapas_pool.loc[
            df_mapas_pool["map_group"] == grupo_pool
        ]


    mapas_disponibles_pool = sorted(
        df_mapas_pool["map"]
        .dropna()
        .unique()
        .tolist()
    )


    # Intentamos usar mapas reconocibles como selección inicial
    mapas_preferidos = [
        mapa
        for mapa in ["arabia", "arena", "nomad"]
        if mapa in mapas_disponibles_pool
    ]

    mapas_por_defecto = mapas_preferidos.copy()

    for mapa in mapas_disponibles_pool:
        if len(mapas_por_defecto) >= 3:
            break

        if mapa not in mapas_por_defecto:
            mapas_por_defecto.append(mapa)


    with col_config_3:
        mapas_seleccionados = st.multiselect(
            "Mapas del draft",
            options=mapas_disponibles_pool,
            default=mapas_por_defecto,
            format_func=formatear_texto,
            key="mapas_pool"
        )


    with col_config_4:
        tamano_pool = st.slider(
            "Tamaño del pool",
            min_value=3,
            max_value=5,
            value=4,
            step=1,
            key="tamano_pool"
        )


    # -----------------------------------------------------
    # VALIDACIÓN DEL POOL DE MAPAS
    # -----------------------------------------------------

    if len(mapas_seleccionados) < 2:

        st.warning(
            "Selecciona al menos dos mapas para construir un draft."
        )

    else:

        # -------------------------------------------------
        # DATOS DEL CONTEXTO SELECCIONADO
        # -------------------------------------------------

        df_pool = df_draft.loc[
            (
                (
                    df_draft["segmento_elo_jugador"]
                    == segmento_pool
                )
                & (
                    df_draft["map"]
                    .isin(mapas_seleccionados)
                )
            )
        ].copy()


        # -------------------------------------------------
        # RESUMEN DE CADA CIVILIZACIÓN EN LOS MAPAS ELEGIDOS
        # -------------------------------------------------

        resumen_pool = (
            df_pool
            .groupby(
                "civ",
                as_index=False
            )
            .agg(
                score_promedio=(
                    "score_draft_mapa",
                    "mean"
                ),
                score_minimo=(
                    "score_draft_mapa",
                    "min"
                ),
                score_maximo=(
                    "score_draft_mapa",
                    "max"
                ),
                apariciones_top5=(
                    "es_top_5",
                    "sum"
                ),
                flexibilidad=(
                    "flexibilidad_total",
                    "mean"
                ),
                familia_militar=(
                    "familia_militar_mas_viable",
                    valor_mas_frecuente
                ),
                estilo=(
                    "estilo_dominante",
                    valor_mas_frecuente
                ),
                etapa_fuerte=(
                    "etapa_fuerte",
                    valor_mas_frecuente
                )
            )
        )


        # Mapa donde cada civilización obtiene su mejor score
        indices_especialidad = (
            df_pool
            .groupby("civ")["score_draft_mapa"]
            .idxmax()
        )

        especialidades = (
            df_pool.loc[
                indices_especialidad,
                [
                    "civ",
                    "map",
                    "score_draft_mapa"
                ]
            ]
            .rename(
                columns={
                    "map": "mapa_especialidad",
                    "score_draft_mapa":
                        "score_especialidad"
                }
            )
        )

        resumen_pool = resumen_pool.merge(
            especialidades,
            on="civ",
            how="left"
        )


        # -------------------------------------------------
        # INFORMACIÓN GENERAL DEL OTRO ARCHIVO DE DRAFT
        # -------------------------------------------------

        resumen_general = (
            df_draft_summary.loc[
                df_draft_summary["segmento_elo_jugador"]
                == segmento_pool,
                [
                    "civ",
                    "score_draft_promedio",
                    "ranking_draft_general"
                ]
            ]
            .rename(
                columns={
                    "score_draft_promedio":
                        "score_general",
                    "ranking_draft_general":
                        "ranking_general"
                }
            )
        )

        resumen_pool = resumen_pool.merge(
            resumen_general,
            on="civ",
            how="left"
        )


        if resumen_pool["score_general"].notna().any():

            resumen_pool["score_general"] = (
                resumen_pool["score_general"]
                .fillna(
                    resumen_pool["score_general"]
                    .median()
                )
            )

        else:

            resumen_pool["score_general"] = (
                resumen_pool["score_promedio"]
            )


        # -------------------------------------------------
        # ÍNDICE PARA CONSTRUIR EL POOL
        # -------------------------------------------------

        resumen_pool["ratio_top5"] = (
            resumen_pool["apariciones_top5"]
            / len(mapas_seleccionados)
        )

        resumen_pool["score_pool"] = (
            0.40
            * normalizar_serie(
                resumen_pool["score_promedio"]
            )
            + 0.20
            * normalizar_serie(
                resumen_pool["score_minimo"]
            )
            + 0.15
            * resumen_pool["ratio_top5"]
            + 0.10
            * normalizar_serie(
                resumen_pool["flexibilidad"]
            )
            + 0.15
            * normalizar_serie(
                resumen_pool["score_general"]
            )
        )


        # -------------------------------------------------
        # SELECCIÓN DEL POOL CON DIVERSIDAD ESTRATÉGICA
        # -------------------------------------------------

        indices_elegidos = []
        familias_elegidas = set()
        estilos_elegidos = set()

        disponibles = resumen_pool.copy()


        for numero_pick in range(tamano_pool):

            candidatos = disponibles.copy()

            if numero_pick == 0:

                candidatos["bono_diversidad"] = 0.0

            else:

                candidatos["bono_familia"] = (
                    candidatos["familia_militar"]
                    .apply(
                        lambda familia: (
                            0.04
                            if str(familia)
                            not in familias_elegidas
                            else 0.0
                        )
                    )
                )

                candidatos["bono_estilo"] = (
                    candidatos["estilo"]
                    .apply(
                        lambda estilo: (
                            0.02
                            if str(estilo)
                            not in estilos_elegidos
                            else 0.0
                        )
                    )
                )

                candidatos["bono_diversidad"] = (
                    candidatos["bono_familia"]
                    + candidatos["bono_estilo"]
                )


            candidatos["score_ajustado"] = (
                candidatos["score_pool"]
                + candidatos["bono_diversidad"]
            )

            indice_pick = (
                candidatos
                .sort_values(
                    [
                        "score_ajustado",
                        "score_pool"
                    ],
                    ascending=False
                )
                .index[0]
            )

            fila_pick = resumen_pool.loc[indice_pick]

            indices_elegidos.append(indice_pick)

            familias_elegidas.add(
                str(fila_pick["familia_militar"])
            )

            estilos_elegidos.add(
                str(fila_pick["estilo"])
            )

            disponibles = disponibles.drop(
                index=indice_pick
            )


        portafolio = (
            resumen_pool
            .loc[indices_elegidos]
            .reset_index(drop=True)
        )


        # -------------------------------------------------
        # ASIGNACIÓN DE ROLES
        # -------------------------------------------------

        portafolio["rol"] = "Pick complementario"

        # Primera selección: ancla del pool
        portafolio.loc[0, "rol"] = "Pick ancla"

        indices_restantes = list(
            range(1, len(portafolio))
        )


        # Civilización más flexible entre las restantes
        if indices_restantes:

            indice_versatil = (
                portafolio.loc[
                    indices_restantes,
                    "flexibilidad"
                ]
                .idxmax()
            )

            portafolio.loc[
                indice_versatil,
                "rol"
            ] = "Pick versátil"

            indices_restantes.remove(
                indice_versatil
            )


        # Mejor especialista entre las restantes
        if indices_restantes:

            indice_especialista = (
                portafolio.loc[
                    indices_restantes,
                    "score_especialidad"
                ]
                .idxmax()
            )

            portafolio.loc[
                indice_especialista,
                "rol"
            ] = "Pick especialista"

        # Asignamos nombres distintos a los picks adicionales
        indices_alternativos = portafolio.index[
            portafolio["rol"] == "Pick complementario"
        ].tolist()

        for numero, indice in enumerate(
            indices_alternativos,
            start=1
        ):

            if len(indices_alternativos) == 1:
                nuevo_rol = "Pick alternativo"
            else:
                nuevo_rol = f"Pick alternativo {numero}"

            portafolio.loc[
                indice,
                "rol"
            ] = nuevo_rol
        # -------------------------------------------------
        # RESUMEN DEL POOL
        # -------------------------------------------------

        civs_seleccionadas = (
            portafolio["civ"]
            .tolist()
        )

        mascara_top5 = (
            df_pool["civ"]
            .isin(civs_seleccionadas)
            & df_pool["es_top_5"]
            .fillna(False)
            .astype(bool)
        )

        mapas_top5_cubiertos = (
            df_pool.loc[
                mascara_top5,
                "map"
            ]
            .nunique()
        )

        mejores_scores_mapa = (
            df_pool.loc[
                df_pool["civ"]
                .isin(civs_seleccionadas)
            ]
            .groupby("map")["score_draft_mapa"]
            .max()
            .reindex(mapas_seleccionados)
        )

        score_cobertura = (
            mejores_scores_mapa.mean()
        )

        familias_distintas = (
            portafolio["familia_militar"]
            .nunique()
        )


        st.subheader("Propuesta de pool competitivo")

        col_resumen_1, col_resumen_2, col_resumen_3, col_resumen_4 = (
            st.columns(4)
        )

        col_resumen_1.metric(
            "Mapas del draft",
            len(mapas_seleccionados)
        )

        col_resumen_2.metric(
            "Tamaño del pool",
            len(portafolio)
        )

        col_resumen_3.metric(
            "Cobertura competitiva",
            f"{mapas_top5_cubiertos}/{len(mapas_seleccionados)}"
        )

        col_resumen_4.metric(
            "Score medio por mapa",
            f"{score_cobertura:.3f}"
        )


        if mapas_top5_cubiertos == len(mapas_seleccionados):

            st.success(
                "El pool propuesto incluye al menos una civilización situada "
                "en el top 5 para cada uno de los mapas seleccionados."
            )

        else:

            mapas_sin_cobertura = (
                len(mapas_seleccionados)
                - mapas_top5_cubiertos
            )

            st.warning(
                f"El pool tiene cobertura top 5 en "
                f"{mapas_top5_cubiertos} de "
                f"{len(mapas_seleccionados)} mapas. "
                f"Quedan {mapas_sin_cobertura} mapas sin una opción "
                f"ubicada entre las cinco mejores."
            )


        st.caption(
            "El score medio por mapa resume la mejor puntuación disponible "
            "dentro del pool para cada mapa seleccionado."
        )


        # -------------------------------------------------
        # TARJETAS DE LOS PICKS
        # -------------------------------------------------

        for inicio in range(
            0,
            len(portafolio),
            3
        ):

            bloque_tarjetas = portafolio.iloc[
                inicio:inicio + 3
            ]

            columnas_tarjetas = st.columns(
                len(bloque_tarjetas)
            )

            for columna, (_, fila) in zip(
                columnas_tarjetas,
                bloque_tarjetas.iterrows()
            ):

                with columna:

                    with st.container(border=True):

                        st.caption(
                            str(fila["rol"]).upper()
                        )

                        st.subheader(
                            formatear_texto(
                                fila["civ"]
                            )
                        )


                        if fila["rol"] == "Pick ancla":

                            st.write(
                                f"Mejor equilibrio general: "
                                f"score promedio "
                                f"**{fila['score_promedio']:.3f}** "
                                f"y top 5 en "
                                f"**{int(fila['apariciones_top5'])}** "
                                f"mapas."
                            )


                        elif fila["rol"] == "Pick versátil":

                            st.write(
                                f"Flexibilidad "
                                f"**{fila['flexibilidad']:.2f}** "
                                f"con perfil principal de "
                                f"**{formatear_texto(fila['familia_militar'])}**."
                            )


                        elif fila["rol"] == "Pick especialista":

                            st.write(
                                f"Especialista para "
                                f"**{formatear_texto(fila['mapa_especialidad'])}** "
                                f"con score "
                                f"**{fila['score_especialidad']:.3f}**."
                            )


                        else:

                            st.write(
                                f"Aporta un perfil "
                                f"**{formatear_texto(fila['estilo'])}** "
                                f"y amplía la variedad militar del pool."
                            )


                        st.caption(
                            f"Familia: "
                            f"{formatear_texto(fila['familia_militar'])} "
                            f"· Etapa: "
                            f"{formatear_texto(fila['etapa_fuerte'])}"
                        )


        # -------------------------------------------------
        # MATRIZ DE COBERTURA
        # -------------------------------------------------

        st.subheader("Matriz de cobertura por mapa")

        st.caption(
            "Cada celda muestra el score de draft de la civilización "
            "en el mapa correspondiente. Las barras más completas "
            "representan una mejor cobertura."
        )


        matriz_cobertura = (
            df_pool.loc[
                df_pool["civ"]
                .isin(civs_seleccionadas)
            ]
            .pivot_table(
                index="civ",
                columns="map",
                values="score_draft_mapa",
                aggfunc="mean"
            )
            .reindex(
                index=civs_seleccionadas,
                columns=mapas_seleccionados
            )
        )


        matriz_cobertura.index = [
            formatear_texto(civilizacion)
            for civilizacion
            in matriz_cobertura.index
        ]

        matriz_cobertura.index.name = "Civilización"

        etiquetas_mapa = {
            mapa: formatear_texto(mapa)
            for mapa in mapas_seleccionados
        }

        matriz_cobertura = (
            matriz_cobertura
            .rename(columns=etiquetas_mapa)
            .reset_index()
        )


        configuracion_columnas = {
            "Civilización":
                st.column_config.TextColumn(
                    "Civilización",
                    width="medium"
                )
        }

        for etiqueta_mapa in etiquetas_mapa.values():

            configuracion_columnas[etiqueta_mapa] = (
                st.column_config.ProgressColumn(
                    etiqueta_mapa,
                    min_value=0.0,
                    max_value=1.0,
                    format="%.3f"
                )
            )


        st.dataframe(
            matriz_cobertura,
            width="stretch",
            hide_index=True,
            column_config=configuracion_columnas
        )


        # -------------------------------------------------
        # EXPLICACIÓN DEL MÉTODO
        # -------------------------------------------------

        with st.expander(
            "¿Por qué se eligieron estas civilizaciones?"
        ):

            st.write(
                "El Draft Planner no selecciona simplemente las "
                "civilizaciones con el score más alto. Busca construir "
                "un grupo que funcione bien en conjunto para los mapas elegidos."
            )

            st.markdown(
                """
                **1. Revisa el rendimiento en todos los mapas**

                Se favorecen las civilizaciones que mantienen buenos resultados
                en el conjunto de mapas seleccionado, no solamente en uno.

                **2. Evita debilidades importantes**

                También se considera el mapa donde cada civilización obtiene
                su resultado más bajo. Así se evita elegir opciones muy fuertes
                en un mapa, pero poco útiles en los demás.

                **3. Premia la consistencia**

                Se toma en cuenta cuántas veces cada civilización aparece entre
                las cinco mejores opciones de los mapas seleccionados.

                **4. Busca variedad estratégica**

                El sistema procura combinar diferentes familias militares y
                estilos de juego para que el pool tenga más alternativas.

                **5. Asigna una función a cada civilización**

                - **Pick ancla:** la opción más sólida para el conjunto de mapas.
                - **Pick versátil:** ofrece mayor flexibilidad estratégica.
                - **Pick especialista:** destaca especialmente en un mapa.
                - **Pick complementario:** añade una alternativa militar o de estilo.
                """
            )

            st.info(
                "En pocas palabras: el objetivo no es recomendar varias "
                "civilizaciones parecidas, sino construir un pool equilibrado "
                "que pueda responder a distintos mapas y escenarios."
            )

            st.caption(
                "Detalle técnico del índice: 40% desempeño promedio, "
                "20% desempeño en el mapa más débil, 15% frecuencia en el "
                "top 5, 10% flexibilidad y 15% desempeño general. Después "
                "se aplica un pequeño bono por diversidad estratégica."
            )


# ---------------------------------------------------------
# 10. PIE DE PÁGINA
# ---------------------------------------------------------

st.divider()

st.caption(
    "Meta Explorer AOE2 · A product by Empire Metrics"
)