import streamlit as st
import pandas as pd
import gspread
from oauth2client.service_account import ServiceAccountCredentials

# =====================================================
# CONFIG
# =====================================================



import base64

def imagen_a_base64(ruta):
    with open(ruta, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")

img_b64 = imagen_a_base64("WhatsApp Image 2026-05-13 at 19.42.58.jpg")


st.set_page_config(
    page_title="ELIVP · Entrevistas",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# =====================================================
# CSS MODO OSCURO
# =====================================================


# Al inicio del script, define el dialog
@st.dialog("Guía de Calificación", width="large")
def modal_info():

    st.markdown("""
    <style>
    .guia-table {
        width: 100%;
        border-collapse: collapse;
        font-family: 'DM Sans', sans-serif;
        font-size: 0.88rem;
    }
    .guia-table th {
        padding: 12px 18px;
        text-align: center;
        font-family: 'DM Mono', monospace;
        font-size: 0.75rem;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        font-weight: 600;
    }
    .th-cumple       { background: #14532d; color: #4ade80; }
    .th-parcial      { background: #78350f; color: #fbbf24; }
    .th-nocumple     { background: #7f1d1d; color: #f87171; }
    .th-criterio     { background: #12151d; color: #5a6275; width: 160px; }

    .guia-table td {
        padding: 14px 18px;
        vertical-align: top;
        border-top: 1px solid #1e2230;
        line-height: 1.6;
        color: #9aa3b8;
    }
    .td-criterio {
        background: #0d0f14;
        color: #f0f2f8 !important;
        font-weight: 600;
        font-size: 0.88rem;
    }
    .td-criterio span {
        display: block;
        font-family: 'DM Mono', monospace;
        font-size: 0.7rem;
        color: #3a4056;
        font-weight: 400;
        margin-top: 3px;
        letter-spacing: 0.06em;
    }
    .td-cumple   { background: rgba(74,222,128,0.05); }
    .td-parcial  { background: rgba(251,191,36,0.05); }
    .td-nocumple { background: rgba(248,113,113,0.05); }

    .tag-cumple   { color: #4ade80; }
    .tag-parcial  { color: #fbbf24; }
    .tag-nocumple { color: #f87171; }
    </style>

    <table class="guia-table">
        <thead>
            <tr>
                <th class="th-criterio"></th>
                <th class="th-cumple">✓ Cumple</th>
                <th class="th-parcial">~ Cumple parcialmente</th>
                <th class="th-nocumple">✕ No cumple</th>
            </tr>
        </thead>
        <tbody>
            <tr>
                <td class="td-criterio">
                    Disponibilidad
                    <span>Horario y compromisos</span>
                </td>
                <td class="td-cumple">
                    Confirma que puede asistir regularmente. Si menciona algún compromiso, tiene claro cómo manejarlo.
                </td>
                <td class="td-parcial">
                    Tiene dudas sobre uno o dos días pero no descarta participar. La situación no es del todo clara.
                </td>
                <td class="td-nocumple">
                    Tiene compromisos que se cruzan con la mayoría de sesiones o no puede garantizar asistencia regular.
                </td>
            </tr>
            <tr>
                <td class="td-criterio">
                    Motivación
                    <span>Claridad e intención</span>
                </td>
                <td class="td-cumple">
                    Explica con claridad por qué quiere participar. Su razón conecta con su situación real o sus metas concretas.
                </td>
                <td class="td-parcial">
                    Hay interés, pero la motivación es vaga o genérica. No logra conectarla con su contexto personal.
                </td>
                <td class="td-nocumple">
                    No logra articular por qué quiere participar, o la razón es puramente instrumental sin interés real en el contenido.
                </td>
            </tr>
            <tr>
                <td class="td-criterio">
                    Compromiso
                    <span>Seriedad percibida</span>
                </td>
                <td class="td-cumple">
                    Transmite que lo toma en serio. Menciona acciones concretas o ya se preparó para participar.
                </td>
                <td class="td-parcial">
                    Parece interesado pero pasivo. No da señales claras de que priorizará el programa si surgen imprevistos.
                </td>
                <td class="td-nocumple">
                    Actitud indiferente o respuestas muy cortas. No muestra claridad sobre lo que implica el programa.
                </td>
            </tr>
        </tbody>
    </table>
    """, unsafe_allow_html=True)
    
st.config.set_option("server.enableStaticServing", True)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Mono:wght@300;400;500&family=DM+Sans:wght@300;400;500&display=swap');

/* ---- BASE ---- */
html, body, [data-testid="stAppViewContainer"], [data-testid="stApp"] {
    background-color: #0d0f14 !important;
    color: #c9cdd8 !important;
    font-family: 'DM Sans', sans-serif !important;
}

[data-testid="stMain"], section.main {
    background-color: #0d0f14 !important;
}

/* ---- HEADER ---- */
.elivp-header {
    display: flex;
    align-items: baseline;
    gap: 14px;
    margin-bottom: 4px;
}

.elivp-title {
    font-family: 'Syne', sans-serif;
    font-weight: 800;
    font-size: 2.6rem;
    letter-spacing: -0.02em;
    color: #f0f2f8;
    line-height: 1;
}

.elivp-badge {
    font-family: 'DM Mono', monospace;
    font-size: 0.72rem;
    font-weight: 500;
    letter-spacing: 0.18em;
    color: #4ade80;
    background: rgba(74,222,128,0.1);
    border: 1px solid rgba(74,222,128,0.25);
    border-radius: 4px;
    padding: 3px 10px;
    text-transform: uppercase;
}

.elivp-caption {
    font-family: 'DM Sans', sans-serif;
    font-size: 0.92rem;
    color: #5a6275;
    margin-bottom: 28px;
    letter-spacing: 0.01em;
}

/* ---- DIVIDER ---- */
hr[data-testid="stDivider"], .elivp-divider {
    border: none !important;
    border-top: 1px solid #1e2230 !important;
    margin: 18px 0 !important;
}

/* ---- EXPANDER ---- */
[data-testid="stExpander"] {
    background: #12151d !important;
    border: 1px solid #1e2230 !important;
    border-radius: 10px !important;
}

[data-testid="stExpander"] summary {
    color: #7a8299 !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.82rem !important;
    letter-spacing: 0.08em !important;
}

/* ---- SELECTBOX CANTIDAD ---- */
[data-testid="stSelectbox"] label {
    color: #7a8299 !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.78rem !important;
    letter-spacing: 0.1em !important;
    text-transform: uppercase !important;
}

[data-testid="stSelectbox"] > div > div {
    background: #12151d !important;
    border: 1px solid #1e2230 !important;
    border-radius: 8px !important;
    color: #c9cdd8 !important;
}

/* ---- TEXT INPUT ---- */
[data-testid="stTextInput"] label {
    color: #7a8299 !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.78rem !important;
    letter-spacing: 0.1em !important;
    text-transform: uppercase !important;
}

[data-testid="stTextInput"] input {
    background: #12151d !important;
    border: 1px solid #1e2230 !important;
    border-radius: 8px !important;
    color: #f0f2f8 !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 1.05rem !important;
    letter-spacing: 0.06em !important;
}

[data-testid="stTextInput"] input:focus {
    border-color: #4ade80 !important;
    box-shadow: 0 0 0 2px rgba(74,222,128,0.12) !important;
}

[data-testid="stTextInput"] input::placeholder {
    color: #2e3447 !important;
}

/* ---- TEXT AREA ---- */
[data-testid="stTextArea"] textarea {
    background: #12151d !important;
    border: 1px solid #1e2230 !important;
    border-radius: 8px !important;
    color: #c9cdd8 !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.9rem !important;
}

[data-testid="stTextArea"] textarea:focus {
    border-color: #4ade80 !important;
    box-shadow: 0 0 0 2px rgba(74,222,128,0.12) !important;
}

[data-testid="stTextArea"] textarea::placeholder {
    color: #2e3447 !important;
}

/* ---- CONTAINER / CARDS ---- */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: #12151d !important;
    border: 1px solid #1e2230 !important;
    border-radius: 12px !important;
    padding: 0 !important;
}

/* ---- INFO BOXES ---- */
[data-testid="stAlert"] {
    background: #0a0c10 !important;
    border: 1px solid #1e2230 !important;
    border-radius: 8px !important;
    color: #8a93aa !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.86rem !important;
}

/* ---- METRIC ---- */
[data-testid="stMetric"] {
    background: #0a0c10 !important;
    border: 1px solid #1e2230 !important;
    border-radius: 10px !important;
    padding: 14px 18px !important;
}

[data-testid="stMetricValue"] {
    color: #4ade80 !important;
    font-family: 'Syne', sans-serif !important;
    font-size: 2rem !important;
    font-weight: 700 !important;
}

[data-testid="stMetricLabel"] {
    color: #5a6275 !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.72rem !important;
    letter-spacing: 0.1em !important;
    text-transform: uppercase !important;
}

/* ---- SUBHEADER / MARKDOWN ---- */
h1, h2, h3, h4, h5 {
    font-family: 'Syne', sans-serif !important;
    color: #f0f2f8 !important;
    font-weight: 700 !important;
}

.section-label {
    font-family: 'DM Mono', monospace;
    font-size: 0.72rem;
    letter-spacing: 0.14em;
    color: #4a5169;
    text-transform: uppercase;
    margin-bottom: 10px;
}

.field-label {
    font-family: 'DM Mono', monospace;
    font-size: 0.75rem;
    letter-spacing: 0.08em;
    color: #5a6275;
    text-transform: uppercase;
    margin: 10px 0 4px 0;
}

/* ---- SUCCESS / ERROR ---- */
[data-testid="stNotification"][data-baseweb="notification"] {
    background: #0d1f16 !important;
    border: 1px solid #22543d !important;
    border-radius: 8px !important;
    color: #4ade80 !important;
}

[data-testid="stException"] {
    background: #1a0e0e !important;
    border: 1px solid #7f1d1d !important;
    border-radius: 8px !important;
}

/* ---- BUTTON PRINCIPAL ---- */
[data-testid="stButton"] button {
    background: linear-gradient(135deg, #166534 0%, #14532d 100%) !important;
    border: 1px solid #22543d !important;
    border-radius: 8px !important;
    color: #4ade80 !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.82rem !important;
    letter-spacing: 0.12em !important;
    text-transform: uppercase !important;
    font-weight: 500 !important;
    transition: all 0.2s ease !important;
    padding: 10px 0 !important;
}

[data-testid="stButton"] button:hover {
    background: linear-gradient(135deg, #15803d 0%, #166534 100%) !important;
    border-color: #4ade80 !important;
    box-shadow: 0 0 16px rgba(74,222,128,0.18) !important;
}

/* ---- CANDIDATO HEADER CHIP ---- */
.candidato-chip {
    display: inline-block;
    font-family: 'DM Mono', monospace;
    font-size: 0.7rem;
    letter-spacing: 0.16em;
    color: #4ade80;
    background: rgba(74,222,128,0.08);
    border: 1px solid rgba(74,222,128,0.2);
    border-radius: 4px;
    padding: 2px 10px;
    text-transform: uppercase;
    margin-bottom: 8px;
}

/* ---- MODAL OVERLAY ---- */
.modal-overlay {
    display: none;
    position: fixed;
    top: 0; left: 0;
    width: 100vw; height: 100vh;
    background: rgba(0,0,0,0.75);
    backdrop-filter: blur(4px);
    z-index: 9999;
    justify-content: center;
    align-items: center;
}

.modal-overlay.active {
    display: flex;
}

.modal-box {
    background: #12151d;
    border: 1px solid #1e2230;
    border-radius: 16px;
    padding: 36px 40px;
    width: 520px;
    max-width: 95vw;
    position: relative;
    box-shadow: 0 32px 80px rgba(0,0,0,0.6);
}

.modal-tag {
    font-family: 'DM Mono', monospace;
    font-size: 0.68rem;
    letter-spacing: 0.18em;
    color: #6366f1;
    background: rgba(99,102,241,0.1);
    border: 1px solid rgba(99,102,241,0.2);
    border-radius: 4px;
    padding: 2px 10px;
    text-transform: uppercase;
    display: inline-block;
    margin-bottom: 14px;
}

.modal-title {
    font-family: 'Syne', sans-serif;
    font-weight: 700;
    font-size: 1.4rem;
    color: #f0f2f8;
    margin-bottom: 8px;
}

.modal-body {
    color: #5a6275;
    font-family: 'DM Sans', sans-serif;
    font-size: 0.9rem;
    line-height: 1.7;
    margin-bottom: 24px;
}

.placeholder-item {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 12px 16px;
    background: #0a0c10;
    border: 1px solid #1e2230;
    border-radius: 8px;
    margin-bottom: 10px;
    opacity: 0.5;
}

.placeholder-dot {
    width: 8px; height: 8px;
    border-radius: 50%;
    background: #1e2230;
    flex-shrink: 0;
}

.placeholder-line {
    height: 10px;
    background: #1e2230;
    border-radius: 4px;
    flex: 1;
}

.modal-close {
    position: absolute;
    top: 18px; right: 22px;
    background: none;
    border: none;
    color: #3a4056;
    font-size: 1.4rem;
    cursor: pointer;
    line-height: 1;
    transition: color 0.2s;
}

.modal-close:hover { color: #c9cdd8; }

.modal-footer {
    font-family: 'DM Mono', monospace;
    font-size: 0.7rem;
    color: #2e3447;
    letter-spacing: 0.08em;
    text-align: center;
    margin-top: 10px;
}

/* ---- VERTICAL SEPARATOR ---- */
.v-sep {
    border-left: 1px solid #ffffff;
    height: 100%;
    min-height: 2200px;
    margin: auto;
    display: block;
}

/* ---- SCROLLBAR ---- */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: #0d0f14; }
::-webkit-scrollbar-thumb { background: #1e2230; border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: #2e3447; }

</style>

<!-- MODAL GLOBAL (compartido) -->
<div class="modal-overlay" id="infoModal">
  <div class="modal-box">
    <button class="modal-close" onclick="closeModal()">×</button>
    <div class="modal-tag">Próximamente</div>
    <div class="modal-title">Información Adicional</div>
    <div class="modal-body">
      Este espacio está reservado para información complementaria del proceso de evaluación.
      Aquí se podrá acceder a criterios extendidos, historial del candidato y recursos de apoyo.
    </div>                                          <!-- ← cierra modal-body -->
    <img f'<img src="data:image/jpeg;base64,{img_b64}" 
            style="width:100%; border-radius:10px; border:1px solid #1e2230; display:block;" />'
    <div class="modal-footer">// contenido en desarrollo · ELIVP</div>
  </div>                                            <!-- ← cierra modal-box -->
</div>                                              <!-- ← cierra modal-overlay -->

<script>
function openModal() {
    document.getElementById('infoModal').classList.add('active');
}
function closeModal() {
    document.getElementById('infoModal').classList.remove('active');
}
document.getElementById('infoModal').addEventListener('click', function(e){
    if(e.target === this) closeModal();
});
</script>
""", unsafe_allow_html=True)

# =====================================================
# GOOGLE SHEETS
# =====================================================

scope = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/drive"
]

creds = ServiceAccountCredentials.from_json_keyfile_name(
    "entrevistas-elivp-5f96466378de.json",
    scope
)

client = gspread.authorize(creds)
sheet = client.open("ELIVP_DB").sheet1

# =====================================================
# LEER DATOS
# =====================================================

data = sheet.get_all_records()
df = pd.DataFrame(data)

# =====================================================
# ASEGURAR COLUMNAS
# =====================================================

nuevas_columnas = [
    "Disponibilidad_Entrevista",
    "Motivacion_Entrevista",
    "Compromiso_Entrevista",
    "Observaciones_PE",
    "Evaluador_PE"
]

for col in nuevas_columnas:
    if col not in df.columns:
        df[col] = ""

# =====================================================
# HEADER
# =====================================================

st.markdown("""
<div class="elivp-header">
    <span class="elivp-title">ELIVP 2026</span>
    <span class="elivp-badge">Sistema de Entrevistas</span>
</div>
<p class="elivp-caption">Evaluación y seguimiento de candidatos · Fase de entrevistas</p>
""", unsafe_allow_html=True)

st.divider()

# =====================================================
# GUIA
# =====================================================

with st.expander("↗ Guía de evaluación", expanded=False):
    st.markdown("""
<div style="font-family:'DM Sans',sans-serif; color:#7a8299; line-height:1.8; font-size:0.9rem;">

<div style="margin-bottom:18px;">
<span style="font-family:'DM Mono',monospace; font-size:0.7rem; letter-spacing:0.14em; color:#4ade80; text-transform:uppercase;">Disponibilidad</span><br>
Evalúe si el candidato cuenta con tiempo y disposición para participar activamente del proceso.
</div>

<div style="margin-bottom:18px;">
<span style="font-family:'DM Mono',monospace; font-size:0.7rem; letter-spacing:0.14em; color:#4ade80; text-transform:uppercase;">Motivación</span><br>
Evalúe claridad de propósito, interés y proyección.
</div>

<div style="margin-bottom:18px;">
<span style="font-family:'DM Mono',monospace; font-size:0.7rem; letter-spacing:0.14em; color:#4ade80; text-transform:uppercase;">Compromiso</span><br>
Evalúe responsabilidad, continuidad y actitud.
</div>

<hr style="border:none;border-top:1px solid #1e2230;margin:14px 0;">

<div>
<span style="font-family:'DM Mono',monospace; font-size:0.7rem; letter-spacing:0.14em; color:#5a6275; text-transform:uppercase;">Escala</span><br>
<span style="color:#4ade80;">●</span> Cumple &nbsp;&nbsp;
<span style="color:#f59e0b;">●</span> Cumple parcialmente &nbsp;&nbsp;
<span style="color:#ef4444;">●</span> No cumple
</div>

</div>
""", unsafe_allow_html=True)

# =====================================================
# CANTIDAD CANDIDATOS
# =====================================================

cantidad = st.selectbox(
    "Candidatos a entrevistar",
    [1, 2, 3]
)

st.divider()

# =====================================================
# IDS
# =====================================================

# =====================================================
# SELECCION CANDIDATOS
# =====================================================

ids = []

# =========================================
# DISPLAY NAMES
# =========================================

df["display_name"] = (
    df["Nombre completo"].astype(str)
    + " · "
    + df["Localidad"].astype(str)
)

nombres_disponibles = sorted(
    df["display_name"]
    .dropna()
    .unique()
)

for i in range(cantidad):

    nombre = st.selectbox(
        f"Candidato {i+1}",
        options=nombres_disponibles,
        index=None,
        placeholder="Escriba un nombre...",
        key=f"id_{i}"
    )

    ids.append(nombre)
# =====================================================
# LAYOUT DINAMICO
# =====================================================

if cantidad == 1:
    layout = st.columns([1])
elif cantidad == 2:
    layout = st.columns([1, 0.03, 1])
else:
    layout = st.columns([1, 0.03, 1, 0.03, 1])

# =====================================================
# LINEAS VERTICALES
# =====================================================

if cantidad >= 2:
    for i in range(1, len(layout), 2):
        with layout[i]:
            st.markdown('<div class="v-sep"></div>', unsafe_allow_html=True)

# =====================================================
# LOOP CANDIDATOS
# =====================================================

for pos, numero_id in enumerate(ids):

    col_actual = layout[0] if cantidad == 1 else layout[pos * 2]

    with col_actual:

        if numero_id:

            candidato = df[
                df["display_name"].astype(str)
                == str(numero_id)
]
            # =========================================
            # SI EXISTE
            # =========================================

            if not candidato.empty:

                idx = candidato.index[0]
                row = candidato.iloc[0]

                with st.container(border=True):

                    # Chip + nombre
                    st.markdown(
                        f'<div class="candidato-chip">Candidato {pos+1}</div>',
                        unsafe_allow_html=True
                    )
                    st.markdown(
                        f"<h3 style='margin:0 0 6px 0;font-size:1.2rem;'>{row['Nombre completo']}</h3>",
                        unsafe_allow_html=True
                    )

                    st.divider()

                    # =====================================
                    # INFORMACION PERSONAL
                    # =====================================

                    with st.container(border=True):

                        st.markdown(
                            '<p class="section-label">Información Personal</p>',
                            unsafe_allow_html=True
                        )

                        st.markdown('<p class="field-label">Fecha de nacimiento</p>', unsafe_allow_html=True)
                        st.info(row["FechaNacimiento"])

                        st.markdown('<p class="field-label">Localidad</p>', unsafe_allow_html=True)
                        st.info(row["Localidad"])

                    # =====================================
                    # FORMACION
                    # =====================================

                    with st.container(border=True):

                        st.markdown(
                            '<p class="section-label">Formación Académica</p>',
                            unsafe_allow_html=True
                        )

                        st.markdown('<p class="field-label">Nivel educativo</p>', unsafe_allow_html=True)
                        st.info(row["NivelEducativo"])

                        st.markdown('<p class="field-label">Estado</p>', unsafe_allow_html=True)
                        st.info(row["EstadoNivelEducativo"])

                        st.markdown('<p class="field-label">Programa</p>', unsafe_allow_html=True)
                        st.info(row["ProgramaNivelEducativo"])

                        st.markdown('<p class="field-label">Acceso a internet</p>', unsafe_allow_html=True)
                        st.info(row["AccesoInternet"])

                        st.markdown('<p class="field-label">Disponibilidad horaria</p>', unsafe_allow_html=True)
                        st.info(row["DisponibilidadHorario"])

                    # =====================================
                    # LIDERAZGO
                    # =====================================

                    with st.container(border=True):

                        st.markdown(
                            '<p class="section-label">Liderazgo y Participación</p>',
                            unsafe_allow_html=True
                        )

                        st.markdown('<p class="field-label">Organización juvenil</p>', unsafe_allow_html=True)
                        st.info(row["NombreOrganizacionJuvenil"])

                        st.markdown('<p class="field-label">Inspiración de liderazgo</p>', unsafe_allow_html=True)
                        st.write(row["InspiracionLiderazgo"])

                        st.markdown('<p class="field-label">Relación con inspiración</p>', unsafe_allow_html=True)
                        st.write(row["RelacionInspiracionLiderazgo"])

                        st.markdown('<p class="field-label">Contacto de inspiración</p>', unsafe_allow_html=True)
                        st.info(row["ContactoInspiracionLiderazgo"])

                    # =====================================
                    # PUNTAJE
                    # =====================================

                    with st.container(border=True):

                        st.markdown(
                            '<p class="section-label">Evaluación Inicial</p>',
                            unsafe_allow_html=True
                        )

                        st.metric(
                            "Puntaje ponderado",
                            row["Puntaje ponderado"]
                        )

                    # =====================================
                    # EVALUACION
                    # =====================================

                    with st.container(border=True):

                        # Header evaluación + botón info
                        col_eval_title, col_eval_btn = st.columns([3, 1])

                        with col_eval_title:
                            st.markdown(
                                '<p class="section-label">Evaluación de Entrevista</p>',
                                unsafe_allow_html=True
                            )

                            st.markdown("""
                                <div style="
                                    background: rgba(74,222,128,0.06);
                                    border-left: 3px solid #4ade80;
                                    border-radius: 0 8px 8px 0;
                                    padding: 10px 16px;
                                    font-family: 'DM Sans', sans-serif;
                                    font-size: 0.85rem;
                                    color: #7a8299;
                                    margin-bottom: 12px;
                                ">
                                Con base a la informacion dada anteriormente y lo mencionado por el candidato, procede a evaluar.
                                </div>
                                """, unsafe_allow_html=True)

                        with col_eval_btn:
                            if st.button("+ Informacion sobre metricas de evaluacion", key=f"info_{pos}"):
                                modal_info()    

                        opciones = [
                            "Cumple",
                            "Cumple parcialmente",
                            "No cumple"
                        ]

                        disponibilidad = st.selectbox(
                            "Disponibilidad",
                            opciones,
                            key=f"disp_{pos}"
                        )

                        motivacion = st.selectbox(
                            "Motivación",
                            opciones,
                            key=f"mot_{pos}"
                        )

                        compromiso = st.selectbox(
                            "Compromiso",
                            opciones,
                            key=f"comp_{pos}"
                        )

                        st.markdown(
                            '<p class="field-label" style="margin-top:14px;">Observaciones</p>',
                            unsafe_allow_html=True
                        )

                        observaciones_pe = st.text_area(
                            label="",
                            placeholder="Escriba sus observaciones sobre el candidato...",
                            key=f"obs_{pos}",
                            height=110
                        )

                        st.markdown(
                            '<p class="field-label">Evaluador</p>',
                            unsafe_allow_html=True
                        )

                        evaluador_pe = st.text_input(
                            label="",
                            placeholder="Nombre completo del evaluador",
                            key=f"eval_{pos}"
                        )

                        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
            # =============================================
            # NO EXISTE
            # =============================================

            else:

                st.markdown(
                    f"""
                    <div style="
                        border: 1px solid #3b1212;
                        background: #140808;
                        border-radius: 10px;
                        padding: 20px 24px;
                        font-family: 'DM Mono', monospace;
                        font-size: 0.82rem;
                        color: #7f2d2d;
                        letter-spacing: 0.06em;
                    ">
                    ✕ &nbsp; No se encontró candidato {pos+1} con ese ID
                    </div>
                    """,
                    unsafe_allow_html=True
                )


# =====================================================
# BOTON GLOBAL GUARDAR
# =====================================================

st.divider()

if st.button(
    "↗ Guardar todas las evaluaciones",
    use_container_width=True
):

    guardados = 0

    for pos, numero_id in enumerate(ids):

        if numero_id:

            candidato = df[
                df["NumeroIdentificacion"].astype(str)
                == str(numero_id)
            ]

            if not candidato.empty:

                idx = candidato.index[0]

                # =====================================
                # ACTUALIZAR DATAFRAME
                # =====================================

                df.loc[
                    idx,
                    "Disponibilidad_Entrevista"
                ] = st.session_state[f"disp_{pos}"]

                df.loc[
                    idx,
                    "Motivacion_Entrevista"
                ] = st.session_state[f"mot_{pos}"]

                df.loc[
                    idx,
                    "Compromiso_Entrevista"
                ] = st.session_state[f"comp_{pos}"]

                df.loc[
                    idx,
                    "Observaciones_PE"
                ] = st.session_state[f"obs_{pos}"]

                df.loc[
                    idx,
                    "Evaluador_PE"
                ] = st.session_state[f"eval_{pos}"]

                guardados += 1

    # =============================================
    # GUARDAR EN GOOGLE SHEETS
    # =============================================

    if guardados > 0:

        sheet.update(
            [df.columns.values.tolist()]
            + df.values.tolist()
        )

        if guardados == 1:

            st.success(
                "✓ 1 evaluación guardada correctamente"
            )

        else:

            st.success(
                f"✓ {guardados} evaluaciones guardadas correctamente"
            )

    else:

        st.warning(
            "No hay candidatos válidos para guardar"
        )