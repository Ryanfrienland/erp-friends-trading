"""
fcc_theme.py : habillage visuel épuré de l'ERP FRIENDS CAMEROON COMMODITIES.

⚠️ Ce module ne contient AUCUNE logique métier : uniquement du CSS.
   Il ne touche ni aux requêtes SQL, ni aux calculs, ni aux PDF.

Utilisation, dans app.py, juste après st.set_page_config(...) :

    from fcc_theme import appliquer_theme
    appliquer_theme()

Comment ça marche : chaque règle est préfixée par #root (identifiant de
l'application Streamlit). Elle l'emporte donc sur tous les anciens blocs <style>
du fichier, quel que soit leur ordre : il n'y a rien à supprimer dans app.py.
"""
import re
import streamlit as st

# ----------------------------------------------------------------------------
# Palette : neutres froids + une seule couleur d'accent (le cacao de la marque)
# ----------------------------------------------------------------------------
_VARIABLES = """
#root {
    --ink: #1B1D21;
    --muted: #6B7280;
    --faint: #9CA3AF;
    --line: #E4E6EA;
    --bg: #F6F7F8;
    --surface: #FFFFFF;
    --accent: #5B3A29;
    --accent-hover: #432A1D;
    --accent-tint: #F3EEEA;
    --radius: 10px;
}
"""

_IMPORT = "@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');"

# ----------------------------------------------------------------------------
# Règles (écrites à plat ; _scoper() ajoute le préfixe #root à chacune)
# ----------------------------------------------------------------------------
_CSS = """
/* ===== Base ===== */
.stApp, .stApp *:not([data-testid="stIconMaterial"]):not([class*="material-symbols"]):not([class*="material-icons"]):not([class*="Material"]) {
    font-family: Inter, "Segoe UI", system-ui, -apple-system, sans-serif;
}
.stApp, [data-testid="stAppViewContainer"], [data-testid="stAppViewContainer"] > .main {
    background: var(--bg) !important;
    color: var(--ink);
}
[data-testid="stHeader"] { background: var(--bg) !important; }
#MainMenu, footer, .stDeployButton { visibility: hidden !important; }
.block-container {
    max-width: 1400px !important;
    padding-top: 2rem !important;
    padding-bottom: 4rem !important;
}

/* ===== Titres ===== */
h1, h2, h3, h4 {
    color: var(--ink) !important;
    font-weight: 600 !important;
    letter-spacing: -0.015em !important;
}
h1 { font-size: 1.65rem !important; margin-bottom: .25rem !important; }
h2 { font-size: 1.3rem !important; }
h3 { font-size: 1.08rem !important; }
h4 { font-size: .98rem !important; }
p, label, li, [data-testid="stCaptionContainer"] { color: #3F4650; }
[data-testid="stCaptionContainer"], .stCaption { color: var(--muted) !important; font-size: .82rem !important; }
hr { border: 0 !important; border-top: 1px solid var(--line) !important; margin: 1.4rem 0 !important; }

/* ===== Boutons ===== */
.stButton > button, .stDownloadButton > button, [data-testid="stFormSubmitButton"] > button {
    min-height: 2.5rem;
    border-radius: 8px !important;
    font-weight: 500 !important;
    font-size: .9rem !important;
    background: var(--surface) !important;
    color: var(--ink) !important;
    border: 1px solid #D5D8DD !important;
    box-shadow: none !important;
    transform: none !important;
    transition: background .15s, border-color .15s !important;
}
.stButton > button:hover, .stDownloadButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover {
    background: #F3F4F6 !important;
    border-color: #B9BEC6 !important;
    transform: none !important;
    box-shadow: none !important;
}
.stButton > button[kind="primary"], [data-testid="stFormSubmitButton"] > button[kind="primary"],
.stDownloadButton > button[kind="primary"] {
    background: var(--accent) !important;
    color: #FFFFFF !important;
    border-color: var(--accent) !important;
}
.stButton > button[kind="primary"]:hover, [data-testid="stFormSubmitButton"] > button[kind="primary"]:hover,
.stDownloadButton > button[kind="primary"]:hover {
    background: var(--accent-hover) !important;
    border-color: var(--accent-hover) !important;
}
.stButton > button[kind="primary"] p, [data-testid="stFormSubmitButton"] > button[kind="primary"] p,
.stDownloadButton > button[kind="primary"] p { color: #FFFFFF !important; }

/* ===== Champs de saisie ===== */
[data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="textarea"],
[data-testid="stSelectbox"] [data-baseweb="select"] > div, [data-testid="stMultiSelect"] [data-baseweb="select"] > div,
[data-testid="stDateInput"] [data-baseweb="input"] {
    border-radius: 8px !important;
    border: 1px solid #D5D8DD !important;
    background: var(--surface) !important;
    box-shadow: none !important;
}
[data-baseweb="base-input"] { border: 0 !important; }
[data-testid="stTextInput"] input, [data-testid="stNumberInput"] input,
[data-testid="stTextArea"] textarea, [data-testid="stDateInput"] input {
    border: 0 !important;
    box-shadow: none !important;
    background: transparent !important;
    color: var(--ink) !important;
}
[data-baseweb="input"]:focus-within, [data-baseweb="textarea"]:focus-within,
[data-testid="stSelectbox"] [data-baseweb="select"]:focus-within > div {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px rgba(91, 58, 41, .12) !important;
}
[data-baseweb="input"]:has(input:disabled), [data-baseweb="textarea"]:has(textarea:disabled) {
    background: #F3F4F6 !important;
}
input:disabled, textarea:disabled {
    -webkit-text-fill-color: #6B7280 !important;
    color: #6B7280 !important;
}
[data-baseweb="tag"] {
    background: var(--accent-tint) !important;
    border-radius: 6px !important;
}
[data-baseweb="tag"], [data-baseweb="tag"] span, [data-baseweb="tag"] svg {
    color: var(--accent) !important;
    fill: var(--accent) !important;
}
[data-testid="stWidgetLabel"] p, .stTextInput label, .stNumberInput label, .stSelectbox label {
    font-size: .82rem !important;
    font-weight: 500 !important;
    color: #4B5563 !important;
}

/* ===== Indicateurs ===== */
[data-testid="stMetric"] {
    background: var(--surface) !important;
    border: 1px solid var(--line) !important;
    border-radius: var(--radius) !important;
    padding: 16px 18px !important;
    box-shadow: none !important;
}
[data-testid="stMetricLabel"] p {
    color: var(--muted) !important;
    font-size: .78rem !important;
    font-weight: 500 !important;
}
[data-testid="stMetricValue"] {
    color: var(--ink) !important;
    font-weight: 600 !important;
    font-size: 1.55rem !important;
    letter-spacing: -0.02em;
}
[data-testid="stMetricDelta"] { font-size: .78rem !important; }

/* ===== Onglets : simple soulignement ===== */
.stTabs [data-baseweb="tab-list"], div[data-testid="stTabs"] [role="tablist"] {
    display: flex !important;
    flex-wrap: wrap !important;
    gap: 2px 26px !important;
    padding: 0 !important;
    border-bottom: 1px solid var(--line) !important;
    overflow: visible !important;
}
.stTabs [data-baseweb="tab"], div[data-testid="stTabs"] button[role="tab"] {
    background: transparent !important;
    border: 0 !important;
    border-bottom: 2px solid transparent !important;
    border-radius: 0 !important;
    box-shadow: none !important;
    padding: 10px 2px !important;
    min-height: 0 !important;
    min-width: 0 !important;
    height: auto !important;
    color: var(--muted) !important;
    font-weight: 500 !important;
}
.stTabs [data-baseweb="tab"] p, div[data-testid="stTabs"] button[role="tab"] p {
    font-size: .9rem !important;
    color: inherit !important;
}
.stTabs [data-baseweb="tab"]:hover, div[data-testid="stTabs"] button[role="tab"]:hover {
    background: transparent !important;
    color: var(--ink) !important;
}
.stTabs [aria-selected="true"], div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
    background: transparent !important;
    color: var(--ink) !important;
    border-bottom: 2px solid var(--accent) !important;
    box-shadow: none !important;
    font-weight: 600 !important;
}
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display: none !important; }

/* ===== Conteneurs, formulaires, panneaux ===== */
[data-testid="stForm"] {
    background: var(--surface) !important;
    border: 1px solid var(--line) !important;
    border-radius: var(--radius) !important;
    padding: 1.2rem 1.3rem !important;
}
[data-testid="stVerticalBlockBorderWrapper"] {
    border-color: var(--line) !important;
    border-radius: var(--radius) !important;
    background: var(--surface);
}
[data-testid="stExpander"] details {
    background: var(--surface) !important;
    border: 1px solid var(--line) !important;
    border-radius: var(--radius) !important;
    box-shadow: none !important;
}
[data-testid="stExpander"] summary { font-weight: 500; }
[data-testid="stDataFrame"] {
    border: 1px solid var(--line) !important;
    border-radius: var(--radius) !important;
    overflow: hidden;
}
[data-testid="stAlert"] { border-radius: 8px !important; border: 0 !important; }
.stProgress > div > div > div > div { background: var(--accent) !important; }
a { color: var(--accent); }

/* ===== Bandeaux de page (anciens dégradés → cartes sobres) ===== */
.dashboard-header, .sale-header, .pref-header, .stock-header,
div[style*="#1e1b4b"], div[style*="linear-gradient(135deg, #1e293b, #0f172a)"] {
    background: var(--surface) !important;
    border: 1px solid var(--line) !important;
    border-left: 3px solid var(--accent) !important;
    border-radius: var(--radius) !important;
    box-shadow: none !important;
    padding: 1.25rem 1.6rem !important;
    margin-bottom: 1.5rem !important;
}
.dashboard-header h1, .sale-header h1, .pref-header h1, .stock-header h1 {
    color: var(--ink) !important;
    font-size: 1.5rem !important;
    font-weight: 600 !important;
}
.dashboard-header p, .sale-header p, .stock-header p, .pref-header .sub, .pref-header .desc {
    color: var(--muted) !important;
    font-size: .92rem !important;
}
.pref-header code { background: #F1F2F4 !important; color: var(--ink) !important; }
div[style*="#1e1b4b"] > div:nth-child(1), div[style*="linear-gradient(135deg, #1e293b, #0f172a)"] > div:nth-child(1) {
    color: var(--ink) !important; font-weight: 600 !important; font-size: 1.5rem !important;
}
div[style*="#1e1b4b"] > div:nth-child(n+2), div[style*="linear-gradient(135deg, #1e293b, #0f172a)"] > div:nth-child(n+2) {
    color: var(--muted) !important; font-size: .92rem !important;
}

/* Cartes sombres de l'espace Direction → cartes claires */
div[style*="#052e16"], div[style*="#451a03"], div[style*="background: #1e293b"] {
    background: var(--surface) !important;
    border: 1px solid var(--line) !important;
    border-radius: var(--radius) !important;
}
div[style*="#052e16"] div, div[style*="#451a03"] div, div[style*="background: #1e293b"] div, div[style*="background: #1e293b"] b {
    color: var(--ink) !important;
}

/* ===== Assistant de vente (étapes + récapitulatifs) ===== */
.stepper { gap: 8px; }
.step {
    background: transparent !important;
    border: 0 !important;
    border-bottom: 2px solid var(--line) !important;
    border-radius: 0 !important;
    color: var(--faint) !important;
    box-shadow: none !important;
    font-weight: 500 !important;
}
.step.done { background: transparent !important; color: var(--muted) !important; border-bottom-color: var(--faint) !important; }
.step.active { background: transparent !important; color: var(--ink) !important; border-bottom-color: var(--accent) !important; font-weight: 600 !important; }
.recap-card {
    background: var(--surface) !important;
    border: 1px solid var(--line) !important;
    border-left: 3px solid var(--accent) !important;
    border-radius: var(--radius) !important;
}
.recap-card h4 { color: var(--ink) !important; font-size: .78rem !important; letter-spacing: .04em !important; }
.recap-row { border-bottom: 1px solid #F0F1F3 !important; }
.balance-card { border-radius: var(--radius) !important; font-size: 1rem !important; font-weight: 500 !important; }

/* ===== Menu latéral ===== */
section[data-testid="stSidebar"] {
    background: var(--surface) !important;
    border-right: 1px solid var(--line) !important;
    box-shadow: none !important;
}
section[data-testid="stSidebar"] > div:first-child { padding: 1.4rem .9rem !important; }
.brand-block { border-bottom: 1px solid var(--line) !important; padding-bottom: 14px !important; margin-bottom: 16px !important; }
.brand-title { font-size: .95rem !important; font-weight: 600 !important; color: var(--ink) !important; letter-spacing: .02em !important; }
.brand-sub { font-size: .68rem !important; color: var(--faint) !important; letter-spacing: .14em !important; font-weight: 500 !important; }
.user-card {
    background: #F9FAFB !important;
    border: 1px solid var(--line) !important;
    border-radius: var(--radius) !important;
    box-shadow: none !important;
    padding: 11px 12px !important;
}
.user-card:hover { box-shadow: none !important; border-color: var(--line) !important; }
.user-avatar {
    background: var(--accent) !important;
    box-shadow: none !important;
    border-radius: 50% !important;
    width: 38px !important; height: 38px !important;
    font-size: .8rem !important;
}
.user-name { font-size: .88rem !important; font-weight: 600 !important; }
.user-role { font-size: .74rem !important; color: var(--muted) !important; }
.menu-section-title { font-size: .68rem !important; letter-spacing: .14em !important; color: var(--faint) !important; font-weight: 600 !important; }
.sidebar-footer { border-top: 1px solid var(--line) !important; color: var(--faint) !important; font-size: .7rem !important; }

section[data-testid="stSidebar"] [class*="st-key-fcc_nav_container"] [data-testid="stButton"] button {
    min-height: 38px !important;
    padding: 8px 12px !important;
    border-radius: 8px !important;
    border: 0 !important;
    border-left: 2px solid transparent !important;
    background: transparent !important;
    color: #4B5563 !important;
    font-size: .88rem !important;
    font-weight: 500 !important;
    box-shadow: none !important;
}
section[data-testid="stSidebar"] [class*="st-key-fcc_nav_container"] [data-testid="stButton"] button {
    display: flex !important;
    justify-content: flex-start !important;
    text-align: left !important;
}
section[data-testid="stSidebar"] [class*="st-key-fcc_nav_container"] [data-testid="stButton"] button > div,
section[data-testid="stSidebar"] [class*="st-key-fcc_nav_container"] [data-testid="stButton"] button [data-testid="stMarkdownContainer"] {
    width: 100% !important;
    justify-content: flex-start !important;
    text-align: left !important;
}
section[data-testid="stSidebar"] [class*="st-key-fcc_nav_container"] [data-testid="stButton"] button p {
    color: inherit !important;
    font-weight: inherit !important;
    text-align: left !important;
}
section[data-testid="stSidebar"] [class*="st-key-fcc_nav_container"] [data-testid="stButton"] button:hover {
    background: #F3F4F6 !important;
    color: var(--ink) !important;
}
section[data-testid="stSidebar"] [class*="st-key-fcc_nav_container"] [data-testid="stButton"] button[kind="primary"] {
    background: var(--accent-tint) !important;
    color: var(--accent) !important;
    border-left: 2px solid var(--accent) !important;
    border-radius: 0 8px 8px 0 !important;
    font-weight: 600 !important;
    box-shadow: none !important;
}
section[data-testid="stSidebar"] [class*="st-key-fcc_nav_container"] [data-testid="stButton"] button[kind="primary"]:hover {
    filter: none !important;
    background: var(--accent-tint) !important;
}
section[data-testid="stSidebar"] button[kind="secondary"] {
    box-shadow: none !important;
}

/* ===== Page de connexion ===== */
.stApp .login-card {
    background: var(--surface) !important;
    border: 1px solid var(--line) !important;
    border-radius: 14px !important;
    box-shadow: 0 1px 2px rgba(16, 24, 40, .04), 0 12px 32px rgba(16, 24, 40, .06) !important;
    backdrop-filter: none !important;
    padding: 40px 38px 30px 38px !important;
}
.login-eyebrow { color: var(--faint) !important; letter-spacing: .16em !important; }
.login-title { color: var(--ink) !important; font-weight: 600 !important; font-size: 1.5rem !important; }
.login-subtitle { color: var(--muted) !important; }
.login-footer { color: var(--faint) !important; }
.stApp .login-card .stTextInput label { color: #4B5563 !important; }
.stApp .login-card .stTextInput input {
    background: var(--surface) !important;
    color: var(--ink) !important;
    border: 1px solid #D5D8DD !important;
}
.stApp .login-card div[data-testid="stFormSubmitButton"] button {
    background: var(--accent) !important;
    box-shadow: none !important;
    transform: none !important;
}
"""


def _separer_selecteurs(sel: str) -> list:
    """Sépare une liste de sélecteurs sur les virgules, hors crochets, parenthèses et guillemets."""
    morceaux, courant, prof, guill = [], "", 0, None
    for c in sel:
        if guill:
            if c == guill:
                guill = None
        elif c in "\"'":
            guill = c
        elif c in "[(":
            prof += 1
        elif c in "])":
            prof -= 1
        elif c == "," and prof == 0:
            morceaux.append(courant.strip())
            courant = ""
            continue
        courant += c
    morceaux.append(courant.strip())
    return [m for m in morceaux if m]


def _scoper(css: str) -> str:
    """Préfixe chaque sélecteur par #root pour l'emporter sur les anciens <style>."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    sortie = []
    for bloc in css.split("}"):
        if "{" not in bloc:
            continue
        sel, decl = bloc.split("{", 1)
        selecteurs = _separer_selecteurs(sel)
        if not selecteurs:
            continue
        # La règle de base .stApp est portée par #root lui-même
        prefixes = ["#root " + s for s in selecteurs]
        sortie.append(",\n".join(prefixes) + " {" + decl.strip() + "}")
    return "\n".join(sortie)


def appliquer_theme() -> None:
    """Injecte le thème visuel. À appeler une fois, juste après st.set_page_config()."""
    css = f"<style>{_IMPORT}\n{_VARIABLES}\n{_scoper(_CSS)}</style>"
    st.markdown(css, unsafe_allow_html=True)


def entete_page(titre: str, sous_titre: str = "") -> None:
    """(Facultatif) En-tête de page sobre, pour remplacer à l'avenir les bandeaux en dégradé."""
    st.markdown(
        f"""
        <div class="dashboard-header">
            <h1>{titre}</h1>
            {f"<p>{sous_titre}</p>" if sous_titre else ""}
        </div>
        """,
        unsafe_allow_html=True,
    )
