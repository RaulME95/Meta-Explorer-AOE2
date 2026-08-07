[README.md](https://github.com/user-attachments/files/30807872/README.md)
<div align="center">

<img src="assets/empire_metrics_icon.png" alt="Empire Metrics" width="120">

# Meta Explorer AOE2

### Analítica y recomendación estratégica para Age of Empires II

**Un producto de Empire Metrics**

[![Abrir aplicación](https://img.shields.io/badge/Streamlit-Abrir%20aplicación-B1842D?logo=streamlit&logoColor=white)](https://meta-explorer-aoe2.streamlit.app)

</div>

---

## Descripción

**Meta Explorer AOE2** es una aplicación interactiva desarrollada en Streamlit para apoyar la toma de decisiones de jugadores de **Age of Empires II**.

La solución transforma datos históricos de partidas ranked 1v1 en recomendaciones prácticas según el mapa, el segmento Elo y el comportamiento del metajuego. Su propósito no es sustituir la experiencia del jugador, sino reducir la incertidumbre al elegir civilizaciones y construir pools competitivos.

La aplicación fue desarrollada como proyecto final de un diplomado en Ciencia de Datos.

## Problema que resuelve

Age of Empires II cuenta con numerosas civilizaciones, mapas y estilos de juego. Esto hace que elegir una civilización adecuada dependa de múltiples factores:

- tipo de mapa;
- nivel competitivo del jugador;
- rendimiento histórico de cada civilización;
- popularidad dentro del meta;
- flexibilidad militar;
- consistencia en distintos escenarios.

La información suele encontrarse dispersa o presentarse como estadísticas generales. **Meta Explorer AOE2** concentra estos elementos en una interfaz sencilla y orientada a decisiones.

## Aplicación

La versión pública está disponible en:

**https://meta-explorer-aoe2.streamlit.app**

## Módulos

### 1. Recomendador Ranked

Sugiere las cinco civilizaciones con mayor recomendación para una combinación de:

- grupo de mapa;
- mapa específico;
- segmento Elo.

El módulo muestra:

- civilización principal;
- score de recomendación;
- perfil dominante;
- familia militar viable;
- especialización;
- etapa fuerte;
- top 5 ordenado.

Las recomendaciones proceden de un modelo híbrido que combina desempeño histórico y modelación supervisada.

### 2. Explorador de Meta

Permite analizar el rendimiento y la popularidad de las civilizaciones desde dos niveles:

- mapa específico;
- grupo de mapas.

Incluye:

- tasa de victoria observada;
- tasa de victoria ajustada;
- popularidad;
- ranking por rendimiento;
- ranking por uso;
- interpretación automática de la diferencia entre la civilización más efectiva y la más popular.

La tasa ajustada reduce la influencia de resultados extremos cuando una civilización tiene pocas observaciones.

### 3. Draft Planner

Construye un pool de civilizaciones para varios mapas. A diferencia del Recomendador Ranked, no busca una sola elección, sino un grupo equilibrado.

El usuario selecciona:

- segmento Elo;
- grupo de mapas;
- mapas del draft;
- tamaño del pool.

El sistema propone roles diferenciados:

- **Pick ancla:** opción más sólida para el conjunto de mapas.
- **Pick versátil:** civilización con mayor flexibilidad estratégica.
- **Pick especialista:** opción especialmente fuerte en un mapa.
- **Pick alternativo:** amplía la variedad militar o de estilo.

También presenta una matriz de cobertura para comparar el score de cada civilización en los mapas elegidos.

## Fuente y adquisición de los datos

Los datos se obtuvieron mediante la **API pública de AoEStats**, consultando el índice de volcados semanales disponible en:

```text
https://aoestats.io/api/db_dumps
```

El proceso de adquisición siguió estos pasos:

1. consultar el catálogo de volcados disponibles;
2. descartar semanas sin partidas o jugadores registrados;
3. verificar que existieran enlaces válidos para los archivos de partidas y jugadores;
4. ordenar los periodos del más reciente al más antiguo;
5. seleccionar las **20 semanas más recientes con datos válidos**;
6. descargar y consolidar los archivos semanales para construir el conjunto maestro.

Esta estrategia permitió trabajar con una fuente distinta de Kaggle, conservar la trazabilidad temporal de los datos y automatizar la selección de periodos válidos.

> **Nota de reproducibilidad:** la API es una fuente dinámica. Al ejecutar nuevamente el proceso, las 20 semanas más recientes pueden diferir de las utilizadas en este proyecto. Por ello, el análisis final conserva las fechas exactas del periodo estudiado: **2025-09-21 a 2026-01-25**.

## Datos

El proyecto utiliza partidas ranked 1v1 de Age of Empires II procesadas y validadas para modelación.

Resumen del conjunto maestro:

| Elemento | Cantidad |
|---|---:|
| Filas jugador-partida | 4,231,316 |
| Partidas | 2,115,658 |
| Jugadores | 99,127 |
| Periodo analizado | 2025-09-21 a 2026-01-25 |

Entre las variables utilizadas se encuentran:

- civilización;
- civilización rival;
- mapa;
- grupo de mapa;
- segmento Elo;
- diferencia de Elo previa;
- condición de favorito;
- parche;
- resultado de la partida.

Para prevenir fuga de información, se excluyeron variables conocidas después del inicio de la partida, como duración, cambio de rating y tiempos de avance de edad.

## Metodología

### Baseline jerárquico

El baseline estima el desempeño esperado utilizando niveles de información progresivos. Cuando un contexto muy específico tiene pocas observaciones, el cálculo retrocede hacia niveles más generales con mayor estabilidad.

Esto permite aprovechar información de:

- civilización;
- mapa;
- grupo de mapa;
- segmento Elo;
- rival;
- contexto competitivo.

### CatBoost combinado

Se entrenó un modelo CatBoost con variables categóricas y numéricas para capturar relaciones no lineales entre civilización, mapa, Elo, rival y contexto.

### Recomendador híbrido

El score final combina:

- **50% baseline jerárquico**
- **50% CatBoost combinado**

Este enfoque conserva la estabilidad del baseline y añade la capacidad predictiva del modelo supervisado.

## Evaluación

La métrica principal fue **NDCG@5**, adecuada para evaluar rankings porque considera:

- si las mejores opciones aparecen dentro del top 5;
- si están ordenadas correctamente;
- si los primeros lugares concentran las recomendaciones más relevantes.

Resultado del modelo híbrido en test:

```text
NDCG@5 = 0.9288
```

Un valor cercano a 1 indica un ranking de alta calidad.

## Lógica del Draft Planner

El Draft Planner utiliza las salidas del modelo y construye un índice de pool con los siguientes componentes:

| Componente | Peso |
|---|---:|
| Desempeño promedio en los mapas elegidos | 40% |
| Rendimiento en el mapa más débil | 20% |
| Frecuencia de aparición en el top 5 | 15% |
| Flexibilidad estratégica | 10% |
| Desempeño general en todos los mapas | 15% |

Después se aplica un pequeño bono de diversidad para evitar que todas las civilizaciones seleccionadas pertenezcan a la misma familia militar o compartan el mismo estilo.

## Arquitectura de la solución

```text
Datos ranked 1v1
        ↓
Limpieza y validación
        ↓
Ingeniería de variables
        ↓
Baseline jerárquico + CatBoost
        ↓
Evaluación con NDCG@5
        ↓
Tablas finales en Parquet
        ↓
Aplicación Streamlit
```

La aplicación no reentrena el modelo en cada consulta. Consume archivos Parquet previamente generados, lo que mejora la estabilidad y el tiempo de respuesta.

## Estructura del repositorio

```text
Meta-Explorer-AOE2/
│
├── app.py
├── requirements.txt
│
├── .streamlit/
│   └── config.toml
│
├── assets/
│   └── empire_metrics_icon.png
│
└── outputs_civdraft_ai/
    ├── recomendaciones_ranked_v1.parquet
    ├── meta_explorer_v1.parquet
    ├── draft_planner_v1.parquet
    └── draft_summary_civ_v1.parquet
```

## Ejecución local

### 1. Clonar el repositorio

```bash
git clone https://github.com/RaulME95/Meta-Explorer-AOE2.git
cd Meta-Explorer-AOE2
```

### 2. Instalar dependencias

```bash
python -m pip install -r requirements.txt
```

### 3. Ejecutar la aplicación

```bash
python -m streamlit run app.py
```

La aplicación se abrirá normalmente en:

```text
http://localhost:8501
```

## Tecnologías

- Python
- pandas
- PyArrow
- CatBoost
- Streamlit
- GitHub
- Streamlit Community Cloud

## Despliegue

La aplicación está desplegada en Streamlit Community Cloud. Los cambios confirmados en la rama `main` del repositorio pueden reflejarse automáticamente en la versión pública.

## Limitaciones

- Las recomendaciones representan patrones históricos del periodo analizado.
- Los cambios de balance y nuevos parches pueden modificar el meta.
- El sistema no incorpora preferencias personales, experiencia con una civilización ni decisiones tomadas durante la partida.
- Una recomendación alta no garantiza la victoria; funciona como apoyo a la decisión.

## Próximas mejoras

- actualizar automáticamente la información con nuevos parches;
- incorporar selección de civilización rival;
- añadir comparaciones directas entre civilizaciones;
- incluir explicaciones visuales por contribución de variables;
- permitir perfiles personalizados por jugador;
- ampliar la evaluación del draft a escenarios de torneos.

## Identidad del proyecto

**Compañía ficticia:** Empire Metrics  
**Producto:** Meta Explorer AOE2  
**Lema:** *Explora el meta. Elige mejor.*

---

<div align="center">

Desarrollado como proyecto final de Ciencia de Datos.

</div>
