import json
import streamlit as st
from google import genai

# ============================================================
# CONFIGURACIÓN DE LA PÁGINA
# ============================================================

st.set_page_config(
    page_title="JobMatch AI | Asistente de Match Laboral",
    page_icon="💼",
    layout="wide",
)

st.title("💼 JobMatch AI")
st.subheader("Optimiza tu búsqueda laboral con Inteligencia Artificial")

st.write(
    "Analiza la compatibilidad de tu CV con cualquier oferta laboral, "
    "descubre fortalezas y genera cartas de presentación personalizadas."
)

# ============================================================
# OBTENER API KEY
# ============================================================

api_key = None

try:
    if "GEMINI_API_KEY" in st.secrets:
        api_key = st.secrets["GEMINI_API_KEY"]
except Exception:
    api_key = None

if not api_key:
    with st.sidebar:
        st.header("⚙️ Configuración")

        st.info(
            "Configura tu API Key para probar localmente."
        )

        api_key = st.text_input(
            "Ingresa tu Gemini API Key",
            type="password"
        )

        st.markdown(
            "[Obtener API Key gratis en Google AI Studio]"
            "(https://aistudio.google.com/)"
        )

# ============================================================
# FORMULARIO DE ENTRADA
# ============================================================

col1, col2 = st.columns(2)

with col1:

    st.markdown("### 1. Tu Perfil / CV")

    cv_text = st.text_area(
        "Pega aquí el texto de tu CV o experiencia laboral:",
        height=250,
        placeholder=(
            "Ej: Desarrollador Python con 2 años de experiencia..."
        ),
    )

with col2:

    st.markdown("### 2. Oferta Laboral")

    job_text = st.text_area(
        "Pega aquí la descripción del puesto de trabajo:",
        height=250,
        placeholder=(
            "Ej: Buscamos un Programador Junior con conocimientos "
            "en Python..."
        ),
    )

# ============================================================
# PROCESAMIENTO
# ============================================================

if st.button(
    "🚀 Analizar Compatibilidad",
    type="primary",
    use_container_width=True
):

    # --------------------------------------------------------
    # VALIDACIONES
    # --------------------------------------------------------

    if not api_key:

        st.error(
            "⚠️ Falta la API Key. "
            "Por favor, ingrésala en la barra lateral."
        )

    elif not cv_text.strip() or not job_text.strip():

        st.warning(
            "⚠️ Por favor completa ambos campos "
            "(CV y Oferta Laboral) antes de continuar."
        )

    else:

        # ----------------------------------------------------
        # PROCESAMIENTO CON GEMINI
        # ----------------------------------------------------

        with st.spinner(
            "🔍 Analizando coincidencia semántica "
            "y evaluando perfil..."
        ):

            try:

                # ====================================================
                # INICIALIZAR CLIENTE
                # ====================================================

                client = genai.Client(
                    api_key=api_key
                )

                # ====================================================
                # MODELO DE GEMINI
                # ====================================================
                #
                # Usamos directamente el modelo indicado por la API.
                # Ya no hacemos detección automática de modelos.
                #

                selected_model = "gemini-3.6-flash"

                # ====================================================
                # PROMPT
                # ====================================================

                prompt = f"""
Eres un experto en Selección de Personal y Reclutamiento Técnico.

Analiza la compatibilidad entre el siguiente CV y la Oferta Laboral.

IMPORTANTE:

- No inventes información sobre el candidato.
- Utiliza únicamente la información presente en el CV.
- Compara las habilidades y experiencia del candidato
  con los requisitos de la oferta.
- El porcentaje de match debe representar una estimación
  razonable de compatibilidad.
- Identifica tanto las coincidencias como las habilidades
  que faltan.
- Genera una carta de presentación profesional y personalizada.
- Responde únicamente con JSON válido.
- No agregues explicaciones fuera del JSON.

CV DEL CANDIDATO:
-----------------

{cv_text}


OFERTA LABORAL:
---------------

{job_text}


Devuelve exactamente esta estructura:

{{
    "match_score": 85,
    "puntos_fuertes": [
        "Punto clave 1",
        "Punto clave 2",
        "Punto clave 3"
    ],
    "skills_faltantes": [
        "Requisito faltante 1",
        "Requisito faltante 2"
    ],
    "carta_presentacion": "Estimado equipo de selección..."
}}
"""

                # ====================================================
                # GENERAR RESPUESTA
                # ====================================================

                response = client.models.generate_content(
                    model=selected_model,
                    contents=prompt,
                )

                # ====================================================
                # COMPROBAR RESPUESTA
                # ====================================================

                if not response.text:

                    st.error(
                        "❌ Gemini no devolvió ninguna respuesta."
                    )

                    st.stop()

                cleaned_response = response.text.strip()

                # ====================================================
                # LIMPIAR BLOQUES MARKDOWN
                # ====================================================

                if cleaned_response.startswith("```json"):

                    cleaned_response = cleaned_response[7:]

                elif cleaned_response.startswith("```"):

                    cleaned_response = cleaned_response[3:]

                if cleaned_response.endswith("```"):

                    cleaned_response = cleaned_response[:-3]

                cleaned_response = cleaned_response.strip()

                # ====================================================
                # CONVERTIR JSON
                # ====================================================

                data = json.loads(cleaned_response)

                # ====================================================
                # REPORTE
                # ====================================================

                st.divider()

                st.header("📊 Reporte de Compatibilidad")

                # ----------------------------------------------------
                # SCORE
                # ----------------------------------------------------

                score = int(
                    data.get("match_score", 0)
                )

                # Evitar valores fuera del rango 0-100

                score = max(
                    0,
                    min(score, 100)
                )

                col_score, col_blank = st.columns([1, 2])

                with col_score:

                    st.metric(
                        label="Porcentaje de Match",
                        value=f"{score}%"
                    )

                st.progress(
                    score / 100
                )

                # ----------------------------------------------------
                # INTERPRETACIÓN DEL SCORE
                # ----------------------------------------------------

                if score >= 80:

                    st.success(
                        "🟢 Excelente compatibilidad con la oferta."
                    )

                elif score >= 60:

                    st.warning(
                        "🟡 Buena compatibilidad, aunque existen "
                        "algunos aspectos que podrías mejorar."
                    )

                else:

                    st.error(
                        "🔴 Compatibilidad baja. "
                        "Conviene revisar los requisitos del puesto."
                    )

                # ====================================================
                # FORTALEZAS Y HABILIDADES FALTANTES
                # ====================================================

                st.divider()

                col_a, col_b = st.columns(2)

                # ----------------------------------------------------
                # PUNTOS FUERTES
                # ----------------------------------------------------

                with col_a:

                    st.success(
                        "### ✅ Puntos Fuertes Identificados"
                    )

                    puntos_fuertes = data.get(
                        "puntos_fuertes",
                        []
                    )

                    if puntos_fuertes:

                        for pf in puntos_fuertes:

                            st.write(
                                f"• {pf}"
                            )

                    else:

                        st.write(
                            "No se identificaron puntos fuertes."
                        )

                # ----------------------------------------------------
                # SKILLS FALTANTES
                # ----------------------------------------------------

                with col_b:

                    st.warning(
                        "### ⚠️ Requisitos / Habilidades Faltantes"
                    )

                    skills_faltantes = data.get(
                        "skills_faltantes",
                        []
                    )

                    if skills_faltantes:

                        for sf in skills_faltantes:

                            st.write(
                                f"• {sf}"
                            )

                    else:

                        st.success(
                            "No se detectaron habilidades "
                            "faltantes importantes."
                        )

                # ====================================================
                # CARTA DE PRESENTACIÓN
                # ====================================================

                st.divider()

                st.subheader(
                    "✉️ Carta de Presentación Optimizada"
                )

                st.info(
                    "Esta carta está redactada resaltando "
                    "tus fortalezas específicas para este puesto:"
                )

                st.text_area(
                    label=(
                        "Puedes copiar directamente este texto "
                        "para tu postulación:"
                    ),
                    value=data.get(
                        "carta_presentacion",
                        ""
                    ),
                    height=220,
                )

            # ========================================================
            # ERROR JSON
            # ========================================================

            except json.JSONDecodeError:

                st.error(
                    "❌ Gemini respondió, pero el resultado "
                    "no pudo interpretarse como JSON."
                )

                st.write(
                    "Respuesta recibida:"
                )

                st.code(
                    response.text
                    if response
                    else "Sin respuesta"
                )

            # ========================================================
            # OTROS ERRORES
            # ========================================================

            except Exception as e:

                st.error(
                    "❌ Ocurrió un error durante el procesamiento."
                )

                st.code(
                    str(e)
                )
