import psycopg2
from psycopg2.extras import RealDictCursor   # si vous voulez des dictionnaires pour les résultats
import os
import io
import hashlib
import streamlit as st
import pandas as pd
from fpdf import FPDF
import sys
import re
import base64
import tempfile
import logging
import requests
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from reportlab.lib.utils import ImageReader
from num2words import num2words
from datetime import datetime, date, timedelta  # 👈 Très important pour la gestion des dates et délais !
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

# Configuration du logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# ==========================================
# 1. CONFIGURATION DE LA PAGE
# ==========================================
st.set_page_config(
    page_title="FRIENDS COCOA COMPANY | ERP",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="expanded"
)
from fcc_theme import appliquer_theme
appliquer_theme()
# =========================================================
# 🎨 DESIGN SYSTEM FCC — REFONTE VISUELLE GLOBALE
# Cette couche ne modifie aucune règle métier ni requête SQL.
# =========================================================
st.markdown("""
<style>
    :root {
        --fcc-ink: #211A16;
        --fcc-cocoa: #6F452D;
        --fcc-cocoa-dark: #38271E;
        --fcc-gold: #C99A52;
        --fcc-gold-soft: #F5EBDD;
        --fcc-green: #28745B;
        --fcc-red: #B84A45;
        --fcc-bg: #F5F6F8;
        --fcc-surface: #FFFFFF;
        --fcc-border: #E6E8EC;
        --fcc-muted: #77808C;
        --fcc-radius: 14px;
        --fcc-shadow: 0 5px 18px rgba(34, 27, 22, .055);
    }

    html, body, [class*="css"] {
        font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }
    .stApp {
        background: var(--fcc-bg);
        color: var(--fcc-ink);
    }
    [data-testid="stAppViewContainer"] > .main {
        background: var(--fcc-bg);
    }
    .block-container {
        max-width: 1600px;
        padding-top: 1.65rem;
        padding-bottom: 3rem;
        padding-left: clamp(1.2rem, 3vw, 2.8rem);
        padding-right: clamp(1.2rem, 3vw, 2.8rem);
    }

    /* Hiérarchie typographique */
    h1, h2, h3, h4 {
        color: var(--fcc-ink) !important;
        letter-spacing: -.025em;
        font-weight: 750 !important;
    }
    h1 { font-size: clamp(1.65rem, 2.4vw, 2.15rem) !important; }
    h2 { font-size: 1.45rem !important; }
    h3 { font-size: 1.12rem !important; }
    p, label, [data-testid="stCaptionContainer"] {
        color: #4B5563;
    }
    hr { border-color: var(--fcc-border) !important; }

    /* Boutons : sobres, lisibles et cohérents */
    .stButton > button, .stDownloadButton > button,
    [data-testid="stFormSubmitButton"] > button {
        min-height: 2.55rem;
        border-radius: 10px !important;
        font-weight: 650 !important;
        border: 1px solid #D9DDE3 !important;
        transition: transform .16s ease, box-shadow .16s ease, border-color .16s ease;
        box-shadow: 0 1px 2px rgba(20, 20, 20, .035);
    }
    .stButton > button:hover, .stDownloadButton > button:hover,
    [data-testid="stFormSubmitButton"] > button:hover {
        transform: translateY(-1px);
        border-color: #C99A52 !important;
        box-shadow: 0 5px 13px rgba(56, 39, 30, .10);
    }
    .stButton > button[kind="primary"],
    [data-testid="stFormSubmitButton"] > button[kind="primary"] {
        background: var(--fcc-cocoa) !important;
        color: #FFFFFF !important;
        border-color: var(--fcc-cocoa) !important;
    }
    .stButton > button[kind="primary"]:hover,
    [data-testid="stFormSubmitButton"] > button[kind="primary"]:hover {
        background: var(--fcc-cocoa-dark) !important;
        border-color: var(--fcc-cocoa-dark) !important;
    }

    /* Champs de saisie */
    [data-testid="stTextInput"] input,
    [data-testid="stNumberInput"] input,
    [data-testid="stTextArea"] textarea,
    [data-testid="stDateInput"] input,
    [data-testid="stSelectbox"] [data-baseweb="select"],
    [data-testid="stMultiSelect"] [data-baseweb="select"] {
        border-radius: 10px !important;
    }
    [data-testid="stTextInput"] input:focus,
    [data-testid="stNumberInput"] input:focus,
    [data-testid="stTextArea"] textarea:focus {
        border-color: var(--fcc-gold) !important;
        box-shadow: 0 0 0 1px var(--fcc-gold) !important;
    }

    /* Cartes KPI et métriques natives Streamlit */
    [data-testid="stMetric"] {
        background: var(--fcc-surface);
        border: 1px solid var(--fcc-border);
        border-radius: var(--fcc-radius);
        padding: 15px 17px;
        box-shadow: var(--fcc-shadow);
    }
    [data-testid="stMetricLabel"] p {
        color: var(--fcc-muted) !important;
        font-size: .82rem !important;
        font-weight: 650 !important;
    }
    [data-testid="stMetricValue"] {
        color: var(--fcc-ink) !important;
        font-weight: 780 !important;
    }

    /* Onglets : vrais boutons lisibles, sans débordement horizontal */
    .stTabs [data-baseweb="tab-list"],
    div[data-testid="stTabs"] [role="tablist"] {
        display: flex !important;
        flex-wrap: wrap !important;
        align-items: stretch !important;
        gap: 8px !important;
        width: 100% !important;
        height: auto !important;
        overflow: visible !important;
        white-space: normal !important;
        border-bottom: 1px solid var(--fcc-border) !important;
        padding: 5px 2px 9px !important;
    }
    .stTabs [data-baseweb="tab"],
    div[data-testid="stTabs"] button[role="tab"] {
        flex: 0 1 auto !important;
        min-width: max-content !important;
        max-width: 100% !important;
        min-height: 43px !important;
        height: auto !important;
        white-space: normal !important;
        text-align: center !important;
        justify-content: center !important;
        border: 1px solid #E5D8CA !important;
        border-radius: 10px !important;
        padding: 10px 15px !important;
        background: #FFFFFF !important;
        color: #594638 !important;
        font-weight: 650 !important;
        line-height: 1.25 !important;
        transition: all .16s ease;
    }
    .stTabs [data-baseweb="tab"]:hover,
    div[data-testid="stTabs"] button[role="tab"]:hover {
        background: #F8F1E9 !important;
        border-color: var(--fcc-gold) !important;
        color: var(--fcc-cocoa-dark) !important;
    }
    .stTabs [aria-selected="true"],
    div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
        color: #FFFFFF !important;
        background: var(--fcc-cocoa) !important;
        border-color: var(--fcc-cocoa) !important;
        box-shadow: 0 3px 9px rgba(56,39,30,.14) !important;
    }
    .stTabs [data-baseweb="tab-highlight"],
    .stTabs [data-baseweb="tab-border"] {
        display: none !important;
    }
    @media (max-width: 850px) {
        .stTabs [data-baseweb="tab"],
        div[data-testid="stTabs"] button[role="tab"] {
            flex: 1 1 190px !important;
            min-width: 0 !important;
        }
    }

    /* Formulaires, tableaux et panneaux */
    [data-testid="stForm"], [data-testid="stExpander"],
    [data-testid="stDataFrame"], [data-testid="stTable"] {
        border-radius: var(--fcc-radius);
    }
    [data-testid="stForm"] {
        background: rgba(255,255,255,.78);
        border: 1px solid var(--fcc-border);
        padding: 1rem 1.1rem;
    }
    [data-testid="stExpander"] details {
        background: var(--fcc-surface);
        border: 1px solid var(--fcc-border);
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(34,27,22,.025);
    }
    [data-testid="stDataFrame"] {
        border: 1px solid var(--fcc-border);
        overflow: hidden;
        background: #FFFFFF;
    }
    [data-testid="stAlert"] { border-radius: 11px; }

    /* Espacements et petites finitions */
    div[data-testid="stVerticalBlock"] > div:has(> [data-testid="stHorizontalBlock"]) {
        min-width: 0;
    }
    .stProgress > div > div > div > div {
        background: var(--fcc-cocoa) !important;
    }
    a { color: var(--fcc-cocoa); }

    @media (max-width: 768px) {
        .block-container { padding-top: 1rem; }
        [data-testid="stMetric"] { padding: 12px; }
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# 🛡️ ANTI DOUBLE-CLIC GLOBAL (tous les boutons et formulaires)
# ==========================================
import time
from streamlit.delta_generator import DeltaGenerator

ANTI_DOUBLE_CLIC_SECONDES = 5
_LABELS_EXEMPTES = ("←", "Retour", "Rafra", "Effacer")   # navigation : jamais bloquée

def _proteger_contre_double_clic(fonction_originale):
    def _wrapper(self, label="Submit", *args, **kwargs):
        clique = fonction_originale(self, label, *args, **kwargs)
        if not clique:
            return clique
        if any(str(label).startswith(x) or x in str(label) for x in _LABELS_EXEMPTES):
            return clique

        cle_widget = kwargs.get("key") or (args[0] if args and isinstance(args[0], str) else "")
        cle_verrou = f"_verrou_{label}|{cle_widget}"
        maintenant = time.time()
        dernier = st.session_state.get(cle_verrou, 0)

        if maintenant - dernier < ANTI_DOUBLE_CLIC_SECONDES:
            st.toast("⏳ Action déjà prise en compte — double clic ignoré.", icon="⚠️")
            return False

        st.session_state[cle_verrou] = maintenant
        return clique
    return _wrapper

try:
    if not getattr(DeltaGenerator, "_anti_double_clic_installe", False):
        DeltaGenerator.button = _proteger_contre_double_clic(DeltaGenerator.button)
        DeltaGenerator.form_submit_button = _proteger_contre_double_clic(DeltaGenerator.form_submit_button)
        DeltaGenerator._anti_double_clic_installe = True
    # Reliaison des raccourcis st.button / st.form_submit_button (à chaque exécution)
    st.button = st._main.button
    st.form_submit_button = st._main.form_submit_button
except Exception as _e:
    logging.error(f"Anti double-clic non installé : {_e}")
from qr_verifier import afficher_page_verification
afficher_page_verification()
# ==========================================
# ==========================================
# 2. BASE DE DONNÉES ET CRÉATION DES TABLES (AVANT LA CONNEXION !)
# ==========================================
import psycopg2
import os
import streamlit as st

def get_connection():
    """Connexion PostgreSQL via Supabase Session Pooler."""
    return psycopg2.connect(
        st.secrets["supabase"]["db_url"],
        sslmode="require"
    )

# Connexion globale
conn = get_connection()
cursor = conn.cursor()

# --- Injection / Mise à jour de l'utilisateur administrateur (sécurisé via secrets) ---
with conn.cursor() as cur:
    # Vérifier si l'utilisateur ADG existe déjà
    cur.execute("SELECT COUNT(*) FROM utilisateurs WHERE username = 'ADG'")
    count = cur.fetchone()[0]

    # Récupérer le mot de passe depuis les secrets
    admin_password = st.secrets.get("admin", {}).get("password")
    if not admin_password:
        # Génération aléatoire si le secret n'est pas défini
        import secrets
        import string
        alphabet = string.ascii_letters + string.digits
        admin_password = ''.join(secrets.choice(alphabet) for _ in range(12))
        print("=" * 60)
        print("🔐 ATTENTION : Le secret 'admin.password' n'est pas défini.")
        print("   Un mot de passe aléatoire a été généré automatiquement.")
        print(f"   Identifiant : ADG")
        print(f"   Mot de passe : {admin_password}")
        print("   Conservez ce mot de passe, ou définissez le secret pour le fixer.")
        print("=" * 60)

    password_hash = hashlib.sha256(admin_password.encode()).hexdigest()

    if count == 0:
        # Création du compte
        cur.execute("""
            INSERT INTO utilisateurs (username, password_hash, role, label)
            VALUES (%s, %s, %s, %s)
        """, ("ADG", password_hash, "Admin", "Administrateur"))
    else:
        # Mise à jour du mot de passe et des droits (si besoin)
        cur.execute("""
            UPDATE utilisateurs
            SET password_hash = %s, role = 'Admin', label = 'Administrateur'
            WHERE username = 'ADG'
        """, (password_hash,))
    conn.commit()

def log_action(action):
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO logs (date, action, utilisateur) VALUES (%s, %s, %s)",
                (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), action, st.session_state.username)
            )
            conn.commit()
    except Exception as e:
        logging.error(f"Erreur log_action: {e}")

# ==========================================
# 3. SYSTÈME DE CONNEXION (SÉCURITÉ)
# ==========================================
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.role = None
    st.session_state.username = None
    st.session_state.dernier_achat_traite = None

def authentifier():
    if not st.session_state.logged_in:

        # --- Styles globaux de la page de connexion ---
        st.markdown(
            """
            <style>
                #MainMenu, header, footer {visibility: hidden;}

                .stApp {
                    background: radial-gradient(circle at 20% 20%, #1a2332 0%, #0b0f19 55%, #060810 100%);
                }

                .block-container {
                    padding-top: 3rem;
                }

                .login-card {
                    background: linear-gradient(180deg, rgba(30,41,59,0.85), rgba(15,23,42,0.95));
                    border: 1px solid rgba(148, 163, 184, 0.15);
                    border-radius: 20px;
                    padding: 40px 40px 32px 40px;
                    box-shadow: 0 25px 60px rgba(0,0,0,0.45), inset 0 1px 0 rgba(255,255,255,0.04);
                    backdrop-filter: blur(6px);
                }

                .login-eyebrow {
                    text-align: center;
                    font-size: 11px;
                    font-weight: 700;
                    letter-spacing: 2.5px;
                    text-transform: uppercase;
                    color: #64748b;
                    margin-bottom: 6px;
                }

                .login-title {
                    text-align: center;
                    font-size: 26px;
                    font-weight: 800;
                    color: #f8fafc;
                    margin-bottom: 4px;
                    letter-spacing: -0.5px;
                }

                .login-subtitle {
                    text-align: center;
                    font-size: 13px;
                    color: #94a3b8;
                    margin-bottom: 28px;
                }

                div[data-testid="stForm"] {
                    border: none;
                    padding: 0;
                    background: transparent;
                }

                .stTextInput label {
                    font-size: 12px !important;
                    font-weight: 600 !important;
                    color: #cbd5e1 !important;
                    letter-spacing: 0.3px;
                }

                .stTextInput input {
                    border-radius: 10px !important;
                    border: 1px solid #334155 !important;
                    background-color: #1e293b !important;
                    color: #f1f5f9 !important;
                    padding: 10px 14px !important;
                }

                .stTextInput input:focus {
                    border-color: #6366f1 !important;
                    box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.15) !important;
                }

                div[data-testid="stFormSubmitButton"] button {
                    background: linear-gradient(135deg, #4f46e5, #4338ca) !important;
                    color: white !important;
                    border: none !important;
                    border-radius: 10px !important;
                    padding: 11px 0 !important;
                    font-weight: 700 !important;
                    letter-spacing: 0.3px;
                    margin-top: 8px;
                    box-shadow: 0 8px 20px rgba(79, 70, 229, 0.35);
                    transition: all 0.15s ease;
                }

                div[data-testid="stFormSubmitButton"] button:hover {
                    box-shadow: 0 10px 26px rgba(79, 70, 229, 0.5);
                    transform: translateY(-1px);
                }

                .login-footer {
                    text-align: center;
                    margin-top: 22px;
                    font-size: 11px;
                    color: #475569;
                    letter-spacing: 0.3px;
                }
            </style>
            """,
            unsafe_allow_html=True
        )

        # On utilise des colonnes pour centrer le formulaire
        col1, col2, col3 = st.columns([1, 1.5, 1])

        with col2:
            st.write("")
            st.write("")

            st.markdown('<div class="login-card">', unsafe_allow_html=True)

            # Logo s'il existe
            if os.path.exists("Logo-FCC.png"):
                col_logo1, col_logo2, col_logo3 = st.columns([1, 1, 1])
                with col_logo2:
                    st.image("Logo-FCC.png", use_container_width=True)
                st.write("")

            st.markdown('<div class="login-eyebrow">Accès sécurisé</div>', unsafe_allow_html=True)
            st.markdown('<div class="login-title">Espace ERP</div>', unsafe_allow_html=True)
            st.markdown('<div class="login-subtitle">Connectez-vous pour accéder à votre plateforme de gestion</div>', unsafe_allow_html=True)

            with st.form("login_form"):
                user = st.text_input("IDENTIFIANT", placeholder="Entrez votre identifiant")
                pwd = st.text_input("MOT DE PASSE", type="password", placeholder="••••••••")
                submit = st.form_submit_button("Se connecter →", use_container_width=True)

                if submit:
                    pwd_hash = hashlib.sha256(pwd.encode()).hexdigest()
                    cursor.execute("""
                        SELECT role, label, permissions, username FROM utilisateurs 
                        WHERE username = %s AND password_hash = %s
                    """, (user.strip(), pwd_hash))
                    record = cursor.fetchone()

                    if record:
                        st.session_state.logged_in = True
                        st.session_state.role = record[0]
                        st.session_state.username = record[1]
                        st.session_state.permissions_raw = record[2]
                        st.session_state.username_id = record[3]
                        st.rerun()
                    else:
                        st.error("❌ Identifiants incorrects.")

            st.markdown('</div>', unsafe_allow_html=True)  # fin .login-card

            st.markdown(
                '<div class="login-footer">🔒 Connexion chiffrée · Toute activité est journalisée</div>',
                unsafe_allow_html=True
            )

        st.stop()

authentifier()

# --- Auto-alerte contrats : 1 seule fois par jour ---
if st.session_state.logged_in:
    try:
        if not st.session_state.get("_email_checked_today"):
            st.session_state._email_checked_today = True
            if not email_deja_envoye_aujourdhui():
                cfg_email = _email_config()
                if cfg_email.get("enabled"):
                    res_email = envoyer_alertes_contrats("contrats_quotidien")
                    if res_email["success"] and res_email["nb_alertes"] > 0:
                        st.toast(
                            f"🔔 {res_email['nb_alertes']} alerte(s) contrat(s) envoyée(s) par email",
                            icon="📧"
                        )
    except Exception as _e:
        logging.error(f"Erreur auto-alerte email : {_e}")
# ==========================================
# 4. FONCTIONS UTILITAIRES ET PDF
# ==========================================
import hashlib
import secrets
import qrcode
from io import BytesIO
from PIL import Image
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4

def calculer_hash_pdf(pdf_bytes: bytes) -> str:
    """Calcule l'empreinte SHA-256 d'un PDF."""
    return hashlib.sha256(pdf_bytes).hexdigest()

def generer_code_verification() -> str:
    """Génère un code court unique et lisible pour vérification manuelle."""
    return secrets.token_hex(4).upper()  # ex: 'A1B2C3D4'

def generer_qr_code(donnees: str, taille: int = 200) -> Image.Image:
    """Génère une image QR code (PIL Image) à partir d'une chaîne de caractères."""
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=8,
        border=2,
    )
    qr.add_data(donnees)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    return img.resize((taille, taille))

from urllib.parse import quote

def _url_verification(reference: str, code: str) -> str:
    """Construit l'URL de vérification à embarquer dans le QR."""
    try:
        base = st.secrets.get("app", {}).get("base_url", "").rstrip("/")
    except Exception:
        base = ""
    if base:
        return f"{base}/?verify_ref={quote(reference)}&verify_code={code}"
    # Fallback si pas de base_url : payload structuré lisible au scan
    return f"ERP-FCC|REF:{reference}|CODE:{code}"


def apposer_qr_sur_pdf(pdf_bytes: bytes, code_verification: str, reference: str,
                       x_qr: float = 45, y_qr: float = 170, largeur_qr: float = 70) -> bytes:
    # On encode l'URL de vérification, pas juste REF|CODE
    contenu_qr = _url_verification(reference, code_verification)
    qr_img = generer_qr_code(contenu_qr, taille=160)

    # --- Création de l'overlay (QR + texte) ---
    overlay_buffer = BytesIO()
    c = canvas.Canvas(overlay_buffer, pagesize=A4)
    c.drawImage(ImageReader(qr_img), x_qr, y_qr, width=largeur_qr, height=largeur_qr)
    c.setFont("Helvetica", 6)
    c.drawString(x_qr - 5, y_qr - 10, f"Réf: {reference}")
    c.drawString(x_qr - 5, y_qr - 20, f"Code: {code_verification}")
    c.drawString(x_qr - 5, y_qr - 30, "Scanner pour vérifier")
    c.save()
    overlay_buffer.seek(0)

    pdf_original = PdfReader(BytesIO(pdf_bytes))
    pdf_overlay = PdfReader(overlay_buffer)

    writer = PdfWriter()
    nb_pages = len(pdf_original.pages)

    for i, page in enumerate(pdf_original.pages):
        # 1) On rattache d'abord la page au writer
        page_writer = writer.add_page(page)
        # 2) Puis on fusionne l'overlay sur la page DÉJÀ attachée
        if i == nb_pages - 1:
            page_writer.merge_page(pdf_overlay.pages[0])

    resultat = BytesIO()
    writer.write(resultat)
    return resultat.getvalue()


# =========================================================
# COORDONNÉES QR CODE — BONS DE PAIEMENT (GLOBAL)
# =========================================================
# Ces valeurs sont dépliées via **QR_BON_PAIEMENT lors de l'appel.
# A4 = 595 x 842 points. Origine en bas à gauche.
QR_BON_PAIEMENT = {
    "x_qr": 440,        # ≈ 170 mm depuis la gauche (bord droit)
    "y_qr": 790,        # ≈ 254 mm depuis le bas (haut de page)
    "largeur_qr": 50,   # ≈ 25 mm
}    
def convertir_df_csv(df):
    return df.to_csv(index=False).encode("utf-8")

def afficher_pdf(pdf_bytes):
    """Génère une iframe HTML pour afficher un PDF en mémoire (Bytes)."""
    base64_pdf = base64.b64encode(pdf_bytes).decode('utf-8')
    pdf_display = f'<iframe src="data:application/pdf;base64,{base64_pdf}" width="100%" height="500" type="application/pdf"></iframe>'
    st.markdown(pdf_display, unsafe_allow_html=True)
    
def convertir_df_excel(df):
    """Convertit un DataFrame en bytes Excel (nécessite openpyxl)."""
    from io import BytesIO
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Donnees')
    return output.getvalue()
# =========================================================
# 🛡️ PATCH GLOBAL FPDF — version IDEMPOTENTE (safe Streamlit)
# =========================================================
import threading

def _sanitize_for_fpdf(txt):
    if txt is None:
        return ""
    if not isinstance(txt, str):
        return str(txt)
    txt = (txt
        .replace("\u2014", "-").replace("\u2013", "-")
        .replace("\u2012", "-").replace("\u2015", "-")
        .replace("\u2212", "-")
        .replace("\u2019", "'").replace("\u2018", "'")
        .replace("\u201C", '"').replace("\u201D", '"')
        .replace("\u2026", "...")
        .replace("\u00A0", " ").replace("\u202F", " ")
        .replace("\u20AC", "EUR")
        .replace("•", "-")
    )
    return txt.encode("latin-1", "replace").decode("latin-1")

def _clean_text(text):
    """
    Nettoie et sécurise les chaînes pour éviter les crashs d'encodage FPDF.
    Remplace tous les caractères typographiques Unicode par leurs
    équivalents ASCII/latin-1.
    """
    if text is None:
        return ""
    if not isinstance(text, str):
        text = str(text)

    # Tirets et espaces typographiques
    text = text.replace("\u2014", "-")   # — em-dash
    text = text.replace("\u2013", "-")   # – en-dash
    text = text.replace("\u2012", "-")   # ‒ figure dash
    text = text.replace("\u2015", "-")   # ― horizontal bar
    text = text.replace("\u2212", "-")   # − signe moins
    text = text.replace("\u00A0", " ")   # espace insécable
    text = text.replace("\u202F", " ")   # espace fine insécable

    # Apostrophes et guillemets
    text = text.replace("\u2019", "'").replace("\u2018", "'")
    text = text.replace("\u201C", '"').replace("\u201D", '"')
    text = text.replace("\u00AB", '"').replace("\u00BB", '"')  # « »

    # Puces et symboles divers
    text = text.replace("•", "-")
    text = text.replace("\u2026", "...")   # …
    text = text.replace("\u20AC", "EUR")   # €
    text = text.replace("\u00B0", "°")   # conserver le symbole °

    # Emojis : tout retirer (FPDF ne les gère pas)
    # On les remplace par rien plutôt que de planter
    text = re.sub(
        r"[\U00010000-\U0010FFFF]",
        "",
        text
    )

    return text

def telecharger_pdf_puis_supprimer(fichier_ou_bytes, label, nom_fichier_export="Document.pdf"):
    """
    Gère le téléchargement d'un PDF, qu'il soit sur le disque (chemin) ou déjà en mémoire (bytes).
    """
    try:
        # CAS 1 : Le document est déjà en mémoire (Bytes)
        if isinstance(fichier_ou_bytes, bytes):
            st.download_button(
                label=label,
                data=fichier_ou_bytes,
                file_name=nom_fichier_export, 
                mime="application/pdf"
            )
            
        # CAS 2 : Le document est un fichier sur le disque dur (Texte/Chemin)
        else:
            with open(fichier_ou_bytes, "rb") as f:
                data = f.read()
                
            st.download_button(
                label=label,
                data=data,
                file_name=nom_fichier_export, 
                mime="application/pdf"
            )
            os.remove(fichier_ou_bytes) # On supprime le fichier temporaire
            
    except Exception as e:
        st.error(f"Erreur de traitement du fichier PDF : {e}")
def _set_font_safely(pdf, style="", size=10):
    font_path = "DejaVuSans.ttf"
    if os.path.exists(font_path):
        try:
            pdf.add_font("DejaVu", "", font_path)
        except Exception:
            pass
    try:
        pdf.set_font("DejaVu", style, size)
    except Exception:
        pdf.set_font("Arial", style, size)


class ContratPDF(FPDF):
    def footer(self):
        # 2. PIED DE PAGE
        self.set_y(-35)
        footer_path = "Footer-FCC.png"
        if os.path.exists(footer_path):
            try:
                self.image(footer_path, x=10, y=self.get_y(), w=165)
            except Exception as e:
                print(f"Erreur footer Contrat : {e}")
        else:
            self.set_font("Helvetica", "I", 8)
            self.set_text_color(150, 150, 150)
            self.cell(0, 10, "[Image de pied de page manquante : Footer-FCC.png]", align="C")


class BonPaiementPDF(FPDF):
    def footer(self):
        # 2. PIED DE PAGE
        self.set_y(-40)
        footer_path = "Footer-FCC.png"
        if os.path.exists(footer_path):
            try:
                self.image(footer_path, x=10, y=self.get_y(), w=165)
            except Exception as e:
                print(f"Erreur footer BonPaiement : {e}")
        else:
            self.set_font("Helvetica", "I", 8)
            self.set_text_color(150, 150, 150)
            self.cell(0, 10, "[Image de pied de page manquante : Footer-FCC.png]", align="C")

class CommercialInvoicePDF(FPDF):
    def footer(self):
        self.set_y(-35)
        try:
            self.image("Footer-FCC.png", x=10, y=self.get_y(), w=190)
        except:
            self.set_font("Arial", "I", 8)
            self.set_text_color(148, 163, 184)
            self.cell(0, 10, "FRIENDS CAMEROON COMMODITIES - Tous droits réservés / All rights reserved", align="C")


# --- 2. FONCTION DE GÉNÉRATION DU PDF ---
def generer_pdf_international(
    id_doc,
    date_str,
    client,
    qte,
    pu,
    total,
    devise="XAF",
    cachet_blob=None,
    incoterm="FOB",
    port_depart="Port de Kribi, Cameroun",
    port_arrivee="",
    condition_paiement="",
    banque_nom="",
    banque_swift="",
    banque_iban="",
    banque_numero_compte="",
    pays_origine="Cameroun",
    numero_lot="",
    poids_brut=None,
    poids_net=None,
    nb_colis="",
    conditionnement="Sacs de jute 60kg",
    poids_sac_kg=1.0,
    hs_code="1801.00",
    numero_commande="",
):
    """
    Génère une Commercial Invoice sur UNE page, conforme aux standards
    douaniers export (mentions HS Code, pays d'origine, poids, colisage)
    exigés par la plupart des administrations douanières et banques
    (crédit documentaire / lettre de crédit).

    Corrections apportées vs version initiale :
    - Tient sur 1 page (marges et interlignes resserrés, zone signature
      remontée juste après le tableau bancaire au lieu d'être poussée
      en bas de page).
    - Ajout des mentions export obligatoires/standards : Country of
      Origin, HS Code, poids brut/net, nombre et type de colis,
      référence commande client.
    - Le bloc TOTAL DUE est aligné avec le tableau des marchandises
      (même grille de colonnes) au lieu d'être positionné en absolu.
    - Prix unitaire affiché avec la devise (ex: "2,500.00 XAF / kg")
      plutôt qu'un nombre nu, ambigu en audit.
    - Gestion propre du cas où `total()` en toutes lettres échoue
      (fallback silencieux, sans dépendance obligatoire).
    - Le cachet est positionné de façon relative (pdf.get_y()) et non
      en coordonnées absolues, ce qui évite tout chevauchement si le
      contenu au-dessus varie en hauteur.
    """
    # --- Calculs automatiques ---
    if poids_net is None:
        poids_net = qte
    
    # Convertir nb_colis en entier (si chaîne vide, on met 0)
    try:
        nb_colis_int = int(nb_colis) if nb_colis is not None and nb_colis != "" else 0
    except (ValueError, TypeError):
        nb_colis_int = 0
    
    if poids_brut is None:
        if nb_colis_int > 0:
            poids_brut = poids_net + (nb_colis_int * poids_sac_kg)
        else:
            poids_brut = poids_net
    
    # Si nb_colis n'est pas fourni ou est vide, on estime automatiquement
    if nb_colis is None or nb_colis == "":
        if conditionnement and "60kg" in conditionnement:
            nb_colis_int = int(poids_net / 60) if poids_net > 0 else 0
        else:
            nb_colis_int = 0
    
    # Réaffecter nb_colis pour le reste du code (désormais c'est un entier)
    nb_colis = nb_colis_int
            
    pdf = CommercialInvoicePDF()
    pdf.alias_nb_pages()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=25)

    #    # ------------------------------------------------------------------
    # BLOC 1 — EN-TÊTE (LOGO & TITRE)
    # ------------------------------------------------------------------
    try:
        pdf.image("Logo-FCC.png", x=10, y=10, w=36)
    except Exception:
        pdf.set_font("Arial", "B", 14)
        pdf.set_text_color(30, 41, 59)
        pdf.set_xy(10, 12)
        pdf.cell(60, 8, "FRIENDS CAMEROON COMMODITIES", ln=0)

    pdf.set_xy(110, 12)
    pdf.set_font("Arial", "B", 20)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(90, 8, "COMMERCIAL INVOICE", ln=1, align="R")

    pdf.set_xy(110, 21)
    pdf.set_font("Arial", "B", 9)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(90, 5, f"INVOICE NO. : INV-{id_doc:04d}", ln=1, align="R")
    pdf.set_x(110)
    pdf.cell(90, 5, f"DATE : {date_str}", ln=1, align="R")
    if numero_commande:
        pdf.set_x(110)
        pdf.cell(90, 5, f"P.O./ORDER REF : {numero_commande}", ln=1, align="R")

    pdf.set_y(38)
    pdf.set_draw_color(226, 232, 240)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(5)

    # ------------------------------------------------------------------
    # BLOC 2 — ADRESSES (ÉMETTEUR & CLIENT) – bilingue
    # ------------------------------------------------------------------
    y_infos = pdf.get_y()

    pdf.set_xy(10, y_infos)
    pdf.set_font("Arial", "B", 8)
    pdf.set_text_color(148, 163, 184)
    pdf.cell(90, 4.5, "ÉMETTEUR / EXPORTER", ln=1)
    pdf.set_x(10)
    pdf.set_font("Arial", "B", 10.5)
    pdf.set_text_color(30, 41, 59)
    pdf.cell(90, 5, "FRIENDS CAMEROON COMMODITIES", ln=1)
    pdf.set_x(10)
    pdf.set_font("Arial", "", 8.5)
    pdf.cell(90, 4.2, "Douala, Région du Littoral, Cameroun", ln=1)
    pdf.set_x(10)
    pdf.cell(90, 4.2, "Email : infos@friendscameroon.cm", ln=1)
    pdf.set_x(10)
    pdf.cell(90, 4.2, f"Country of Origin / Pays d'origine : {pays_origine}", ln=1)

    pdf.set_xy(110, y_infos)
    pdf.set_font("Arial", "B", 8)
    pdf.set_text_color(148, 163, 184)
    pdf.cell(90, 4.5, "FACTURÉ À / BILLED TO", ln=1)

    nom_c = client.get("nom", "Client Inconnu")
    pdf.set_x(110)
    pdf.set_font("Arial", "B", 10.5)
    pdf.set_text_color(30, 41, 59)
    pdf.multi_cell(90, 5, nom_c)

    pdf.set_font("Arial", "", 8.5)
    if client.get("email"):
        pdf.set_x(110)
        pdf.cell(90, 4.2, f"Email : {client['email']}", ln=1)
    if client.get("pays"):
        pdf.set_x(110)
        pdf.cell(90, 4.2, f"Destination / Pays : {client['pays']}", ln=1)
    if client.get("nui"):
        pdf.set_x(110)
        pdf.cell(90, 4.2, f"Tax ID / VAT (NUI) : {client['nui']}", ln=1)

    pdf.ln(6)

    # ------------------------------------------------------------------
    # BLOC 3 — DÉTAILS D'EXPORTATION (2 rangées) – bilingue
    # ------------------------------------------------------------------
    y_box = pdf.get_y()
    pdf.set_fill_color(241, 245, 249)
    pdf.set_draw_color(226, 232, 240)
    pdf.rect(10, y_box, 190, 24, "DF")

    # Ligne 1 : Incoterm, ports, devise, HS Code
    pdf.set_xy(10, y_box + 2)
    pdf.set_font("Arial", "B", 7.3)
    pdf.set_text_color(100, 116, 139)
    for label, w in [("Incoterm", 38), ("Port of Loading / Embarquement", 48),
                     ("Port of Discharge / Déchargement", 48), ("Devise / Currency", 28), ("HS Code", 28)]:
        pdf.cell(w, 4.5, label, align="C")
    pdf.ln(4.5)

    pdf.set_x(10)
    pdf.set_font("Arial", "B", 8.5)
    pdf.set_text_color(30, 41, 59)
    pdf.cell(38, 5.5, incoterm, align="C")
    pdf.cell(48, 5.5, port_depart, align="C")
    pdf.cell(48, 5.5, port_arrivee if port_arrivee else "TBD", align="C")
    pdf.cell(28, 5.5, devise, align="C")
    pdf.cell(28, 5.5, hs_code, align="C")
    pdf.ln(7)

    # Ligne 2 : Poids, emballage, colis
    pdf.set_x(10)
    pdf.set_font("Arial", "B", 7.3)
    pdf.set_text_color(100, 116, 139)
    for label, w in [("Gross Weight / Poids Brut", 38), ("Net Weight / Poids Net", 48),
                     ("Packaging / Emballage", 48), ("No. of Packages / Nb Colis", 28), ("", 28)]:
        pdf.cell(w, 4.5, label, align="C")
    pdf.ln(4.5)

    pdf.set_x(10)
    pdf.set_font("Arial", "B", 8.5)
    pdf.set_text_color(30, 41, 59)
    poids_brut_txt = f"{poids_brut:,.2f} kg" if poids_brut else f"{qte:,.2f} kg"
    poids_net_txt = f"{poids_net:,.2f} kg" if poids_net else f"{qte:,.2f} kg"
    pdf.cell(38, 5.5, poids_brut_txt, align="C")
    pdf.cell(48, 5.5, poids_net_txt, align="C")
    pdf.cell(48, 5.5, conditionnement, align="C")
    pdf.cell(28, 5.5, str(nb_colis) if nb_colis > 0 else "-", align="C")
    pdf.cell(28, 5.5, "", align="C")
    pdf.ln(9)

    # ------------------------------------------------------------------
    # BLOC 4 — TABLEAU DES MARCHANDISES
    # ------------------------------------------------------------------
    pdf.set_font("Arial", "B", 9.5)
    pdf.set_fill_color(15, 23, 42)
    pdf.set_text_color(255, 255, 255)
    pdf.set_draw_color(15, 23, 42)

    col_desc, col_qty, col_pu, col_total = 70, 30, 45, 45

    pdf.cell(col_desc, 9, " Description of Goods", border=1, fill=True)
    pdf.cell(col_qty, 9, "Qty (kg)", border=1, align="C", fill=True)
    pdf.cell(col_pu, 9, f"Unit Price ({devise})", border=1, align="C", fill=True)
    pdf.cell(col_total, 9, f"Total ({devise})", border=1, align="C", fill=True)
    pdf.ln()

    pdf.set_font("Arial", "", 9.5)
    pdf.set_text_color(30, 41, 59)

    desc_marchandise = " Cacao (Fèves / Cocoa Beans)"
    if numero_lot:
        desc_marchandise += f"\n Lot n° {numero_lot}"

    y_row = pdf.get_y()
    pdf.multi_cell(col_desc, 11 if numero_lot else 11, desc_marchandise, border="LR")
    y_after_desc = pdf.get_y()
    row_h = y_after_desc - y_row

    pdf.set_xy(10 + col_desc, y_row)
    pdf.cell(col_qty, row_h, f"{qte:,.2f}", border="LR", align="C")
    pdf.cell(col_pu, row_h, f"{pu:,.2f}", border="LR", align="C")
    pdf.cell(col_total, row_h, f"{total:,.2f}", border="LR", align="R")
    pdf.set_y(y_after_desc)

    pdf.cell(col_desc + col_qty + col_pu + col_total, 0, "", border="T", ln=1)

    # ------------------------------------------------------------------
    # BLOC 5 — TOTAL (aligné sur la grille du tableau ci-dessus)
    # ------------------------------------------------------------------
    pdf.ln(4)
    pdf.set_x(10 + col_desc + col_qty)
    pdf.set_font("Arial", "B", 11)
    pdf.set_fill_color(241, 245, 249)
    pdf.set_draw_color(203, 213, 225)
    pdf.cell(col_pu, 9, "TOTAL DUE", border=1, fill=True, align="C")
    pdf.cell(col_total, 9, f"{total:,.2f} {devise}", border=1, align="R", fill=True)
    pdf.ln(11)

    pdf.set_x(10)
    pdf.set_font("Arial", "B", 8.5)
    pdf.cell(0, 4.5, "Arrêtée à la somme de / Amount in words :", ln=1)
    pdf.set_x(10)
    pdf.set_font("Arial", "I", 9.5)

    try:
        from num2words import num2words
        nom_devise = "Francs CFA" if devise == "XAF" else devise
        montant_lettres = f"{num2words(int(total), lang='fr').capitalize()} {nom_devise}."
    except Exception:
        montant_lettres = "_" * 90

    pdf.multi_cell(190, 5, montant_lettres)
    pdf.ln(4)

    # ------------------------------------------------------------------
    # BLOC 6 — CONDITIONS & COORDONNÉES BANCAIRES
    # ------------------------------------------------------------------
    pdf.set_x(10)
    pdf.set_font("Arial", "B", 9)
    pdf.set_fill_color(248, 250, 252)
    pdf.set_draw_color(203, 213, 225)
    pdf.cell(190, 6.5, " Conditions de Paiement & Coordonnées Bancaires", border="LTR", fill=True, ln=1)

    pdf.set_font("Arial", "", 8.5)
    pdf.set_x(10)
    pdf.cell(190, 5.2, f"  Termes de paiement : {condition_paiement}", border="LR", ln=1)
    pdf.set_x(10)
    pdf.cell(190, 5.2, f"  Banque / Bank : {banque_nom}", border="LR", ln=1)
    pdf.set_x(10)
    pdf.cell(190, 5.2, f"  Numéro de compte / Account Number : {banque_numero_compte}", border="LR", ln=1)
    pdf.set_x(10)
    pdf.cell(190, 5.2, f"  Code SWIFT / BIC : {banque_swift}   |   IBAN : {banque_iban}", border="LR", ln=1)
    pdf.set_x(10)
    pdf.cell(190, 5.2, "  Nom du compte / Account Name : FRIENDS CAMEROON COMMODITIES", border="LBR", ln=1)

    pdf.ln(6)

    # ------------------------------------------------------------------
    # BLOC 7 — MENTION LÉGALE + SIGNATURE (compact, reste sur la page 1)
    # ------------------------------------------------------------------
    pdf.set_x(10)
    pdf.set_font("Arial", "I", 7.5)
    pdf.set_text_color(100, 116, 139)
    pdf.multi_cell(
        190, 3.8,
        "Nous certifions que les informations contenues dans cette facture sont exactes et "
        "que les marchandises décrites ci-dessus sont d'origine Cameroun, sauf indication contraire.\n"
        "We certify that the information on this invoice is true and correct and that the goods "
        "described above originate from Cameroon unless otherwise stated.",
    )
    pdf.ln(4)

    y_signatures = pdf.get_y()
    pdf.set_x(110)
    pdf.set_font("Arial", "B", 9.5)
    pdf.set_text_color(30, 41, 59)
    pdf.multi_cell(
        90, 4.6,
        "Pour la Direction,\nFRIENDS CAMEROON COMMODITIES\n\n\n\n___________________________\nVisa & Cachet de la Direction",
        align="C",
    )

    if cachet_blob:
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp_file:
                tmp_file.write(cachet_blob)
                tmp_path = tmp_file.name
            pdf.image(tmp_path, x=122.5, y=y_signatures + 10, w=60)
            os.remove(tmp_path)
        except Exception as e:
            print(f"Erreur lors de l'insertion du cachet : {e}")

    filename = f"Commercial_Invoice_{id_doc}.pdf"
    pdf.output(filename)

    return filename

def calculer_refractions_avec_coeff(
    poids_net,
    humidite,
    taux_debris,
    taux_etrangers,
    taux_plates,
    taux_mdc,
    seuils=None,
    refaction_humidite_pct=0.72   # valeur fixe en % du poids net, si excédent
):
    """
    Calcule les réfactions :
      - Humidité : si excédent > 0, on déduit un pourcentage fixe (par défaut 0.72%)
      - Autres : on déduit proportionnellement à l'excédent (en %)
    """
    if seuils is None:
        seuils = {
            'humidite': 8.0,
            'debris': 1.5,
            'etrangers': 0.75,
            'plates': 1.5,
            'mdc': 3.0
        }

    # 1. Calcul des excédents (en points de pourcentage)
    exces = {
        'humidite': max(0, humidite - seuils['humidite']),
        'debris': max(0, taux_debris - seuils['debris']),
        'etrangers': max(0, taux_etrangers - seuils['etrangers']),
        'plates': max(0, taux_plates - seuils['plates']),
        'mdc': max(0, taux_mdc - seuils['mdc'])
    }

    # 2. Réfaction en poids pour chaque catégorie
    ref_par_cat = {}
    total_ref = 0.0

    for cat, ex in exces.items():
        if ex > 0:
            if cat == 'humidite':
                # Réfaction fixe : poids_net * 0.72 / 100
                ref = poids_net * refaction_humidite_pct / 100.0
            else:
                # Réfaction proportionnelle à l'excédent
                ref = poids_net * ex / 100.0
            ref_par_cat[cat] = ref
            total_ref += ref

    poids_net_paye = max(0.0, poids_net - total_ref)

    return {
        'excès': exces,
        'réfactions_détaillées': ref_par_cat,
        'total_réfaction': total_ref,
        'poids_net_payable': poids_net_paye,
        'taux_réfaction_pct': (total_ref / poids_net * 100) if poids_net > 0 else 0,
    }
    
def enregistrer_analyse_et_sync_achat(conn, id_achat, humidite, moisies, ardoises,
                                      mitees, germees, violettes, white_spots, 
                                      poids_net, taux_debris, taux_etrangers,
                                      taux_plates, taux_mdc):
    """
    Insère les résultats d’analyse et met à jour la table achats
    avec le poids net payable calculé à partir des réfactions.
    """
    cursor = conn.cursor()

    # 1. Insertion / mise à jour complète dans analyses_qualite
    sql_analyse = """
    INSERT INTO analyses_qualite (
        id_achat, humidite, feves_moisies, feves_ardoisees,
        feves_mitees, feves_germees, feves_violettes_c1,
        white_spots_c1, autres_defauts
    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    ON CONFLICT (id_achat) DO UPDATE SET
        humidite = EXCLUDED.humidite,
        feves_moisies = EXCLUDED.feves_moisies,
        feves_ardoisees = EXCLUDED.feves_ardoisees,
        feves_mitees = EXCLUDED.feves_mitees,
        feves_germees = EXCLUDED.feves_germees,
        feves_violettes_c1 = EXCLUDED.feves_violettes_c1,
        white_spots_c1 = EXCLUDED.white_spots_c1
    """
    cursor.execute(sql_analyse, (
        id_achat, humidite, moisies, ardoises,
        mitees, germees, violettes, white_spots
    ))

    # 2. Calcul des réfactions (uniquement sur les critères retenus)
    #    On suppose que taux_debris, taux_etrangers, taux_plates, taux_mdc sont disponibles
    ref_result = calculer_refractions_avec_coeff(
        poids_net=poids_net,
        humidite=humidite,
        taux_debris=taux_debris,
        taux_etrangers=taux_etrangers,
        taux_plates=taux_plates,
        taux_mdc=taux_mdc)
    poids_net_paye = ref_result['poids_net_payable']
    total_ref = ref_result['total_réfaction']

    # 3. Mise à jour de la table achats
    sql_achat = """
        UPDATE achats 
        SET poids_net = %s, deductions = %s 
        WHERE id = %s
    """
    cursor.execute(sql_achat, (poids_net_paye, total_ref, id_achat))

    conn.commit()
    return ref_result  # optionnel : pour réutilisation

def generer_bon_paiement_pdf(
    data_paiement, type_document=None, signataire=("DG", "DGD"), cachet_blob=None
):
    """Génère un PDF professionnel et personnalisé selon le contexte.

    type_document peut valoir :
    - 'bon_paiement'       : Se concentre uniquement sur l'acompte décaissé ce
    jour.
    - 'engagement_dette'   : Met en évidence le Net, les déductions et le RESTE
    À PAYER.
    - 'reglement_dette'    : Utilisé pour le remboursement ultérieur d'une
    dette.
    """
    pdf = BonPaiementPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=30)
    # 1. LOGO DE L'ENTREPRISE
    try:
        pdf.image("Logo-FCC.png", x=10, y=5, w=60)
    except FileNotFoundError:
        pass

    pdf.set_y(35)
    
    # --- DÉTERMINATION DU TYPE DE DOCUMENT ---
    # Rétrocompatibilité avec l'ancien système de flags
    if type_document == "bon_caisse":
        type_document = "bon_paiement"
    if not type_document:
        is_reliquat = data_paiement.get(
            "type_bon"
        ) == "reliquat" or data_paiement.get("is_reliquat", False)
        type_document = "reglement_dette" if is_reliquat else "bon_paiement"

    # --- ENRICHISSEMENT AUTOMATIQUE DES DONNÉES DEPUIS LA BD ---
    fournisseur_nom = data_paiement.get("fournisseur", "")
    num_lot = data_paiement.get("num_lot", "______")
    num_contrat = data_paiement.get("num_contrat", "")
    num_bon = data_paiement.get("num_paiement", "______")

    # Gestion sécurisée de la date
    if "date" in data_paiement and data_paiement["date"]:
        date_bon = data_paiement["date"]
    else:
        date_bon = datetime.now().strftime("%d/%m/%Y")

    fournisseur_info = {
        "nom": fournisseur_nom,
        "telephone": "N/A",
        "ville": "N/A",
        "rccm": "N/A",
        "adresse": "N/A",
        "nui": "N/A",
        "compte": data_paiement.get("num_compte", "N/A"),
    }

    # Récupération automatique du fournisseur en base (CORRIGÉ AVEC fetch_one)
    if fournisseur_nom:
        try:
            res = fetch_one(
                """
                SELECT nom, telephone, ville, Rccm, adresse, numero_de_compte, nui 
                FROM fournisseurs 
                WHERE nom = %s
            """,
                (fournisseur_nom,),
            )
            if res:
                fournisseur_info["nom"] = res[0] or fournisseur_nom
                fournisseur_info["telephone"] = res[1] or "N/A"
                fournisseur_info["ville"] = res[2] or "N/A"
                fournisseur_info["rccm"] = res[3] or "N/A"
                fournisseur_info["adresse"] = res[4] or "N/A"
                fournisseur_info["compte"] = (
                    data_paiement.get("num_compte") or res[5] or "N/A"
                )
                fournisseur_info["nui"] = res[6] or "N/A"
        except Exception as e:
            logging.error(f"Erreur recup fournisseur PDF: {e}")

    # Récupération de l'achat (CORRIGÉ AVEC fetch_one)
    if num_lot and num_lot != "______":
        try:
            row = fetch_one(
                """
                SELECT quantite_kg, prix_unitaire, total, montant_avance, poids_net, numero_contrat, deductions, libelle_deductions
                FROM achats 
                WHERE numero_de_lot = %s
            """,
                (num_lot,),
            )
            if row:
                if "quantite_kg" not in data_paiement or not data_paiement.get("quantite_kg"):
                    data_paiement["quantite_kg"] = row[0]
                if "prix_unitaire" not in data_paiement or not data_paiement.get("prix_unitaire"):
                    data_paiement["prix_unitaire"] = row[1]
                if "total" not in data_paiement or not data_paiement.get("total"):
                    data_paiement["total"] = row[2]

                # CORRECTION : On récupère l'avance peu importe le type de document si non spécifié
                if not any(data_paiement.get(k) for k in ["versement", "montant", "montant_paye", "montant_verse"]):
                    data_paiement["versement"] = row[3] if row[3] is not None else 0.0

                if "poids_net" not in data_paiement or not data_paiement.get("poids_net"):
                    data_paiement["poids_net"] = row[4]
                if not num_contrat or num_contrat in ["______", "N/A", ""]:
                    num_contrat = row[5] or "______"
                if "deductions" not in data_paiement:
                    data_paiement["deductions"] = row[6] if row[6] else 0.0
                if "libelle_deductions" not in data_paiement:
                    data_paiement["libelle_deductions"] = row[7] if row[7] else ""
        except Exception as e:
            logging.error(f"Erreur recup achat PDF: {e}")


    # Variables financières robustes (gestion de plusieurs clés possibles)
    pu = float(data_paiement.get("prix_unitaire", data_paiement.get("pu", 0)))
    qte = float(data_paiement.get("quantite_kg", data_paiement.get("qte", 0)))
    valeur_brute = pu * qte
    
    # Recherche élargie du versement
    versement = float(
        data_paiement.get("versement") or 
        data_paiement.get("montant") or 
        data_paiement.get("montant_paye") or 
        data_paiement.get("montant_verse") or 
        0.0
    )
    if versement == 0.0 and 'valeurbrute' in locals() and valeur_brute > 0:
        versement = valeur_brute
    
    poids_net = data_paiement.get("poids_net", f"{qte:,.2f}")

    deductions = float(data_paiement.get("deductions", 0.0))
    libelle_deductions = data_paiement.get(
        "libelle_deductions", "Déductions (Transport/Avances)"
    )
    if not libelle_deductions:
        libelle_deductions = "Déductions (Transport/Avances)"

    # --- DÉFINITIONS DU TITRE SELON LE MODE ---
    titres = {
        "bon_paiement": "BON DE PAIEMENT (ACOMPTE)",
        "bon_caisse": "BON DE PAIEMENT (ACOMPTE)",
        "engagement_dette": "ENGAGEMENT DE REGLEMENT (RESTE A PAYER)",
        "reglement_dette": "REÇU DE REGLEMENT DE DETTE",
    }
    titre_document = titres.get(type_document, "BON DE PAIEMENT")

    # 2. EN-TÊTE : DEUX COLONNES CÔTE À CÔTE
    y_top_header = pdf.get_y()

    # --- À GAUCHE : RÉFÉRENCES ---
    pdf.set_xy(10, y_top_header)
    _set_font_safely(pdf, "B", 13)
    pdf.set_text_color(30, 41, 59)
    pdf.cell(90, 8, _clean_text(titre_document), ln=1)

    curr_y_gauche = y_top_header + 10
    references = [
        ("Numéro :", num_bon),
        ("Date :", date_bon),
        ("N° Contrat :", num_contrat),
        ("N° Lot :", num_lot),
    ]
    for label, val in references:
        pdf.set_xy(10, curr_y_gauche)
        _set_font_safely(pdf, "B", 9.5)
        pdf.set_text_color(100, 116, 139)
        pdf.cell(25, 5.5, _clean_text(label))
        _set_font_safely(pdf, "", 9.5)
        pdf.set_text_color(30, 41, 59)
        pdf.cell(65, 5.5, _clean_text(f"{val}"), ln=1)
        curr_y_gauche += 5.5

    # --- À DROITE : INFOS DU FOURNISSEUR ---
    x_bloc = 120
    largeur_label, largeur_valeur = 22, 53
    largeur_totale = largeur_label + largeur_valeur

    pdf.set_xy(x_bloc, y_top_header)
    pdf.set_fill_color(245, 245, 245)
    pdf.set_draw_color(180, 180, 180)
    _set_font_safely(pdf, "B", 9)
    pdf.cell(
        largeur_totale,
        4,
        _clean_text(" INFORMATIONS DU FOURNISSEUR"),
        border=1,
        ln=1,
        fill=True,
    )

    infos_f = [
        ("Nom :", fournisseur_info["nom"]),
        ("Tél :", fournisseur_info["telephone"]),
        ("Ville :", fournisseur_info["ville"]),
        ("RCCM :", fournisseur_info["rccm"]),
        ("Adresse :", fournisseur_info["adresse"]),
        ("N° Compte :", fournisseur_info["compte"]),
        ("NUI :", fournisseur_info["nui"]),
    ]
    curr_y_droite = y_top_header + 4
    for label, val in infos_f:
        pdf.set_xy(x_bloc, curr_y_droite)
        _set_font_safely(pdf, "B", 8.5)
        pdf.cell(largeur_label, 4.5, _clean_text(f" {label}"), border="LTB")
        _set_font_safely(pdf, "", 8.5)
        pdf.cell(largeur_valeur, 4.5, _clean_text(f" {val}"), border="RTB", ln=1)
        curr_y_droite += 4.5

    pdf.set_y(max(curr_y_gauche, curr_y_droite) + 6)

    # 3. TABLEAU 1 : DÉTAILS DE LA MARCHANDISE
    #    ⚠️ CAS SPÉCIAL : PRÉFINANCEMENT (pas de lot de cacao, pas de quantité)
    is_prefinancement = (
        (num_lot and "PREFINANCEMENT" in str(num_lot).upper())
        or str(num_bon).startswith("PAY-PREF-")
    )

    _set_font_safely(pdf, "B", 10)
    pdf.set_fill_color(230, 245, 230)
    pdf.set_draw_color(120, 120, 120)

    if is_prefinancement:
        # ---- Tableau adapté au préfinancement ----
        pdf.cell(110, 8, " DESIGNATION DE L'AVANCE", border=1, fill=True, align="L")
        pdf.cell(70, 8, "MONTANT (FCFA)", border=1, fill=True, align="C")
        pdf.ln()
    
        _set_font_safely(pdf, "", 10)
        pdf.cell(110, 8, _clean_text(" Avance financière sur contrat fournisseur"),
                 border=1, align="L")
        pdf.cell(70, 8, f"{float(data_paiement.get('total', 0)):,.0f}",
                 border=1, ln=1, align="C")
    
        # Ligne contrat lié
        if num_contrat and num_contrat not in ("______", "N/A", ""):
            _set_font_safely(pdf, "I", 9)
            pdf.set_fill_color(245, 245, 245)
            pdf.cell(180, 7, _clean_text(f" Contrat lié : {num_contrat}"),
                     border=1, fill=True, ln=1)
    
        # Ligne observations
        obs = data_paiement.get("observations") or ""
        if obs:
            _set_font_safely(pdf, "I", 8)
            pdf.multi_cell(180, 5, _clean_text(f" Observations : {obs}"), border=1, align="L")
    
        pdf.ln(3)
    
    else:
        # ---- Tableau classique (achat de cacao) ----
        pdf.cell(70, 8, " DESIGNATION", border=1, fill=True, align="L")
        pdf.cell(40, 8, "PRIX / KG", border=1, fill=True, align="C")
        pdf.cell(40, 8, "QUANTITE", border=1, fill=True, align="C")
        pdf.cell(40, 8, "MONTANT BRUT", border=1, fill=True, align="C")
        pdf.ln()
    
        _set_font_safely(pdf, "", 10)
        prefix_desig = (
            "Règlement Reliquat -"
            if type_document == "reglement_dette"
            else "Achat Cacao -"
        )
        designation_text = f" {prefix_desig} Lot N° {num_lot}"
        pdf.cell(70, 8, _clean_text(designation_text), border=1, align="L")
        pdf.cell(40, 8, f"{pu:,.0f} FCFA", border=1, align="C")
        pdf.cell(40, 8, f"{qte:,.2f} kg", border=1, align="C")
        pdf.cell(40, 8, f"{valeur_brute:,.0f} FCFA", border=1, ln=1, align="C")
    
        # SOUS-TOTAL (uniquement pour les achats)
        pdf.set_fill_color(245, 245, 245)
        _set_font_safely(pdf, "B", 10)
        pdf.cell(150, 7, "POIDS NET : ", border=1, fill=True, align="R")
        pdf.cell(40, 7, f"{poids_net} kg ", border=1, ln=1, fill=True, align="R")
        pdf.cell(150, 7, "VALEUR DU LOT BRUT : ", border=1, fill=True, align="R")
        pdf.cell(40, 7, f"{valeur_brute:,.0f} FCFA ", border=1, ln=1, fill=True, align="R")
    
    
    
    pdf.ln(5)

    # 4. TABLEAU 2 : SITUATION FINANCIÈRE PERSONNALISÉE
    #    ⚠️ Détection : préfinancement = pas de lot de cacao, juste une avance
    is_prefinancement = (
        (num_lot and "PREFINANCEMENT" in str(num_lot).upper())
        or (num_lot and "PRÉFINANCEMENT" in str(num_lot).upper())
        or str(num_bon).startswith("PAY-PREF-")
    )

    _set_font_safely(pdf, "B", 11)
    pdf.cell(0, 6, _clean_text("SITUATION COMPTABLE ET RÈGLEMENT"), ln=1)
    pdf.ln(2)

    pdf.set_fill_color(230, 240, 250)
    _set_font_safely(pdf, "B", 10)
    pdf.cell(110, 8, " Flux Financier", border=1, fill=True, align="L")
    pdf.cell(40, 8, "Proportion (%)", border=1, fill=True, align="C")
    pdf.cell(40, 8, "Montant (FCFA)", border=1, ln=1, fill=True, align="C")

    montant_cible_lettres = 0

    # ==================== CAS 1 : BON DE PAIEMENT (ACOMPTE SEUL) ====================
    if type_document == "bon_paiement" or type_document == "bon_caisse":

        if is_prefinancement:
            # ---------- Branche PRÉFINANCEMENT : pas de cacao, juste une avance ----------
            montant_avance = float(data_paiement.get("total", 0) or 0)

            _set_font_safely(pdf, "", 10)
            pdf.cell(110, 7, " Montant de l'avance accordée", border=1, align="L")
            pdf.cell(40, 7, "100.0 %", border=1, align="C")
            pdf.cell(40, 7, f"{montant_avance:,.0f} ", border=1, ln=1, align="R")

            pdf.set_fill_color(230, 245, 230)
            _set_font_safely(pdf, "B", 10)
            pdf.cell(110, 8, " AVANCE À VERSER AU FOURNISSEUR", border=1, fill=True, align="L")
            pdf.cell(40, 8, "100.0 %", border=1, fill=True, align="C")
            pdf.cell(40, 8, f"{montant_avance:,.0f} ", border=1, ln=1, fill=True, align="R")

            montant_cible_lettres = montant_avance

        else:
            # ---------- Branche ACHAT CLASSIQUE (comportement d'origine) ----------
            _set_font_safely(pdf, "", 10)
            pdf.cell(110, 7, " Valeur Totale Cacao (Brut)", border=1, align="L")
            pdf.cell(40, 7, "100.0 %", border=1, align="C")
            pdf.cell(40, 7, f"{valeur_brute:,.0f} ", border=1, ln=1, align="R")

            base_calcul = valeur_brute
            if deductions > 0:
                pct_deduct = (deductions / valeur_brute * 100) if valeur_brute > 0 else 0.0
                pdf.set_fill_color(253, 244, 245)
                _set_font_safely(pdf, "I", 10)
                pdf.cell(110, 7, f" - {libelle_deductions} (Déduction)", border=1, fill=True, align="L")
                pdf.cell(40, 7, f"-{pct_deduct:.1f} %", border=1, fill=True, align="C")
                pdf.cell(40, 7, f"-{deductions:,.0f} ", border=1, ln=1, fill=True, align="R")
                base_calcul = valeur_brute - deductions

            pct_avance = (versement / base_calcul * 100) if base_calcul > 0 else 0.0
            pdf.set_fill_color(230, 245, 230)
            _set_font_safely(pdf, "B", 10)
            pdf.cell(110, 8, " ACOMPTE VERSÉ CE JOUR (CASH)", border=1, fill=True, align="L")
            pdf.cell(40, 8, f"{pct_avance:.1f} %", border=1, fill=True, align="C")
            pdf.cell(40, 8, f"{versement:,.0f} ", border=1, ln=1, fill=True, align="R")

            montant_cible_lettres = versement

    # ==================== CAS 2 : ENGAGEMENT DE RÈGLEMENT (RESTE A PAYER) ====================
    elif type_document == "engagement_dette":
        _set_font_safely(pdf, "", 10)
        pdf.cell(110, 7, " Valeur Totale Cacao (Brut)", border=1, align="L")
        pdf.cell(40, 7, "100.0 %", border=1, align="C")
        pdf.cell(40, 7, f"{valeur_brute:,.0f} ", border=1, ln=1, align="R")

        net_a_payer = valeur_brute
        if deductions > 0:
            pct_deduct = (
                (deductions / valeur_brute * 100) if valeur_brute > 0 else 0.0
            )
            pdf.set_fill_color(253, 244, 245)
            _set_font_safely(pdf, "I", 10)
            pdf.cell(
                110,
                7,
                f" - {libelle_deductions} (Déduction)",
                border=1,
                fill=True,
                align="L",
            )
            pdf.cell(
                40, 7, f"-{pct_deduct:.1f} %", border=1, fill=True, align="C"
            )
            pdf.cell(
                40, 7, f"-{deductions:,.0f} ", border=1, ln=1, fill=True, align="R"
            )
            net_a_payer = valeur_brute - deductions

        pdf.set_fill_color(245, 245, 245)
        _set_font_safely(pdf, "B", 10)
        pdf.cell(
            110, 7, " VALEUR NETTE COMPTABLE", border=1, fill=True, align="L"
        )
        pdf.cell(
            40,
            7,
            f"{(net_a_payer / valeur_brute * 100):.1f} %",
            border=1,
            fill=True,
            align="C",
        )
        pdf.cell(
            40, 7, f"{net_a_payer:,.0f} ", border=1, ln=1, fill=True, align="R"
        )

        pct_avance = (
            (versement / net_a_payer * 100) if net_a_payer > 0 else 0.0
        )
        _set_font_safely(pdf, "", 10)
        pdf.cell(
            110, 7, " - Acompte versé ce jour (Déduit)", border=1, align="L"
        )
        pdf.cell(40, 7, f"-{pct_avance:.1f} %", border=1, align="C")
        pdf.cell(40, 7, f"-{versement:,.0f} ", border=1, ln=1, align="R")

        reste_a_payer = net_a_payer - versement
        pct_reste = (
            (reste_a_payer / valeur_brute * 100) if valeur_brute > 0 else 0.0
        )
        pdf.set_fill_color(254, 243, 199)
        _set_font_safely(pdf, "B", 11)
        pdf.cell(
            110,
            9,
            " RESTE À PAYER (SOLDE DÛ AU FOURNISSEUR)",
            border=1,
            fill=True,
            align="L",
        )
        pdf.cell(40, 9, f"{pct_reste:.1f} %", border=1, fill=True, align="C")
        pdf.cell(
            40, 9, f"{reste_a_payer:,.0f} ", border=1, ln=1, fill=True, align="R"
        )

        montant_cible_lettres = reste_a_payer

    # ==================== CAS 3 : REÇU DE RÈGLEMENT DE DETTE (APUREMENT) ====================
    elif type_document == "reglement_dette":
        dette_initiale = float(data_paiement.get("dette_initiale", data_paiement.get("reste", 0.0)))
        montant_regle = float(data_paiement.get("montant_regle", data_paiement.get("montant", 0.0)))
        deductions = float(data_paiement.get("deductions", 0.0))
        libelle_deductions = data_paiement.get("libelle_deductions", "Déductions (Transport/Avances)")
    
    # Affichage de la dette initiale
        _set_font_safely(pdf, "", 10)
        pdf.cell(110, 7, " Dette Suspendue Initiale", border=1, align="L")
        pdf.cell(40, 7, "100.0 %", border=1, align="C")
        pdf.cell(40, 7, f"{dette_initiale:,.0f} ", border=1, ln=1, align="R")
    
        net_dette = dette_initiale
        if deductions > 0:
         pct_deduct = (deductions / dette_initiale * 100) if dette_initiale > 0 else 0.0
         pdf.set_fill_color(253, 244, 245)
         _set_font_safely(pdf, "I", 10)
         pdf.cell(110, 7, f" - {libelle_deductions} (Imputé sur reliquat)", border=1, fill=True, align="L")
         pdf.cell(40, 7, f"-{pct_deduct:.1f} %", border=1, fill=True, align="C")
         pdf.cell(40, 7, f"-{deductions:,.0f} ", border=1, ln=1, fill=True, align="R")
         net_dette = dette_initiale - deductions

        pct_versement = (montant_regle / net_dette * 100) if net_dette > 0 else 0.0
        pdf.set_fill_color(230, 245, 230)
        _set_font_safely(pdf, "B", 10)
        pdf.cell(110, 8, " VERSEMENT EFFECTUÉ CE JOUR", border=1, fill=True, align="L")
        pdf.cell(40, 8, f"{pct_versement:.1f} %", border=1, fill=True, align="C")
        pdf.cell(40, 8, f"{montant_regle:,.0f} ", border=1, ln=1, fill=True, align="R")
    
        nouveau_reste = net_dette - montant_regle
        pct_nouveau_reste = (nouveau_reste / dette_initiale * 100) if dette_initiale > 0 else 0.0
        pdf.set_fill_color(250, 240, 240)
        _set_font_safely(pdf, "B", 10)
        pdf.cell(110, 8, " NOUVEAU RESTE À PAYER (SOLDE FINAL)", border=1, fill=True, align="L")
        pdf.cell(40, 8, f"{pct_nouveau_reste:.1f} %", border=1, fill=True, align="C")
        pdf.cell(40, 8, f"{nouveau_reste:,.0f} ", border=1, ln=1, fill=True, align="R")
    
        montant_cible_lettres = montant_regle

    pdf.ln(6)

    # 5. ZONE DE TEXTE (MONTANT EN LETTRES COMPLET ET PROPRE)
    _set_font_safely(pdf, "B", 10)

    if type_document == "engagement_dette":
        phrase_arrete = "Somme restant due arrêtée en toutes lettres : "
    else:
        phrase_arrete = "Montant décaissé arrêté en toutes lettres : "

    pdf.write(6, _clean_text(phrase_arrete))
    _set_font_safely(pdf, "I", 10)

    try:
        from num2words import num2words

        montant_lettres = f"{num2words(int(montant_cible_lettres), lang='fr').capitalize()} FCFA"
    except ImportError:
        montant_lettres = "__________________________________________________"

    pdf.write(6, _clean_text(f"{montant_lettres}\n"))

    _set_font_safely(pdf, "B", 10)
    pdf.write(6, _clean_text("Mode de règlement : "))
    _set_font_safely(pdf, "", 10)
    mode_regl = data_paiement.get(
        "mode_reglement", "Espèces / Virement Bancaire"
    )
    pdf.write(6, _clean_text(f"{mode_regl}\n"))
    pdf.ln(5)

    # 6. BLOC DE SIGNATURES ADAPTÉ
    if pdf.get_y() > 220:
        pdf.add_page()

    _set_font_safely(pdf, "B", 10)
    y_signatures = pdf.get_y()


    # Signature droite (Fournisseur / Direction)
    pdf.set_y(y_signatures)
    pdf.set_x(110)

    if type_document == "engagement_dette":
        pdf.multi_cell(
            90,
            5,
            "Le Fournisseur,\n(Lu et Approuvé pour accord du"
            " Solde)\n\n\n\n\n___________________________\nNom, Signature &"
            " Date",
            align="C",
        )
    else:
        titre_signataire = (
            signataire
            if "signataire" in locals() and signataire
            else ("DG", "DGD")
        )
        pdf.multi_cell(
            90,
            5,
            f"Pour la Direction Générale,\n{titre_signataire}\n\n\n\n\n___________________________\nNom"
            " & Signature / Visa",
            align="C",
        )

        # Insertion dynamique du cachet
        cachet_blob = data_paiement.get("fichier_cachet") or cachet_blob
        if "cachet_blob" in locals() and cachet_blob:
            try:
                with tempfile.NamedTemporaryFile(
                    delete=False, suffix=".png"
                ) as tmp_file:
                    tmp_file.write(cachet_blob)
                    tmp_path = tmp_file.name

                pdf.image(tmp_path, x=130.5, y=y_signatures + 12, w=65)
                os.remove(tmp_path)
            except Exception as e:
                print(f"Erreur lors du placement du cachet dans le PDF : {e}")

    
    noms_fichiers = {
        "bon_paiement": f"Bon_Acompte_{num_bon}.pdf",
        "engagement_dette": f"Engagement_Solde_{num_bon}.pdf",
        "reglement_dette": f"Recu_Reglement_Dette_{num_bon}.pdf",
    }
    filename = noms_fichiers.get(type_document, f"Document_{num_bon}.pdf")
    pdf.output(filename)

    # --- AJOUT POUR CORRIGER L'APERÇU ---
    # On lit le fichier généré pour extraire les bytes
    with open(filename, "rb") as f:
        pdf_bytes = f.read()

    # On retourne un tuple contenant le nom ET le binaire
    return filename, pdf_bytes

import os
import tempfile
import qrcode
# Assurez-vous d'avoir importé _clean_text et ContratPDF dans votre fichier

def generer_contrat_pdf(
    data_contrat,
    type_document="contrat",
    signataire=("DG", "DGD"),
    cachet_blob=None,
):
    pdf = ContratPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=30)

    # 1. LOGO FCC (Haut Gauche)
    try:
        pdf.image("Logo-FCC.png", x=10, y=5, w=65)
    except FileNotFoundError:
        pass

    # 2. QR CODE D'AUTHENTICITÉ (Haut Droite - Si disponible)
    code_verif = data_contrat.get("code_verification") or data_contrat.get("code_verif")
    if code_verif:
        try:
            # Génération du QR code en image temporaire
            qr_data = f"Ref: {data_contrat.get('num', '')} | Code: {code_verif}"
            qr = qrcode.QRCode(box_size=4, border=1)
            qr.add_data(qr_data)
            qr.make(fit=True)
            qr_img = qr.make_image(fill_color="black", back_color="white")
            with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp_qr:
                qr_img.save(tmp_qr.name)
                tmp_qr_path = tmp_qr.name
            # Affichage du QR code (Coin supérieur droit : x=165, y=8, largeur=28mm)
            pdf.image(tmp_qr_path, x=165, y=8, w=28)
            # Mention du code sous le QR Code
            pdf.set_xy(155, 37)
            pdf.set_font("Times", "B", 8)
            pdf.cell(48, 4, _clean_text(f"Code : {code_verif}"), align="C")
            os.remove(tmp_qr_path)
        except Exception as e:
            print(f"Erreur d'insertion du QR Code : {e}")

    # 3. EN-TÊTE DU CONTRAT
    pdf.set_y(38)
    pdf.set_font("Times", "B", 14)
    pdf.cell(
        0,
        8,
        "CONTRAT D'ACHAT CACAO / PURCHASE CONTRACT FOR COCOA",
        ln=1,
        align="C",
    )
    pdf.set_font("Times", "B", 12)
    pdf.cell(
        0,
        8,
        _clean_text(
            f"N° {data_contrat.get('num', '______')} | Date :"
            f" {data_contrat.get('date', '______')}"
        ),
        ln=1,
        align="C",
    )
    pdf.ln(4)
    pdf.set_draw_color(150, 150, 150)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(6)

    # 4. INFORMATIONS FOURNISSEUR & CONTRAT
    pdf.set_font("Times", "B", 12)
    pdf.cell(0, 6, "CONDITIONS ET TERMES DU CONTRAT", ln=1)
    pdf.ln(3)
    infos = [
        ("Nom du fournisseur", data_contrat.get("fournisseur", "")),
        (
            "Téléphone & Adresse",
            f"{data_contrat.get('telephone', 'N/A')} |"
            f" {data_contrat.get('ville', '')} - {data_contrat.get('adresse', '')}",
        ),
        (
            "NUI / RCCM",
            f"{data_contrat.get('nui', 'N/A')} /"
            f" {data_contrat.get('rccm', 'N/A')}",
        ),
        (
            "Compte Bancaire",
            data_contrat.get("compte") or data_contrat.get("numero_de_compte") or "N/A",
        ),
        ("Lieu de livraison", data_contrat.get("lieu", "")),
        ("Quantite", f"{data_contrat.get('qte', '')} kg"),
        ("Prix au kg", f"{data_contrat.get('pu', '')} FCFA"),
        ("Delai de livraison", data_contrat.get("delai", "")),
        ("Provenance", data_contrat.get("provenance", "")),
        (
            "Termes de Paiement",
            data_contrat.get("termes_de_paiement", data_contrat.get("termes", "")),
        ),
    ]
    for label, valeur in infos:
        pdf.set_font("Times", "B", 10)
        pdf.cell(40, 6, _clean_text(label), ln=0)
        pdf.set_font("Times", "", 10)
        pdf.cell(0, 6, _clean_text(f": {valeur}"), ln=1)
    pdf.ln(6)

    # 5. SPÉCIFICATIONS DE QUALITÉ
    pdf.set_font("Times", "B", 11)
    pdf.set_fill_color(240, 240, 240)
    pdf.cell(60, 7, "Specifications de qualite", border=1, fill=True)
    pdf.cell(55, 7, "Normes / Seuils admis", border=1, ln=1, fill=True)
    pdf.set_font("Times", "", 10)
    specs = [
        ("Taux humidite max", "8% -REF(Si>8%) Volume brut/0,92"),
        ("Dechets", "1.5%"),
        ("Moisissures", "7%"),
        ("Ardoises", "7%"),
        ("Autres defauts", "2,5%"),
        ("Feves plates", "0,5%"),
        ("Matieres etrangeres", "0,5%"),
        ("Non fume", "Obligatoire"),
    ]
    for s, v in specs:
        pdf.cell(60, 6, _clean_text(s), border=1)
        pdf.cell(55, 6, _clean_text(v), border=1, ln=1)
    pdf.ln(6)

    # 6. CLAUSES ET CONDITIONS
    pdf.set_font("Times", "B", 11)
    pdf.cell(0, 6, "Clauses et Conditions Generales :", ln=1)
    pdf.ln(2)
    pdf.set_font("Times", "", 10)
    clauses = [
        (
            "1- La livraison est validee uniquement par le bordereau de l'usine"
            " a l'entree effective du produit en magasin. Ce bon detaille la"
            " qualite, la quantite et l'analyse du produit. Ce bordereau"
            " d'entree est etabli en presence du fournisseur, de maniere"
            " contradictoire et ne peut donc pas etre conteste par la suite."
        ),
        (
            "2- L'acheteur ne maintiendra pas le prix et les conditions du"
            " present contrat au-dela du delai de livraison maximum stipule"
            " dans le present contrat. Au-dela de ce delai de livraison,"
            " l'acheteur aura le droit de reviser le prix et les conditions du"
            " present contrat."
        ),
        (
            "3- Lorsque le fournisseur livre moins de cacao que la quantite"
            " specifiee sur le present contrat, et si le delai maximum est"
            " depasse, l'acheteur aura le droit de reviser le prix et les"
            " conditions du present contrat pour la quantite de cacao restante"
            " a livrer."
        ),
        (
            "4- Le fournisseur doit livrer 100% du cacao specifie dans le"
            " present contrat +/-3%."
        ),
        (
            "5- Le fournisseur s'engage a respecter tous les termes du"
            " contrat. Dans le cas contraire, il en sera tenu pleinement"
            " responsable."
        ),
        (
            "6- L'acheteur fournira au fournisseur un exemplaire du present"
            " contrat."
        ),
        (
            "7- Si le taux d'humidite depasse les 8%, une refraction sur le"
            " prix sera appliquee."
        ),
        (
            "8- Si les autres defauts sont superieurs aux specifications de"
            " qualite, une decote sera appliquee sur le prix. Cette decote est"
            " cumulative (Voir bareme de decote ci-dessous)."
        ),
        (
            "9- En cas de litige, seules les juridictions de Douala seront"
            " competentes."
        ),
        (
            "10- Les paiements seront effectués dans un compte bancaire que"
            " le fournisseur transmettra dans les (04 jours) ouvrables dès"
            " delivrance du bordereau de reception et d'analyse du produit."
        ),
    ]
    
    # =========================================================
    # 6. CLAUSES ET CONDITIONS
    # =========================================================
    
    for clause in clauses:
        texte_clause = _clean_text(clause)
    
        # FPDF gère automatiquement le passage à la page suivante
        # grâce à set_auto_page_break(auto=True, margin=30).
        pdf.multi_cell(
            0,
            5,
            texte_clause,
            align="J"
        )
        pdf.ln(2)
    
    pdf.set_font("Times", "B", 10)
    pdf.cell(0, 6, "Le signataire du present contrat declare :", ln=1)
    pdf.set_font("Times", "I", 10)
    pdf.multi_cell(
        0,
        5,
        _clean_text(
            "- Au moment du depot en magasin, il a la pleine propriete des"
            " produits, qu'ils sont libres et resteront libres de tout"
            " engagement."
        ),
        align="J",
    )
    pdf.ln(1)

    pdf.set_font("Times", "", 10)
    pdf.write(
        5,
        _clean_text(
            "- Il accepte irrevocablement le transfert de propriete de produit,"
            " au profit de "
        ),
    )
    pdf.set_font("Times", "B", 10)
    pdf.write(5, "FRIENDS CAMEROON COMMODITIES")
    pdf.set_font("Times", "", 10)
    pdf.write(5, _clean_text(", des son entree en magasin.\n"))
    pdf.write(
        5,
        _clean_text(
            "- Le signataire du present contrat accepte irrevocablement le"
            " transfert de propriete de produit au profit de "
        ),
    )
    pdf.set_font("Times", "B", 10)
    pdf.write(5, "FRIENDS CAMEROON COMMODITIES")
    pdf.set_font("Times", "", 10)
    pdf.write(5, ".\n")
    pdf.ln(2)

    pdf.set_font("Times", "", 10)
    pdf.multi_cell(
        0,
        5,
        _clean_text(
            "- Le prix du present contrat ne pourra en aucun cas etre modifie"
            " par le fournisseur quel que soit l'evolution du marche.\n-"
            " Le fournisseur comprend et accepte irrevocablement l'ensemble"
            " des conditions et termes du present contrat."
        ),
        align="J",
    )
    pdf.ln(6)

    pdf.set_font("Times", "BU", 11)
    pdf.cell(
        0, 6, "Bareme de decote sur prix pour ardoises et/ou moisis :", ln=1
    )
    pdf.ln(2)
    pdf.set_font("Times", "", 10)
    bareme = (
        "- De 10 a 12% = 10F ; Au-dela de 12%, le cacao est systematiquement"
        " rejete.\n- Si le fournisseur souhaite recuperer son cacao = frais de"
        " dechargement + analyses + rechargement = 20F/Kg Poids Net.\n- Ces"
        " tarifs sont fermes, definis et strictement non negociables."
    )
    pdf.multi_cell(0, 5, _clean_text(bareme), align="J")
    pdf.ln(10)

    # 7. ZONE DE SIGNATURE ET CACHETS
    if pdf.get_y() > 200:
        pdf.add_page()
    pdf.set_font("Times", "B", 10)
    y_signatures = pdf.get_y() + 8

    # ====== PARTIE ACHETEUR (GAUCHE) ======
    pdf.set_xy(10, y_signatures)
    pdf.multi_cell(
        90,
        5,
        _clean_text("Pour l'Acheteur,\nFRIENDS CAMEROON COMMODITIES"),
        align="C",
    )
    # Position du cachet juste sous le nom de la société
    y_cachet = pdf.get_y() + 3
    fichier_cachet = cachet_blob or data_contrat.get("fichier_cachet")
    hauteur_cachet = 0
    
    if fichier_cachet:
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp_file:
                tmp_file.write(fichier_cachet)
                tmp_path = tmp_file.name
            # Largeur 52 mm, centré sur la colonne (x = 10 + (90-52)/2 ≈ 29)
            pdf.image(tmp_path, x=29, y=y_cachet, w=52)
            os.remove(tmp_path)
            # Hauteur approximative du cachet (52 mm de large → ~28-32 mm de haut)
            hauteur_cachet = 30
        except Exception as e:
            print(f"Erreur cachet : {e}")

    # ====== PARTIE FOURNISSEUR (DROITE) ======
    pdf.set_xy(110, y_signatures)
    pdf.set_font("Times", "B", 10)
    nom_fournisseur = data_contrat.get("fournisseur", "Le Fournisseur")
    pdf.multi_cell(
        90,
        5,
        _clean_text(f"Pour le Fournisseur,\n{nom_fournisseur}"),
        align="C",
    )

    # CORRECTION 2 : ALIGNEMENT DYNAMIQUE IDENTIQUE
    # On calcule la ligne la plus basse requise (avec ou sans cachet) pour aligner les deux signatures au même niveau.
    y_ligne_commune = max(y_signatures + 15, y_cachet + hauteur_cachet + 2)

    # --- Ligne Acheteur (Gauche) ---
    pdf.set_xy(10, y_ligne_commune)
    pdf.set_font("Times", "B", 10)
    pdf.cell(90, 6, "___________________________", align="C", ln=1)
    pdf.set_x(10)
    pdf.set_font("Times", "", 8)
    pdf.cell(90, 4, "Nom, Signature & Cachet", align="C")

    # --- Ligne Fournisseur (Droite) ---
    pdf.set_xy(110, y_ligne_commune)
    pdf.set_font("Times", "B", 10)
    pdf.cell(90, 6, "___________________________", align="C", ln=1)
    pdf.set_x(110)
    pdf.set_font("Times", "", 8)
    pdf.cell(90, 4, "Nom & Signature", align="C")

    return bytes(pdf.output())

def regenerer_contrat(row_id):
    """Récupère un contrat par son ID en BDD et génère le fichier PDF avec son statut et son cachet."""
    query = """
        SELECT 
            c.numero_contrat, c.date_signature, f.nom AS fournisseur,
            c.lieu_livraison, c.quantite_prevue, c.prix_unitaire,
            c.delai_livraison, c.provenance, c.termes_de_paiement,
            c.statut, c.signataire,
            f.telephone, f.ville, f.adresse, f.Rccm, f.NUI, f.numero_de_compte
        FROM contrats c
        JOIN fournisseurs f ON c.id_fournisseur = f.id
        WHERE c.id = %s
    """
    # Remplacer cursor.execute par fetch_one
    data = fetch_one(query, (row_id,))
    if not data:
        return None

    statut = data[9] if data[9] else "EN_ATTENTE"
    signataire = data[10] if len(data) > 10 and data[10] else None

    fichier_cachet = None

    if statut == "VALIDE":
        if signataire:
            # Utiliser fetch_one
            res_cachet = fetch_one("""
                SELECT fichier_cachet
                FROM cachets_direction
                WHERE role_signataire = %s
                LIMIT 1
            """, (signataire,))
        else:
            # Utiliser fetch_one
            res_cachet = fetch_one("""
                SELECT fichier_cachet
                FROM cachets_direction
                WHERE role_signataire IN ('DG', 'DGD')
                LIMIT 1
            """)
        if res_cachet:
            fichier_cachet = res_cachet[0]

    data_pour_pdf = {
        "num": data[0],
        "date": data[1],
        "fournisseur": data[2],
        "lieu": data[3],
        "qte": data[4],
        "pu": data[5],
        "delai": data[6],
        "provenance": data[7],
        "termes_de_paiement": data[8],
        "statut": statut,
        "signataire": signataire,
        "fichier_cachet": fichier_cachet,
        "telephone": data[11] or "N/A",
        "ville": data[12] or "N/A",
        "adresse": data[13] or "N/A",
        "rccm": data[14] or "N/A",
        "nui": data[15] or "N/A",
        "compte": data[16] or "N/A"
    }

    try:
        return generer_contrat_pdf(data_pour_pdf)
    except Exception as e:
        logging.error(f"Erreur lors de la génération du contrat PDF : {e}")
        return None
    
def fmt_number(val, suffix="KG"):
    """Formate un nombre proprement avec séparateur de milliers."""
    try:
        return f"{float(val):,.2f} {suffix}".replace(",", " ").replace(".00", "")
    except (ValueError, TypeError):
        return f"{val} {suffix}".strip()

class BonReceptionPDF(FPDF):
    def __init__(self):
        super().__init__(orientation='L', unit='mm', format='A4')
        
    def footer(self):
        self.set_y(-45)
        if os.path.exists("Footer-FCC.png"):
            try:
                self.image("Footer-FCC.png", x=15, y=self.get_y(), w=200)
                return
            except Exception:
                pass
        _set_font_safely(self, "I", 8)
        self.set_text_color(148, 163, 184)
        self.cell(0, 10, _clean_text("Document généré automatiquement — Friends Cameroon Commodities"), align="C")

# ==========================================
# MODULE EMAIL — ALERTES CONTRATS
# ==========================================

def _email_config():
    """Lit la configuration email depuis les secrets Streamlit."""
    try:
        cfg = st.secrets.get("email", {})
        return {
            "provider":      cfg.get("provider", "brevo"),
            "brevo_api_key": cfg.get("brevo_api_key", ""),
            "sender":        cfg.get("sender_email", ""),
            "name":          cfg.get("sender_name", "ERP Friends Cameroon Commodities"),
            "recipients": [
                e.strip()
                for e in cfg.get("alert_recipients", "").split(",")
                if e.strip()
            ],
            "enabled": bool(cfg.get("alerts_enabled", False)),
        }
    except Exception as e:
        logging.error(f"Erreur config email : {e}")
        return {"enabled": False}


def envoyer_email_html(sujet: str, html_body: str, destinataires: list) -> tuple:
    """
    Envoie un email HTML via l'API Brevo (HTTPS, jamais bloqué par Streamlit Cloud).
    Retourne (succès: bool, message_erreur: str|None).
    """
    cfg = _email_config()
    if not cfg.get("enabled"):
        return False, "L'envoi d'emails est désactivé dans les secrets."

    api_key = cfg.get("brevo_api_key")
    if not api_key or not api_key.startswith("xkeysib-"):
        return False, "Clé API Brevo manquante ou invalide."

    if not destinataires:
        return False, "Aucun destinataire configuré."

    url = "https://api.brevo.com/v3/smtp/email"
    headers = {
        "accept": "application/json",
        "api-key": api_key,
        "content-type": "application/json",
    }

    payload = {
        "sender": {
            "name": cfg.get("name", "ERP FCC"),
            "email": cfg.get("sender", ""),
        },
        "to": [{"email": email} for email in destinataires],
        "subject": sujet,
        "htmlContent": html_body,
    }

    try:
        response = requests.post(url, json=payload, headers=headers, timeout=20)
        if response.status_code in (200, 201, 202):
            logging.info(f"✅ Email Brevo envoyé → {', '.join(destinataires)}")
            return True, None
        else:
            error_message = f"HTTP {response.status_code} - {response.text[:300]}"
            logging.error(f"❌ Erreur Brevo : {error_message}")
            return False, error_message
    except Exception as e:
        logging.error(f"❌ Erreur envoi email Brevo : {e}")
        return False, str(e)

def collecter_alertes_contrats() -> list:
    """
    Analyse les contrats actifs et retourne la liste des contrats
    nécessitant une alerte, avec le motif et le niveau d'urgence.
    """
    from datetime import datetime as _dt, date as _date

    contrats = fetch_all("""
        SELECT
            c.id, c.numero_contrat, f.nom AS fournisseur,
            c.date_signature, c.delai_livraison,
            c.quantite_prevue, c.prix_unitaire,
            c.statut, c.provenance,
            COALESCE((
    SELECT SUM(COALESCE(NULLIF(TRIM(poids_net::text), '')::numeric, 0))
    FROM achats
    WHERE numero_contrat = c.numero_contrat
), 0) AS qte_livree
        FROM contrats c
        JOIN fournisseurs f ON c.id_fournisseur = f.id
        WHERE c.statut IN ('Actif', 'VALIDE')
        ORDER BY c.delai_livraison ASC
    """)

    aujourd_hui = _date.today()
    alertes = []

    for c in contrats:
        (
            c_id, num, fourn, date_sig, delai,
            qte_prevue, pu, statut, prov, qte_livree
        ) = c

        qte_prevue = float(qte_prevue or 0)
        qte_livree = float(qte_livree or 0)
        progression = (qte_livree / qte_prevue) if qte_prevue > 0 else 1.0

        # Convertir délai
        delai_date = None
        if delai:
            for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
                try:
                    delai_date = _dt.strptime(str(delai)[:10], fmt).date()
                    break
                except (ValueError, TypeError):
                    pass

        jours_restants = (delai_date - aujourd_hui).days if delai_date else None

        # --- Règles d'alerte ---
        motif = None
        urgence = "info"   # 'critical', 'warning', 'info'

        if jours_restants is not None:
            # 1. En retard
            if jours_restants < 0 and progression < 1.0:
                motif = f"🔴 EN RETARD de {abs(jours_restants)} jours"
                urgence = "critical"
            # 2. Échéance dans 3 jours et < 80% livré
            elif 0 <= jours_restants <= 3 and progression < 0.8:
                motif = f"🟠 Échéance dans {jours_restants}j — seulement {progression*100:.0f}% livré"
                urgence = "warning"
            # 3. Échéance dans 7 jours et < 50% livré
            elif 4 <= jours_restants <= 7 and progression < 0.5:
                motif = f"🟡 Échéance dans {jours_restants}j — {progression*100:.0f}% livré"
                urgence = "warning"

        # 4. Dépassement : livré > 110%
        if qte_prevue > 0 and qte_livree > qte_prevue * 1.10:
            motif = f"⚠️ DÉPASSEMENT : {qte_livree:,.0f} kg livrés pour {qte_prevue:,.0f} kg prévus"
            urgence = "warning"

        # 5. Contrat inactif (>30j sans livraison)
        if qte_livree == 0 and date_sig:
            try:
                ds = _dt.strptime(str(date_sig)[:10], "%Y-%m-%d").date()
                if (aujourd_hui - ds).days > 30:
                    motif = f"⏳ Signé depuis {(aujourd_hui - ds).days}j — AUCUNE livraison"
                    urgence = "warning"
            except (ValueError, TypeError):
                pass

        if motif:
            alertes.append({
                "id": c_id,
                "numero": num,
                "fournisseur": fourn,
                "provenance": prov or "N/A",
                "qte_prevue": qte_prevue,
                "qte_livree": qte_livree,
                "progression_pct": progression * 100,
                "delai": delai_date.strftime("%d/%m/%Y") if delai_date else "N/A",
                "jours_restants": jours_restants,
                "motif": motif,
                "urgence": urgence,
            })

    # Trier par urgence puis par jours_restants
    alertes.sort(key=lambda x: (
        {"critical": 0, "warning": 1, "info": 2}.get(x["urgence"], 3),
        x["jours_restants"] if x["jours_restants"] is not None else 99999,
    ))
    return alertes


def construire_email_html_alertes(alertes: list) -> str:
    """Construit le corps HTML de l'email d'alertes."""
    nb = len(alertes)
    if nb == 0:
        return "<p>Aucune alerte à signaler.</p>"

    date_str = datetime.now().strftime("%d/%m/%Y à %H:%M")

    # Compteurs
    critiques = sum(1 for a in alertes if a["urgence"] == "critical")
    warnings = sum(1 for a in alertes if a["urgence"] == "warning")

    # Lignes du tableau
    lignes_html = ""
    for a in alertes:
        couleur_bg = "#FEE2E2" if a["urgence"] == "critical" else "#FEF3C7"
        couleur_txt = "#991B1B" if a["urgence"] == "critical" else "#92400E"
        lignes_html += f"""
        <tr style="background-color:{couleur_bg};">
            <td style="padding:10px; border:1px solid #E2E8F0; font-weight:700;
                       color:{couleur_txt};">{a['numero']}</td>
            <td style="padding:10px; border:1px solid #E2E8F0;">{a['fournisseur']}</td>
            <td style="padding:10px; border:1px solid #E2E8F0; text-align:center;">
                {a['delai']}
            </td>
            <td style="padding:10px; border:1px solid #E2E8F0; text-align:right;">
                {a['qte_livree']:,.0f} / {a['qte_prevue']:,.0f} kg
                <br><small style="color:#64748B;">({a['progression_pct']:.0f}%)</small>
            </td>
            <td style="padding:10px; border:1px solid #E2E8F0;
                       color:{couleur_txt}; font-weight:600;">{a['motif']}</td>
        </tr>
        """

    html = f"""
    <html>
    <body style="font-family: -apple-system, 'Segoe UI', Arial, sans-serif;
                 background:#F8FAFC; padding:20px; margin:0;">
      <div style="max-width:900px; margin:auto; background:#FFFFFF;
                  border-radius:12px; overflow:hidden;
                  box-shadow:0 4px 16px rgba(0,0,0,0.08);">

        <!-- Bandeau -->
        <div style="background:linear-gradient(135deg,#4F46E5,#7C3AED);
                    padding:24px 28px; color:#FFFFFF;">
            <h1 style="margin:0; font-size:22px;">🔔 Alertes Contrats — ERP Friends Cameroon Commodities</h1>
            <div style="font-size:13px; opacity:0.9; margin-top:6px;">
                Généré le {date_str}
            </div>
        </div>

        <!-- Compteurs -->
        <div style="padding:20px 28px; background:#F1F5F9;
                    display:flex; gap:16px; flex-wrap:wrap;">
            <div style="background:#FFFFFF; padding:12px 18px; border-radius:8px;
                        border-left:4px solid #DC2626; min-width:150px;">
                <div style="font-size:12px; color:#64748B;">🔴 CRITIQUES</div>
                <div style="font-size:26px; font-weight:800; color:#DC2626;">{critiques}</div>
            </div>
            <div style="background:#FFFFFF; padding:12px 18px; border-radius:8px;
                        border-left:4px solid #F59E0B; min-width:150px;">
                <div style="font-size:12px; color:#64748B;">🟠 À SURVEILLER</div>
                <div style="font-size:26px; font-weight:800; color:#F59E0B;">{warnings}</div>
            </div>
            <div style="background:#FFFFFF; padding:12px 18px; border-radius:8px;
                        border-left:4px solid #4F46E5; min-width:150px;">
                <div style="font-size:12px; color:#64748B;">📋 TOTAL ALERTES</div>
                <div style="font-size:26px; font-weight:800; color:#4F46E5;">{nb}</div>
            </div>
        </div>

        <!-- Tableau -->
        <div style="padding:20px 28px;">
            <h2 style="font-size:16px; color:#0F172A; margin-top:0;">
                Contrats nécessitant votre attention
            </h2>
            <table style="width:100%; border-collapse:collapse; font-size:13px;">
                <thead>
                    <tr style="background:#1E293B; color:#FFFFFF;">
                        <th style="padding:10px; text-align:left;">N° Contrat</th>
                        <th style="padding:10px; text-align:left;">Fournisseur</th>
                        <th style="padding:10px; text-align:center;">Échéance</th>
                        <th style="padding:10px; text-align:right;">Livré / Prévu</th>
                        <th style="padding:10px; text-align:left;">Motif</th>
                    </tr>
                </thead>
                <tbody>
                    {lignes_html}
                </tbody>
            </table>
        </div>

        <!-- Footer -->
        <div style="background:#0F172A; color:#94A3B8; padding:16px 28px;
                    font-size:11px; text-align:center;">
            🔒 Email automatique — ERP Friends Cameroon Commodities<br>
            Pour modifier les destinataires, contactez l'administrateur système.
        </div>

      </div>
    </body>
    </html>
    """
    return html


def envoyer_alertes_contrats(type_alerte: str = "contrats_quotidien") -> dict:
    """
    Collecte les alertes, envoie l'email et log l'opération.
    Retourne un dict avec le statut.
    """
    cfg = _email_config()
    result = {
        "success": False,
        "nb_alertes": 0,
        "message": "",
        "erreur": None,
    }

    # Collecte
    alertes = collecter_alertes_contrats()
    result["nb_alertes"] = len(alertes)

    # Pas d'alerte = pas d'email
    if not alertes:
        result["success"] = True
        result["message"] = "Aucune alerte — pas d'email envoyé."
        return result

    # HTML
    html = construire_email_html_alertes(alertes)
    sujet = f"🔔 {len(alertes)} contrat(s) à surveiller — ERP FCC"

    # Envoi
    ok, err = envoyer_email_html(sujet, html, cfg.get("recipients", []))
    result["success"] = ok
    result["erreur"] = err
    result["message"] = "Email envoyé avec succès." if ok else f"Échec : {err}"

    # Log en base
    try:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO email_alerts_log
                (type_alerte, destinataires, nb_alertes, statut, message_erreur, details)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                type_alerte,
                ", ".join(cfg.get("recipients", [])),
                len(alertes),
                "SUCCESS" if ok else "ERROR",
                err,
                f"{len(alertes)} alerte(s) : " + ", ".join(a["numero"] for a in alertes[:5])
            ))
            conn.commit()
    except Exception as log_err:
        logging.error(f"Erreur log email : {log_err}")

    return result


def email_deja_envoye_aujourdhui() -> bool:
    """Vérifie si un email d'alerte a déjà été envoyé aujourd'hui."""
    try:
        row = fetch_one("""
            SELECT COUNT(*) FROM email_alerts_log
            WHERE type_alerte = 'contrats_quotidien'
              AND DATE(date_envoi) = CURRENT_DATE
              AND statut = 'SUCCESS'
        """)
        return (row[0] > 0) if row else False
    except Exception:
        return False

def sync_stock_apres_vente(numero_lot, quantite_livree):
    """
    Met à jour stock_par_magasin.quantite_livree quand une vente est livrée.
    À appeler après chaque UPDATE de ventes.statut_livraison = 'Livré'.
    """
    try:
        with conn.cursor() as cur:
            cur.execute("""
                UPDATE stock_par_magasin
                SET quantite_livree = quantite_livree + %s,
                    date_derniere_maj = CURRENT_TIMESTAMP
                WHERE numero_lot = %s
            """, (quantite_livree, numero_lot))
            conn.commit()
    except Exception as e:
        conn.rollback()
        logging.error(f"Erreur sync stock après vente : {e}")
    
def generer_bon_reception_pdf(data, filename=None):
    num_br = data.get('num_br', 'BR-TEMP')
    if not filename:
        filename = os.path.join(tempfile.gettempdir(), f"Bon_Reception_{num_br}.pdf")
        
    pdf = BonReceptionPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=35)
    pdf.set_margins(15, 15, 15)
    
    C_PRIMARY = (30, 41, 59)
    C_SECONDARY = (71, 85, 105)
    C_BG_LIGHT = (248, 250, 252)
    C_BORDER = (226, 232, 240)
    C_TEXT = (15, 23, 42)
    
    # 1. EN-TÊTE
    pdf.set_fill_color(*C_PRIMARY)
    pdf.rect(190, 15, 92, 28, 'F')
    
    pdf.set_xy(190, 18)
    _set_font_safely(pdf, "B", 12)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(92, 6, _clean_text("BON DE RÉCEPTION"), ln=1, align="C")
    
    _set_font_safely(pdf, "B", 11)
    pdf.set_x(190)
    pdf.cell(92, 6, _clean_text(f"N° {num_br}"), ln=1, align="C")
    
    _set_font_safely(pdf, "", 9)
    pdf.set_x(190)
    pdf.cell(92, 5, _clean_text(f"Date : {data.get('date', 'N/A')}"), ln=1, align="C")
    
    # Logo & Coordonnées (Gauche)
    logo_path = "Logo-FCC.png"
    if os.path.exists(logo_path):
        try:
            pdf.image(logo_path, x=15, y=12, w=70)
            pdf.set_y(38)
        except Exception:
            pdf.set_y(15)
    else:
        pdf.set_y(25)
    
    pdf.ln(12)
    
    def draw_section_header(title):
        pdf.ln(4)
        pdf.set_fill_color(*C_BG_LIGHT)
        pdf.set_draw_color(*C_PRIMARY)
        pdf.set_text_color(*C_PRIMARY)
        _set_font_safely(pdf, "B", 10)
        pdf.cell(267, 8, _clean_text(f"  {title}"), border="B", fill=True, ln=1)
        pdf.ln(3)
        
    def draw_grid_row(label1, val1, label2=None, val2=None):
        _set_font_safely(pdf, "B", 9)
        pdf.set_text_color(*C_TEXT)

        if label2 is None and val2 is None:
            pdf.cell(50, 8, _clean_text(label1), ln=0)

            _set_font_safely(pdf, "", 9)
            pdf.cell(217, 8, _clean_text(str(val1)), ln=1)

        else:
            pdf.cell(50, 8, _clean_text(label1), ln=0)

            _set_font_safely(pdf, "", 9)
            pdf.cell(83, 8, _clean_text(str(val1)), ln=0)

            _set_font_safely(pdf, "B", 9)
            pdf.cell(50, 8, _clean_text(label2), ln=0)

            _set_font_safely(pdf, "", 9)
            pdf.cell(84, 8, _clean_text(str(val2)), ln=1)

        pdf.set_draw_color(*C_BORDER)
        pdf.line(15, pdf.get_y(), 282, pdf.get_y())

    # 2. SECTIONS DU DOCUMENT
    draw_section_header("INFORMATIONS LOGISTIQUES & CONTRACTUELLES")
    draw_grid_row("MAGASIN DESTINATION :", data.get('magasin', 'N/A'), "FOURNISSEUR :", data.get('fournisseur', 'N/A'))
    draw_grid_row("N° CAMION :", data.get('camion', 'N/A'), "N° CONTRAT LIÉ :", data.get('numero_contrat', 'N/A'))
    draw_grid_row("NOM CHAUFFEUR :", data.get('chauffeur', 'N/A'), "PROVENANCE :", data.get('provenance', 'Non spécifiée'))
    draw_grid_row("POIDS NET DÉCLARÉ :", f"{data.get('poids_net_declarer', 0)} kg", "ECART DE POIDS :", f"{data.get('ecart_de_poids', 0)} kg")
    draw_grid_row("NATURE DU PRODUIT :", data.get('nature_produit', 'N/A'))
    draw_grid_row("CENTRE D'ACHAT :", data.get('centre_achat', 'N/A'))

    draw_section_header("RÉSUMÉ DE LA PESÉE")
    draw_grid_row("N° LOT :", data.get('numero_lot', 'N/A'), "NOMBRE DE SACS :", f"{data.get('sacs', 0)} sacs")
    draw_grid_row("POIDS BRUT CONSTATÉ :", f"{data.get('poids_brut', 0)} kg", "POIDS NET RETENU :", f"{data.get('poids_net', 0)} kg")

    # 3. ZONE SIGNATURES
    pdf.ln(12)
    y_sig = pdf.get_y()
    
    pdf.set_fill_color(*C_BG_LIGHT)
    pdf.set_draw_color(*C_BORDER)
    pdf.rect(30, y_sig, 95, 30, 'DF')
    pdf.set_xy(30, y_sig + 3)
    _set_font_safely(pdf, "B", 9)
    pdf.set_text_color(*C_PRIMARY)
    pdf.cell(95, 5, _clean_text("VISA & SIGNATURE TRANSPORTEUR"), ln=1, align="C")
    
    pdf.set_xy(172, y_sig)
    pdf.rect(172, y_sig, 95, 30, 'DF')
    pdf.set_xy(172, y_sig + 3)
    pdf.cell(95, 5, _clean_text("CACHET & SIGNATURE MAGASINIER"), ln=1, align="C")

    pdf.output(filename)
    return filename

# =====================================================================
# --- GENERATEUR 2 : BORDEREAU DE LIVRAISON (BL) - FPDF (PAYSAGE)
# =====================================================================

class BordereauLivraisonPDF(FPDF):
    def __init__(self):
        super().__init__(orientation='L', unit='mm', format='A4')
    def footer(self):
        self.set_y(-45) # Ajusté pour laisser de la place
        if os.path.exists("Footer-FCC.png"):
            try:
                self.image("Footer-FCC.png", x=15, y=self.get_y(), w=227)
                return
            except Exception:
                pass
        _set_font_safely(self, "I", 8)
        self.set_text_color(148, 163, 184)
        self.cell(0, 10, _clean_text("Document généré automatiquement — Friends Cameroon Commodities"), align="C")


# ==========================================================================
# CONTRAT DE TRANSPORT — MISE EN PAGE CALQUÉE SUR LE MODÈLE FCC (TRANSP/001)
# ==========================================================================
PREFIXE_CONTRAT_TRANSPORT = "TRANSF"   # mettez "TRANSP" si vous voulez suivre le modèle manuscrit


def _tt(valeur):
    """Nettoie un texte pour les polices FPDF 'core' (latin-1) en gardant « »."""
    if valeur is None:
        return ""
    s = str(valeur)
    for a, b in (
        ("\u2014", "-"), ("\u2013", "-"), ("\u2012", "-"), ("\u2212", "-"),
        ("\u2019", "'"), ("\u2018", "'"),
        ("\u201C", "\u00AB"), ("\u201D", "\u00BB"),
        ("\u2026", "..."), ("\u00A0", " "), ("\u202F", " "),
        ("\u20AC", "EUR"), ("\u2022", "-"),
    ):
        s = s.replace(a, b)
    s = re.sub(r"[\U00010000-\U0010FFFF]", "", s)
    return s.encode("latin-1", "replace").decode("latin-1")


def _tm(valeur):
    """Idem, mais neutralise les marqueurs markdown de FPDF (**, __, --)."""
    return _tt(valeur).replace("**", "*").replace("__", "_").replace("--", "-")


def _fmt_fr(nombre):
    try:
        return f"{float(nombre):,.0f}".replace(",", " ")
    except (ValueError, TypeError):
        return str(nombre)


def _geometrie_transport():
    """Géométrie commune au PDF et au placement du QR code (unités : mm / points)."""
    mm = 72 / 25.4
    fw, fh = 0.0, 0.0
    if os.path.exists("Footer-FCC.png"):
        try:
            with Image.open("Footer-FCC.png") as im:
                wpx, hpx = im.size
            fw = 150.0
            fh = fw * hpx / wpx
            if fh > 20:
                fh = 20.0
                fw = fh * wpx / hpx
        except Exception:
            fw = fh = 0.0
    bas = fh if fh else 6.0
    footer_y = 297 - bas - 4
    y_limit = footer_y - 3
    sig_h = 32.0
    return {
        "footer_w": fw, "footer_h": fh, "footer_y": footer_y,
        "y_limit": y_limit, "sig_h": sig_h, "sig_top": y_limit - sig_h,
        # QR centré entre les deux signatures, calé juste au-dessus du pied de page
        "qr_size_pt": 56,
        "qr_x_pt": 105 * mm - 28,
        "qr_y_pt": (297 - y_limit) * mm + 33,
    }


ARTICLES_TRANSPORT = [
    ("Article 1 - Objet.",
     "Le Transporteur s'engage, moyennant prix, à déplacer par route les marchandises remises par le "
     "Donneur d'ordre (l'expéditeur), du lieu de prise en charge au lieu de livraison indiqués ci-dessous. "
     "Le contrat est constaté par une lettre de voiture établie en un original (remis à l'expéditeur) et au "
     "moins deux copies (l'une conservée par le Transporteur, l'autre accompagnant la marchandise). Ne sont "
     "pas couverts par le présent modèle : les marchandises dangereuses, les transports funéraires et les "
     "transports de déménagement."),
    ("Article 2 - Désignation du transport.", None),   # le tableau est inséré ici
    ("Article 3 - Obligations du Transporteur.",
     "Il fournit un véhicule en bon état, adapté à la marchandise ; vérifie à la prise en charge le nombre de "
     "colis, leurs marques et numéros ainsi que l'état apparent de la marchandise et de son emballage, et "
     "inscrit ses réserves motivées sur la lettre de voiture ; livre la marchandise au destinataire, contre "
     "décharge et dans le délai convenu, après l'avoir avisé de son arrivée ; avise sans délai l'ayant droit "
     "de tout empêchement au transport ou à la livraison et lui demande des instructions."),
    ("Article 4 - Obligations du Donneur d'ordre.",
     "Il emballe la marchandise de manière adéquate ; fournit exactement les informations, instructions et "
     "documents nécessaires (notamment douaniers) ; déclare au préalable la nature et la valeur des "
     "documents, espèces ou marchandises de grande valeur, que le Transporteur n'est pas tenu de transporter ; "
     "et ne remet aucune marchandise dangereuse. Il répond du préjudice causé par un défaut d'emballage, un "
     "vice propre de la marchandise, ou l'omission, l'insuffisance ou l'inexactitude de ses déclarations."),
    ("Article 5 - Prix et paiement.", "__PRIX__"),
    ("Article 6 - Responsabilité et assurance.",
     "Le Transporteur répond de l'avarie, de la perte totale ou partielle et du retard survenus entre la prise "
     "en charge et la livraison, sauf exonération prouvée dans les cas prévus à l'article 17 de l'Acte uniforme "
     "(faute ou ordre de l'ayant droit, vice propre de la marchandise, circonstances inévitables et "
     "irrémédiables, risques particuliers prévus par la loi). L'indemnité est calculée d'après la valeur de la "
     "marchandise et ne peut excéder 5 000 FCFA par kilogramme de poids brut, ou le montant de la valeur "
     "déclarée à la lettre de voiture ; en cas de retard, elle ne peut excéder le prix du transport. Elle porte "
     "intérêt à 5 % l'an à compter de la réclamation écrite. Toute stipulation contraire à l'Acte uniforme est "
     "nulle. Le Transporteur justifie d'une assurance de responsabilité civile ; le Donneur d'ordre peut assurer "
     "sa marchandise, sans que le Transporteur puisse se faire céder le bénéfice de cette assurance."),
    ("Article 7 - Réserves, réclamations et prescription.",
     "La livraison est constatée par un bon de déchargement ou de réception signé par le destinataire ou son "
     "représentant habilité, indiquant le tonnage reçu et les éventuelles réserves. Le destinataire adresse au "
     "Transporteur un avis écrit précisant la nature des pertes ou avaries : au plus tard le premier jour "
     "ouvrable suivant la livraison si elles sont apparentes ; dans les sept jours de la livraison, dimanches et "
     "jours fériés non compris, si elles ne le sont pas ; et, pour obtenir une indemnité de retard, dans les "
     "vingt et un jours de l'avis d'arrivée. À défaut, la marchandise est présumée reçue dans l'état décrit à la "
     "lettre de voiture. Toute action est subordonnée à une réclamation écrite adressée au Transporteur au plus "
     "tard 60 jours après la livraison (ou six mois après la prise en charge à défaut de livraison) et se "
     "prescrit par un an à compter de la livraison (trois ans en cas de dol ou de faute équivalente)."),
    ("Article 8 - Durée et résiliation.",
     "Le contrat prend effet à la signature pour ce transport unique. En cas de manquement grave non réparé "
     "huit (8) jours après mise en demeure par lettre recommandée, l'autre partie peut le résilier de plein "
     "droit, sans préjudice de ses droits à réparation."),
    ("Article 9 - Confidentialité.",
     "Les parties s'interdisent de divulguer les informations commerciales échangées à l'occasion du présent "
     "contrat."),
    ("Article 10 - Droit applicable et litiges.",
     "Le contrat est régi par l'Acte uniforme et, pour ce qu'il ne règle pas, par le droit camerounais. Les "
     "parties recherchent d'abord une solution amiable ; à défaut, tout litige est soumis à la juridiction "
     "compétente de Douala, conformément aux articles 26 et 27 de l'Acte uniforme."),
]


def _rendre_contrat_transport(data_contrat, lignes, cachet_blob, fs, geo):
    """Dessine le contrat à la taille de police `fs`. Retourne le PDF, ou None si ça dépasse 1 page."""
    pdf = FPDF("P", "mm", "A4")
    pdf.set_margins(12, 8, 12)
    pdf.set_auto_page_break(False)
    pdf.add_page()

    LARG = 186
    lh = round(fs * 0.43, 2)           # interligne
    X0 = 12

    def nb_l(largeur, contenu):
        contenu = str(contenu).replace("\n", " ")
        if not contenu.strip():
            return 1
        n, courant = 1, ""
        for mot in contenu.split():
            essai = mot if not courant else courant + " " + mot
            if pdf.get_string_width(essai) <= largeur:
                courant = essai
            else:
                n += 1
                courant = mot
        return n

    def para(md, espace=1.1):
        pdf.set_x(X0)
        pdf.set_font("Times", "", fs)
        pdf.multi_cell(LARG, lh, md, align="J", markdown=True)
        pdf.ln(espace)

    # ---------------- EN-TÊTE ----------------
    y_bas = 28.0
    if os.path.exists("Logo-FCC.png"):
        try:
            with Image.open("Logo-FCC.png") as im:
                wpx, hpx = im.size
            lw = 34.0
            pdf.image("Logo-FCC.png", x=X0, y=8, w=lw)
            y_bas = max(y_bas, 8 + lw * hpx / wpx + 2)
        except Exception:
            pass

    pdf.set_font("Times", "B", 12.5)
    pdf.set_xy(50, 10)
    pdf.cell(148, 6, "CONTRAT DE TRANSPORT ROUTIER DE MARCHANDISES", align="C")
    pdf.set_font("Times", "BI", 10)
    pdf.set_xy(50, 17)
    pdf.cell(148, 5, _tt(f"Contrat n° {data_contrat.get('num', '')}"), align="C")
    pdf.set_font("Times", "I", 7.5)
    pdf.set_xy(50, 23)
    pdf.multi_cell(
        148, 3.2,
        _tt("Régi par l'Acte uniforme OHADA du 22 mars 2003 relatif aux contrats de transport de "
            "marchandises par route (« l'Acte uniforme »)"),
        align="C",
    )
    y_bas = max(y_bas, pdf.get_y() + 1)
    pdf.set_draw_color(0, 0, 0)
    pdf.line(X0, y_bas, 198, y_bas)
    pdf.set_y(y_bas + 3)

    # ---------------- PARTIES ----------------
    nom = _tm(data_contrat.get("transporteur_nom", "N/A"))
    cni = _tm(data_contrat.get("transporteur_cni", "N/A") or "N/A")
    niu = _tm(data_contrat.get("transporteur_nui", "N/A") or "N/A")
    tel = _tm(data_contrat.get("transporteur_telephone", "N/A") or "N/A")

    para("**ENTRE : FRIENDS CAMEROON COMMODITIES** (FCC), SARL, RCCM n° CM-DLA-01-2024-B12-00270, "
         "NIU : M032416606242H, siège social à Douala, représentée par le Département Transport et "
         "Logistique, ci-après « **le Donneur d'ordre** » ;".replace("« ", "\u00AB ").replace(" »", " \u00BB"))
    para(f"**ET : M./Mme {nom}**, CNI : {cni}, NIU : {niu}, Téléphone : {tel}, ci-après "
         "« **le Transporteur** ».")

    # ---------------- ARTICLES ----------------
    def ligne_grille(l1, v1, l2, v2):
        ws = (30, 63, 30, 63)
        pdf.set_font("Times", "B", fs)
        n_l1, n_l2 = nb_l(ws[0] - 2.4, l1), nb_l(ws[2] - 2.4, l2)
        pdf.set_font("Times", "", fs)
        n_v1, n_v2 = nb_l(ws[1] - 2.4, v1), nb_l(ws[3] - 2.4, v2)
        h = max(n_l1, n_l2, n_v1, n_v2) * lh + 2.4
        y = pdf.get_y()
        x = X0
        for w, txt, gras, fond in ((ws[0], l1, True, True), (ws[1], v1, False, False),
                                   (ws[2], l2, True, True), (ws[3], v2, False, False)):
            pdf.set_draw_color(120, 120, 120)
            if fond:
                pdf.set_fill_color(235, 235, 235)
                pdf.rect(x, y, w, h, "DF")
            else:
                pdf.rect(x, y, w, h)
            pdf.set_font("Times", "B" if gras else "", fs)
            n = nb_l(w - 2.4, txt)
            pdf.set_xy(x + 1, y + (h - n * lh) / 2)
            pdf.multi_cell(w - 2, lh, txt, align="L")
            x += w
        pdf.set_xy(X0, y + h)

    for titre, corps in ARTICLES_TRANSPORT:
        if titre.startswith("Article 2"):
            para(f"**{titre}**", espace=0.8)
            for i, lg in enumerate(lignes, start=1):
                if len(lignes) > 1:
                    pdf.set_x(X0)
                    pdf.set_font("Times", "BI", fs)
                    pdf.cell(LARG, lh, f"Transport n°{i}", align="L")
                    pdf.ln(lh)
                march = _tm(lg.get("marchandise") or "Fèves de Cacao")
                if "sac" not in march.lower():
                    march += ", emballé en sacs"
                poids = lg.get("colis_poids_net", "")
                if isinstance(poids, (int, float)):
                    poids = f"{poids:,.0f} kg".replace(",", " ")
                ligne_grille("Marchandise", march, "Colis / poids net", _tm(poids))
                ligne_grille("Prise en charge", _tm(f"{lg.get('lieu_prise_en_charge', '')}, - date à convenir"),
                             "Livraison", _tm(f"{lg.get('lieu_livraison', '')} - délai : à convenir"))
                ligne_grille("Destinataire", _tm(lg.get("destinataire") or "FCC"),
                             "Valeur déclarée", _tm(lg.get("valeur_declaree") or "Cf. Lettre de voiture"))
                pdf.ln(1.2)
            pdf.ln(0.8)
            continue

        if corps == "__PRIX__":
            termes = _tm(data_contrat.get(
                "termes_paiement",
                "70 % au chargement, 30 % après déchargement au lieu de la livraison.")).strip().rstrip(".")
            if len(lignes) == 1:
                prix = float(lignes[0].get("prix_par_tonne", 0) or 0)
                phrase = f"Le prix du transport est fixé à **{_fmt_fr(prix)} FCFA / Tonne**."
            else:
                morceaux = []
                for i, lg in enumerate(lignes, start=1):
                    morceaux.append(
                        f"transport n°{i} ({_tm(lg.get('lieu_prise_en_charge', ''))} vers "
                        f"{_tm(lg.get('lieu_livraison', ''))}) : **{_fmt_fr(lg.get('prix_par_tonne', 0))} FCFA / Tonne**")
                phrase = "Le prix du transport est fixé comme suit : " + " ; ".join(morceaux) + "."
            corps = f"{phrase} Il est payable par le Donneur d'ordre de la manière suivante : {termes}."
            para(f"**{titre}** {corps}")
            continue

        para(f"**{titre}** {_tt(corps)}")

    # ---------------- Vérification : tout doit tenir au-dessus de la zone signature ----------------
    sig_top = geo["sig_top"]
    if pdf.get_y() > sig_top - 9:
        return None

    # ---------------- FAIT À + SIGNATURES (ancrées en bas de page) ----------------
    date_sig = _tm(data_contrat.get("date_signature", ""))
    lieu_sig = _tm(data_contrat.get("lieu_signature", "Douala"))
    pdf.set_font("Times", "B", fs)
    pdf.set_xy(X0, sig_top - 6.5)
    pdf.cell(LARG, lh, f"Fait à {lieu_sig}, le {date_sig}, en deux (2) exemplaires originaux.")

    pdf.set_font("Times", "B", fs)
    pdf.set_xy(X0, sig_top)
    pdf.multi_cell(80, lh + 0.3, "**Le Donneur d'ordre**\nDépartement Transport & Logistique - FCC",
                   align="C", markdown=True)
    pdf.set_xy(118, sig_top)
    pdf.multi_cell(80, lh + 0.3, f"**Le Transporteur**\n{nom}", align="C", markdown=True)

    if cachet_blob:
        tmp_path = None
        try:
            octets = bytes(cachet_blob)
            with Image.open(BytesIO(octets)) as im:
                wpx, hpx = im.size
            h_max = geo["sig_h"] - 9
            w_c = min(34.0, h_max * wpx / hpx)
            with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp:
                tmp.write(octets)
                tmp_path = tmp.name
            pdf.image(tmp_path, x=X0 + (80 - w_c) / 2, y=sig_top + 8, w=w_c)
        except Exception as e:
            logging.error(f"Erreur cachet contrat transport : {e}")
        finally:
            if tmp_path and os.path.exists(tmp_path):
                try:
                    os.remove(tmp_path)
                except OSError:
                    pass

    # ---------------- PIED DE PAGE ----------------
    if geo["footer_h"]:
        try:
            pdf.image("Footer-FCC.png", x=(210 - geo["footer_w"]) / 2, y=geo["footer_y"], w=geo["footer_w"])
        except Exception as e:
            logging.error(f"Erreur footer contrat transport : {e}")
    else:
        pdf.set_font("Times", "", 6.5)
        pdf.set_text_color(100, 100, 100)
        pdf.set_xy(X0, 289)
        pdf.cell(LARG, 4, "FRIENDS CAMEROON COMMODITIES - RCCM : CM-DLA-01-2024-B12-00270 - "
                          "NIU : M032416606242H", align="C")
    return pdf


def generer_contrat_transport_pdf(data_contrat, lignes, cachet_blob=None):
    """Contrat de transport OHADA sur 1 page A4, calqué sur le modèle FCC (textes complets).
    La police est réduite automatiquement si le nombre de lignes l'exige."""
    geo = _geometrie_transport()
    if not lignes:
        lignes = [{}]
    for fs in (10, 9.5, 9, 8.5, 8, 7.5, 7, 6.5):
        pdf = _rendre_contrat_transport(data_contrat, lignes, cachet_blob, fs, geo)
        if pdf is not None:
            return bytes(pdf.output())
    raise ValueError("Le contrat ne tient pas sur une page A4 : réduisez le nombre de lignes de transport.")


def charger_contrat_transport(numero_contrat):
    """Retourne (data_pdf, lignes_pdf, signataire) à partir du numéro de contrat."""
    row_c = fetch_one("""
        SELECT ct.numero_contrat, ct.date_signature, ct.lieu_signature, ct.termes_paiement,
               ct.signataire, COALESCE(ct.transporteur_cni, ''),
               p.nom, p.telephone, p.nui
        FROM contrats_transport ct
        LEFT JOIN prestataires p ON ct.id_prestataire = p.id
        WHERE ct.numero_contrat = %s
    """, (numero_contrat,))
    if not row_c:
        return None, None, None

    rows = fetch_all("""
        SELECT ctl.marchandise, ctl.lieu_prise_en_charge, ctl.colis_poids_net,
               ctl.prix_par_tonne, ctl.destinataire, ctl.lieu_livraison, ctl.valeur_declaree
        FROM contrats_transport_lignes ctl
        JOIN contrats_transport ct ON ctl.id_contrat = ct.id
        WHERE ct.numero_contrat = %s
        ORDER BY ctl.id
    """, (numero_contrat,))
    lignes_pdf = [{
        "marchandise": r[0], "lieu_prise_en_charge": r[1], "colis_poids_net": r[2],
        "prix_par_tonne": float(r[3] or 0), "destinataire": r[4],
        "lieu_livraison": r[5], "valeur_declaree": r[6],
    } for r in rows]

    d = row_c[1]
    date_str = d.strftime('%d/%m/%Y') if hasattr(d, 'strftime') else str(d or '')
    data_pdf = {
        "num": row_c[0],
        "date_signature": date_str,
        "lieu_signature": row_c[2] or "Douala",
        "termes_paiement": row_c[3] or "",
        "transporteur_cni": row_c[5] or "N/A",
        "transporteur_nom": row_c[6] or "N/A",
        "transporteur_telephone": row_c[7] or "N/A",
        "transporteur_nui": row_c[8] or "N/A",
    }
    return data_pdf, lignes_pdf, row_c[4]

def generer_bordereau_livraison_pdf(data_bl, filename=None):
    num_bl = data_bl.get('num_bl', 'BL-TEMP')
    if not filename:
        filename = os.path.join(tempfile.gettempdir(), f"BL_{num_bl}.pdf")
        
    pdf = BordereauLivraisonPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=35)
    pdf.set_margins(15, 15, 15)
    
    C_PRIMARY = (30, 41, 59)
    C_SECONDARY = (71, 85, 105)
    C_BG_LIGHT = (248, 250, 252)
    C_BORDER = (226, 232, 240)
    C_TEXT = (15, 23, 42)
    
    # 1. EN-TÊTE
    pdf.set_fill_color(*C_PRIMARY)
    pdf.rect(190, 15, 92, 28, 'F')
    
    pdf.set_xy(190, 18)
    _set_font_safely(pdf, "B", 12)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(92, 6, _clean_text("BORDEREAU DE LIVRAISON"), ln=1, align="C")
    
    _set_font_safely(pdf, "B", 11)
    pdf.set_x(190)
    pdf.cell(92, 6, _clean_text(f"N° {num_bl}"), ln=1, align="C")
    
    _set_font_safely(pdf, "", 9)
    pdf.set_x(190)
    pdf.cell(92, 5, _clean_text(f"Date : {data_bl.get('date', 'N/A')}"), ln=1, align="C")
    
    # Logo & Coordonnées (Gauche)
    logo_path = "Logo-FCC.png"
    if os.path.exists(logo_path):
        try:
            # w augmenté à 70. FPDF calcule la hauteur automatiquement pour ne pas déformer
            pdf.image(logo_path, x=15, y=12, w=70)
            pdf.set_y(38)
        except Exception:
            pdf.set_y(15)
    else:
        pdf.set_y(25)
            
    pdf.ln(12)
    
    def draw_section_header(title):
        pdf.ln(4)
        pdf.set_fill_color(*C_BG_LIGHT)
        pdf.set_draw_color(*C_PRIMARY)
        pdf.set_text_color(*C_PRIMARY)
        _set_font_safely(pdf, "B", 10)
        pdf.cell(267, 8, _clean_text(f"  {title}"), border="B", fill=True, ln=1)
        pdf.ln(3)
        
    def draw_grid_row(label1, val1, label2, val2):
        _set_font_safely(pdf, "B", 9)
        pdf.set_text_color(*C_TEXT)
        pdf.cell(50, 8, _clean_text(label1), ln=0)
        
        _set_font_safely(pdf, "", 9)
        pdf.cell(83, 8, _clean_text(str(val1)), ln=0)
        
        _set_font_safely(pdf, "B", 9)
        pdf.cell(50, 8, _clean_text(label2), ln=0)
        
        _set_font_safely(pdf, "", 9)
        pdf.cell(84, 8, _clean_text(str(val2)), ln=1)
        
        pdf.set_draw_color(*C_BORDER)
        pdf.line(15, pdf.get_y(), 282, pdf.get_y())

    # 2. SECTIONS DU DOCUMENT
    draw_section_header("CARACTÉRISTIQUES DE LA MARCHANDISE")
    draw_grid_row("PRODUIT / NATURE :", data_bl.get('nature', 'CACAO GRADE 1'), "NOMBRE DE SACS :", f"{data_bl.get('sacs', 0)} sacs")
    draw_grid_row("POIDS NET SORTI :", f"{data_bl.get('poids_net', 0)} kg", "MAGASIN DÉPART :", data_bl.get('magasin_depart', 'N/A'))
    draw_grid_row("TAUX HUMIDITÉ :", f"{data_bl.get('taux_humidite', 0)} %", "TAUX MOISISSURE :", f"{data_bl.get('taux_moisissure', 0)} %")
    
    draw_section_header("DESTINATION & LOGISTIQUE")
    draw_grid_row("DESTINATAIRE :", data_bl.get('destination', 'N/A'), "N° CAMION :", data_bl.get('camion', 'N/A'))
    draw_grid_row("NOM CHAUFFEUR :", data_bl.get('chauffeur', 'N/A'), "DATE D'EXPÉDITION :", data_bl.get('date', 'N/A'))

    # 3. ZONE SIGNATURES
    pdf.ln(12)
    y_sig = pdf.get_y()
    
    pdf.set_fill_color(*C_BG_LIGHT)
    pdf.set_draw_color(*C_BORDER)
    pdf.rect(30, y_sig, 95, 30, 'DF')
    pdf.set_xy(30, y_sig + 3)
    _set_font_safely(pdf, "B", 9)
    pdf.set_text_color(*C_PRIMARY)
    pdf.cell(95, 5, _clean_text("SIGNATURE TRANSPORTEUR / CHAUFFEUR"), ln=1, align="C")
    
    pdf.set_xy(172, y_sig)
    pdf.rect(172, y_sig, 95, 30, 'DF')
    pdf.set_xy(172, y_sig + 3)
    pdf.cell(95, 5, _clean_text("VISA / CACHET RESPONSABLE MAGASIN"), ln=1, align="C")

    pdf.output(filename)
    return filename

import os
import tempfile
import qrcode
from fpdf import FPDF
import logging

class BulletinAnalysePDF(FPDF):
    def footer(self):
        self.set_y(-25)
        if os.path.exists("Footer-FCC.png"):
            try:
                self.image("Footer-FCC.png", x=10, y=self.get_y(), w=165)
            except Exception as e:
                logging.error(f"Erreur footer : {e}")
        else:
            self.set_font("Helvetica", "I", 8)
            self.set_text_color(120, 120, 120)
            self.cell(0, 10, "Document officiel d'analyse qualité - FCC", align="C")

def _clean(text):
    """Nettoie le texte pour éviter les erreurs d'encodage FPDF standard."""
    return str(text).encode('latin-1', 'replace').decode('latin-1')

def generer_bulletin_analyse_cacao_pdf(data, filename="Bulletin_Analyse_Cacao.pdf"):
    pdf = BulletinAnalysePDF(orientation='P', unit='mm', format='A4')
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=30)
    
    # ---- EN-TÊTE ----
    if os.path.exists("Logo-FCC.png"):
        try:
            pdf.image("Logo-FCC.png", x=10, y=8, w=35)
        except Exception as e:
            logging.error(f"Erreur logo : {e}")
            
    type_b = data.get("type_bulletin") or "Tout Venant (TV)"
    titre_pdf = "BULLETIN D'ANALYSE EXPORT" if "Export" in str(type_b) else "BULLETIN D'ANALYSE TOUT VENANT (TV)"
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_xy(50, 12)
    pdf.cell(110, 10, _clean(titre_pdf), border=1, ln=1, align="C")
    
    # ---- 1. INFORMATIONS GÉNÉRALES RÉCEPTION ----
    pdf.set_y(32)
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_fill_color(230, 230, 230)
    pdf.cell(190, 6, _clean(" 1. INFORMATIONS DE LA RÉCEPTION & ÉCHANTILLON"), border=1, ln=1, fill=True)
    
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(95, 6, _clean(f" N° Bulletin : {data.get('numero_br')}"), border="L-R-B")
    poids_brut_val = data.get('poids_brut_receptionne') or 0
    pdf.cell(95, 6, _clean(f" Poids Brut Réceptionné : {poids_brut_val:,.2f} Kg"), border="R-B", ln=1)
    poids_net_rec = data.get('poids_net_reception') or poids_brut_val
    pdf.cell(95, 6, _clean(f" Poids Net Réception : {poids_net_rec:,.2f} Kg"), border="L-R-B")
    pdf.cell(95, 6, _clean(f" Échantillon Analysé : {data.get('poids_total', 0) or 0:,.2f} g"), border="R-B", ln=1)
    if data.get("numero_lot") or data.get("fournisseur"):
        pdf.cell(95, 6, _clean(f" Lot : {data.get('numero_lot', 'N/A')}"), border="L-R-B")
        pdf.cell(95, 6, _clean(f" Fournisseur : {data.get('fournisseur', 'N/A')}"), border="R-B", ln=1)
    
    pdf.ln(4)

    # ---- 2. TAMISAGE, FÈVES PLATES & CORPS ÉTRANGERS ----
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(190, 6, _clean(" 2. TAMISAGE, FÈVES PLATES & CORPS ÉTRANGERS"), border=1, ln=1, fill=True)
    
    pdf.set_font("Helvetica", "B", 8)
    pdf.cell(80, 5, _clean("Élément"), border=1, align="C")
    pdf.cell(55, 5, _clean("Poids (g)"), border=1, align="C")
    pdf.cell(55, 5, _clean("Taux (%)"), border=1, ln=1, align="C")
    
    pdf.set_font("Helvetica", "", 8)
    items_tami = [
        ("Débris Tamisage", data.get('p_debris'), data.get('t_debris')),
        ("Fèves Plates", data.get('p_plates'), data.get('t_plates')),
        ("Corps Étrangers", data.get('p_etrangers'), data.get('t_etrangers'))
    ]
    for nom, p, t in items_tami:
        pdf.cell(80, 5, _clean(f" {nom}"), border=1)
        pdf.cell(55, 5, f"{(p or 0):.2f} g", border=1, align="C")
        pdf.cell(55, 5, f"{(t or 0):.2f} %", border=1, ln=1, align="C")

    pdf.ln(4)

    # ---- 3. MATIÈRE DÉRIVÉE DU CACAO (MDC) ----
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(190, 6, _clean(" 3. MATIÈRE DÉRIVÉE DU CACAO (MDC)"), border=1, ln=1, fill=True)
    
    pdf.set_font("Helvetica", "B", 8)
    pdf.cell(95, 5, _clean("Composante"), border=1, align="C")
    pdf.cell(95, 5, _clean("Poids (g)"), border=1, ln=1, align="C")
    
    pdf.set_font("Helvetica", "", 8)
    items_mdc = [
        ("Crabots", data.get('p_crabots')),
        ("Fèves Brisées", data.get('p_brisees')),
        ("Fragments / Coques", data.get('p_frag'))
    ]
    for nom, p in items_mdc:
        pdf.cell(95, 5, _clean(f" {nom}"), border=1)
        pdf.cell(95, 5, f"{(p or 0):.2f} g", border=1, ln=1, align="C")
        
    pdf.set_font("Helvetica", "B", 8)
    pdf.cell(95, 5, _clean(" SOUS-TOTAL MDC"), border=1)
    pdf.cell(95, 5, f"{(data.get('st_mdc_poids') or 0):.2f} g  |  {(data.get('st_mdc_taux') or 0):.2f} %", border=1, ln=1, align="C")

    pdf.ln(4)

    # ---- 4. HUMIDITÉ & ÉPREUVE À LA COUPE ----
    # ---- 4. HUMIDITÉ & ÉPREUVE À LA COUPE ----
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(190, 6, _clean(" 4. HUMIDITÉ "), border=1, ln=1, fill=True)

    pdf.set_font("Helvetica", "", 8)
    pdf.cell(63, 5, _clean(f" Taux d'Humidité : {(data.get('humidite') or 0):.1f} %"), border=1)

    pdf.ln(5)

    # ---- 5. ÉPREUVE À LA COUPE (3 x 100 fèves) ----
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_fill_color(240, 240, 240)
    pdf.cell(190, 6, _clean(" 5. ÉPREUVE À LA COUPE (3 x 100 fèves)"), border=1, ln=1, fill=True)

    # En-tête du tableau
    pdf.set_font("Helvetica", "B", 8)
    pdf.cell(50, 5, _clean("Défaut"), border=1, align="C")
    pdf.cell(30, 5, _clean("C1"), border=1, align="C")
    pdf.cell(30, 5, _clean("C2"), border=1, align="C")
    pdf.cell(30, 5, _clean("C3"), border=1, align="C")
    pdf.cell(50, 5, _clean("Moyenne (%)"), border=1, ln=1, align="C")

    # Données
    defauts_pdf = [
        ("Moisissures", 'moisies_c1', 'moisies_c2', 'moisies_c3', 'pct_moisies'),
        ("Ardoises", 'ardoisees_c1', 'ardoisees_c2', 'ardoisees_c3', 'pct_ardoisees'),
        ("Mitées", 'mitees_c1', 'mitees_c2', 'mitees_c3', 'pct_mitees'),
        ("Germées", 'germees_c1', 'germees_c2', 'germees_c3', 'pct_germees'),
        ("Violettes", 'violettes_c1', 'violettes_c2', 'violettes_c3', 'pct_violettes'),
        ("White spots", 'white_spots_c1', 'white_spots_c2', 'white_spots_c3', 'pct_white_spots'),
    ]

    pdf.set_font("Helvetica", "", 8)
    for label, c1_key, c2_key, c3_key, moy_key in defauts_pdf:
        c1 = data.get(c1_key, 0)
        c2 = data.get(c2_key, 0)
        c3 = data.get(c3_key, 0)
        moy = data.get(moy_key, 0)
        pdf.cell(50, 5, _clean(f" {label}"), border=1)
        pdf.cell(30, 5, f"{c1}", border=1, align="C")
        pdf.cell(30, 5, f"{c2}", border=1, align="C")
        pdf.cell(30, 5, f"{c3}", border=1, align="C")
        pdf.cell(50, 5, f"{moy:.1f} %", border=1, ln=1, align="C")

    # Grainage
    pdf.set_font("Helvetica", "B", 9)
    pdf.cell(140, 6, _clean(" GRAINAGE (Nb fèves / 100 g)"), border=1)
    feves_100g = data.get('feves_pour_100g', 0)
    pdf.cell(50, 6, f"{feves_100g:.1f}", border=1, ln=1, align="C")

    if feves_100g > 120:
        pdf.set_text_color(200, 0, 0)
        pdf.set_font("Helvetica", "B", 9)
        pdf.cell(0, 5, _clean("⚠️ GRAINAGE > 120 → REJET AUTOMATIQUE"), ln=1, align="L")
        pdf.set_text_color(0, 0, 0)

    pdf.ln(6)


    # ---- 6. BILAN DES RÉFRACTIONS (avec coefficient) ----
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_fill_color(200, 220, 240)
    pdf.cell(190, 6, _clean(f" 6. BILAN DES RÉFRACTIONS (coeff. {data.get('coeff_applique', 0.3)*100:.0f}%)"), border=1, ln=1, fill=True)

    # Poids net réceptionné
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(130, 6, _clean(" Poids Net Réceptionné (base)"), border=1)
    pdf.cell(60, 6, f"{data.get('poids_net_reception', 0):,.2f} Kg", border=1, ln=1, align="R")

    # Liste des réfactions (seulement celles > 0) - critères retenus
    items_ref = [
        ('Humidité', data.get('ref_humidite', 0)),
        ('Débris tamisage', data.get('ref_debris', 0)),
        ('Corps étrangers', data.get('ref_etrangers', 0)),
        ('Fèves plates', data.get('ref_plates', 0)),
        ('MDC (crabots+brisees+frag)', data.get('ref_mdc', 0)),
    ]
    pdf.set_text_color(180, 0, 0)
    for label, val in items_ref:
        if val > 0:
            pdf.cell(130, 6, _clean(f" Réfraction {label}"), border=1)
            pdf.cell(60, 6, f"- {val:,.2f} Kg", border=1, ln=1, align="R")

    # Total des réfractions (en noir)
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Helvetica", "B", 9)
    pdf.cell(130, 6, _clean(" TOTAL RÉFRACTIONS"), border=1)
    pdf.cell(60, 6, f"- {data.get('total_ref', 0):,.2f} Kg", border=1, ln=1, align="R")

    # Poids net payable (vert)
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_fill_color(220, 245, 220)
    pdf.cell(130, 8, _clean(" POIDS NET PAYABLE (BASE DE FACTURATION)"), border=1, fill=True)
    pdf.cell(60, 8, f"{data.get('poids_net_paye', 0):,.2f} Kg", border=1, ln=1, align="R", fill=True)

    # Affichage du plafond si appliqué
    plafond = data.get('plafond_applique', 0)
    if plafond > 0 and data.get('total_ref', 0) == plafond:
        pdf.set_font("Helvetica", "I", 8)
        pdf.set_text_color(100, 100, 100)
        pdf.cell(0, 5, _clean(f"(Plafond de réfaction de {data.get('plafond_pourcentage', 1.0):.1f}% appliqué)"), ln=1)

    # ---- SIGNATURES & CACHET ----
    pdf.ln(8)
    y_sig = pdf.get_y()
    
    # Cadre Analyste / Contrôleur
    pdf.set_xy(10, y_sig)
    pdf.rect(10, y_sig, 85, 30)
    pdf.set_xy(10, y_sig + 2)
    pdf.set_font("Helvetica", "B", 8)
    pdf.cell(85, 4, _clean("VISA & SIGNATURE ANALYSTE"), align="C")

    # Cadre Responsable Qualité / Cachet
    pdf.set_xy(115, y_sig)
    pdf.rect(115, y_sig, 85, 30)
    pdf.set_xy(115, y_sig + 2)
    pdf.cell(85, 4, _clean("CACHET & SIGNATURE RESP. QUALITÉ"), align="C")

    # Insertion Cachet BLOB (si fourni)
    if data.get('fichier_cachet'):
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp:
                tmp.write(data.get('fichier_cachet'))
                tmp_path = tmp.name
            pdf.image(tmp_path, x=135, y=y_sig + 7, w=45)
            os.remove(tmp_path)
        except Exception as e:
            logging.error(f"Erreur cachet : {e}")

    # ---- GENERATION QR CODE VERIFICATION ----
    donnees_qr = f"BR:{data.get('numero_br')}|BRUT:{data.get('poids_brut_receptionne')}KG|NET:{data.get('poids_net_paye')}KG"
    try:
        qr = qrcode.QRCode(box_size=3, border=1)
        qr.add_data(donnees_qr)
        qr.make(fit=True)
        qr_img = qr.make_image(fill_color="black", back_color="white")
        
        with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp_qr:
            qr_img.save(tmp_qr.name)
            tmp_qr_path = tmp_qr.name
            
        pdf.image(tmp_qr_path, x=170, y=8, w=22)
        os.remove(tmp_qr_path)
    except Exception as e:
        logging.error(f"Erreur QR Code : {e}")

    # Exportation finale
    pdf.output(filename)
    with open(filename, "rb") as f:
        pdf_bytes = f.read()

    return filename, pdf_bytes

def determiner_statut_qualite(
    humidite,
    taux_debris,
    taux_etrangers,
    taux_mdc,
    moisies,
    ardoisees,
    grainage,
    contamination="Conforme",
):
    """
    Retourne :
        CONFORME
        REFACTURE
        DECLASSE
        REJETE
    """

    motifs_rejet = []
    motifs_declassement = []
    motifs_refaction = []

    # =========================================================
    # 1. REJET : défauts critiques
    # =========================================================

    if humidite > 12:
        motifs_rejet.append(f"Humidité critique : {humidite:.1f}%")

    if moisies > 12:
        motifs_rejet.append(f"Moisissures critiques : {moisies:.1f}%")

    if ardoisees > 12:
        motifs_rejet.append(f"Ardoisées critiques : {ardoisees:.1f}%")

    if taux_debris > 5:
        motifs_rejet.append(f"Débris critiques : {taux_debris:.2f}%")

    if taux_etrangers > 5:
        motifs_rejet.append(
            f"Corps étrangers critiques : {taux_etrangers:.2f}%"
        )

    if grainage > 120:
        motifs_rejet.append(
            f"Grainage critique : {grainage:.1f} fèves/100g"
        )

    # Contamination dangereuse
    if contamination in ["Fumé/Hammy", "Autre"]:
        motifs_rejet.append(
            f"Contamination organoleptique : {contamination}"
        )

    if motifs_rejet:
        return {
            "statut": "REJETE",
            "motifs": motifs_rejet,
            "niveau": 4
        }

    # =========================================================
    # 2. DÉCLASSEMENT : qualité insuffisante mais cacao
    #    encore commercialisable
    # =========================================================

    if moisies > 7:
        motifs_declassement.append(
            f"Moisissures élevées : {moisies:.1f}%"
        )

    if ardoisees > 7:
        motifs_declassement.append(
            f"Ardoisées élevées : {ardoisees:.1f}%"
        )

    if taux_mdc > 6:
        motifs_declassement.append(
            f"MDC élevée : {taux_mdc:.2f}%"
        )

    if grainage > 100:
        motifs_declassement.append(
            f"Grainage élevé : {grainage:.1f} fèves/100g"
        )

    if motifs_declassement:
        return {
            "statut": "DECLASSE",
            "motifs": motifs_declassement,
            "niveau": 3
        }

    # =========================================================
    # 3. REFACTURATION : dépassement léger des tolérances
    # =========================================================

    if humidite > 8:
        motifs_refaction.append(
            f"Humidité : {humidite:.1f}%"
        )

    if taux_debris > 1.5:
        motifs_refaction.append(
            f"Débris : {taux_debris:.2f}%"
        )

    if taux_etrangers > 0.75:
        motifs_refaction.append(
            f"Corps étrangers : {taux_etrangers:.2f}%"
        )

    if taux_mdc > 3:
        motifs_refaction.append(
            f"MDC : {taux_mdc:.2f}%"
        )

    if motifs_refaction:
        return {
            "statut": "REFACTURE",
            "motifs": motifs_refaction,
            "niveau": 2
        }

    # =========================================================
    # 4. CONFORME
    # =========================================================

    return {
        "statut": "CONFORME",
        "motifs": [],
        "niveau": 1
    }
# ==========================================
# 5. FONCTIONS UTILITAIRES DE DONNÉES
# ==========================================
# ----- Fonctions pour interagir avec PostgreSQL sans SQLAlchemy -----
def get_single_value(query, default=0):
    try:
        with conn.cursor() as cur:
            cur.execute(query)
            row = cur.fetchone()
            return row[0] if row and row[0] is not None else default
    except Exception:
        conn.rollback()
        raise

def fetch_all(query, params=None):
    try:
        with conn.cursor() as cur:
            if params is None:
                cur.execute(query)
            else:
                if not isinstance(params, (tuple, list)):
                    params = (params,)
                cur.execute(query, tuple(params))
            return cur.fetchall()
    except Exception as e:
        conn.rollback()          # <-- indispensable
        logging.error(f"Erreur fetch_all : {e}")
        raise

def fetch_one(query, params=None, default=None):
    try:
        with conn.cursor() as cur:
            if params is None:
                cur.execute(query)
            else:
                if not isinstance(params, (tuple, list)):
                    params = (params,)
                cur.execute(query, tuple(params))
            row = cur.fetchone()
            return row if row is not None else default
    except Exception as e:
        conn.rollback()          # <-- indispensable
        logging.error(f"Erreur fetch_one : {e}")
        raise

def get_dataframe_from_query(query, params=None):
    import pandas as pd
    try:
        with conn.cursor() as cur:
            cur.execute(query, params or ())
            rows = cur.fetchall()
            if not rows:
                return pd.DataFrame()
            colnames = [desc[0] for desc in cur.description]
            return pd.DataFrame(rows, columns=colnames)
    except Exception as e:
        conn.rollback()          # <-- indispensable
        logging.error(f"Erreur get_dataframe_from_query : {e}")
        raise
        
@st.cache_data(ttl=60)
def get_stock_actuel():
    """Retourne le stock actuel (entrée - sortie) en kg."""
    entree = get_single_value("SELECT COALESCE(SUM(quantite_kg), 0) FROM stock WHERE type = 'Entrée'")
    sortie = get_single_value("SELECT COALESCE(SUM(quantite_kg), 0) FROM stock WHERE type = 'Sortie'")
    return entree - sortie
    
def safe_df(query, params=None):
    """
    Variante de get_dataframe_from_query qui normalise automatiquement
    les noms de colonnes en minuscules pour éviter les surprises PostgreSQL.
    À utiliser quand on veut ensuite accéder aux colonnes avec row['xxx'].
    """
    df = get_dataframe_from_query(query, params)
    if not df.empty:
        df.columns = [str(c).strip().lower() for c in df.columns]
    return df
    
def insert_dict(cursor, table, data):
    """
    Insère une ligne dans `table` à partir d'un dictionnaire `data` (colonne -> valeur).
    Retourne l'ID inséré si la table a une colonne `id` avec RETURNING, sinon None.
    """
    columns = data.keys()
    values = [data[col] for col in columns]
    placeholders = ', '.join(['%s'] * len(columns))
    cols = ', '.join(columns)
    query = f"INSERT INTO {table} ({cols}) VALUES ({placeholders}) RETURNING id"
    cursor.execute(query, values)
    row = cursor.fetchone()
    return row[0] if row else None
    
SQL_STOCK_MAGASINS = """
    SELECT
        m.id, m.nom, m.emplacement, m.capacite_kg, m.responsable,
        COALESCE((
            SELECT SUM(spm.poids_net_payable
                       + spm.quantite_transferee_in
                       - spm.quantite_transferee_out)
            FROM stock_par_magasin spm WHERE spm.magasin = m.nom
        ), 0)
        - COALESCE((
            SELECT SUM(v.quantite_kg) FROM ventes v
            WHERE v.id_magasin = m.id AND v.statut_livraison = 'Livré'
        ), 0)
        + COALESCE((
            SELECT SUM(a.quantite_kg) FROM ajustements_stock_magasin a
            WHERE a.id_magasin = m.id
        ), 0) AS stock_actuel
    FROM magasins m
    ORDER BY m.nom
"""
        
with st.sidebar:
    # ==============================================================
    # STYLES DU MENU LATÉRAL — VERSION CLAIRE & MODERNE
    # ==============================================================
    st.markdown("""
    <style>
        /* ============ FOND DU SIDEBAR (CLAIR) ============ */
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #FFFFFF 0%, #F8FAFC 100%);
            border-right: 1px solid #E2E8F0;
            box-shadow: 4px 0 24px rgba(15, 23, 42, 0.04);
        }

        section[data-testid="stSidebar"] > div:first-child {
            padding-top: 1.2rem;
            padding-left: 0.9rem;
            padding-right: 0.9rem;
        }

        /* ============ BRAND / LOGO ============ */
        .brand-block {
            text-align: center;
            padding: 6px 0 16px 0;
            border-bottom: 1px solid #E2E8F0;
            margin-bottom: 18px;
        }
        .brand-title {
            font-size: 15px;
            font-weight: 800;
            color: #0F172A;
            letter-spacing: 0.3px;
            margin-top: 6px;
        }
        .brand-sub {
            font-size: 10px;
            color: #94A3B8;
            letter-spacing: 1.8px;
            text-transform: uppercase;
            margin-top: 3px;
            font-weight: 600;
        }

        /* ============ CARTE UTILISATEUR (CLAIRE) ============ */
        .user-card {
            display: flex;
            align-items: center;
            gap: 12px;
            padding: 14px;
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 14px;
            margin-bottom: 16px;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.06);
            transition: all 0.2s ease;
        }
        .user-card:hover {
            box-shadow: 0 6px 16px rgba(15, 23, 42, 0.10);
            border-color: #CBD5E1;
        }
        .user-avatar {
            width: 44px;
            height: 44px;
            border-radius: 12px;
            background: linear-gradient(135deg, #8B5E3C 0%, #C99A52 100%);
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 800;
            font-size: 15px;
            color: #FFFFFF;
            letter-spacing: 0.5px;
            box-shadow: 0 4px 12px rgba(139, 94, 60, 0.28);
            flex-shrink: 0;
        }
        .user-info { min-width: 0; flex: 1; }
        .user-name {
            font-size: 14px;
            font-weight: 700;
            color: #0F172A;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }
        .user-role {
            font-size: 11px;
            color: #64748B;
            margin-top: 3px;
            font-weight: 500;
            letter-spacing: 0.2px;
        }

        /* ============ TITRE DE SECTION ============ */
        .menu-section-title {
            font-size: 10.5px;
            font-weight: 700;
            color: #94A3B8;
            text-transform: uppercase;
            letter-spacing: 2px;
            margin: 8px 0 10px 8px;
        }

        /* ============ MENU DE NAVIGATION (CLAIR + FORT CONTRASTE) ============ */
        section[data-testid="stSidebar"] div[role="radiogroup"] {
            gap: 4px !important;
        }

        section[data-testid="stSidebar"] div[role="radiogroup"] > label {
            padding: 12px 14px !important;
            border-radius: 10px !important;
            background: transparent !important;
            border: 1px solid transparent !important;
            transition: all 0.15s ease !important;
            cursor: pointer !important;
            margin: 0 !important;
            position: relative;
        }

        section[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {
            background: #F1F5F9 !important;
            border-color: #E2E8F0 !important;
            transform: translateX(2px);
        }

        /* Cacher la puce ronde par défaut */
        section[data-testid="stSidebar"] div[role="radiogroup"] > label > div:first-child {
            display: none !important;
        }

        /* Texte du menu — BIEN LISIBLE */
        section[data-testid="stSidebar"] div[role="radiogroup"] > label p {
            font-size: 14px !important;
            font-weight: 600 !important;
            color: #1E293B !important;
            margin: 0 !important;
            letter-spacing: 0.1px;
        }

        /* ============ ÉLÉMENT SÉLECTIONNÉ ============ */
        section[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) {
            background: linear-gradient(135deg, #6F452D 0%, #9A7047 100%) !important;
            border-color: #8B5E3C !important;
            box-shadow: 0 8px 20px rgba(111, 69, 45, 0.24) !important;
            transform: translateX(0);
        }
        section[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) p {
            color: #FFFFFF !important;
            font-weight: 700 !important;
        }

        /* Petite barre décorative à gauche de l'item actif */
        section[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked)::before {
            content: "";
            position: absolute;
            left: -0.9rem;
            top: 50%;
            transform: translateY(-50%);
            width: 3px;
            height: 60%;
            background: linear-gradient(180deg, #8B5E3C, #C99A52);
            border-radius: 0 4px 4px 0;
        }

        /* ============ BOUTON DÉCONNEXION ============ */
        section[data-testid="stSidebar"] button[kind="secondary"] {
            background: #FFFFFF !important;
            color: #DC2626 !important;
            border: 1px solid #FECACA !important;
            border-radius: 10px !important;
            font-weight: 600 !important;
            transition: all 0.15s ease !important;
            box-shadow: 0 2px 6px rgba(220, 38, 38, 0.06);
        }
        section[data-testid="stSidebar"] button[kind="secondary"]:hover {
            background: #FEF2F2 !important;
            border-color: #FCA5A5 !important;
            color: #B91C1C !important;
            box-shadow: 0 4px 12px rgba(220, 38, 38, 0.15);
        }

        /* ============ PIED DE SIDEBAR ============ */
        .sidebar-footer {
            margin-top: 20px;
            padding-top: 14px;
            border-top: 1px solid #E2E8F0;
            font-size: 10.5px;
            color: #94A3B8;
            text-align: center;
            letter-spacing: 0.5px;
            font-weight: 500;
        }

        /* ============ SCROLLBAR STYLÉE ============ */
        section[data-testid="stSidebar"] ::-webkit-scrollbar {
            width: 6px;
        }
        section[data-testid="stSidebar"] ::-webkit-scrollbar-track {
            background: transparent;
        }
        section[data-testid="stSidebar"] ::-webkit-scrollbar-thumb {
            background: #CBD5E1;
            border-radius: 3px;
        }
        section[data-testid="stSidebar"] ::-webkit-scrollbar-thumb:hover {
            background: #94A3B8;
        }

        /* ==========================================================
           CORRECTION NAVIGATION V2 — éléments compacts et alignés
           ========================================================== */
        section[data-testid="stSidebar"],
        section[data-testid="stSidebar"][aria-expanded="true"] {
            width: 278px !important;
            min-width: 278px !important;
        }

        section[data-testid="stSidebar"] > div:first-child {
            padding-left: 0.65rem !important;
            padding-right: 0.65rem !important;
        }

        /* Supprimer réellement les cercles radio (DOM Streamlit récent) */
        section[data-testid="stSidebar"] div[role="radiogroup"] input[type="radio"],
        section[data-testid="stSidebar"] div[role="radiogroup"] label svg {
            display: none !important;
            appearance: none !important;
        }
        section[data-testid="stSidebar"] div[role="radiogroup"] > label {
            display: flex !important;
            align-items: center !important;
            width: 100% !important;
            box-sizing: border-box !important;
            min-height: 38px !important;
            padding: 8px 10px !important;
            margin: 0 !important;
            gap: 0 !important;
        }
        section[data-testid="stSidebar"] div[role="radiogroup"] > label > div:first-child {
            display: none !important;
            width: 0 !important;
            min-width: 0 !important;
            margin: 0 !important;
            padding: 0 !important;
        }
        section[data-testid="stSidebar"] div[role="radiogroup"] > label p {
            font-size: 13px !important;
            line-height: 1.35 !important;
            white-space: normal !important;
            word-break: normal !important;
            overflow-wrap: break-word !important;
            margin: 0 !important;
        }

        /* Les sous-onglets s'adaptent à la largeur disponible :
           ils passent à la ligne au lieu de sortir de l'écran. */
        div[data-testid="stTabs"] [role="tablist"] {
            display: flex !important;
            flex-wrap: wrap !important;
            gap: 5px !important;
            width: 100% !important;
            overflow: visible !important;
            white-space: normal !important;
        }
        div[data-testid="stTabs"] button[role="tab"] {
            flex: 0 1 auto !important;
            min-width: 0 !important;
            max-width: 100% !important;
            white-space: normal !important;
            height: auto !important;
            min-height: 42px !important;
            padding: 9px 12px !important;
            line-height: 1.25 !important;
            text-align: center !important;
        }
        div[data-testid="stTabs"] button[role="tab"] p {
            white-space: normal !important;
            overflow-wrap: break-word !important;
            font-size: 13px !important;
            line-height: 1.25 !important;
        }
        div[data-testid="stTabs"] [data-testid="stTabContent"] {
            width: 100% !important;
            min-width: 0 !important;
        }

        /* Empêcher les blocs de formulaire/tableaux de forcer
           une largeur supérieure à celle de la page. */
        section.main > div,
        div[data-testid="stMainBlockContainer"] {
            min-width: 0 !important;
        }

        /* ==========================================================
           NAVIGATION FCC — boutons pleine largeur, sans radio
           ========================================================== */
        section[data-testid="stSidebar"] {
            width: 304px !important;
            min-width: 304px !important;
        }
        section[data-testid="stSidebar"] [class*="st-key-fcc_nav_container"] [data-testid="stButton"] {
            width: 100% !important;
            margin: 0 0 5px 0 !important;
        }
        section[data-testid="stSidebar"] [class*="st-key-fcc_nav_container"] [data-testid="stButton"] button {
            width: 100% !important;
            min-height: 42px !important;
            height: auto !important;
            justify-content: flex-start !important;
            text-align: left !important;
            white-space: normal !important;
            line-height: 1.25 !important;
            padding: 9px 12px !important;
            border-radius: 10px !important;
            font-size: 13px !important;
            font-weight: 600 !important;
            box-shadow: none !important;
        }
        section[data-testid="stSidebar"] [class*="st-key-fcc_nav_container"] [data-testid="stButton"] button p {
            text-align: left !important;
            white-space: normal !important;
            overflow-wrap: anywhere !important;
            line-height: 1.25 !important;
            margin: 0 !important;
        }
        section[data-testid="stSidebar"] [class*="st-key-fcc_nav_container"] [data-testid="stButton"] button[kind="secondary"] {
            background: transparent !important;
            color: #334155 !important;
            border: 1px solid transparent !important;
        }
        section[data-testid="stSidebar"] [class*="st-key-fcc_nav_container"] [data-testid="stButton"] button[kind="secondary"]:hover {
            background: #F3EDE7 !important;
            color: #6F452D !important;
            border-color: #E7D8CA !important;
        }
        section[data-testid="stSidebar"] [class*="st-key-fcc_nav_container"] [data-testid="stButton"] button[kind="primary"] {
            background: linear-gradient(135deg, #6F452D 0%, #9A7047 100%) !important;
            color: #FFFFFF !important;
            border: 1px solid #8B5E3C !important;
            box-shadow: 0 5px 13px rgba(111, 69, 45, 0.18) !important;
        }
        section[data-testid="stSidebar"] [class*="st-key-fcc_nav_container"] [data-testid="stButton"] button[kind="primary"]:hover {
            filter: brightness(1.04);
        }
    </style>
    """, unsafe_allow_html=True)

    # ==============================================================
    # BLOC MARQUE / LOGO
    # ==============================================================
    if os.path.exists("Logo-FCC.png"):
        col_logo_sb = st.columns([1, 2, 1])[1]
        with col_logo_sb:
            st.image("Logo-FCC.png", use_container_width=True)
    st.markdown("""
        <div class="brand-block">
            <div class="brand-title">FRIENDS TRADING</div>
            <div class="brand-sub">ERP · Gestion Cacao</div>
        </div>
    """, unsafe_allow_html=True)

    # ==============================================================
    # CARTE UTILISATEUR (avec avatar à initiales)
    # ==============================================================
    role_badges = {
        "Admin": "🔴 Administrateur",
        "Direction": "🟣 Direction",
        "Employé": "🟢 Employé",
        "Employe": "🟢 Employé",
    }
    badge = role_badges.get(st.session_state.role, f"⚪ {st.session_state.role}")

    # Calcul des initiales
    nom_complet = st.session_state.username or "Utilisateur"
    mots = [m for m in nom_complet.split() if m]
    if len(mots) >= 2:
        initiales = (mots[0][0] + mots[1][0]).upper()
    elif len(mots) == 1:
        initiales = mots[0][:2].upper()
    else:
        initiales = "U"

    st.markdown(f"""
        <div class="user-card">
            <div class="user-avatar">{initiales}</div>
            <div class="user-info">
                <div class="user-name">👤 {nom_complet}</div>
                <div class="user-role">{badge}</div>
            </div>
        </div>
    """, unsafe_allow_html=True)

    # ==============================================================
    # BOUTON DÉCONNEXION
    # ==============================================================
    if st.button("🚪 Déconnexion", use_container_width=True):
        log_action("Déconnexion")
        st.session_state.logged_in = False
        st.rerun()

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    # ==============================================================
    # LISTE DE RÉFÉRENCE DES ONGLETS
    # ==============================================================
    ONGLETS_DISPONIBLES = [
        "🏠 Tableau de Bord",
        "📦 Mouvements de Stock",
        "🎒 Mouvements de Sacs",
        "🧾 Achats (Entrees)",
        "🛍️ Ventes (Sorties)",
        "👥 Clients",
        "🤝 Fournisseurs",
        "💰 Préfinancement Fournisseurs",
        "🏗️ Prestataires & Transitaires",
        "📝 Contrats",
        "🏪 Magasins",
        "👑 Espace Direction",
        "⚙️ Administration & Backup"
    ]

    # ==============================================================
    # RÉCUPÉRATION DES PERMISSIONS
    # ==============================================================
    permissions_raw = st.session_state.get("permissions_raw", None)

    if permissions_raw is not None and permissions_raw != "":
        menus_autorises = [m.strip() for m in permissions_raw.split(",") if m.strip()]
        menus = [m for m in menus_autorises if m in ONGLETS_DISPONIBLES]
    else:
        if st.session_state.role == "Admin":
            menus = ONGLETS_DISPONIBLES.copy()
        else:
            menus = [m for m in ONGLETS_DISPONIBLES if m != "⚙️ Administration & Backup"]

    if not menus:
        menus = ["🏠 Tableau de Bord"]

    # ==============================================================
    # TITRE DU MENU + RADIO STYLÉ
    # ==============================================================
    st.markdown(
        '<div class="menu-section-title">📋 Navigation</div>',
        unsafe_allow_html=True
    )

    # Navigation principale FCC : vrais boutons, et non des boutons radio.
    # La sélection est conservée dans session_state et les permissions existantes
    # continuent de déterminer la liste `menus` affichée.
    cle_nav = "fcc_navigation_active"
    if st.session_state.get(cle_nav) not in menus:
        st.session_state[cle_nav] = menus[0]

    with st.container(key="fcc_nav_container"):
        for i, menu_item in enumerate(menus):
            est_actif = (st.session_state.get(cle_nav) == menu_item)
            if st.button(
                menu_item,
                key=f"fcc_nav_item_{i}",
                type="primary" if est_actif else "secondary",
                use_container_width=True,
                help=f"Ouvrir le module {menu_item}"
            ):
                st.session_state[cle_nav] = menu_item
                st.rerun()

    choix = st.session_state[cle_nav]

    # ==============================================================
    # PIED DE SIDEBAR
    # ==============================================================
    st.markdown(
        f"""
        <div class="sidebar-footer">
            {len(menus)} module{'s' if len(menus) > 1 else ''} accessible{'s' if len(menus) > 1 else ''}
            <br>ERP FCC · v2.0
        </div>
        """,
        unsafe_allow_html=True
    )
# ==========================================
# 7. PAGES DE L'APPLICATION
# ==========================================

import plotly.graph_objects as go

if choix == "🏠 Tableau de Bord":
    # ---------------------------------------------------------
    # 0. INJECTION CSS (Pour sublimer les cartes et l'en-tête)
    # ---------------------------------------------------------
    st.markdown("""
        <style>
            /* Style pour l'en-tête */
            .dashboard-header {
                background: linear-gradient(125deg, #38271E 0%, #6F452D 58%, #8B5E3C 100%);
                padding: 1.8rem 2rem;
                border-radius: 16px;
                color: white;
                margin-bottom: 2rem;
                box-shadow: 0 12px 28px -8px rgba(56,39,30,0.28);
            }
            .dashboard-header h1 {
                color: #FFFFFF !important;
                font-weight: 700 !important;
                margin-bottom: 0.2rem !important;
            }
            .dashboard-header p {
                color: #94A3B8 !important;
                font-size: 1.05rem;
                margin: 0;
            }
            /* Style pour la banner de balance */
            .balance-card {
                padding: 1.2rem;
                border-radius: 12px;
                text-align: center;
                font-weight: 600;
                font-size: 1.2rem;
                margin-top: 1rem;
            }
            .balance-positive {
                background-color: #ECFDF5;
                color: #065F46;
                border: 1px solid #A7F3D0;
            }
            .balance-negative {
                background-color: #FEF2F2;
                color: #991B1B;
                border: 1px solid #FECACA;
            }
        </style>
    """, unsafe_allow_html=True)

    # ---------------------------------------------------------
    # 1. EN-TÊTE DASHBOARD
    # ---------------------------------------------------------
    st.markdown("""
        <div class="dashboard-header">
            <h1>🏠 Tableau de Bord Général</h1>
            <p>Vue d'ensemble stratégique et analytique en temps réel — <b>Friends Cameroon Commodities</b></p>
        </div>
    """, unsafe_allow_html=True)

    # ---------------------------------------------------------
    # 2. RÉCUPÉRATION DES DONNÉES GLOBALES (AVEC DEVISE)
    # ---------------------------------------------------------
    def get_val(q, default=0):
        with conn.cursor() as cur:
            cur.execute(q)
            row = cur.fetchone()
            return row[0] if row and row[0] is not None else default

    try:
        # --- Achats (toujours en FCFA) ---
        tot_achats = get_val("SELECT COALESCE(SUM(total), 0) FROM achats WHERE statut != 'En attente de facturation'")
        dette_fournisseurs = get_val("""
    SELECT COALESCE(SUM(
        a.total - COALESCE(a.montant_avance, 0)
        - COALESCE((SELECT SUM(montant_impute) FROM imputations_prefinancements WHERE id_achat = a.id), 0)
    ), 0)
    FROM achats a WHERE a.statut != 'En attente de facturation'
""")
        total_volume_achete = get_val("SELECT COALESCE(SUM(quantite_kg), 0) FROM achats WHERE statut != 'En attente de facturation'")

        # --- Ventes : regrouper par devise ---
        ventes_par_devise = {}
        creances_par_devise = {}
        
        with conn.cursor() as cur:
            # Totaux des ventes (toutes confondues)
            cur.execute("""
                SELECT devise, COALESCE(SUM(total), 0)
                FROM ventes
                GROUP BY devise
            """)
            for row in cur.fetchall():
                ventes_par_devise[row[0]] = row[1]
        
            # Créances = tout ce qui n'est PAS totalement payé
            cur.execute("""
                SELECT devise, COALESCE(SUM(total), 0)
                FROM ventes
                WHERE statut_paiement IS DISTINCT FROM 'Payé en totalité'
                GROUP BY devise
            """)
            for row in cur.fetchall():
                creances_par_devise[row[0]] = row[1]

            # Créances clients par devise
            cur.execute("""
                SELECT devise, COALESCE(SUM(total), 0) 
                FROM ventes 
                WHERE statut_paiement != 'Payé' 
                GROUP BY devise
            """)
            for row in cur.fetchall():
                creances_par_devise[row[0]] = row[1]

            # Volume total vendu (kg) - pas de devise
            cur.execute("SELECT COALESCE(SUM(quantite_kg), 0) FROM ventes WHERE statut != 'En attente de facturation'")
            total_volume_vendu = cur.fetchone()[0] or 0

            # --- Stock (Aligné sur SQL_STOCK_MAGASINS) ---
            df_stock_global = get_dataframe_from_query(SQL_STOCK_MAGASINS)
            if not df_stock_global.empty:
                stock_actuel = float(pd.to_numeric(df_stock_global["stock_actuel"], errors="coerce").fillna(0).sum())
            else:
                stock_actuel = 0.0

        # --- Taux de change (à personnaliser) ---
        TAUX_CHANGE = {
            'XAF': 1.0,
            'EUR': 655.957,   # 1 EUR = 655.957 XAF
            'USD': 600.0,     # Exemple, à ajuster
            'GBP': 750.0,     # Exemple
        }

        # Calcul du total des ventes en FCFA (pour la balance)
        tot_ventes_xaf = 0.0
        for devise, montant in ventes_par_devise.items():
            tot_ventes_xaf += montant * TAUX_CHANGE.get(devise, 1.0)

        benefice_brut = tot_ventes_xaf - tot_achats

    except Exception as e:
        st.error(f"❌ Erreur lors du chargement des données du tableau de bord : {e}")
        st.stop()

    # ---------------------------------------------------------
    # 3. AFFICHAGE DES KPIS (avec devises pour les ventes)
    # ---------------------------------------------------------
    st.markdown("### 💰 Santé Financière")
    with st.container(border=True):
        f1, f2, f3, f4 = st.columns(4)

        # Dépenses (Achats) – toujours en FCFA
        f1.metric("Dépenses (Achats)", f"{tot_achats:,.0f} FCFA".replace(",", " "))

        # Revenus (Ventes) – affichage par devise
        if ventes_par_devise:
            # On construit une chaîne du type "54 000 EUR, 120 000 XAF"
            parts = []
            for devise, montant in sorted(ventes_par_devise.items()):
                parts.append(f"{montant:,.0f} {devise}".replace(",", " "))
            f2.metric("Revenus (Ventes)", ", ".join(parts))
        else:
            f2.metric("Revenus (Ventes)", "0 FCFA")

        # Dette Fournisseurs – toujours en FCFA
        avances_prefin = get_val("""
            SELECT COALESCE(SUM(pf.montant_verse - COALESCE((
                SELECT SUM(montant_impute) FROM imputations_prefinancements
                WHERE id_prefinancement = pf.id
            ), 0)), 0)
            FROM prefinancements_fournisseurs pf
            WHERE pf.statut IN ('VERSE','PARTIELLEMENT_RECUPERE')
        """)
        
        dette_nette = float(dette_fournisseurs) - float(avances_prefin)
        
        avances_prefin_f = float(avances_prefin)
        dette_nette = float(dette_fournisseurs) - avances_prefin_f
        
        f3.metric(
            "Dette Fournisseurs (nette)",
            f"{dette_nette:,.0f} FCFA".replace(",", " "),
            delta=f"dont {avances_prefin_f:,.0f} F d'avances" if avances_prefin_f > 0 else None,
            delta_color="normal"
        )

        # Créances Clients – par devise
        if creances_par_devise:
            parts = []
            for devise, montant in sorted(creances_par_devise.items()):
                parts.append(f"{montant:,.0f} {devise}".replace(",", " "))
            f4.metric("Créances Clients", ", ".join(parts), delta="+À recouvrir", delta_color="normal")
        else:
            f4.metric("Créances Clients", "0 FCFA", delta="+À recouvrir", delta_color="normal")

        # Banner dynamique de la balance commerciale (en FCFA)
        balance_class = "balance-positive" if benefice_brut >= 0 else "balance-negative"
        balance_icon = "📈" if benefice_brut >= 0 else "📉"
        st.markdown(f"""
            <div class="balance-card {balance_class}">
                {balance_icon} Balance Commerciale Brute (en FCFA) : <b>{benefice_brut:,.0f} FCFA</b>
            </div>
        """, unsafe_allow_html=True)

    st.write("") # Espacement

    # --- SECTION LOGISTIQUE & STOCKS (inchangée) ---
    st.markdown("### 📦 Mouvements & Stocks Physiques (Cacao)")
    with st.container(border=True):
        l1, l2, l3 = st.columns(3)
        l1.metric("Total Acheté (Historique)", f"{total_volume_achete:,.0f} kg".replace(",", " "))
        l2.metric("Total Vendu (Historique)", f"{total_volume_vendu:,.0f} kg".replace(",", " "))

        delta_val = total_volume_achete - total_volume_vendu
        l3.metric(
            "Stock Actuel Disponible",
            f"{stock_actuel:,.0f} kg".replace(",", " "),
            delta=f"{delta_val:,.0f} kg (Théorique)".replace(",", " ")
        )

    st.write("")

    # ---------------------------------------------------------
    # 4. GRAPHIQUE PROFESSIONNEL (PLOTLY) – FLUX ACHATS / VENTES
    # ---------------------------------------------------------
    st.markdown("### 📊 Évolution Temporelle des Flux (kg)")

    # =========================================================
    # ACHATS
    # =========================================================
    with conn.cursor() as cur:
        cur.execute("""
            SELECT
                DATE(date) AS "Jour",
                COALESCE(SUM(quantite_kg), 0) AS "Achats"
            FROM achats
            GROUP BY DATE(date)
            ORDER BY DATE(date)
        """)

        rows_achats = cur.fetchall()
        colnames_achats = [desc[0] for desc in cur.description]

    df_achats = pd.DataFrame(
        rows_achats,
        columns=colnames_achats
    )

    # =========================================================
    # VENTES
    # =========================================================
    with conn.cursor() as cur:
        cur.execute("""
            SELECT
                DATE(date_vente) AS "Jour",
                COALESCE(SUM(quantite_kg), 0) AS "Ventes"
            FROM ventes
            GROUP BY DATE(date_vente)
            ORDER BY DATE(date_vente)
        """)

        rows_ventes = cur.fetchall()
        colnames_ventes = [desc[0] for desc in cur.description]

    df_ventes = pd.DataFrame(
        rows_ventes,
        columns=colnames_ventes
    )

    # =========================================================
    # NORMALISATION DES DATAFRAMES
    # =========================================================

    # Nettoyage des noms de colonnes
    df_achats.columns = df_achats.columns.astype(str).str.strip()
    df_ventes.columns = df_ventes.columns.astype(str).str.strip()

    # Sécurité : garantir la présence de Jour
    if "Jour" not in df_achats.columns:
        st.error(
            f"❌ La colonne 'Jour' est absente de df_achats. "
            f"Colonnes reçues : {list(df_achats.columns)}"
        )
        st.stop()

    if "Jour" not in df_ventes.columns:
        st.error(
            f"❌ La colonne 'Jour' est absente de df_ventes. "
            f"Colonnes reçues : {list(df_ventes.columns)}"
        )
        st.stop()

    # Conversion des dates
    df_achats["Jour"] = pd.to_datetime(
        df_achats["Jour"],
        errors="coerce"
    )

    df_ventes["Jour"] = pd.to_datetime(
        df_ventes["Jour"],
        errors="coerce"
    )

    # Conversion des quantités
    df_achats["Achats"] = pd.to_numeric(
        df_achats["Achats"],
        errors="coerce"
    ).fillna(0)

    df_ventes["Ventes"] = pd.to_numeric(
        df_ventes["Ventes"],
        errors="coerce"
    ).fillna(0)

    # Suppression des dates invalides
    df_achats = df_achats.dropna(subset=["Jour"])
    df_ventes = df_ventes.dropna(subset=["Jour"])

    # =========================================================
    # FUSION
    # =========================================================

    df_merged = pd.merge(
        df_achats[["Jour", "Achats"]],
        df_ventes[["Jour", "Ventes"]],
        on="Jour",
        how="outer"
    )

    df_merged["Achats"] = df_merged["Achats"].fillna(0)
    df_merged["Ventes"] = df_merged["Ventes"].fillna(0)

    df_merged = df_merged.sort_values(
        "Jour"
    ).reset_index(drop=True)

    # =========================================================
    # AFFICHAGE DU GRAPHIQUE
    # =========================================================

    if not df_merged.empty:

        # -----------------------------------------------------
        # IMPORTANT :
        # Conversion pandas -> listes Python simples
        # Évite le problème Plotly / Narwhals / Python 3.14
        # -----------------------------------------------------

        jours = (
            df_merged["Jour"]
            .dt.strftime("%Y-%m-%d")
            .tolist()
        )

        achats = (
            pd.to_numeric(
                df_merged["Achats"],
                errors="coerce"
            )
            .fillna(0)
            .astype(float)
            .tolist()
        )

        ventes = (
            pd.to_numeric(
                df_merged["Ventes"],
                errors="coerce"
            )
            .fillna(0)
            .astype(float)
            .tolist()
        )

        # -----------------------------------------------------
        # CRÉATION DU GRAPHIQUE
        # -----------------------------------------------------

        fig = go.Figure()

        # =========================
        # ACHATS
        # =========================

        fig.add_trace(
            go.Scatter(
                x=jours,
                y=achats,
                name="Achats (Entrées)",
                mode="lines+markers",
                line=dict(
                    width=3,
                    color="#D97706"
                ),
                fill="tozeroy",
                fillcolor="rgba(217, 119, 6, 0.10)"
            )
        )

        # =========================
        # VENTES
        # =========================

        fig.add_trace(
            go.Scatter(
                x=jours,
                y=ventes,
                name="Ventes (Sorties)",
                mode="lines+markers",
                line=dict(
                    width=3,
                    color="#059669"
                ),
                fill="tozeroy",
                fillcolor="rgba(5, 150, 105, 0.10)"
            )
        )

        # -----------------------------------------------------
        # MISE EN FORME
        # -----------------------------------------------------

        fig.update_layout(
            template="plotly_white",
            margin=dict(
                l=20,
                r=20,
                t=30,
                b=20
            ),
            height=380,
            hovermode="x unified",
            xaxis_title="Date",
            yaxis_title="Quantité (kg)",
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1
            )
        )

        # -----------------------------------------------------
        # AFFICHAGE
        # -----------------------------------------------------

        st.plotly_chart(
            fig,
            use_container_width=True,
            key="dashboard_flux_achats_ventes"
        )

    else:

        st.info(
            "💡 Aucune donnée d'achat ou de vente disponible "
            "pour afficher l'évolution temporelle."
        )
    # ---------------------------------------------------------
    # 5. RECHERCHE INTELLIGENTE STYLE MOTEUR (inchangée)
    # ---------------------------------------------------------
    st.markdown("### 🔎 Moteur de Recherche Rapide")

    with st.container(border=True):
        search_term = st.text_input(
            "Recherche globale dans l'application",
            placeholder="Entrez un nom de client, fournisseur, N° de Lot ou Contrat...",
            label_visibility="collapsed"
        )

        if search_term:
            param = f"%{search_term}%"
            st.markdown(f"**Résultats de la recherche pour :** `{search_term}`")

            col_a, col_v = st.columns(2)

            # --- Recherche Achats ---
            with col_a:
                try:
                    query_achats = """
                        SELECT a.date as Date, a.numero_de_lot as Lot, f.nom as Fournisseur,
                               a.quantite_kg as Quantite, a.total as Total
                        FROM achats a
                        JOIN fournisseurs f ON a.id_fournisseur = f.id
                        WHERE f.nom LIKE %s OR a.numero_de_lot LIKE %s OR a.numero_contrat LIKE %s
                        LIMIT 5
                    """
                    df_search_a = get_dataframe_from_query(query_achats, params=(param, param, param))
                    if not df_search_a.empty:
                        st.caption("🛒 **Achats trouvés**")
                        st.dataframe(
                            df_search_a,
                            use_container_width=True,
                            hide_index=True,
                            column_config={
                                "Quantite": st.column_config.NumberColumn("Quantité", format="%d kg"),
                                "Total": st.column_config.NumberColumn("Total", format="%d FCFA")
                            }
                        )
                    else:
                        st.caption("🛒 Aucun achat ne correspond.")
                except Exception as e:
                    logging.error(f"Erreur recherche achats: {e}")

            # --- Recherche Ventes ---
            with col_v:
                try:
                    query_ventes = """
                        SELECT v.date_vente as Date, c.nom as Client, v.quantite_kg as Quantite,
                               v.total as Total, v.devise as Devise
                        FROM ventes v
                        JOIN clients c ON v.id_client = c.id
                        WHERE c.nom LIKE %s
                        LIMIT 5
                    """
                    df_search_v = get_dataframe_from_query(query_ventes, params=(param,))
                    if not df_search_v.empty:
                        st.caption("🤝 **Ventes trouvées**")
                        st.dataframe(
                            df_search_v,
                            use_container_width=True,
                            hide_index=True,
                            column_config={
                                "Quantite": st.column_config.NumberColumn("Quantité", format="%d kg"),
                                "Total": st.column_config.NumberColumn("Total", format="%d {Devise}")
                            }
                        )
                    else:
                        st.caption("🤝 Aucune vente ne correspond.")
                except Exception as e:
                    logging.error(f"Erreur recherche ventes: {e}")
                    
elif choix == "🧾 Achats (Entrees)":
    st.title("🧾 Facturation des Réceptions")
    st.markdown(
        "Transformez un Bon de Réception (BR) en facture fournisseur. "
        "**La réception physique se fait dans 🏪 Magasins → 📥 RÉCEPTION (BR)**."
    )
    st.divider()

    if "dernier_achat_traite" not in st.session_state:
        st.session_state.dernier_achat_traite = ""

    tab1, tab2, tab3 = st.tabs([
        "🛒 Facturer un BR",
        "📄 Historique & Documents",
        "💸 Règlement des Dettes"
    ])

    
    # ==========================================
    # TAB 2 : HISTORIQUE GÉNÉRAL
    # ==========================================
    with tab2:
        # Utilisation de get_dataframe_from_query pour éviter SQLAlchemy
        df = get_dataframe_from_query("""
            SELECT 
                a.id, 
                a.date, 
                f.nom AS "Fournisseur", 
                a.numero_de_lot AS "N° Lot", 
                a.quantite_kg AS "Qte (kg)", 
                a.prix_unitaire AS "PU", 
                a.total AS "Total Net (FCFA)", 
                (COALESCE(a.montant_avance, 0) 
                 + COALESCE((SELECT SUM(ip.montant_impute) 
                             FROM imputations_prefinancements ip 
                             WHERE ip.id_achat = a.id), 0)
                ) AS "Avance Versée (FCFA)", 
                (a.total 
                 - COALESCE(a.montant_avance, 0) 
                 - COALESCE((SELECT SUM(ip.montant_impute) 
                             FROM imputations_prefinancements ip 
                             WHERE ip.id_achat = a.id), 0)
                ) AS "Reste à Payer", 
                a.statut AS "Statut", 
                a.numero_contrat AS "N° Contrat", 
                a.poids_brut AS "Poids Brut", 
                a.poids_net AS "Poids Net", 
                f.numero_de_compte AS "N° Compte Fournisseur",
                f.id AS "id_fourn", 
                a.deductions AS "Deductions", 
                a.libelle_deductions AS "Motif Déduction"
            FROM achats a 
            JOIN fournisseurs f ON a.id_fournisseur = f.id
            WHERE a.statut != 'En attente de facturation' 
            ORDER BY a.id DESC
        """)

        if not df.empty:
            st.markdown("### 📊 Vue d'Ensemble")
            kpi1, kpi2, kpi3 = st.columns(3)
            kpi1.metric("Volume Total (kg)", f"{df['Qte (kg)'].sum():,.0f}")
            kpi2.metric("Achats Validés (FCFA)", f"{df['Total Net (FCFA)'].sum():,.0f}")
            kpi3.metric("Dettes Fournisseurs (FCFA)", f"{df['Reste à Payer'].sum():,.0f}", delta_color="inverse")

            st.markdown("<br>", unsafe_allow_html=True)
            filtre_f = st.text_input("🔎 Recherche rapide par fournisseur...", placeholder="Tapez un nom...")
            if filtre_f:
                df = df[df["Fournisseur"].str.contains(filtre_f, case=False, na=False)]

            st.dataframe(
                df, use_container_width=True, hide_index=True,
                column_config={
                    "PU": st.column_config.NumberColumn(format="%d FCFA"),
                    "Total Net (FCFA)": st.column_config.NumberColumn(format="%d FCFA"),
                    "Avance Versée (FCFA)": st.column_config.NumberColumn(format="%d FCFA"),
                    "Reste à Payer": st.column_config.NumberColumn(format="%d FCFA"),
                    "Deductions": st.column_config.NumberColumn(format="%d FCFA")
                }
            )

            st.divider()
            st.markdown("### 🖨️ Pôle Documentaire")

            col_gen, col_dl = st.columns(2)

            with col_gen:
                with st.container(border=True):
                    st.subheader("1. Éditer un nouveau document")
                    # Convertir les lignes en listes pour le selectbox
                    rows = df.values.tolist()
                    sel = st.selectbox(
                        "Sélectionner un achat :", rows,
                        format_func=lambda x: f"Lot: {x[3]} | {x[2]} (Net: {x[6]:,.0f} F)"
                    )

                    if sel:
                        id_f_selectionne, compte_principal = sel[14], sel[13]
                        comptes_annexes = fetch_all(
                            "SELECT type_compte, nom_institution, numero_compte, titulaire FROM comptes_fournisseurs WHERE id_fournisseur = %s",
                            (id_f_selectionne,)
                        )

                        options_paiement = [f"[Bancaire] {compte_principal}"] if compte_principal and compte_principal != "N/A" else []
                        options_paiement.extend([f"[{c[0]}] {c[1]} - {c[2]} ({c[3]})" for c in comptes_annexes])
                        options_paiement.extend(["[Espèces] Paiement Cash", "[Chèque] Paiement par Chèque", "[Mobile Money] Paiement par Mobile Money"])

                        compte_choisi = st.selectbox("💳 Mode de règlement :", options_paiement)
                        mode_regl_propre = compte_choisi.split("]")[0].replace("[", "").strip()
                        compte_propre = "N/A" if mode_regl_propre in ["Espèces", "Mobile Money", "Chèque"] else compte_choisi.split("] ", 1)[1].strip()

                        data_p = {
                            "num_paiement": f"PAY-{sel[0]}-{sel[3]}",
                            "date": sel[1],
                            "fournisseur": sel[2],
                            "num_contrat": sel[10] or "N/A",
                            "num_lot": sel[3] or "N/A",
                            "mode_reglement": mode_regl_propre,
                            "num_compte": compte_propre,
                            "total": float(sel[6]),
                            "versement": float(sel[7]),
                            "reste": float(sel[8]),
                            "deductions": float(sel[15]) if sel[15] else 0.0,
                            "libelle_deductions": sel[16] or ""
                        }

                        if st.button("📄 Bordereau de Paiement", use_container_width=True):
                            with conn.cursor() as cur:
                                cur.execute("""
                                    INSERT INTO documents_generes (type_doc, reference, montant, demandeur, description, statut)
                                    VALUES (%s, %s, %s, %s, %s, %s)
                                """, ('bon_paiement', data_p.get('num_paiement'), data_p.get('total'),
                                      st.session_state.get('username', 'Agent'), 'Bordereau de détail', 'EN_ATTENTE'))
                                conn.commit()
                            st.toast("📥 Bordereau soumis avec succès !")

                        if st.button("💵 Bon de Caisse (Acompte)", use_container_width=True):
                            with conn.cursor() as cur:
                                cur.execute("""
                                    INSERT INTO documents_generes (type_doc, reference, montant, demandeur, description, statut)
                                    VALUES (%s, %s, %s, %s, %s, %s)
                                """, ('bon_caisse', data_p.get('num_paiement'), data_p.get('versement'),
                                      st.session_state.get('username', 'Agent'), 'Bon de caisse / Acompte', 'EN_ATTENTE'))
                                conn.commit()
                            st.toast("📥 Bon de Caisse soumis !")

                        if float(sel[8]) > 0:
                            if st.button("📝 Reconnaissance Dette", use_container_width=True):
                                with conn.cursor() as cur:
                                    cur.execute("""
                                        INSERT INTO documents_generes (type_doc, reference, montant, demandeur, description, statut)
                                        VALUES (%s, %s, %s, %s, %s, %s)
                                    """, ('engagement_dette', data_p.get('num_paiement'), float(sel[8]),
                                          st.session_state.get('username', 'Agent'), 'Reconnaissance de dette', 'EN_ATTENTE'))
                                    conn.commit()
                                st.toast("📥 Engagement de dette soumis !")
                        else:
                            st.success("✅ Achat soldé, aucune dette.")

            with col_dl:
                with st.container(border=True):
                    st.subheader("2. Télécharger les validés")
            
                    df_valides = get_dataframe_from_query(
                        """
                        SELECT id, type_doc, reference, montant, demandeur,
                               description, statut
                        FROM documents_generes
                        WHERE statut = 'VALIDE'
                        ORDER BY id DESC
                        """
                    )
            
                    if df_valides.empty:
                        st.info("ℹ️ Aucun document validé disponible.")
            
                    else:
                        doc_sel = st.selectbox(
                            "Sélectionner un document PDF :",
                            df_valides.values.tolist(),
                            format_func=lambda x: f"[{x[1].upper()}] Réf: {x[2]}"
                        )
            
                        if doc_sel:
                            id_doc, type_doc, ref_doc = doc_sel[0], doc_sel[1], doc_sel[2]
            
                            # =====================================================
                            # SÉLECTION DU COMPTE BANCAIRE
                            # =====================================================
                            st.markdown("---")
                            st.markdown("**🏦 Choix du compte bancaire pour le PDF**")
            
                            id_achat_temp = None
            
                            if ref_doc:
                                if ref_doc.startswith("PAY-PREF-"):
                                    id_achat_temp = None
            
                                elif ref_doc.startswith("PAY-"):
                                    match = re.match(r"^PAY-(\d+)(?:-|$)", ref_doc)
                                    if match:
                                        id_achat_temp = int(match.group(1))
            
                                elif ref_doc.startswith("REG-"):
                                    match = re.search(r"REG-(\d+)-", ref_doc)
                                    if match:
                                        id_achat_temp = int(match.group(1))
            
                            compte_a_utiliser = "N/A"
            
                            if id_achat_temp:
                                id_f_temp_row = fetch_one(
                                    "SELECT id_fournisseur FROM achats WHERE id = %s",
                                    (id_achat_temp,)
                                )
            
                                if id_f_temp_row:
                                    id_f_temp = id_f_temp_row[0]
            
                                    comptes_dispo = fetch_all(
                                        """
                                        SELECT numero_compte, nom_institution
                                        FROM comptes_fournisseurs
                                        WHERE id_fournisseur = %s
                                        """,
                                        (id_f_temp,)
                                    )
            
                                    if comptes_dispo:
                                        options_comptes = [
                                            f"{c[0]} ({c[1]})" for c in comptes_dispo
                                        ]
            
                                        compte_a_utiliser = st.selectbox(
                                            "Sélectionner le compte à afficher sur le PDF :",
                                            options_comptes,
                                            key=f"compte_pdf_{id_doc}"
                                        )
                                    else:
                                        st.warning(
                                            "Aucun compte secondaire trouvé pour ce fournisseur. "
                                            "Le compte principal sera utilisé."
                                        )
            
                            # =====================================================
                            # GÉNÉRATION DU PDF
                            # =====================================================
                            if st.button(
                                "🖨️ Générer le PDF",
                                type="primary",
                                use_container_width=True,
                                key=f"generer_pdf_{id_doc}"
                            ):
                                try:
                                    res_pdf = None
                                    pdf_bytes = None
                                    path_pdf = None
            
                                    row_sign = fetch_one(
                                        "SELECT signataire FROM documents_generes WHERE id = %s",
                                        (id_doc,)
                                    )
                                    signataire_doc = row_sign[0] if row_sign else None
            
                                    cachet_a_utiliser = None
            
                                    if signataire_doc:
                                        res_cachet = fetch_one(
                                            """
                                            SELECT fichier_cachet
                                            FROM cachets_direction
                                            WHERE role_signataire = %s
                                            """,
                                            (signataire_doc,)
                                        )
                                        cachet_a_utiliser = (
                                            res_cachet[0] if res_cachet else None
                                        )
            
                                    if not cachet_a_utiliser:
                                        res_cachet = fetch_one(
                                            """
                                            SELECT fichier_cachet
                                            FROM cachets_direction
                                            WHERE role_signataire = 'DG'
                                            """
                                        )
                                        cachet_a_utiliser = (
                                            res_cachet[0] if res_cachet else None
                                        )
            
                                    row_code = fetch_one(
                                        """
                                        SELECT code_verification, montant
                                        FROM documents_generes
                                        WHERE id = %s
                                        """,
                                        (id_doc,)
                                    )
            
                                    code_verif = row_code[0] if row_code else None
                                    montant_doc = (
                                        float(row_code[1] or 0) if row_code else 0.0
                                    )

                                    
                                    # =====================================================
                                    # CAS 1 : BON DE PAIEMENT D'UN PREFINANCEMENT
                                    # =====================================================
                                    if ref_doc.startswith("PAY-PREF-"):
                                    
                                        ref_pref = ref_doc.replace("PAY-", "", 1)
                                    
                                        pref_data = fetch_one("""
                                            SELECT
                                                pf.id,
                                                f.nom,
                                                pf.montant_accorde,
                                                pf.numero_contrat,
                                                pf.observations
                                            FROM prefinancements_fournisseurs pf
                                            JOIN fournisseurs f ON f.id = pf.id_fournisseur
                                            WHERE pf.reference = %s
                                        """, (ref_pref,))
                                    
                                        if not pref_data:
                                            st.error(f"Préfinancement introuvable : {ref_pref}")
                                            st.stop()
                                    
                                        data_paiement = {
                                            "num_paiement": ref_doc,
                                            "date": datetime.now().strftime("%d/%m/%Y"),
                                            "fournisseur": pref_data[1],
                                            "num_lot": "N/A - PREFINANCEMENT",
                                            "num_contrat": pref_data[3] or "Avance générale",
                                            "quantite_kg": 0.0,
                                            "prix_unitaire": 0.0,
                                            "total": float(pref_data[2] or 0),
                                            "poids_net": 0.0,
                                            "deductions": 0.0,
                                            "libelle_deductions": "Aucune",
                                            "mode_reglement": "Virement bancaire",
                                            "code_verification": code_verif,
                                            "montant_regle": montant_doc,
                                            "versement": montant_doc,
                                            "reste": 0.0,
                                            "num_compte": compte_a_utiliser
                                        }
                                    
                                        res_pdf = generer_bon_paiement_pdf(
                                            data_paiement=data_paiement,
                                            type_document=type_doc,
                                            signataire=signataire_doc or "DG",
                                            cachet_blob=cachet_a_utiliser
                                        )
                                    
                                    # =====================================================
                                    # CAS 2 : BON DE PAIEMENT D'UN ACHAT CLASSIQUE
                                    # =====================================================
                                    else:
                                    
                                        if not id_achat_temp:
                                            st.error(
                                                f"Impossible de retrouver l'achat associé à {ref_doc}."
                                            )
                                            st.stop()
                                    
                                        row = fetch_one("""
                                            SELECT
                                                a.id,
                                                a.numero_de_lot,
                                                f.nom,
                                                a.quantite_kg,
                                                a.prix_unitaire,
                                                a.total,
                                                a.montant_avance,
                                                a.numero_contrat,
                                                a.poids_net,
                                                a.deductions,
                                                a.libelle_deductions
                                            FROM achats a
                                            JOIN fournisseurs f ON a.id_fournisseur = f.id
                                            WHERE a.id = %s
                                        """, (id_achat_temp,))
                                    
                                        if not row:
                                            st.error("Achat introuvable.")
                                            st.stop()
                                    
                                        total_achat = float(row[5] or 0)
                                        avance_actuelle = float(row[6] or 0)
                                    
                                        data_paiement = {
                                            "num_paiement": ref_doc,
                                            "date": datetime.now().strftime("%d/%m/%Y"),
                                            "fournisseur": row[2],
                                            "num_lot": row[1],
                                            "num_contrat": row[7] or "N/A",
                                            "quantite_kg": float(row[3] or 0),
                                            "prix_unitaire": float(row[4] or 0),
                                            "total": total_achat,
                                            "poids_net": float(row[8] or 0),
                                            "deductions": float(row[9] or 0),
                                            "libelle_deductions": row[10] or "",
                                            "mode_reglement": "Virement bancaire",
                                            "code_verification": code_verif,
                                            "montant_regle": montant_doc,
                                            "num_compte": compte_a_utiliser
                                        }
                                    
                                        if type_doc == "reglement_dette":
                                            avance_avant = max(0.0, avance_actuelle - montant_doc)
                                            dette_initiale = max(0.0, total_achat - avance_avant)
                                    
                                            data_paiement["dette_initiale"] = dette_initiale
                                            data_paiement["versement"] = montant_doc
                                            data_paiement["reste"] = max(
                                                0.0, dette_initiale - montant_doc
                                            )
                                    
                                        elif type_doc in [
                                            "bon_paiement",
                                            "bon_caisse",
                                            "engagement_dette"
                                        ]:
                                            data_paiement["versement"] = (
                                                montant_doc if montant_doc > 0 else avance_actuelle
                                            )
                                            data_paiement["reste"] = max(
                                                0.0, total_achat - avance_actuelle
                                            )
                                    
                                        else:
                                            data_paiement["versement"] = avance_actuelle
                                            data_paiement["reste"] = max(
                                                0.0, total_achat - avance_actuelle
                                            )
                                    
                                        res_pdf = generer_bon_paiement_pdf(
                                            data_paiement=data_paiement,
                                            type_document=type_doc,
                                            signataire=signataire_doc or "DG",
                                            cachet_blob=cachet_a_utiliser
                                        )

                                    
                                    # =====================================================
                                    # RÉCUPÉRATION DU PDF GÉNÉRÉ
                                    # =====================================================
                                    path_pdf = None
                                    pdf_bytes = None
                                    
                                    if isinstance(res_pdf, tuple):
                                        for item in res_pdf:
                                            if isinstance(item, bytes):
                                                pdf_bytes = item
                                            elif isinstance(item, str):
                                                path_pdf = item
                                    
                                    elif isinstance(res_pdf, bytes):
                                        pdf_bytes = res_pdf
                                    
                                    elif isinstance(res_pdf, str):
                                        path_pdf = res_pdf
                                    
                                    # Si le générateur retourne un chemin de fichier
                                    if path_pdf and os.path.exists(path_pdf):
                                        with open(path_pdf, "rb") as f:
                                            pdf_bytes = f.read()
                                    
                                        try:
                                            os.remove(path_pdf)
                                        except Exception:
                                            pass
                                    
                                    # Téléchargement
                                    if pdf_bytes and code_verif:
                                        if type_doc in ("bon_paiement", "bon_caisse", "engagement_dette", "reglement_dette"):
                                            pdf_bytes = apposer_qr_sur_pdf(pdf_bytes, code_verif, ref_doc, **QR_BON_PAIEMENT)
                                        else:
                                            pdf_bytes = apposer_qr_sur_pdf(pdf_bytes, code_verif, ref_doc)
                                    if pdf_bytes:
                                        st.download_button(
                                            label="💾 Cliquez ici pour enregistrer",
                                            data=pdf_bytes,
                                            file_name=f"{type_doc}_{ref_doc}.pdf",
                                            mime="application/pdf",
                                            use_container_width=True,
                                            key=f"download_pdf_{id_doc}"
                                        )
                                    else:
                                        st.error(
                                            "❌ Impossible de récupérer le PDF. "
                                            "Vérifie le retour de generer_bon_paiement_pdf()."
                                        )   
                                except Exception as e:
                                    st.error(f"❌ Erreur de génération : {e}")               
    # ==========================================
    # TAB 3 : RÈGLEMENT DES DETTES
    # ==========================================
    with tab3:
        st.markdown("### 💸 Guichet de Règlement des Dettes")

        achats_dettes = fetch_all("""
            SELECT 
                a.id, 
                f.nom AS fournisseur, 
                a.numero_de_lot, 
                a.total, 
                COALESCE(a.montant_avance, 0) AS montant_avance,
                (a.total 
                 - COALESCE(a.montant_avance, 0)
                 - COALESCE((SELECT SUM(montant_impute) 
                             FROM imputations_prefinancements 
                             WHERE id_achat = a.id), 0)
                ) AS reste_a_payer, 
                a.numero_contrat
            FROM achats a 
            JOIN fournisseurs f ON a.id_fournisseur = f.id
            WHERE (a.total 
                   - COALESCE(a.montant_avance, 0)
                   - COALESCE((SELECT SUM(montant_impute) 
                               FROM imputations_prefinancements 
                               WHERE id_achat = a.id), 0)
                  ) > 0.01 
              AND a.statut != 'En attente de facturation'
            ORDER BY a.id DESC
        """)

        if not achats_dettes:
            st.success("🎉 Excellente nouvelle ! Aucun reste à payer en attente.")
        else:
            dict_dettes = {
                f"Lot: {d[2]} | {d[1]} | Reste: {d[5]:,.0f} FCFA": d 
                for d in achats_dettes
            }

            with st.form("form_reglement_dette", clear_on_submit=True):
                dette_selectionnee = st.selectbox(
                    "Sélectionner la dette à solder *", 
                    list(dict_dettes.keys())
                )
                infos_dette = dict_dettes[dette_selectionnee]

                id_achat              = infos_dette[0]
                fourn_nom             = infos_dette[1]
                lot_concerne          = infos_dette[2]
                total_net_dette       = float(infos_dette[3] or 0.0)
                avance_actuelle       = float(infos_dette[4] or 0.0)
                reste_a_payer_actuel  = float(infos_dette[5] or 0.0)

                # ---------------------------------------------------------
                # Récupérer les imputations préfinancement AVANT l'affichage
                # (pour afficher une situation comptable cohérente)
                # ---------------------------------------------------------
                imputations_pref = fetch_one("""
                    SELECT COALESCE(SUM(montant_impute), 0)
                    FROM imputations_prefinancements
                    WHERE id_achat = %s
                """, (id_achat,))
                total_impute_pref = float(imputations_pref[0] or 0) if imputations_pref else 0.0
                deja_couvert = avance_actuelle + total_impute_pref

                st.markdown("---")
                m1, m2, m3 = st.columns(3)
                m1.metric("Total Facturé", f"{total_net_dette:,.0f} F")
                m2.metric(
                    "Déjà couvert",
                    f"{deja_couvert:,.0f} F",
                    delta=(
                        f"dont {total_impute_pref:,.0f} F d'avances"
                        if total_impute_pref > 0 else None
                    ),
                    delta_color="off"
                )
                m3.metric(
                    "Reste à Payer",
                    f"{reste_a_payer_actuel:,.0f} F",
                    delta="- Dette",
                    delta_color="inverse"
                )
                st.markdown("---")

                c_pay1, c_pay2 = st.columns(2)
                montant_regle = c_pay1.number_input(
                    "Nouveau montant à verser (FCFA) *",
                    min_value=0.0,
                    max_value=float(reste_a_payer_actuel),
                    step=5000.0
                )
                date_reglement = c_pay2.date_input("Date d'opération", value=date.today())

                # ---------------------------------------------------------
                # Comptes de paiement du fournisseur
                # ---------------------------------------------------------
                id_f_dette = fetch_one(
                    "SELECT id_fournisseur FROM achats WHERE id = %s", 
                    (id_achat,)
                )[0]
                compte_f_principal = fetch_one(
                    "SELECT numero_de_compte FROM fournisseurs WHERE id = %s", 
                    (id_f_dette,)
                )[0]
                comptes_f_annexes = fetch_all(
                    """
                    SELECT type_compte, nom_institution, numero_compte, titulaire 
                    FROM comptes_fournisseurs 
                    WHERE id_fournisseur = %s
                    """,
                    (id_f_dette,)
                )

                options_regl = (
                    [f"[Principal] {compte_f_principal}"] 
                    if compte_f_principal and compte_f_principal != "N/A" 
                    else []
                )
                options_regl.extend([
                    f"[{ca[0]}] {ca[1]} - {ca[2]} ({ca[3]})" 
                    for ca in comptes_f_annexes
                ])
                options_regl.extend(["[Espèces] Paiement Cash"])

                mode_regl_dette = st.selectbox("Mode de Paiement :", options_regl)

                st.markdown("<br>", unsafe_allow_html=True)
                submit_reglement = st.form_submit_button(
                    "✅ Valider le paiement", 
                    type="primary", 
                    use_container_width=True
                )

                # ---------------------------------------------------------
                # TRAITEMENT
                # ---------------------------------------------------------
                if submit_reglement:
                    if montant_regle <= 0:
                        st.error("❌ Le montant du règlement doit être supérieur à 0.")
                    elif montant_regle > reste_a_payer_actuel:
                        st.error(
                            f"❌ Le montant saisi ({montant_regle:,.0f} FCFA) "
                            f"dépasse le reste à payer ({reste_a_payer_actuel:,.0f} FCFA)."
                        )
                    else:
                        # Calcul du nouveau reste : total − nouveau montant_avance − imputations préfinancement
                        nouvelle_avance = avance_actuelle + float(montant_regle)
                        nouveau_reste   = total_net_dette - nouvelle_avance - total_impute_pref
                        nouveau_statut  = "Paye" if nouveau_reste <= 0.1 else "Avance"

                        with conn.cursor() as cur:
                            # 1. Mise à jour de l'achat
                            cur.execute(
                                "UPDATE achats SET montant_avance = %s, statut = %s WHERE id = %s",
                                (nouvelle_avance, nouveau_statut, id_achat)
                            )

                            # 2. Créer le document de règlement à valider par la Direction
                            ref_reglement = f"REG-{id_achat}-{datetime.now().strftime('%Y%m%d%H%M%S')}"
                            cur.execute("""
                                INSERT INTO documents_generes 
                                    (type_doc, reference, montant, demandeur, description, statut)
                                VALUES (%s, %s, %s, %s, %s, %s)
                            """, (
                                'reglement_dette',
                                ref_reglement,
                                montant_regle,
                                st.session_state.get('username', 'Agent'),
                                f"Règlement du lot {lot_concerne} ({fourn_nom}) — "
                                f"{montant_regle:,.0f} FCFA | Mode: {mode_regl_dette} | Date: {date_reglement}",
                                'EN_ATTENTE'
                            ))
                            conn.commit()

                        log_action(
                            f"Dette réglée de {montant_regle:,.0f} FCFA pour l'achat N°{id_achat} "
                            f"(Lot {lot_concerne}) — Document {ref_reglement}"
                        )
                        st.success(
                            f"✅ Paiement de {montant_regle:,.0f} FCFA enregistré ! "
                            f"Reste dû : {nouveau_reste:,.0f} FCFA. "
                            f"Le document (réf. {ref_reglement}) a été soumis à la Direction pour validation."
                        )
                        st.rerun()

    # ==========================================
    # TAB 1 : FACTURATION D'UN BR
    # ==========================================
    with tab1:
        st.markdown("### 🛠️ Facturation d'un Bon de Réception")

        st.info(
            "💡 **Workflow normal :**\n"
            "1. Le camion arrive → **🏪 Magasins → 📥 RÉCEPTION (BR)**\n"
            "2. L'échantillon est analysé → **🧪 Unité d'Analyse**\n"
            "3. **Ici** → vous facturez le lot analysé\n\n"
            "❓ **Aucun BR disponible ?** Allez d'abord réceptionner le camion dans "
            "**🏪 Magasins → 📥 RÉCEPTION (BR)**."
        )

        # ============================================================
        # RÉCUPÉRATION DES BR EN ATTENTE
        # ============================================================
        br_en_attente = fetch_all("""
            SELECT 
                a.id, a.numero_de_lot, f.nom, a.quantite_kg, a.date, 
                a.numero_contrat, a.poids_brut, a.poids_net, a.nombre_de_sacs, 
                a.id_fournisseur, a.poids_net_paye, a.numero_br
            FROM achats a 
            JOIN fournisseurs f ON a.id_fournisseur = f.id
            WHERE a.statut = 'En attente de facturation' 
            ORDER BY a.id DESC
        """)

        if not br_en_attente:
            st.success("🎉 Aucun BR en attente de facturation. Tous les lots reçus sont facturés.")
            st.markdown(
                """
                ### 📥 Prochaine étape
                Rendez-vous dans **🏪 Magasins → 📥 RÉCEPTION (BR)** 
                pour enregistrer l'arrivée d'un camion de cacao.
                """
            )
            st.stop()

        # ============================================================
        # SÉLECTION DU BR
        # ============================================================
        dict_br = {
            f"BR {b[11] or 'N/A'} | Lot {b[1]} | {b[2]} | {b[3]:,.0f} kg "
            f"(Reçu le {b[4]}) | Contrat: {b[5] or 'Spot'}": b
            for b in br_en_attente
        }

        with st.container(border=True):
            br_selectionne = st.selectbox(
                "📋 Sélectionner le BR à facturer *", 
                list(dict_br.keys())
            )
            infos_br = dict_br[br_selectionne]
            (
                id_achat_br, num_lot_valeur, nom_f, qte_defaut, date_br, 
                ncc, pb_defaut, pn_defaut, nds_defaut, id_f, poids_net_paye, num_br
            ) = infos_br

        # ============================================================
        # ANALYSE QUALITÉ
        # ============================================================
        analyse_existe = False
        analyse_data = None

        row_analyse = fetch_one("""
            SELECT 
                aq.taux_humidite, aq.taux_debris_tamisage, aq.taux_corps_etrangers,
                aq.taux_feves_plates, aq.feves_moisies_pct, aq.feves_ardoisees_pct,
                aq.feves_mitees_pct, aq.feves_germees_pct, aq.taux_crabots,
                aq.taux_feves_brisees, aq.taux_fragments_coques,
                a.poids_net_paye, aq.statut_qualite
            FROM analyses_qualite aq
            JOIN achats a ON aq.id_achat = a.id
            WHERE aq.id_achat = %s
        """, (id_achat_br,))

        if row_analyse:
            analyse_existe = True
            analyse_data = {
                "humidite": row_analyse[0],
                "debris": row_analyse[1],
                "etrangers": row_analyse[2],
                "plates": row_analyse[3],
                "moisies": row_analyse[4],
                "ardoises": row_analyse[5],
                "mitees": row_analyse[6],
                "germees": row_analyse[7],
                "crabots": row_analyse[8],
                "brisees": row_analyse[9],
                "frag": row_analyse[10],
                "poids_net_paye": row_analyse[11],
                "statut_qualite": row_analyse[12],
            }
            poids_net_paye = row_analyse[11] if row_analyse[11] else pn_defaut

        if not analyse_existe:
            st.warning(
                "⚠️ **Ce lot n'a pas encore été analysé.** "
                "La facturation est impossible sans analyse qualité."
            )
            st.info(
                "👉 Rendez-vous dans **🏪 Magasins → 🧪 UNITÉ D'ANALYSE** "
                "pour saisir les résultats d'analyse de ce lot."
            )
            st.stop()

        # Affichage du résumé analyse
        with st.container(border=True):
            st.success(
                f"✅ **Analyse qualité effectuée** — "
                f"Statut : **{analyse_data['statut_qualite']}**"
            )

            with st.expander("📊 Détail des réfractions appliquées", expanded=False):
                cols = st.columns(4)
                cols[0].metric("Humidité", f"{analyse_data['humidite']:.1f} %")
                cols[1].metric("Débris tamisage", f"{analyse_data['debris']:.1f} %")
                cols[2].metric("Corps étrangers", f"{analyse_data['etrangers']:.1f} %")
                cols[3].metric("Fèves plates", f"{analyse_data['plates']:.1f} %")

                cols[0].metric("Moisissures", f"{analyse_data['moisies']:.1f} %")
                cols[1].metric("Ardoises", f"{analyse_data['ardoises']:.1f} %")
                cols[2].metric(
                    "Autres défauts",
                    f"{analyse_data['mitees'] + analyse_data['germees'] + analyse_data['crabots'] + analyse_data['brisees'] + analyse_data['frag']:.1f} %"
                )
                cols[3].metric(
                    "⚖️ Poids net payable",
                    f"{poids_net_paye:,.2f} kg"
                )

        # ============================================================
        # RÉCUPÉRATION DU PRIX CONTRAT (si applicable)
        # ============================================================
        pu_contrat_par_defaut = 0.0
        if ncc and ncc != "ACHAT-SPOT":
            row_c = fetch_one(
                "SELECT prix_unitaire FROM contrats WHERE numero_contrat = %s",
                (ncc,)
            )
            if row_c:
                pu_contrat_par_defaut = float(row_c[0])
                st.info(
                    f"🔗 **Contrat {ncc}** : Prix unitaire verrouillé à "
                    f"**{pu_contrat_par_defaut:,.0f} FCFA/kg**."
                )
        else:
            st.info("🛒 **Achat spot** : Saisissez librement le prix unitaire ci-dessous.")

        # ============================================================
        # FORMULAIRE DE FACTURATION
        # ============================================================
        with st.form("form_facturation_br", clear_on_submit=False):
            st.subheader("💵 Informations Financières")

            c1, c2, c3, c4 = st.columns(4)
            qte = c1.number_input(
                "Qté Nette à facturer (kg) *",
                min_value=0.0,
                value=float(poids_net_paye) if poids_net_paye > 0 else 0.0,
                step=50.0,
                disabled=False,
                help="Fixée par l'analyse qualité — non modifiable."
            )
            pu = c2.number_input(
                "Prix Unitaire (FCFA) *",
                min_value=0.0,
                value=float(pu_contrat_par_defaut),
                step=50.0,
                disabled=(ncc != "ACHAT-SPOT" and pu_contrat_par_defaut > 0),
                help="Verrouillé si contrat lié."
            )
            statut = c3.selectbox("Statut Paiement", ["Paye", "Avance", "Non Paye"])
            avance_saisie = c4.number_input(
                "Montant Versé (Si Avance)", 
                min_value=0.0, 
                step=5000.0
            )

            st.markdown("---")
            st.subheader("📉 Frais & Déductions")
            f1, f2 = st.columns(2)
            montant_deduction = f1.number_input(
                "Montant à déduire (FCFA)", 
                min_value=0.0, 
                step=1000.0,
                help="Transport, Décote qualité, etc."
            )
            motif_deduction = f2.text_input(
                "Motif détaillé", 
                placeholder="Ex: Décote humidité > 8%..."
            )

            st.markdown("---")
            st.subheader("📦 Logistique & Stockage")
            d1, d2, d3, d4 = st.columns(4)
            ndl = d1.text_input("Numéro de Lot", value=num_lot_valeur, disabled=True)
            pb = d2.text_input("Poids Brut (kg)", value=str(pb_defaut), disabled=True)
            pn = d3.text_input("Poids Net (kg)", value=str(pn_defaut), disabled=True)
            nds = d4.number_input(
                "Nombre de Sacs", 
                min_value=0, 
                value=int(nds_defaut), 
                step=1,
                disabled=False
            )

            # Localisation du magasin où le lot est stocké
            mag_associe = fetch_one("""
                SELECT magasin_destination FROM stock 
                WHERE id_achat = %s AND type = 'Entrée'
                ORDER BY id DESC LIMIT 1
            """, (id_achat_br,))
            magasin_stock = mag_associe[0] if mag_associe else "Non identifié"
            st.caption(f"🏪 Magasin de stockage : **{magasin_stock}**")

            st.markdown("<br>", unsafe_allow_html=True)
            submitted = st.form_submit_button(
                "💰 Valider la Facturation", 
                type="primary", 
                use_container_width=True
            )

            if submitted:
                total_brut = qte * pu
                total_net = total_brut - montant_deduction

                if qte <= 0:
                    st.error("❌ Quantité invalide.")
                elif pu <= 0:
                    st.error("❌ Le prix unitaire doit être supérieur à 0.")
                elif statut == "Avance" and (avance_saisie <= 0 or avance_saisie >= total_net):
                    st.error("❌ L'avance versée doit être strictement comprise entre 0 et le net à payer.")
                else:
                    empreinte_achat = f"{nom_f}_{qte}_{pu}_{ndl}"
                    if st.session_state.dernier_achat_traite == empreinte_achat:
                        st.warning("⚠️ Double soumission détectée.")
                    else:
                        mt_avance = (
                            total_net if statut == "Paye" 
                            else (0.0 if statut == "Non Paye" else avance_saisie)
                        )
                        date_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                        try:
                            with conn.cursor() as cur:
                                # Mise à jour de l'achat : on passe de "En attente de facturation" 
                                # au statut de paiement
                                cur.execute("""
                                    UPDATE achats
                                    SET date = %s, quantite_kg = %s, prix_unitaire = %s, 
                                        total = %s, statut = %s, montant_avance = %s,
                                        deductions = %s, libelle_deductions = %s, 
                                        poids_net_paye = %s
                                    WHERE id = %s
                                """, (
                                    date_now, qte, pu, total_net, statut, mt_avance,
                                    montant_deduction, motif_deduction, 
                                    qte, id_achat_br
                                ))

                                # Mise à jour du stock (quantité nette payable)
                                cur.execute("""
                                    UPDATE stock
                                    SET quantite_kg = %s
                                    WHERE id_achat = %s AND type = 'Entrée'
                                """, (qte, id_achat_br))
                                conn.commit()

                            if 'get_stock_actuel' in globals():
                                get_stock_actuel.clear()

                            log_action(
                                f"Facturation lot {ndl} (BR {num_br}) — "
                                f"{total_net:,.0f} FCFA — Statut: {statut}"
                            )
                            st.session_state.dernier_achat_traite = empreinte_achat
                            st.success(
                                f"✅ Lot **{ndl}** facturé ! "
                                f"Reste à payer : **{total_net - mt_avance:,.0f} FCFA**"
                            )

                            # ============================================================
                            # DÉTECTION PRÉFINANCEMENT
                            # ============================================================
                            if id_f:
                                _contrat_achat = ncc if ncc and ncc != "ACHAT-SPOT" else None

                                prefins_dispo = fetch_all("""
                                    SELECT pf.id, pf.reference, pf.numero_contrat,
                                           pf.montant_verse - COALESCE(SUM(ip.montant_impute), 0) AS solde
                                    FROM prefinancements_fournisseurs pf
                                    LEFT JOIN imputations_prefinancements ip 
                                        ON ip.id_prefinancement = pf.id
                                    WHERE pf.id_fournisseur = %s
                                      AND pf.statut IN ('VERSE', 'PARTIELLEMENT_RECUPERE')
                                      AND (
                                          pf.numero_contrat IS NULL
                                          OR pf.numero_contrat = %s
                                      )
                                    GROUP BY pf.id
                                    HAVING pf.montant_verse - COALESCE(SUM(ip.montant_impute), 0) > 0.01
                                    ORDER BY 
                                        CASE 
                                            WHEN pf.numero_contrat = %s THEN 0
                                            WHEN pf.numero_contrat IS NULL THEN 1
                                            ELSE 2
                                        END,
                                        pf.date_creation ASC
                                """, (id_f, _contrat_achat or "", _contrat_achat or ""))

                                if prefins_dispo:
                                    st.session_state["pre_fin_proposition"] = {
                                        "id_achat": id_achat_br,
                                        "total_achat": total_net,
                                        "fourn_nom": nom_f,
                                        "contrat_achat": _contrat_achat,
                                        "prefins": prefins_dispo,
                                    }

                            st.rerun()

                        except Exception as e:
                            conn.rollback()
                            st.error(f"❌ Erreur critique : {e}")

        # ============================================================
        # DÉTECTION AUTOMATIQUE DE PRÉFINANCEMENT
        # ============================================================
        prop = st.session_state.get("pre_fin_proposition")
        if prop:
            with st.container(border=True):
                st.markdown("### 💰 Préfinancement détecté pour ce fournisseur")

                if prop.get('contrat_achat'):
                    st.info(
                        f"Le fournisseur **{prop['fourn_nom']}** dispose d'avance(s) "
                        f"utilisable(s) pour cet achat rattaché au contrat "
                        f"**{prop['contrat_achat']}**."
                    )
                else:
                    st.info(
                        f"Le fournisseur **{prop['fourn_nom']}** dispose d'avance(s) "
                        f"utilisable(s) pour cet **achat spot** (sans contrat)."
                    )

                c_achat, c_prefin = st.columns(2)
                with c_achat:
                    st.metric("Montant à imputer", f"{prop['total_achat']:,.0f} FCFA")
                with c_prefin:
                    st.metric("Préfinancements compatibles", f"{len(prop['prefins'])}")

                options_prefin = {}
                for p in prop['prefins']:
                    id_pf_p, ref_pf, contrat_pf, solde_pf = p
                    if contrat_pf == prop.get('contrat_achat'):
                        badge = "✅ Même contrat"
                    elif contrat_pf is None:
                        badge = "🌐 Avance générale"
                    else:
                        badge = f"📄 Contrat {contrat_pf}"

                    lbl = f"{ref_pf} — {float(solde_pf):,.0f} FCFA ({badge})"
                    options_prefin[lbl] = p

                choix_pf_lbl = st.selectbox(
                    "Sélectionner le préfinancement",
                    list(options_prefin.keys()),
                    key="pre_fin_choice"
                )
                pf = options_prefin[choix_pf_lbl]
                id_pref = pf[0]
                solde_pf = float(pf[3])
                contrat_pf = pf[2]

                mt_a_imputer = st.number_input(
                    "Montant à imputer *",
                    min_value=0.0,
                    max_value=float(min(solde_pf, prop['total_achat'])),
                    value=float(min(solde_pf, prop['total_achat'])),
                    step=10000.0,
                    key="pre_fin_montant"
                )

                col_ok, col_no = st.columns(2)
                with col_ok:
                    if st.button(
                        "✅ Confirmer l'imputation", 
                        type="primary", 
                        use_container_width=True, 
                        key="btn_imput_conf"
                    ):
                        try:
                            ref_mvt = f"MVT-IMP-{id_pref}-{prop['id_achat']}-{datetime.now().strftime('%Y%m%d%H%M%S')}"
                            comment_auto = "Imputation auto après facturation"
                            if prop.get('contrat_achat'):
                                comment_auto += f" (Contrat {prop['contrat_achat']})"

                            with conn.cursor() as cur:
                                cur.execute("""
                                    INSERT INTO imputations_prefinancements
                                    (id_prefinancement, id_achat, montant_impute)
                                    VALUES (%s,%s,%s)
                                """, (id_pref, prop['id_achat'], mt_a_imputer))
                                cur.execute("""
                                    INSERT INTO mouvements_prefinancements
                                    (id_prefinancement, type_mouvement, montant, 
                                     reference_operation, id_achat, commentaire)
                                    VALUES (%s,'IMPUTATION',%s,%s,%s,%s)
                                """, (
                                    id_pref, mt_a_imputer, ref_mvt, 
                                    prop['id_achat'], comment_auto
                                ))
                                conn.commit()

                            # Mise à jour du statut du préfinancement
                            with conn.cursor() as cur:
                                cur.execute("""
                                    SELECT pf.montant_verse, COALESCE(SUM(ip.montant_impute), 0)
                                    FROM prefinancements_fournisseurs pf
                                    LEFT JOIN imputations_prefinancements ip 
                                        ON ip.id_prefinancement = pf.id
                                    WHERE pf.id = %s
                                    GROUP BY pf.id, pf.montant_verse
                                """, (id_pref,))
                                row_s = cur.fetchone()
                                if row_s:
                                    verse = float(row_s[0] or 0)
                                    impute = float(row_s[1] or 0)
                                    if impute >= verse - 0.01:
                                        new_st = 'SOLDE'
                                    elif impute > 0:
                                        new_st = 'PARTIELLEMENT_RECUPERE'
                                    else:
                                        new_st = 'VERSE'
                                    cur.execute(
                                        "UPDATE prefinancements_fournisseurs "
                                        "SET statut=%s WHERE id=%s",
                                        (new_st, id_pref)
                                    )
                                    conn.commit()

                            st.success(
                                f"✅ {mt_a_imputer:,.0f} FCFA imputés sur le préfinancement."
                            )
                            log_action(
                                f"Imputation auto {mt_a_imputer:,.0f} FCFA — "
                                f"achat #{prop['id_achat']} sur préfinancement #{id_pref}"
                            )
                            st.session_state.pop("pre_fin_proposition", None)
                            st.balloons()
                            st.rerun()
                        except Exception as e:
                            conn.rollback()
                            st.error(f"❌ Erreur d'imputation : {e}")

                with col_no:
                    if st.button(
                        "⏭️ Ignorer pour cette fois", 
                        use_container_width=True, 
                        key="btn_imput_skip"
                    ):
                        st.session_state.pop("pre_fin_proposition", None)
                        st.rerun()
                        
elif choix == "🛍️ Ventes (Sorties)":
    # =================================================================
    # STYLES MODERNES
    # =================================================================
    st.markdown("""
        <style>
            .sale-header {
                background: linear-gradient(135deg, #065F46 0%, #047857 100%);
                padding: 1.8rem 2rem;
                border-radius: 16px;
                color: white;
                margin-bottom: 1.5rem;
                box-shadow: 0 10px 30px -5px rgba(6, 95, 70, 0.4);
            }
            .sale-header h1 { color: #FFF !important; margin: 0 !important; font-size: 1.9rem; }
            .sale-header p  { color: #A7F3D0 !important; margin: 0.2rem 0 0 0; font-size: 1rem; }

            .stepper {
                display: flex; justify-content: space-between;
                padding: 1rem 0; margin-bottom: 1.5rem;
            }
            .step {
                flex: 1; text-align: center; padding: 0.7rem 0.4rem;
                border-radius: 10px; margin: 0 4px;
                background: #F1F5F9; color: #64748B;
                font-size: 0.85rem; font-weight: 600;
                border: 2px solid transparent;
                transition: all 0.2s;
            }
            .step.active {
                background: linear-gradient(135deg, #059669, #047857);
                color: white; border-color: #10B981;
                box-shadow: 0 4px 12px rgba(5, 150, 105, 0.3);
            }
            .step.done { background: #D1FAE5; color: #065F46; border-color: #10B981; }

            .recap-card {
                background: #F8FAFC; border-radius: 12px;
                padding: 1rem 1.2rem; margin-bottom: 1rem;
                border-left: 4px solid #059669;
            }
            .recap-card h4 {
                color: #065F46; font-size: 0.9rem;
                text-transform: uppercase; letter-spacing: 0.5px;
                margin: 0 0 0.5rem 0;
            }
            .recap-row {
                display: flex; justify-content: space-between;
                padding: 0.35rem 0; border-bottom: 1px dashed #E2E8F0;
                font-size: 0.9rem;
            }
            .recap-row:last-child { border-bottom: none; }
            .recap-row span:first-child { color: #64748B; }
            .recap-row span:last-child { color: #1E293B; font-weight: 600; }
        </style>
    """, unsafe_allow_html=True)

    st.markdown("""
        <div class="sale-header">
            <h1>🛍️ Vente & Exportation Internationale</h1>
            <p>Pilotez vos contrats d'export de cacao de bout en bout — Devis, qualité, logistique, paiement</p>
        </div>
    """, unsafe_allow_html=True)

    # =================================================================
    # INITIALISATION DE L'ÉTAT DU WIZARD
    # =================================================================
    if "sale_step" not in st.session_state:
        st.session_state.sale_step = 1
    if "sale_data" not in st.session_state:
        st.session_state.sale_data = {}

    # =================================================================
    # INDICATEUR D'ÉTAPES
    # =================================================================
    steps_labels = ["1️⃣ Client & Commande", "2️⃣ Produit & Qualité",
                    "3️⃣ Logistique", "4️⃣ Paiement", "5️⃣ Récapitulatif"]
    steps_html = ""
    for i, label in enumerate(steps_labels, start=1):
        css = "active" if st.session_state.sale_step == i else \
              ("done" if st.session_state.sale_step > i else "")
        steps_html += f'<div class="step {css}">{label}</div>'
    st.markdown(f'<div class="stepper">{steps_html}</div>', unsafe_allow_html=True)

    # =================================================================
    # DONNÉES DE BASE (chargées une fois)
    # =================================================================
    clients_db = fetch_all("SELECT id, nom, devise_preferee, email, pays, nui FROM clients ORDER BY nom")
    dict_clients = {c[1]: {"id": c[0], "devise": c[2], "email": c[3], "pays": c[4], "nui": c[5]} for c in clients_db}

    magasins_db = fetch_all("SELECT id, nom FROM magasins ORDER BY nom")
    dict_magasins = {m[1]: m[0] for m in magasins_db}

    banques_db = fetch_all("SELECT nom, swift, iban, numero_compte FROM banques ORDER BY nom")
    dict_banques = {b[0]: {"swift": b[1], "iban": b[2], "numero_compte": b[3]} for b in banques_db}

    if not clients_db or not magasins_db:
        st.warning("⚠️ Configurez au moins un client et un magasin avant de continuer.")
        st.stop()

    d = st.session_state.sale_data  # raccourci

    # =================================================================
    # ÉTAPE 1 : CLIENT & COMMANDE
    # =================================================================
    if st.session_state.sale_step == 1:
        with st.container(border=True):
            st.markdown("### 👤 Étape 1 — Client & Référence Commande")

            c1, c2 = st.columns(2)
            with c1:
                client_nom = st.selectbox(
                    "Client acheteur *",
                    list(dict_clients.keys()),
                    index=list(dict_clients.keys()).index(d["client_nom"]) if d.get("client_nom") in dict_clients else 0,
                    key="w1_client"
                )
                client_info = dict_clients[client_nom]

                col_a, col_b = st.columns(2)
                with col_a:
                    st.markdown(f"**🌍 Pays :** {client_info['pays'] or 'N/A'}")
                with col_b:
                    st.markdown(f"**🆔 Tax ID :** {client_info['nui'] or 'N/A'}")
                st.caption(f"📧 {client_info['email'] or 'Email non renseigné'}")

            with c2:
                numero_commande = st.text_input(
                    "Référence commande client (P.O.) *",
                    value=d.get("numero_commande", ""),
                    placeholder="Ex: PO-2026-0458",
                    help="Numéro de bon de commande fourni par le client — indispensable pour la Commercial Invoice."
                )
                date_vente = st.date_input(
                    "Date de la vente",
                    value=d.get("date_vente", date.today()),
                    key="w1_date"
                )

            st.divider()
            st.markdown("#### 📝 Observations commerciales")
            observations = st.text_area(
                "Notes / Instructions particulières",
                value=d.get("observations", ""),
                placeholder="Ex: Client demande certification Rainforest, envoi des docs par DHL...",
                height=80
            )

        col_nav1, col_nav2 = st.columns([1, 1])
        with col_nav2:
            if st.button("Suivant : Produit & Qualité →", type="primary", use_container_width=True):
                if not numero_commande.strip():
                    st.error("❌ La référence commande client (P.O.) est obligatoire.")
                else:
                    d.update({
                        "client_nom": client_nom,
                        "client_info": client_info,
                        "numero_commande": numero_commande.strip(),
                        "date_vente": date_vente,
                        "observations": observations,
                    })
                    st.session_state.sale_step = 2
                    st.rerun()

    # =================================================================
    # ÉTAPE 2 : PRODUIT & QUALITÉ
    # =================================================================
    elif st.session_state.sale_step == 2:
        with st.container(border=True):
            st.markdown("### 📦 Étape 2 — Produit, Quantité & Qualité")

            c1, c2 = st.columns(2)
            with c1:
                magasin_source = st.selectbox(
                    "Magasin de départ *",
                    list(dict_magasins.keys()),
                    index=list(dict_magasins.keys()).index(d["magasin_source"]) if d.get("magasin_source") in dict_magasins else 0,
                    key="w2_magasin"
                )

            with c2:
                # Récupération des lots en stock dans ce magasin
                lots_dispo = fetch_all("""
                    SELECT a.numero_de_lot, a.poids_net_paye, a.poids_net,
                           aq.taux_humidite, aq.statut_qualite
                    FROM stock s
                    JOIN achats a ON s.id_achat = a.id
                    LEFT JOIN analyses_qualite aq ON a.id = aq.id_achat
                    WHERE s.magasin_destination = %s
                      AND s.type = 'Entrée'
                      AND a.statut != 'En attente de facturation'
                    ORDER BY a.date DESC
                """, (magasin_source,))

                # 🔒 On oblige la sélection d'un lot réel (plus de vente générique)
                if not lots_dispo:
                    st.error("❌ Aucun lot en stock dans ce magasin. Impossible de vendre.")
                    st.stop()

                lots_options = [f"Lot {l[0]} — {float(l[1] or 0):,.0f} kg — Qualité: {l[4] or 'N/A'}" for l in lots_dispo]

                lot_selectionne = st.selectbox(
                    "Lot source à vendre *",
                    lots_options,
                    index=0,
                    key="w2_lot",
                    help="Sélectionnez le lot spécifique pour tracer la qualité et mettre à jour le stock."
                )

            st.divider()

            # --- Détails produit ---
            st.markdown("#### 🌱 Détails du Produit")
            c3, c4, c5 = st.columns(3)
            with c3:
                grade_produit = st.selectbox(
                    "Grade / Qualité commerciale",
                    ["Grade I (Standard Export)", "Grade II", "Grade III", "Tout Venant", "Premium / Specialty"],
                    index=["Grade I (Standard Export)", "Grade II", "Grade III", "Tout Venant", "Premium / Specialty"].index(d.get("grade_produit", "Grade I (Standard Export)")),
                    key="w2_grade"
                )
            with c4:
                certification = st.selectbox(
                    "Certification",
                    ["Aucune", "Rainforest Alliance", "UTZ", "Fairtrade", "Organic / Bio", "Multiple"],
                    index=["Aucune", "Rainforest Alliance", "UTZ", "Fairtrade", "Organic / Bio", "Multiple"].index(d.get("certification", "Aucune")),
                    key="w2_cert"
                )
            with c5:
                humidite_facturee = st.number_input(
                    "Humidité facturée (%)",
                    min_value=0.0, max_value=20.0,
                    value=float(d.get("humidite_facturee", 7.5)),
                    step=0.1,
                    help="Taux d'humidité officiel annoncé sur la facture commerciale."
                )

            st.divider()

            # --- Quantités & conditionnement ---
            st.markdown("#### ⚖️ Quantité & Conditionnement")
            c6, c7, c8 = st.columns(3)
            with c6:
                poids_net = st.number_input(
                    "Poids net (kg) *",
                    min_value=0.0,
                    value=float(d.get("poids_net", 0.0)),
                    step=500.0,
                    key="w2_poids_net"
                )
            with c7:
                poids_sac_kg = st.number_input(
                    "Poids par sac (kg)",
                    min_value=1.0, max_value=100.0,
                    value=float(d.get("poids_sac_kg", 60.0)),
                    step=1.0,
                    key="w2_poids_sac"
                )
            with c8:
                # Calcul auto du nombre de sacs
                nb_sacs_auto = int(poids_net / poids_sac_kg) if poids_sac_kg > 0 else 0
                nombre_de_sacs = st.number_input(
                    "Nombre de sacs *",
                    min_value=0,
                    value=int(d.get("nombre_de_sacs", nb_sacs_auto)),
                    step=1,
                    key="w2_nb_sacs"
                )

            # Calcul auto du poids brut
            poids_brut_auto = poids_net + (nombre_de_sacs * 0.5)  # 0.5 kg par sac vide
            c9, c10 = st.columns(2)
            with c9:
                poids_brut = st.number_input(
                    "Poids brut (kg) — calculé automatiquement",
                    min_value=0.0,
                    value=float(d.get("poids_brut", poids_brut_auto)),
                    step=10.0,
                    help="Poids net + poids des sacs vides (0.5 kg par sac)."
                )
            with c10:
                conditionnement = st.text_input(
                    "Type de conditionnement",
                    value=d.get("conditionnement", "Sacs de jute 60kg — neufs, propres, sans odeur"),
                    key="w2_cond"
                )

        col_nav1, col_nav2, col_nav3 = st.columns([1, 1, 1])
        with col_nav1:
            if st.button("← Retour", use_container_width=True):
                st.session_state.sale_step = 1
                st.rerun()
        with col_nav3:
            if st.button("Suivant : Logistique →", type="primary", use_container_width=True):
                if poids_net <= 0:
                    st.error("❌ Le poids net doit être supérieur à 0.")
                elif nombre_de_sacs <= 0:
                    st.error("❌ Le nombre de sacs doit être supérieur à 0.")
                else:
                    d.update({
                        "magasin_source": magasin_source,
                        "lot_selectionne": lot_selectionne,
                        "numero_lot_source": lot_selectionne.split(" — ")[0].replace("Lot ", "").strip(),
                        "grade_produit": grade_produit,
                        "certification": certification,
                        "humidite_facturee": humidite_facturee,
                        "poids_net": poids_net,
                        "poids_brut": poids_brut,
                        "poids_sac_kg": poids_sac_kg,
                        "nombre_de_sacs": nombre_de_sacs,
                        "conditionnement": conditionnement,
                    })
                    st.session_state.sale_step = 3
                    st.rerun()

    # =================================================================
    # ÉTAPE 3 : LOGISTIQUE & INCOTERM
    # =================================================================
    elif st.session_state.sale_step == 3:
        with st.container(border=True):
            st.markdown("### 🚢 Étape 3 — Logistique Internationale")

            c1, c2 = st.columns(2)
            with c1:
                incoterm = st.selectbox(
                    "Incoterm 2020 *",
                    ["FOB", "CIF", "CFR", "EXW", "DAP", "DDP", "FCA"],
                    index=["FOB", "CIF", "CFR", "EXW", "DAP", "DDP", "FCA"].index(d.get("incoterm", "FOB")),
                    help="FOB = Free On Board — le plus courant pour l'export cacao Cameroun."
                )
            with c2:
                mode_transport = st.selectbox(
                    "Mode de transport *",
                    ["Maritime (Conteneur 20')", "Maritime (Conteneur 40')", "Maritime (Vrac)", "Aérien", "Routier"],
                    index=["Maritime (Conteneur 20')", "Maritime (Conteneur 40')", "Maritime (Vrac)", "Aérien", "Routier"].index(d.get("mode_transport", "Maritime (Conteneur 20')")),
                    key="w3_mode"
                )

            st.divider()
            st.markdown("#### 🌍 Ports")
            c3, c4 = st.columns(2)
            with c3:
                port_depart = st.text_input(
                    "Port d'embarquement *",
                    value=d.get("port_depart", "Port Autonome de Douala (PAD), Cameroun"),
                    key="w3_pdep"
                )
            with c4:
                port_arrivee = st.text_input(
                    "Port de destination *",
                    value=d.get("port_arrivee", ""),
                    placeholder="Ex: Port de Rotterdam, Pays-Bas",
                    key="w3_parr"
                )

            st.divider()
            st.markdown("#### 📄 Références logistiques")
            c5, c6 = st.columns(2)
            with c5:
                numero_booking = st.text_input(
                    "N° Booking / B/L",
                    value=d.get("numero_booking", ""),
                    placeholder="Ex: MAEU-2026-0458",
                    help="Peut être renseigné plus tard après réservation du fret."
                )
            with c6:
                transitaire = st.text_input(
                    "Transitaire / Freight forwarder",
                    value=d.get("transitaire", ""),
                    placeholder="Ex: SDV Cameroun, Maersk Logistics"
                )

            st.divider()
            st.markdown("#### 🏷️ Codes douaniers")
            c7, c8 = st.columns(2)
            with c7:
                hs_code = st.text_input(
                    "Code SH / HS Code",
                    value=d.get("hs_code", "1801.00"),
                    help="1801.00 = Fèves de cacao, entières ou brisées."
                )
            with c8:
                pays_origine = st.text_input(
                    "Pays d'origine",
                    value=d.get("pays_origine", "Cameroun"),
                    key="w3_pays"
                )

        col_nav1, col_nav3 = st.columns([1, 1])
        with col_nav1:
            if st.button("← Retour", use_container_width=True):
                st.session_state.sale_step = 2
                st.rerun()
        with col_nav3:
            if st.button("Suivant : Paiement →", type="primary", use_container_width=True):
                if not port_arrivee.strip():
                    st.error("❌ Le port de destination est obligatoire.")
                else:
                    d.update({
                        "incoterm": incoterm,
                        "mode_transport": mode_transport,
                        "port_depart": port_depart,
                        "port_arrivee": port_arrivee,
                        "numero_booking": numero_booking,
                        "transitaire": transitaire,
                        "hs_code": hs_code,
                        "pays_origine": pays_origine,
                    })
                    st.session_state.sale_step = 4
                    st.rerun()

    # =================================================================
    # ÉTAPE 4 : PAIEMENT & BANQUE
    # =================================================================
    elif st.session_state.sale_step == 4:
        with st.container(border=True):
            st.markdown("### 💰 Étape 4 — Conditions Financières & Bancaires")

            prix_a_fixer = st.checkbox(
                "🏷️ Prix à fixer ultérieurement (ex : transfert vers SICCACO)",
                value=d.get("prix_a_fixer", False),
                key="w4_prix_diff",
                help="La sortie de stock est enregistrée maintenant, le prix sera saisi plus tard."
            )

            c1, c2, c3 = st.columns(3)
            with c1:
                qte_kg = float(d.get("poids_net", 0.0))
                pu = st.number_input(
                    "Prix unitaire *",
                    min_value=0.0,
                    value=float(d.get("pu", 0.0)),
                    step=10.0,
                    key="w4_pu",
                    disabled=prix_a_fixer
                )
                if prix_a_fixer:
                    pu = 0.0
            with c2:
                devise_client = d["client_info"]["devise"] if d.get("client_info") else "XAF"
                devises = ["XAF", "EUR", "USD", "GBP"]
                devise = st.selectbox(
                    "Devise de facturation *",
                    devises,
                    index=devises.index(devise_client) if devise_client in devises else 0,
                    key="w4_devise"
                )
            with c3:
                total_vente = qte_kg * pu
                st.metric("Montant total", "À fixer" if prix_a_fixer else f"{total_vente:,.0f} {devise}")

            st.divider()
            st.markdown("#### 💳 Termes de paiement")
            termes_list = [
                "T/T 100% à la livraison entrepôt",
                "T/T 90% à la livraison — 10% après B/L",
                "T/T 90% à la livraison — 5% B/L — 5% à destination",
                "Crédit Documentaire (L/C) irrévocable à vue",
                "Crédit Documentaire (L/C) 30 jours",
                "CAD (Cash Against Documents)",
            ]
            termes_paiement = st.selectbox(
                "Termes *",
                termes_list,
                index=termes_list.index(d.get("termes_paiement")) if d.get("termes_paiement") in termes_list else 0,
                key="w4_termes"
            )

            c4, c5 = st.columns(2)
            with c4:
                reference_lc = st.text_input(
                    "Référence L/C (si applicable)",
                    value=d.get("reference_lc", ""),
                    placeholder="Ex: LC-UBA-2026-0458"
                )
            with c5:
                statut_paiement = st.selectbox(
                    "Statut initial du paiement *",
                    ["En attente", "Avance reçue", "Payé en totalité"],
                    index=["En attente", "Avance reçue", "Payé en totalité"].index(d.get("statut_paiement", "En attente")),
                    key="w4_statut",
                    disabled=prix_a_fixer
                )
                if prix_a_fixer:
                    statut_paiement = "En attente"

            avance_saisie = 0.0
            if statut_paiement == "Avance reçue":
                avance_saisie = st.number_input(
                    "💵 Montant de l'avance reçue *",
                    min_value=0.0,
                    max_value=float(total_vente) if total_vente > 0 else 1_000_000_000.0,
                    value=float(d.get("avance_saisie", 0.0)),
                    step=100000.0,
                    help="Montant strictement inférieur au total de la vente."
                )
                if avance_saisie > 0 and total_vente > 0:
                    pct = (avance_saisie / total_vente) * 100
                    st.caption(f"➡️ Avance : **{pct:.1f}%** — Reste dû : **{total_vente - avance_saisie:,.0f} {devise}**")
            elif statut_paiement == "Payé en totalité":
                st.success(f"✅ La totalité ({total_vente:,.0f} {devise}) sera considérée comme encaissée.")

            st.divider()
            st.markdown("#### 🏦 Banque du client (pour la facture)")
            c6, c7 = st.columns(2)
            with c6:
                banque_client = st.text_input(
                    "Nom de la banque du client",
                    value=d.get("banque_client", ""),
                    placeholder="Ex: HSBC London, Citibank NY"
                )
            with c7:
                swift_client = st.text_input(
                    "Code SWIFT / BIC du client",
                    value=d.get("swift_client", ""),
                    placeholder="Ex: HSBCGB2L"
                )

        col_nav1, col_nav3 = st.columns([1, 1])
        with col_nav1:
            if st.button("← Retour", use_container_width=True):
                st.session_state.sale_step = 3
                st.rerun()
        with col_nav3:
            if st.button("Vérifier le récapitulatif →", type="primary", use_container_width=True):
                if pu <= 0 and not prix_a_fixer:
                    st.error("❌ Le prix unitaire doit être supérieur à 0 (ou cochez « Prix à fixer »).")
                elif statut_paiement == "Avance reçue" and (avance_saisie <= 0 or avance_saisie >= total_vente):
                    st.error("❌ Le montant de l'avance doit être strictement compris entre 0 et le total.")
                else:
                    d.update({
                        "pu": pu,
                        "prix_a_fixer": prix_a_fixer,   # <-- AJOUT
                        "devise": devise,
                        "total_vente": total_vente,
                        "termes_paiement": termes_paiement,
                        "reference_lc": reference_lc,
                        "statut_paiement": statut_paiement,
                        "avance_saisie": avance_saisie,
                        "banque_client": banque_client,
                        "swift_client": swift_client,
                    })
                    st.session_state.sale_step = 5
                    st.rerun()

    # =================================================================
    # ÉTAPE 5 : RÉCAPITULATIF & VALIDATION
    # =================================================================
    elif st.session_state.sale_step == 5:
        st.markdown("### ✅ Étape 5 — Récapitulatif & Validation")

        col_r1, col_r2 = st.columns(2)

        with col_r1:
            st.markdown(f"""
                <div class="recap-card">
                    <h4>👤 Client & Commande</h4>
                    <div class="recap-row"><span>Client</span><span>{d.get('client_nom','')}</span></div>
                    <div class="recap-row"><span>P.O. Client</span><span>{d.get('numero_commande','')}</span></div>
                    <div class="recap-row"><span>Pays client</span><span>{d.get('client_info',{}).get('pays','') or 'N/A'}</span></div>
                    <div class="recap-row"><span>Date</span><span>{d.get('date_vente','')}</span></div>
                </div>
            """, unsafe_allow_html=True)

            st.markdown(f"""
                <div class="recap-card">
                    <h4>📦 Produit & Qualité</h4>
                    <div class="recap-row"><span>Lot source</span><span>{d.get('numero_lot_source') or 'Vente générique'}</span></div>
                    <div class="recap-row"><span>Grade</span><span>{d.get('grade_produit','')}</span></div>
                    <div class="recap-row"><span>Certification</span><span>{d.get('certification','')}</span></div>
                    <div class="recap-row"><span>Humidité facturée</span><span>{d.get('humidite_facturee', 0)} %</span></div>
                    <div class="recap-row"><span>Poids net</span><span>{d.get('poids_net',0):,.2f} kg</span></div>
                    <div class="recap-row"><span>Poids brut</span><span>{d.get('poids_brut',0):,.2f} kg</span></div>
                    <div class="recap-row"><span>Sacs</span><span>{d.get('nombre_de_sacs',0)} × {d.get('poids_sac_kg',60)} kg</span></div>
                </div>
            """, unsafe_allow_html=True)

        with col_r2:
            st.markdown(f"""
                <div class="recap-card">
                    <h4>🚢 Logistique</h4>
                    <div class="recap-row"><span>Incoterm</span><span>{d.get('incoterm','')}</span></div>
                    <div class="recap-row"><span>Mode</span><span>{d.get('mode_transport','')}</span></div>
                    <div class="recap-row"><span>Port départ</span><span>{d.get('port_depart','')}</span></div>
                    <div class="recap-row"><span>Port arrivée</span><span>{d.get('port_arrivee','')}</span></div>
                    <div class="recap-row"><span>Booking</span><span>{d.get('numero_booking') or 'À renseigner'}</span></div>
                    <div class="recap-row"><span>HS Code</span><span>{d.get('hs_code','')}</span></div>
                </div>
            """, unsafe_allow_html=True)

            st.markdown(f"""
                <div class="recap-card">
                    <h4>💰 Paiement</h4>
                    <div class="recap-row"><span>Prix unitaire</span><span>{d.get('pu',0):,.2f} {d.get('devise','')}/kg</span></div>
                    <div class="recap-row"><span>Total</span><span>{d.get('total_vente',0):,.0f} {d.get('devise','')}</span></div>
                    <div class="recap-row"><span>Termes</span><span>{d.get('termes_paiement','')[:40]}...</span></div>
                    <div class="recap-row"><span>Statut</span><span>{d.get('statut_paiement','')}</span></div>
                    <div class="recap-row"><span>Avance</span><span>{d.get('avance_saisie',0):,.0f} {d.get('devise','')}</span></div>
                </div>
            """, unsafe_allow_html=True)

        st.divider()

        # Vérification du stock disponible
        df_st = get_dataframe_from_query(SQL_STOCK_MAGASINS)
        ligne_mag = df_st[df_st["nom"] == d.get("magasin_source")]
        stock_dispo = float(ligne_mag["stock_actuel"].iloc[0]) if not ligne_mag.empty else 0.0

        if d.get("poids_net", 0) > stock_dispo:
            st.error(f"⚠️ Stock insuffisant dans **{d.get('magasin_source')}** : "
                     f"disponible {stock_dispo:,.2f} kg — demandé {d.get('poids_net',0):,.2f} kg.")
        else:
            st.success(f"✅ Stock disponible suffisant dans {d.get('magasin_source')} : {stock_dispo:,.2f} kg.")

        st.markdown("<br>", unsafe_allow_html=True)

        col_nav1, col_nav2, col_nav3 = st.columns([1, 1, 1])
        with col_nav1:
            if st.button("← Modifier", use_container_width=True):
                st.session_state.sale_step = 4
                st.rerun()

        with col_nav3:
            if st.button("🚀 Valider & Enregistrer la Vente", type="primary", use_container_width=True):
                try:
                    id_c = d["client_info"]["id"]
                    id_m = dict_magasins[d["magasin_source"]]
                    total_vente = d["total_vente"]

                    if d["statut_paiement"] == "Payé en totalité":
                        avance_initiale = total_vente
                    elif d["statut_paiement"] == "Avance reçue":
                        avance_initiale = d["avance_saisie"]
                    else:
                        avance_initiale = 0.0

                    date_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    documents_requis = "Commercial Invoice, Packing List, Bill of Lading, Certificat d'Origine, Certificat Phytosanitaire"

                    with conn.cursor() as cur:
                        cur.execute("""
                            INSERT INTO ventes (
                                date_vente, client_nom, id_magasin, id_client,
                                quantite_kg, prix_unitaire, montant_total, total,
                                statut_paiement, termes_paiement, statut_livraison,
                                incoterm, port_embarquement, port_dechargement, devise,
                                montant_avance,
                                numero_commande_client, numero_lot_source,
                                poids_brut, poids_net, nombre_de_sacs, poids_sac_kg,
                                conditionnement, hs_code, pays_origine,
                                grade_produit, humidite_facturee, certification,
                                mode_transport, numero_booking, transitaire,
                                banque_client, swift_client, reference_lc,
                                documents_requis, observations
                            ) VALUES (
                                %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'En attente d''expédition',
                                %s, %s, %s, %s, %s,
                                %s, %s, %s, %s, %s, %s, %s, %s, %s,
                                %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
                            ) RETURNING id
                        """, (
                            date_now, d["client_nom"], id_m, id_c,
                            d["poids_net"], d["pu"], total_vente, total_vente,
                            d["statut_paiement"], d["termes_paiement"],
                            d["incoterm"], d["port_depart"], d["port_arrivee"], d["devise"],
                            avance_initiale,
                            d["numero_commande"], d.get("numero_lot_source"),
                            d["poids_brut"], d["poids_net"], d["nombre_de_sacs"], d["poids_sac_kg"],
                            d["conditionnement"], d["hs_code"], d["pays_origine"],
                            d["grade_produit"], d["humidite_facturee"], d["certification"],
                            d["mode_transport"], d.get("numero_booking"), d.get("transitaire"),
                            d.get("banque_client"), d.get("swift_client"), d.get("reference_lc"),
                            documents_requis, d.get("observations")
                        ))
                        id_vente = cur.fetchone()[0]
                        cur.execute("UPDATE ventes SET prix_a_fixer = %s WHERE id = %s",
                                    (bool(d.get("prix_a_fixer")), id_vente))
                        if not d.get("prix_a_fixer"):
                            cur.execute("""
                                INSERT INTO documents_generes (type_doc, reference, montant, demandeur, description, statut)
                                VALUES (%s, %s, %s, %s, %s, %s)
                            """, (
                                'facture_vente', f"INV-{id_vente:04d}", total_vente,
                                st.session_state.get('username', 'Agent'),
                                f"Export {d['poids_net']:,.0f} kg cacao vers {d['client_nom']} ({d['port_arrivee']}) — P.O. {d['numero_commande']}",
                                'EN_ATTENTE'
                            ))
                        conn.commit()

                    log_action(f"Vente export INV-{id_vente:04d} : {d['poids_net']:,.0f} kg vers {d['client_nom']}")

                    st.balloons()
                    if d.get("prix_a_fixer"):
                        st.success(f"🎉 Vente **INV-{id_vente:04d}** enregistrée (prix à fixer). "
                                   f"Vous pouvez expédier via 🏪 Magasins → 📤 EXPÉDITION.")
                    else:
                        st.success(
                            f"🎉 Vente **INV-{id_vente:04d}** enregistrée ! "
                            f"Avance : {avance_initiale:,.0f} {d['devise']} — "
                            f"Reste dû : {total_vente - avance_initiale:,.0f} {d['devise']}"
                        )
                    st.info("📌 Le document a été transmis à la Direction pour validation de la Commercial Invoice.")

                    # Reset du wizard
                    st.session_state.sale_step = 1
                    st.session_state.sale_data = {}
                    st.rerun()

                except Exception as e:
                    conn.rollback()
                    st.error(f"❌ Erreur lors de l'enregistrement : {e}")

    # =================================================================
    # ONGLET 2 : HISTORIQUE & FACTURES
    # =================================================================
    tab1, tab2, tab3, tab4 = st.tabs([
        "🚀 Nouvelle Vente",
        "📄 Historique & Factures",
        "💸 Règlement Client",
        "🏷️ Prix à fixer"
    ])

    with tab1:
        st.info("👆 Utilisez le wizard ci-dessus pour créer une nouvelle vente export.")

    with tab2:
        st.divider()
        st.subheader("🖨️ Édition de la Commercial Invoice")

        df_ventes = get_dataframe_from_query("""
            SELECT v.id, v.id_client, v.date_vente as Date, c.nom as Client,
                   v.quantite_kg as Qte, v.prix_unitaire as PU, v.total as Total,
                   v.devise as Devise, v.incoterm as Incoterm, v.termes_paiement as Termes,
                   v.port_embarquement, v.port_dechargement,
                   COALESCE(v.numero_commande_client,'') AS PO,
                   COALESCE((
                       SELECT statut FROM documents_generes
                       WHERE type_doc = 'facture_vente'
                         AND reference = 'INV-' || LPAD(v.id::text, 4, '0')
                       ORDER BY id DESC LIMIT 1
                   ), 'EN_ATTENTE') AS Statut_Validation,
                   COALESCE((
                       SELECT signataire FROM documents_generes
                       WHERE type_doc = 'facture_vente'
                         AND reference = 'INV-' || LPAD(v.id::text, 4, '0')
                       ORDER BY id DESC LIMIT 1
                   ), '') AS Signataire
            FROM ventes v
            JOIN clients c ON v.id_client = c.id
            ORDER BY v.id DESC
        """)

        if not df_ventes.empty:
            st.dataframe(df_ventes, use_container_width=True, hide_index=True)

            with st.expander("🏦 Ajouter un compte bancaire"):
                with st.form("form_add_banque_new", clear_on_submit=True):
                    b1, b2, b3, b4 = st.columns(4)
                    b_nom = b1.text_input("Banque *")
                    b_swift = b2.text_input("SWIFT / BIC *")
                    b_iban = b3.text_input("IBAN *")
                    b_numero_compte = b4.text_input("N° Compte *")
                    if st.form_submit_button("✅ Enregistrer", use_container_width=True):
                        if all([b_nom, b_swift, b_iban, b_numero_compte]):
                            with conn.cursor() as cur:
                                cur.execute("INSERT INTO banques (nom, swift, iban, numero_compte) VALUES (%s,%s,%s,%s)",
                                            (b_nom, b_swift, b_iban, b_numero_compte))
                                conn.commit()
                            st.success("Banque ajoutée !")
                            st.rerun()

            st.divider()
            sel = st.selectbox(
                "📦 Sélectionner une expédition :",
                df_ventes.values.tolist(),
                format_func=lambda x: f"INV-{int(x[0]):04d} | {x[3]} | {x[4]:,.0f} kg | {x[6]:,.0f} {x[7]} | {x[11]} ({x[12]})"
            )

            if not banques_db:
                st.warning("⚠️ Aucune banque enregistrée.")
            else:
                choix_banque = st.selectbox("💳 Compte bancaire pour la facture :", list(dict_banques.keys()))

                if st.button("📄 Générer la Commercial Invoice", type="primary", use_container_width=True):
                    statut_valid = sel[12] if len(sel) > 12 else None
                    signataire = sel[13] if len(sel) > 13 else None

                    if statut_valid != 'VALIDE':
                        st.error("❌ Cette vente n'a pas encore été validée par la Direction.")
                    else:
                        try:
                            cachet = None
                            if signataire:
                                res_c = fetch_one("SELECT fichier_cachet FROM cachets_direction WHERE role_signataire = %s", (signataire,))
                                if res_c: cachet = res_c[0]

                            infos_client = fetch_one("SELECT nom, email, pays, nui FROM clients WHERE id = %s", (sel[1],))
                            dict_client = {
                                "nom": infos_client[0] if infos_client else sel[3],
                                "email": infos_client[1] if infos_client else "",
                                "pays": infos_client[2] if infos_client else "",
                                "nui": infos_client[3] if infos_client else ""
                            }

                            ref_doc = f"INV-{int(sel[0]):04d}"
                            row_code = fetch_one("SELECT code_verification FROM documents_generes WHERE reference = %s AND type_doc = %s", (ref_doc, 'facture_vente'))
                            code_verif = row_code[0] if row_code else None

                            # Récupérer les données enrichies
                            row_full = fetch_one("""
                                SELECT poids_net, poids_brut, nombre_de_sacs, conditionnement,
                                       hs_code, pays_origine, grade_produit, humidite_facturee,
                                       numero_commande_client, numero_lot_source,
                                       certification, numero_booking
                                FROM ventes WHERE id = %s
                            """, (int(sel[0]),))

                            nom_fichier = generer_pdf_international(
                                id_doc=int(sel[0]),
                                date_str=str(sel[2]).split(" ")[0],
                                client=dict_client,
                                qte=sel[4],
                                pu=sel[5],
                                total=sel[6],
                                devise=sel[7],
                                incoterm=sel[8],
                                condition_paiement=sel[9],
                                port_depart=sel[10],
                                port_arrivee=sel[11],
                                banque_nom=choix_banque,
                                banque_swift=dict_banques[choix_banque]["swift"],
                                banque_iban=dict_banques[choix_banque]["iban"],
                                banque_numero_compte=dict_banques[choix_banque]["numero_compte"],
                                cachet_blob=cachet,
                                numero_commande=row_full[8] if row_full else "",
                                numero_lot=row_full[9] if row_full else "",
                                nb_colis=row_full[2] if row_full else 0,
                                conditionnement=row_full[3] if row_full else "Sacs de jute 60kg",
                                hs_code=row_full[4] if row_full else "1801.00",
                                pays_origine=row_full[5] if row_full else "Cameroun",
                                poids_net=row_full[0] if row_full else sel[4],
                                poids_brut=row_full[1] if row_full else sel[4],
                            )

                            with open(nom_fichier, "rb") as pdf_file:
                                pdf_bytes = pdf_file.read()
                            if os.path.exists(nom_fichier):
                                os.remove(nom_fichier)

                            if code_verif:
                                pdf_bytes = apposer_qr_sur_pdf(pdf_bytes, code_verif, ref_doc)

                            st.success("✅ Commercial Invoice générée !")
                            st.download_button(
                                "⬇️ Télécharger la Commercial Invoice",
                                data=pdf_bytes,
                                file_name=f"Commercial_Invoice_{int(sel[0]):04d}.pdf",
                                mime="application/pdf",
                                use_container_width=True
                            )
                        except Exception as ex_gen:
                            st.error(f"❌ Erreur PDF : {ex_gen}")
        else:
            st.info("Aucune vente enregistrée pour le moment.")

    
    # =================================================================
    # ONGLET 3 : RÈGLEMENT CLIENT
    # =================================================================
    with tab3:
        st.markdown("### 💸 Guichet d'Encaissement Client")
        st.caption("ℹ️ Un encaissement est une écriture de trésorerie : il est enregistré directement, sans validation Direction.")
    
        ventes_dues = fetch_all("""
            SELECT v.id, v.client_nom, v.devise, v.total,
                   COALESCE(v.montant_avance, 0) AS avance,
                   (v.total - COALESCE(v.montant_avance, 0)) AS reste,
                   v.statut_paiement, v.numero_commande_client
            FROM ventes v
            WHERE COALESCE(v.montant_avance, 0) < v.total
              AND v.statut_paiement != 'Payé en totalité'
            ORDER BY v.id DESC
        """)
    
        if not ventes_dues:
            st.success("🎉 Aucune vente en attente de règlement.")
        else:
            dict_ventes_dues = {
                f"INV-{v[0]:04d} | {v[1]} | Reste: {v[5]:,.0f} {v[2]}": v
                for v in ventes_dues
            }
    
            with st.form("form_reglement_client", clear_on_submit=True):
                choix_v = st.selectbox("Sélectionner la vente", list(dict_ventes_dues.keys()))
                v = dict_ventes_dues[choix_v]
    
                id_vente, client_nom, devise, total, avance, reste, statut_actuel, po = v
    
                # ✅ Conversion explicite en float
                total  = float(total or 0.0)
                avance = float(avance or 0.0)
                reste  = float(reste or 0.0)
    
                c1, c2, c3 = st.columns(3)
                c1.metric("Total facturé",   f"{total:,.0f} {devise}")
                c2.metric("Déjà encaissé",   f"{avance:,.0f} {devise}")
                c3.metric("Reste à payer",   f"{reste:,.0f} {devise}")
    
                montant = st.number_input(
                    "Montant encaissé",
                    min_value=0.0,
                    max_value=float(reste),
                    step=5000.0
                )
                date_p = st.date_input("Date d'encaissement", value=date.today())
                mode = st.selectbox("Mode", ["Virement bancaire", "Espèces", "Chèque", "Mobile Money"])
                reference_virement = st.text_input(
                    "Référence bancaire / N° de chèque (optionnel)",
                    placeholder="Ex: VIR-2026-0045"
                )
    
                if st.form_submit_button("✅ Enregistrer l'encaissement", type="primary", use_container_width=True):
                    if montant <= 0:
                        st.error("❌ Montant invalide.")
                    else:
                        nouvelle_avance = avance + float(montant)
                        nouveau_reste   = total - nouvelle_avance
                        nouveau_statut  = "Payé en totalité" if nouveau_reste <= 0.01 else "Avance reçue"
    
                        # ✅ Mise à jour directe : pas de document_generes, pas de validation Direction
                        with conn.cursor() as cur:
                            cur.execute(
                                "UPDATE ventes SET montant_avance = %s, statut_paiement = %s WHERE id = %s",
                                (nouvelle_avance, nouveau_statut, id_vente)
                            )
                            conn.commit()
    
                        ref_bancaire = f" [{reference_virement}]" if reference_virement else ""
                        log_action(
                            f"Encaissement {montant:,.0f} {devise} — Vente INV-{id_vente:04d} "
                            f"({client_nom}) via {mode}{ref_bancaire}"
                        )
    
                        st.success(
                            f"✅ Encaissement de {montant:,.0f} {devise} enregistré ! "
                            f"Reste dû : {nouveau_reste:,.0f} {devise}"
                        )
                        st.rerun()
    with tab4:
        st.markdown("### 🏷️ Ventes en attente de fixation de prix")
        ventes_pf = fetch_all("""
            SELECT id, client_nom, quantite_kg, devise, numero_commande_client,
                   statut_livraison, numero_lot_source
            FROM ventes
            WHERE COALESCE(prix_a_fixer, FALSE) = TRUE
            ORDER BY id DESC
        """)

        if not ventes_pf:
            st.success("✅ Aucune vente en attente de prix.")
        else:
            dict_pf = {
                f"INV-{v[0]:04d} | {v[1]} | {float(v[2]):,.0f} kg | Livraison : {v[5]}": v
                for v in ventes_pf
            }
            with st.form("form_fixer_prix", clear_on_submit=True):
                choix_pf = st.selectbox("Vente concernée", list(dict_pf.keys()))
                v = dict_pf[choix_pf]
                id_v, cli, qte_v, dev_v = v[0], v[1], float(v[2] or 0), v[3]

                devises = ["XAF", "EUR", "USD", "GBP"]
                c1, c2 = st.columns(2)
                pu_final = c1.number_input("Prix unitaire définitif (par kg) *", min_value=0.0, step=10.0)
                dev_final = c2.selectbox("Devise", devises,
                                         index=devises.index(dev_v) if dev_v in devises else 0)
                st.caption(f"Total calculé : **{qte_v * pu_final:,.0f} {dev_final}**")

                if st.form_submit_button("✅ Fixer le prix", type="primary", use_container_width=True):
                    if pu_final <= 0:
                        st.error("❌ Le prix doit être supérieur à 0.")
                    else:
                        total_f = qte_v * pu_final
                        try:
                            with conn.cursor() as cur:
                                cur.execute("""
                                    UPDATE ventes
                                    SET prix_unitaire = %s, montant_total = %s, total = %s,
                                        devise = %s, prix_a_fixer = FALSE
                                    WHERE id = %s
                                """, (pu_final, total_f, total_f, dev_final, id_v))
                                cur.execute("""
                                    INSERT INTO documents_generes
                                    (type_doc, reference, montant, demandeur, description, statut)
                                    VALUES ('facture_vente', %s, %s, %s, %s, 'EN_ATTENTE')
                                """, (
                                    f"INV-{id_v:04d}", total_f,
                                    st.session_state.get('username', 'Agent'),
                                    f"Prix fixé : {qte_v:,.0f} kg × {pu_final:,.2f} {dev_final} — {cli}"
                                ))
                                conn.commit()
                            log_action(f"Prix fixé INV-{id_v:04d} : {pu_final:,.2f} {dev_final}/kg ({total_f:,.0f})")
                            st.success(f"✅ Prix fixé. Facture transmise à la Direction ({total_f:,.0f} {dev_final}).")
                            st.rerun()
                        except Exception as e:
                            conn.rollback()
                            st.error(f"❌ {e}")
if choix == "🤝 Fournisseurs":
    st.title("🤝 Répertoire des Fournisseurs")
    
    # ---- ONGLETS : liste en premier ----
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "📋 Liste",
        "➕ Ajouter",
        "📝 Modifier",
        "💳 Comptes de Paiement",
        "🗑️ Supprimer",
        "📦 Livraisons & Contrats"
    ])

    # ============================================================
    # TAB 1 : LISTE DES FOURNISSEURS
    # ============================================================
    with tab1:
        st.subheader("📋 Tous les fournisseurs")
        
        df_all = get_dataframe_from_query("""
            SELECT 
                id,
                nom,
                telephone,
                ville,
                Rccm,
                nui,
                adresse,
                pays,
                code_postal,
                adresse_complete,
                tva_intra,
                devise_preferee,
                condition_paiement,
                langue_facture,
                numero_de_compte,
                email,
                COALESCE(TO_CHAR(date_ajout, 'DD/MM/YYYY'), '—') AS date_ajout
            FROM fournisseurs
            ORDER BY id DESC
        """)

        if df_all.empty:
            st.info("Aucun fournisseur enregistré pour le moment.")
        else:
            total = len(df_all)
            derniers = df_all.head(3)['nom'].tolist()
            col_met1, col_met2, col_met3 = st.columns(3)
            col_met1.metric("🏢 Total fournisseurs", total)
            col_met2.metric("📅 Derniers ajouts", ", ".join(derniers) if derniers else "Aucun")
            col_met3.metric("📞 Avec téléphone", df_all['telephone'].notna().sum())

            st.divider()

            search = st.text_input("🔍 Rechercher un fournisseur (nom, téléphone, ville)", placeholder="Ex: ETS, 677...")
            if search:
                mask = (
                    df_all['nom'].str.contains(search, case=False, na=False) |
                    df_all['telephone'].str.contains(search, case=False, na=False) |
                    df_all['ville'].str.contains(search, case=False, na=False)
                )
                df_filtered = df_all[mask]
            else:
                df_filtered = df_all

            if df_filtered.empty:
                st.warning("Aucun résultat pour cette recherche.")
            else:
                st.markdown("##### 📄 Détail des fournisseurs")
                st.dataframe(
                    df_filtered,
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "id": st.column_config.NumberColumn("ID", width="small"),
                        "nom": st.column_config.TextColumn("Nom", width="medium"),
                        "telephone": st.column_config.TextColumn("Téléphone", width="small"),
                        "ville": st.column_config.TextColumn("Ville", width="small"),
                        "Rccm": st.column_config.TextColumn("RCCM", width="small"),
                        "nui": st.column_config.TextColumn("NUI", width="small"),
                        "adresse": st.column_config.TextColumn("Adresse", width="medium"),
                        "numero_de_compte": st.column_config.TextColumn("Compte / Mobile", width="medium"),
                        "date_ajout": st.column_config.TextColumn("Date ajout", width="small"),
                        "email": st.column_config.TextColumn("Email", width="medium"),
                        "pays": st.column_config.TextColumn("Pays", width="medium"),
                        "code_postal": st.column_config.TextColumn("Code Postal", width="medium"),
                        "adresse_complete": st.column_config.TextColumn("Adresse complète", width="medium"),
                        "tva_intra": st.column_config.TextColumn("TVA Intracommunautaire", width="medium"),
                        "devise_preferee": st.column_config.TextColumn("Devise préférée", width="medium"),
                        "condition_paiement": st.column_config.TextColumn("Condition de paiement", width="medium"),
                        "langue_facture": st.column_config.TextColumn("Langue de facture", width="medium"),
                    }
                )
                st.caption("💡 Utilisez les onglets « Modifier » ou « Supprimer » pour agir sur un fournisseur spécifique.")

    # ============================================================
    # TAB 2 : AJOUT DE FOURNISSEUR
    # ============================================================
    with tab2:
        st.subheader("➕ Ajouter un nouveau fournisseur")
        with st.form("add_f", clear_on_submit=True):
            c1, c2, c3 = st.columns(3)
            nom = c1.text_input("Nom *")
            tel = c2.text_input("Téléphone *")
            ville = c3.text_input("Ville")
            
            c4, c5, c6 = st.columns(3)
            rccm = c4.text_input("RCCM")
            nui = c5.text_input("NUI")
            adr = c6.text_input("Adresse")
            
            # --- Nouveaux champs ---
            st.subheader("📌 Informations complémentaires")
            col1, col2, col3 = st.columns(3)
            email = col1.text_input("Email")
            pays = col2.text_input("Pays", value="Cameroun")
            code_postal = col3.text_input("Code Postal")
            
            col4, col5, col6 = st.columns(3)
            adresse_complete = col4.text_input("Adresse complète")
            tva_intra = col5.text_input("TVA Intracommunautaire")
            devise_preferee = col6.selectbox("Devise préférée", ["XAF", "EUR", "USD", "GBP"])
            
            col7, col8 = st.columns(2)
            condition_paiement = col7.text_input("Condition de paiement", value="30 jours net")
            langue_facture = col8.selectbox("Langue de facturation", ["fr", "en"])
            # --- Fin des nouveaux champs ---
            
            ndc = st.text_input("Numéro de Compte / Téléphone Mobile Money")
            
            if st.form_submit_button("💾 Enregistrer", use_container_width=True):
                if nom and tel:
                    with conn.cursor() as cur:
                        cur.execute("""
                            INSERT INTO fournisseurs 
                            (nom, telephone, ville, Rccm, adresse, numero_de_compte, nui, 
                            email, pays, code_postal, adresse_complete, tva_intra, 
                            devise_preferee, condition_paiement, langue_facture, date_ajout)
                            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, CURRENT_TIMESTAMP)
                        """, (nom, tel, ville, rccm, adr, ndc, nui, 
                            email, pays, code_postal, adresse_complete, 
                            tva_intra, devise_preferee, condition_paiement, langue_facture))
                        conn.commit()
                    log_action(f"Ajout fournisseur {nom}")
                    st.success("✅ Fournisseur créé avec succès !")
                    st.rerun()
                else:
                    st.error("❌ Le nom et le téléphone sont obligatoires.")

    # ============================================================
    # TAB 3 : MODIFICATION DE FOURNISSEUR
    # ============================================================
    with tab3:
        st.subheader("📝 Modifier un fournisseur existant")
        f_list = fetch_all("SELECT id, nom FROM fournisseurs")
        if f_list:
            dict_edit_f = {f"{f[1]} (ID: {f[0]})": f[0] for f in f_list}
            chosen_f = st.selectbox("Sélectionner le fournisseur à modifier", list(dict_edit_f.keys()))
            id_to_edit = dict_edit_f[chosen_f]

            current_vals = fetch_one(
                "SELECT nom, telephone, ville, Rccm, adresse, numero_de_compte, nui, email, pays, code_postal, adresse_complete, tva_intra, devise_preferee, condition_paiement, langue_facture FROM fournisseurs WHERE id=%s",
                (id_to_edit,)
            )

            with st.form("edit_f_form"):
                e1, e2, e3 = st.columns(3)
                m_nom = e1.text_input("Nom", value=current_vals[0])
                m_tel = e2.text_input("Téléphone", value=current_vals[1])
                m_ville = e3.text_input("Ville", value=current_vals[2] or "")
                
                e4, e5, e6 = st.columns(3)
                m_rccm = e4.text_input("RCCM", value=current_vals[3] or "")
                m_nui = e5.text_input("NUI", value=current_vals[6] or "")
                m_adr = e6.text_input("Adresse", value=current_vals[4] or "")
                
                e7, e8, e9, e10 = st.columns(4)
                m_ndc = e7.text_input("Numéro de Compte", value=current_vals[5] or "")
                m_email = e8.text_input("Email", value=current_vals[7] or "")
                m_pays = e9.text_input("Pays", value=current_vals[8] or "")
                m_code_postal = e10.text_input("Code Postal", value=current_vals[9] or "")
                
                e11, e12, e13, e14 = st.columns(4)
                m_adr_complete = e11.text_input("Adresse complète", value=current_vals[10] or "")
                m_tva_intra = e12.text_input("TVA Intracommunautaire", value=current_vals[11] or "")
                m_devise = e13.text_input("Devise préférée", value=current_vals[12] or "")
                m_condition_paiement = e14.text_input("Condition de paiement", value=current_vals[13] or "")
                
                e15 = st.columns(1)[0]
                m_langue_facture = e15.text_input("Langue de facture", value=current_vals[14] or "")

                if st.form_submit_button("💾 Sauvegarder les modifications", use_container_width=True):
                    with conn.cursor() as cur:
                        cur.execute(
                            "UPDATE fournisseurs SET nom=%s, telephone=%s, ville=%s, Rccm=%s, adresse=%s, numero_de_compte=%s, nui=%s, email=%s, pays=%s, code_postal=%s, adresse_complete=%s, tva_intra=%s, devise_preferee=%s, condition_paiement=%s, langue_facture=%s WHERE id=%s",
                            (m_nom, m_tel, m_ville, m_rccm, m_adr, m_ndc, m_nui, m_email, m_pays, m_code_postal, m_adr_complete, m_tva_intra, m_devise, m_condition_paiement, m_langue_facture, id_to_edit)
                        )
                        conn.commit()
                    log_action(f"Modification fournisseur ID {id_to_edit}")
                    st.success("✅ Modifications enregistrées !")
                    st.rerun()
        else:
            st.info("Aucun fournisseur à modifier.")

    # ============================================================
    # ============================================================
    # TAB 4 : COMPTES DE PAIEMENT
    # ============================================================
    with tab4:
        st.subheader("💳 Liaison de comptes bancaires et mobiles de secours")
        f_list = fetch_all("SELECT id, nom FROM fournisseurs")
        
        if not f_list:
            st.info("Aucun fournisseur enregistré. Créez-en un dans l'onglet 'Ajouter' d'abord.")
        else:
            dict_comptes_f = {f"{f[1]} (ID: {f[0]})": f[0] for f in f_list}
            chosen_f_for_accounts = st.selectbox("Sélectionner le fournisseur à équiper :", list(dict_comptes_f.keys()))
            id_f_selected = dict_comptes_f[chosen_f_for_accounts]
            
            st.divider()

            col_left, col_right = st.columns(2)

            with col_left:
                st.markdown("##### ➕ Lier un nouveau compte")

                # 👇 ON SORT LE SELECTBOX DU FORMULAIRE ICI
                type_c = st.selectbox(
                    "Type de compte",
                    ["Mobile Money", "Bancaire"],
                    key="type_select_outside"
                )

                with st.form("form_add_payment_acc", clear_on_submit=True):
                    inst = ""
                    num_c = ""
                    titulaire_c = ""

                    if type_c == "Mobile Money":
                        inst = st.selectbox("Opérateur", ["MTN MoMo", "Orange Money", "Wave"])
                        num_c = st.text_input("Numéro de Téléphone", placeholder="Ex: 677... ou 650...")
                        titulaire_c = st.text_input("Nom officiel du titulaire", placeholder="Ex: ETS FRIENDS TRADING")
                    elif type_c == "Bancaire":
                        inst = st.text_input("Nom de la Banque", placeholder="Ex: Afriland First Bank, SGC, CCA...")
                        num_c = st.text_input("Numéro de compte", placeholder="Ex: RIB")
                        titulaire_c = st.text_input("Nom officiel du titulaire", placeholder="Ex: ETS FRIENDS TRADING")

                    submit_payment = st.form_submit_button("💾 Enregistrer ce moyen de paiement", use_container_width=True)

                    if submit_payment:
                        if not num_c or not titulaire_c or not inst:
                            st.error("Tous les champs sont obligatoires.")
                        else:
                            try:
                                with conn.cursor() as cur:
                                    cur.execute(
                                        """
                                        INSERT INTO comptes_fournisseurs (id_fournisseur, type_compte, nom_institution, numero_compte, titulaire)
                                        VALUES (%s, %s, %s, %s, %s)
                                        """,
                                        (id_f_selected, type_c, inst, num_c, titulaire_c)
                                    )
                                    conn.commit()
                                log_action(f"Nouveau moyen de paiement {type_c} ({inst}) lié au fournisseur ID {id_f_selected}")
                                st.success("✅ Moyen de paiement enregistré !")
                                st.rerun()
                            except Exception as e:
                                st.error(f"Erreur lors de l'enregistrement : {e}")
    # ============================================================
    # TAB 5 : SUPPRESSION DE FOURNISSEUR
    # ============================================================
    with tab5:
        st.subheader("🗑️ Supprimer un fournisseur")
        f_list = fetch_all("SELECT id, nom FROM fournisseurs")
        if f_list:
            dict_del_f = {f"{f[1]} (ID: {f[0]})": f[0] for f in f_list}
            to_del = st.selectbox("Sélectionner le fournisseur à supprimer", list(dict_del_f.keys()))
            id_to_del = dict_del_f[to_del]

            if st.button("❌ Supprimer définitivement", type="primary", key="del_f_final_btn", use_container_width=True):
                row = fetch_one("SELECT COUNT(*) FROM achats WHERE id_fournisseur=%s", (id_to_del,))
                has_achats = row[0] if row else 0
                if has_achats > 0:
                    st.error("⚠️ Sécurité : Impossible de supprimer ce fournisseur car il possède des lots de cacao enregistrés.")
                else:
                    with conn.cursor() as cur:
                        cur.execute("DELETE FROM fournisseurs WHERE id=%s", (id_to_del,))
                        conn.commit()
                    log_action(f"Suppression fournisseur ID {id_to_del}")
                    st.success("Fournisseur supprimé !")
                    st.rerun()
        else:
            st.info("Aucun fournisseur à supprimer.")

    # ============================================================
    # TAB 6 : HISTORIQUE DES LIVRAISONS & CONTRATS
    # ============================================================
    with tab6:
        st.subheader("📦 Historique des lots et contrats livrés")
        f_list = fetch_all("SELECT id, nom FROM fournisseurs")

        if not f_list:
            st.info("Aucun fournisseur enregistré.")
        else:
            dict_hist_f = {f"{f[1]} (ID: {f[0]})": f[0] for f in f_list}
            chosen_f_hist = st.selectbox(
                "Sélectionner le fournisseur à consulter :", 
                list(dict_hist_f.keys()), 
                key="hist_f_select"
            )
            id_f_hist = dict_hist_f[chosen_f_hist]

            st.divider()

            try:
                # Utilisation de get_dataframe_from_query avec paramètres
                df_achats = get_dataframe_from_query("""
                    SELECT 
                        id AS "ID Lot",
                        date AS "Date Livraison",
                        numero_de_lot AS "Code Lot / Contrat",
                        poids_net AS "Poids Net (kg)",
                        prix_unitaire AS "Prix / kg",
                        total AS "Montant Total",
                        statut AS "Statut"
                    FROM achats 
                    WHERE id_fournisseur = %s
                    ORDER BY id DESC
                """, (id_f_hist,))

                if not df_achats.empty:
                    for col in ['Poids Net (kg)', 'Prix / kg', 'Montant Total']:
                        df_achats[col] = pd.to_numeric(df_achats[col], errors='coerce').fillna(0.0)

                    total_lots = len(df_achats)
                    total_poids = df_achats["Poids Net (kg)"].sum()
                    total_montant = df_achats["Montant Total"].sum()

                    kpi1, kpi2, kpi3 = st.columns(3)
                    kpi1.metric("📦 Lots Livrés", f"{total_lots}")
                    kpi2.metric("⚖️ Volume Cumulé", f"{total_poids:,.0f} kg".replace(",", " "))
                    kpi3.metric("💰 Valeur Totale", f"{total_montant:,.0f} FCFA".replace(",", " "))

                    st.markdown("##### 📄 Détail des opérations")
                    st.dataframe(
                        df_achats,
                        use_container_width=True,
                        hide_index=True,
                        column_config={
                            "Poids Net (kg)": st.column_config.NumberColumn(format="%.2f kg"),
                            "Prix / kg": st.column_config.NumberColumn(format="%.2f FCFA"),
                            "Montant Total": st.column_config.NumberColumn(format="%.2f FCFA")
                        }
                    )
                else:
                    st.warning("⚠️ Aucun lot de cacao ou contrat enregistré pour ce fournisseur.")

            except Exception as e:
                st.error(f"Erreur lors de la récupération de l'historique des achats : {e}")
elif choix == "💰 Préfinancement Fournisseurs":

    # ---------- STYLES ----------
    st.markdown("""
        <style>
            .pref-header {
                background: linear-gradient(135deg, #78350f 0%, #0f172a 100%);
                padding: 1.8rem 2rem;
                border-radius: 16px;
                margin-bottom: 1.5rem;
                border: 1px solid #b45309;
                box-shadow: 0 10px 30px -5px rgba(180, 83, 9, 0.25);
            }
            .pref-header h1 { color:#F8FAFC !important; font-size:1.8rem; margin:0 !important; font-weight:800; }
            .pref-header .sub { color:#FCD34D; font-size:14px; margin-top:4px; font-weight:600; }
            .pref-header .desc { color:#CBD5E1; font-size:13px; margin-top:10px; line-height:1.6; }
        </style>
    """, unsafe_allow_html=True)

    st.markdown("""
        <div class="pref-header">
            <h1>💰 Préfinancement des Fournisseurs</h1>
            <div class="sub">Avances financières · Rattachement aux BR · Récupération sur facturation</div>
            <div class="desc">
                Une avance <b>n'est pas un achat</b>. Elle ne crée aucun mouvement de stock ni ligne
                dans <code>achats</code>. Elle est récupérée progressivement lors de la
                <b>facturation des BR réellement livrés</b>.
            </div>
        </div>
    """, unsafe_allow_html=True)

    # ---------- HELPERS ----------
    def _get_solde_prefin(id_pref):
        row = fetch_one("""
            SELECT pf.montant_verse - COALESCE(SUM(ip.montant_impute), 0)
            FROM prefinancements_fournisseurs pf
            LEFT JOIN imputations_prefinancements ip ON ip.id_prefinancement = pf.id
            WHERE pf.id = %s
            GROUP BY pf.id, pf.montant_verse
        """, (id_pref,))
        return float(row[0]) if row and row[0] is not None else 0.0

    def _recalc_statut_prefin(id_pref):
        row = fetch_one("""
            SELECT pf.montant_verse, COALESCE(SUM(ip.montant_impute), 0)
            FROM prefinancements_fournisseurs pf
            LEFT JOIN imputations_prefinancements ip ON ip.id_prefinancement = pf.id
            WHERE pf.id = %s
            GROUP BY pf.id, pf.montant_verse
        """, (id_pref,))
        if not row:
            return None
        verse = float(row[0] or 0)
        impute = float(row[1] or 0)
        if verse <= 0:
            return 'VALIDE'
        if impute >= verse - 0.01:
            return 'SOLDE'
        if impute > 0:
            return 'PARTIELLEMENT_RECUPERE'
        return 'VERSE'

    def _update_statut_prefin(id_pref):
        s = _recalc_statut_prefin(id_pref)
        if s:
            with conn.cursor() as cur:
                cur.execute("UPDATE prefinancements_fournisseurs SET statut=%s WHERE id=%s", (s, id_pref))
                conn.commit()
        return s

    def _gen_reference_prefin():
        today_str = datetime.now().strftime('%Y%m%d')
        row = fetch_one("""
            SELECT reference FROM prefinancements_fournisseurs
            WHERE reference LIKE %s ORDER BY id DESC LIMIT 1
        """, (f"PREF-{today_str}-%",))
        if row and row[0]:
            try:
                next_num = int(row[0].split('-')[-1]) + 1
            except Exception:
                next_num = 1
        else:
            next_num = 1
        return f"PREF-{today_str}-{next_num:04d}"

    # ---------- TABS ----------
    tab1, tab2, tab3, tab4 = st.tabs([
        "➕ Nouveau préfinancement",
        "📊 Suivi des avances",
        "🔗 Imputation sur achats",
        "📜 Journal & Historique"
    ])

    # ================================================================
    # ================================================================
    # TAB 1 : NOUVEAU PRÉFINANCEMENT
    # ================================================================
    with tab1:
        st.markdown("### ➕ Créer un dossier de préfinancement")
        st.caption("Créer la demande. Le versement effectif se fait à la création.")

        fournisseurs_dispo = fetch_all("SELECT id, nom FROM fournisseurs ORDER BY nom")

        if not fournisseurs_dispo:
            st.warning("⚠️ Aucun fournisseur. Créez-en un dans **🤝 Fournisseurs** d'abord.")
        else:
            dict_f = {f[1]: f[0] for f in fournisseurs_dispo}
            ref_auto = _gen_reference_prefin()

            # ----- SÉLECTEUR FOURNISSEUR (hors form pour filtrer les contrats) -----
            f_nom = st.selectbox(
                "🏢 Fournisseur *", 
                list(dict_f.keys()), 
                key="pref_fournisseur"
            )

            # Charger les contrats actifs DE CE FOURNISSEUR
            contrats_dispo = fetch_all("""
                SELECT numero_contrat, quantite_prevue, prix_unitaire
                FROM contrats 
                WHERE id_fournisseur = %s AND statut IN ('Actif', 'VALIDE')
                ORDER BY numero_contrat DESC
            """, (dict_f[f_nom],))

            options_contrats = ["— Avance générale (sans contrat spécifique) —"]
            for c in contrats_dispo:
                options_contrats.append(
                    f"{c[0]} — {c[1]:,.0f} kg @ {c[2]:,.0f} F/kg"
                )

            with st.form("form_prefinancement", clear_on_submit=True):
                c1, c2 = st.columns(2)
                with c1:
                    montant_accorde = st.number_input(
                        "💵 Montant accordé (FCFA) *",
                        min_value=1000.0, step=50000.0, value=1000000.0
                    )
                    contrat_choisi = st.selectbox(
                        "📄 Contrat lié (optionnel)", 
                        options_contrats,
                        help="Rattacher l'avance à un contrat permet de tracer la récupération par contrat."
                    )
                with c2:
                    st.text_input("🔖 Référence (auto)", value=ref_auto, disabled=True)
                    conditions = st.text_area(
                        "📝 Conditions & observations",
                        placeholder="Ex: Avance sur 3 livraisons prévues en novembre.",
                        height=100
                    )

                if st.form_submit_button("💾 Créer le dossier", type="primary", use_container_width=True):
                    if montant_accorde <= 0:
                        st.error("❌ Montant invalide.")
                    else:
                        # Extraire le numéro de contrat (ou None si "général")
                        if contrat_choisi == options_contrats[0]:
                            numero_contrat_final = None
                        else:
                            numero_contrat_final = contrat_choisi.split(" — ")[0].strip()

                        try:
                            with conn.cursor() as cur:
                                # 1. Création du préfinancement en statut EN_ATTENTE (plus 'VERSE')
                                cur.execute("""
                                    INSERT INTO prefinancements_fournisseurs
                                    (reference, id_fournisseur, montant_accorde, montant_verse, 
                                     statut, observations, cree_par,
                                     numero_contrat)
                                    VALUES (%s,%s,%s,%s,'EN_ATTENTE',%s,%s,%s)
                                    RETURNING id
                                """, (
                                    ref_auto, dict_f[f_nom], montant_accorde, 0.0, # 0 versé pour l'instant
                                    conditions.strip() if conditions else None,
                                    st.session_state.get('username', 'Agent'),
                                    numero_contrat_final
                                ))
                                id_pref = cur.fetchone()[0]

                                # 2. Création du Bon de Paiement pour la Direction
                                ref_doc = f"PAY-{ref_auto}"
                                description_doc = f"Préfinancement fournisseur {f_nom} - Réf: {ref_auto}"
                                if numero_contrat_final:
                                    description_doc += f" (Contrat {numero_contrat_final})"

                                cur.execute("""
                                    INSERT INTO documents_generes 
                                    (type_doc, reference, montant, demandeur, description, statut)
                                    VALUES ('bon_paiement', %s, %s, %s, %s, 'EN_ATTENTE')
                                """, (
                                    ref_doc, 
                                    montant_accorde, 
                                    st.session_state.get('username', 'Agent'), 
                                    description_doc
                                ))
                                
                                conn.commit()

                            suffixe = f" · Contrat {numero_contrat_final}" if numero_contrat_final else " · Avance générale"
                            log_action(f"Demande de préfinancement {ref_auto} ({montant_accorde:,.0f} FCFA){suffixe} soumise à la Direction")
                            
                            st.success(f"✅ Dossier **{ref_auto}** créé ({montant_accorde:,.0f} FCFA){suffixe}.")
                            st.info("📥 Un **Bon de Paiement** a été automatiquement généré et transmis à la Direction pour validation.")
                            st.rerun()
                        except Exception as e:
                            conn.rollback()
                            st.error(f"❌ {e}")
    # ================================================================
    # TAB 2 : SUIVI DES AVANCES
    # ================================================================
    with tab2:
        st.markdown("### 📊 Suivi des préfinancements")

        kpi = fetch_one("""
            SELECT
                COUNT(*) FILTER (WHERE statut NOT IN ('ANNULE','SOLDE')) AS nb_actifs,
                COALESCE(SUM(montant_verse), 0) AS total_verse,
                COALESCE((SELECT SUM(montant_impute) FROM imputations_prefinancements), 0) AS total_impute
            FROM prefinancements_fournisseurs
        """)
        nb_actifs = int(kpi[0] or 0) if kpi else 0
        total_verse = float(kpi[1] or 0) if kpi else 0.0
        total_impute = float(kpi[2] or 0) if kpi else 0.0
        solde_global = max(0.0, total_verse - total_impute)

        k1, k2, k3, k4 = st.columns(4)
        k1.metric("📁 Dossiers actifs", nb_actifs)
        k2.metric("💸 Total versé", f"{total_verse:,.0f} F".replace(",", " "))
        k3.metric("✅ Total imputé", f"{total_impute:,.0f} F".replace(",", " "))
        k4.metric("🎯 Reste à récupérer", f"{solde_global:,.0f} F".replace(",", " "))

        st.divider()

        fc1, fc2 = st.columns([1, 1])
        with fc1:
            filtre_statut = st.multiselect(
                "Filtrer par statut",
                ["EN_ATTENTE","VALIDE","VERSE","PARTIELLEMENT_RECUPERE","SOLDE","ANNULE"],
                default=["EN_ATTENTE","VALIDE","VERSE","PARTIELLEMENT_RECUPERE"]
            )
        with fc2:
            recherche_f = st.text_input("🔎 Rechercher", placeholder="Référence ou fournisseur")

        rows = fetch_all("""
    SELECT pf.id, pf.reference, f.nom, pf.id_fournisseur, pf.date_creation,
           pf.montant_accorde, pf.montant_verse, pf.statut,
           COALESCE(imp.total_impute, 0) AS impute,
           pf.observations, pf.valide_par
    FROM prefinancements_fournisseurs pf
    JOIN fournisseurs f ON pf.id_fournisseur = f.id
    LEFT JOIN (
        SELECT id_prefinancement, SUM(montant_impute) AS total_impute
        FROM imputations_prefinancements
        GROUP BY id_prefinancement
    ) imp ON imp.id_prefinancement = pf.id
    ORDER BY pf.id DESC
""")

        if not rows:
            st.info("ℹ️ Aucun préfinancement enregistré.")
        else:
            rows_f = [r for r in rows if r[7] in filtre_statut and (
                not recherche_f or recherche_f.lower() in (r[1] or "").lower()
                or recherche_f.lower() in (r[2] or "").lower()
            )]

            if not rows_f:
                st.warning("Aucun dossier pour ces critères.")
            else:
                statut_labels = {
                    'EN_ATTENTE': ('⏳', 'En attente de validation'),
                    'VALIDE': ('✅', 'Validé — à verser'),
                    'VERSE': ('💸', 'Versé — non imputé'),
                    'PARTIELLEMENT_RECUPERE': ('🔄', 'Partiellement récupéré'),
                    'SOLDE': ('🎯', 'Soldé'),
                    'ANNULE': ('❌', 'Annulé'),
                }

                for r in rows_f:
                    (id_pf, ref, fourn, id_f, date_c, accorde, verse, statut,
                     impute, obs, valide_par) = r
                    accorde = float(accorde or 0)
                    verse = float(verse or 0)
                    impute = float(impute or 0)
                    solde = max(0.0, verse - impute)
                    pct = (impute / verse * 100) if verse > 0 else 0.0
                    icone, label = statut_labels.get(statut, ('❓', statut))

                    with st.expander(
                        f"{icone} **{ref}** — {fourn} — Versé: {verse:,.0f} F | Solde: {solde:,.0f} F",
                        expanded=False
                    ):
                        ce1, ce2, ce3 = st.columns([2, 1, 1])
                        ce1.markdown(f"**Statut :** {icone} {label}")
                        ce2.metric("Accordé", f"{accorde:,.0f} F")
                        ce3.metric("Versé", f"{verse:,.0f} F")

                        st.markdown(f"**Récupération : {impute:,.0f} F / {verse:,.0f} F ({pct:.1f}%)**")
                        st.progress(min(1.0, pct / 100.0))
                        st.caption(f"📅 Créé le {date_c} · 📝 {obs or '—'} · ✅ Validé par {valide_par or '—'}")
                        st.divider()

                        if statut == 'EN_ATTENTE':
                            st.info("⏳ En attente de validation Direction.")
                            if st.session_state.role == "Admin":
                                cv1, cv2 = st.columns(2)
                                if cv1.button("✅ Valider (Admin)", key=f"val_{id_pf}", use_container_width=True):
                                    with conn.cursor() as cur:
                                        cur.execute("""
                                            UPDATE prefinancements_fournisseurs
                                            SET statut='VALIDE', valide_par=%s, date_validation=NOW()
                                            WHERE id=%s
                                        """, (st.session_state.get('username','Admin'), id_pf))
                                        cur.execute("""
                                            UPDATE documents_generes
                                            SET statut='VALIDE', signataire=%s, date_signature=NOW()
                                            WHERE reference=%s AND type_doc='prefinancement'
                                        """, (st.session_state.get('username','Admin'), ref))
                                        conn.commit()
                                    st.rerun()
                                if cv2.button("❌ Annuler", key=f"ann_{id_pf}", use_container_width=True):
                                    with conn.cursor() as cur:
                                        cur.execute("UPDATE prefinancements_fournisseurs SET statut='ANNULE' WHERE id=%s", (id_pf,))
                                        conn.commit()
                                    st.rerun()

                        elif statut == 'VALIDE':
                            st.info("✅ Validé — enregistrez le versement.")
                            with st.form(f"form_vers_{id_pf}"):
                                v1, v2 = st.columns(2)
                                with v1:
                                    mt_vers = st.number_input(
                                        "Montant versé *",
                                        min_value=0.0, max_value=accorde,
                                        value=accorde, step=10000.0
                                    )
                                    mode = st.selectbox("Mode", ["Virement bancaire","Espèces","Chèque","Mobile Money","Autre"])
                                with v2:
                                    dt_vers = st.date_input("Date", value=date.today())
                                    ref_vir = st.text_input("Référence / pièce", placeholder="VIR-2026-XXXX")
                                if st.form_submit_button("💸 Confirmer le versement", type="primary", use_container_width=True):
                                    if mt_vers <= 0:
                                        st.error("❌ Montant invalide.")
                                    else:
                                        try:
                                            ref_mvt = f"MVT-VER-{id_pf}-{datetime.now().strftime('%Y%m%d%H%M%S')}"
                                            with conn.cursor() as cur:
                                                cur.execute("""
                                                    UPDATE prefinancements_fournisseurs
                                                    SET montant_verse=%s, statut='VERSE' WHERE id=%s
                                                """, (mt_vers, id_pf))
                                                cur.execute("""
                                                    INSERT INTO mouvements_prefinancements
                                                    (id_prefinancement, type_mouvement, montant, reference_operation,
                                                     commentaire, cree_par)
                                                    VALUES (%s,'VERSEMENT',%s,%s,%s,%s)
                                                """, (
                                                    id_pf, mt_vers, ref_mvt,
                                                    f"Mode: {mode} | Date: {dt_vers} | Réf: {ref_vir or 'N/A'}",
                                                    st.session_state.get('username','Agent')
                                                ))
                                                conn.commit()
                                            log_action(f"Versement préfinancement {ref} : {mt_vers:,.0f} FCFA")
                                            st.success("✅ Versement enregistré.")
                                            st.balloons()
                                            st.rerun()
                                        except Exception as e:
                                            conn.rollback()
                                            st.error(f"❌ {e}")

                        elif statut in ('VERSE', 'PARTIELLEMENT_RECUPERE'):
                            st.success(f"💰 Solde disponible : **{solde:,.0f} FCFA**")
                            imputations = fetch_all("""
                                SELECT ip.id_achat, a.numero_de_lot, ip.montant_impute, ip.date_imputation
                                FROM imputations_prefinancements ip
                                JOIN achats a ON ip.id_achat = a.id
                                WHERE ip.id_prefinancement=%s
                                ORDER BY ip.date_imputation DESC
                            """, (id_pf,))
                            if imputations:
                                df_i = pd.DataFrame(imputations, columns=["ID Achat","N° Lot","Montant","Date"])
                                st.dataframe(df_i[["N° Lot","Montant","Date"]], use_container_width=True,
                                             hide_index=True,
                                             column_config={"Montant": st.column_config.NumberColumn(format="%d FCFA")})
                            else:
                                st.info("ℹ️ Aucune imputation encore.")
                            st.caption("👉 Voir onglet **🔗 Imputation sur achats**.")

                            with st.expander("💵 Enregistrer un remboursement du fournisseur"):
                                with st.form(f"remb_{id_pf}"):
                                    r1, r2 = st.columns(2)
                                    with r1:
                                        mt_remb = st.number_input("Montant remboursé", min_value=0.01,
                                                                  max_value=float(solde), step=10000.0)
                                    with r2:
                                        ref_remb = st.text_input("Référence / Justificatif")
                                    motif_remb = st.text_input("Motif")
                                    if st.form_submit_button("💵 Enregistrer", use_container_width=True):
                                        try:
                                            ref_mvt = f"MVT-REM-{id_pf}-{datetime.now().strftime('%Y%m%d%H%M%S')}"
                                            with conn.cursor() as cur:
                                                cur.execute("""
                                                    UPDATE prefinancements_fournisseurs
                                                    SET montant_verse = montant_verse - %s WHERE id=%s
                                                """, (mt_remb, id_pf))
                                                cur.execute("""
                                                    INSERT INTO mouvements_prefinancements
                                                    (id_prefinancement, type_mouvement, montant, reference_operation,
                                                     commentaire, cree_par)
                                                    VALUES (%s,'REMBOURSEMENT',%s,%s,%s,%s)
                                                """, (
                                                    id_pf, mt_remb, ref_mvt,
                                                    f"Motif: {motif_remb or 'N/A'} | Réf: {ref_remb or 'N/A'}",
                                                    st.session_state.get('username','Agent')
                                                ))
                                                conn.commit()
                                            _update_statut_prefin(id_pf)
                                            log_action(f"Remboursement préfinancement {ref} : {mt_remb:,.0f} FCFA")
                                            st.rerun()
                                        except Exception as e:
                                            conn.rollback()
                                            st.error(f"❌ {e}")

                        elif statut == 'SOLDE':
                            st.success("🎯 Préfinancement totalement récupéré.")

                        elif statut == 'ANNULE':
                            st.error("❌ Dossier annulé.")

    # ================================================================
    # ================================================================
    # TAB 3 : IMPUTATION SUR ACHATS
    # ================================================================
    with tab3:
        st.markdown("### 🔗 Imputation des avances sur les achats facturés")
        st.caption("Sélectionnez un fournisseur préfinancé, puis imputez son avance sur les BR facturés.")

        fournisseurs_avec_prefin = fetch_all("""
            SELECT DISTINCT f.id, f.nom
            FROM fournisseurs f
            JOIN prefinancements_fournisseurs pf ON pf.id_fournisseur = f.id
            WHERE pf.statut IN ('VERSE','PARTIELLEMENT_RECUPERE')
            ORDER BY f.nom
        """)

        if not fournisseurs_avec_prefin:
            st.info("ℹ️ Aucun fournisseur n'a de préfinancement en cours avec solde disponible.")
        else:
            dict_f_prefin = {f[1]: f[0] for f in fournisseurs_avec_prefin}
            fourn_choisi = st.selectbox("🏢 Fournisseur", list(dict_f_prefin.keys()), key="imput_f")
            id_f_imput = dict_f_prefin[fourn_choisi]

            # ---- Préfinancements AVEC numéro de contrat ----
            prefins_ouverts = fetch_all("""
                SELECT pf.id, pf.reference, pf.montant_verse,
                       COALESCE(SUM(ip.montant_impute), 0) AS impute,
                       pf.numero_contrat
                FROM prefinancements_fournisseurs pf
                LEFT JOIN imputations_prefinancements ip ON ip.id_prefinancement = pf.id
                WHERE pf.id_fournisseur=%s AND pf.statut IN ('VERSE','PARTIELLEMENT_RECUPERE')
                GROUP BY pf.id
                HAVING pf.montant_verse - COALESCE(SUM(ip.montant_impute),0) > 0.01
                ORDER BY pf.date_creation ASC
            """, (id_f_imput,))

            # ---- Achats AVEC numéro de contrat ----
            achats_ouverts = fetch_all("""
                SELECT a.id, a.numero_de_lot, a.numero_contrat, a.date,
                       a.total, COALESCE(a.montant_avance,0) AS avance,
                       COALESCE((SELECT SUM(montant_impute) FROM imputations_prefinancements WHERE id_achat=a.id),0) AS deja_impute
                FROM achats a
                WHERE a.id_fournisseur=%s AND a.statut != 'En attente de facturation'
                  AND (a.total - COALESCE(a.montant_avance,0)
                       - COALESCE((SELECT SUM(montant_impute) FROM imputations_prefinancements WHERE id_achat=a.id),0)) > 0.01
                ORDER BY a.date ASC
            """, (id_f_imput,))

            col_p, col_a = st.columns(2)
            dict_prefins = {}
            dict_achats = {}

            with col_p:
                st.markdown("#### 💰 Préfinancements disponibles")
                if not prefins_ouverts:
                    st.warning("Aucun préfinancement ouvert.")
                else:
                    for pf in prefins_ouverts:
                        s = float(pf[2]) - float(pf[3])
                        contrat_label = f"📄 Contrat : <b>{pf[4]}</b>" if pf[4] else "— Avance générale"
                        lbl = f"{pf[1]} — {s:,.0f} F"
                        dict_prefins[lbl] = {
                            'id': pf[0],
                            'solde': s,
                            'contrat': pf[4]  # None si général
                        }
                        st.markdown(f"""
                            <div style="background:#F0FDF4;border-left:4px solid #16A34A;
                                        padding:10px 14px;border-radius:8px;margin-bottom:8px;">
                                <div style="font-weight:700;color:#065F46;font-size:13px;">{pf[1]}</div>
                                <div style="color:#16A34A;font-size:12px;">Solde : <b>{s:,.0f} FCFA</b></div>
                                <div style="color:#059669;font-size:11px;margin-top:3px;">{contrat_label}</div>
                            </div>
                        """, unsafe_allow_html=True)

            with col_a:
                st.markdown("#### 🧾 Achats à imputer")
                if not achats_ouverts:
                    st.success("✅ Aucun achat à imputer.")
                else:
                    for ac in achats_ouverts:
                        reste = float(ac[4]) - float(ac[5]) - float(ac[6])
                        contrat_label = f"📄 Contrat : <b>{ac[2]}</b>" if ac[2] else "— Achat spot (sans contrat)"
                        lbl = f"Lot {ac[1]} — {reste:,.0f} F"
                        dict_achats[lbl] = {
                            'id': ac[0],
                            'reste': reste,
                            'contrat': ac[2]
                        }
                        st.markdown(f"""
                            <div style="background:#FEF3C7;border-left:4px solid #F59E0B;
                                        padding:10px 14px;border-radius:8px;margin-bottom:8px;">
                                <div style="font-weight:700;color:#78350F;font-size:13px;">Lot {ac[1]}</div>
                                <div style="color:#B45309;font-size:11px;">Total : {float(ac[4]):,.0f} F | Avance post-BR : {float(ac[5]):,.0f} F</div>
                                <div style="color:#92400E;font-size:12px;font-weight:700;">Reste : {reste:,.0f} FCFA</div>
                                <div style="color:#A16207;font-size:11px;margin-top:3px;">{contrat_label}</div>
                            </div>
                        """, unsafe_allow_html=True)

            if dict_prefins and dict_achats:
                st.divider()
                st.markdown("#### 🎯 Réaliser une imputation")

                # ---- ÉTAPE 1 : l'utilisateur choisit d'abord l'ACHAT ----
                st.markdown("**1️⃣ Sélectionnez l'achat à régler**")
                al = st.selectbox(
                    "🧾 Achat", 
                    list(dict_achats.keys()), 
                    key="sel_achat_imput"
                )
                id_a = dict_achats[al]['id']
                sol_a = dict_achats[al]['reste']
                contrat_a = dict_achats[al]['contrat']

                # ---- ÉTAPE 2 : préfinancements triés par pertinence ----
                st.markdown("**2️⃣ Sélectionnez le préfinancement à utiliser**")
                matching_pfs = [
                    k for k, v in dict_prefins.items()
                    if contrat_a and v['contrat'] == contrat_a
                ]
                others_pfs = [k for k in dict_prefins.keys() if k not in matching_pfs]
                ordered_pfs = matching_pfs + others_pfs

                pl = st.selectbox(
                    "💰 Préfinancement", 
                    ordered_pfs, 
                    key="sel_pref_imput",
                    help="Les préfinancements du même contrat sont affichés en priorité."
                )
                id_p = dict_prefins[pl]['id']
                sol_p = dict_prefins[pl]['solde']
                contrat_p = dict_prefins[pl]['contrat']

                # ---- Contrôle de cohérence contrat ----
                if contrat_a and contrat_p and contrat_a != contrat_p:
                    st.warning(
                        f"⚠️ **Incohérence de contrat détectée**\n\n"
                        f"- L'achat est lié au contrat **{contrat_a}**\n"
                        f"- Le préfinancement est lié au contrat **{contrat_p}**\n\n"
                        f"Vous pouvez continuer si c'est intentionnel, mais vérifiez bien votre comptabilité analytique."
                    )
                elif contrat_a and contrat_p and contrat_a == contrat_p:
                    st.success(f"✅ Cohérent : achat et préfinancement tous deux liés au contrat **{contrat_a}**.")
                elif contrat_p is None:
                    st.info("ℹ️ Ce préfinancement est une **avance générale** (non rattachée à un contrat), utilisable pour n'importe quel achat.")
                elif contrat_a is None:
                    st.info("ℹ️ Cet achat est un **achat spot** (non rattaché à un contrat), utilisable avec n'importe quelle avance.")

                # ---- FORM avec montant + aperçu ----
                with st.form("form_imputation", clear_on_submit=True):
                    mt_max = min(sol_p, sol_a)
                    mt = st.number_input(
                        "💵 Montant à imputer *", 
                        min_value=0.0,
                        max_value=float(mt_max), 
                        value=float(mt_max), 
                        step=10000.0
                    )
                    comm = st.text_input("Commentaire (optionnel)")

                    st.markdown("#### 📊 Situation après imputation")
                    c1, c2, c3 = st.columns(3)
                    with c1:
                        st.metric(
                            "💰 Solde préfinancement",
                            f"{sol_p:,.0f} F",
                            delta=f"-{mt:,.0f} F" if mt > 0 else None,
                            delta_color="inverse"
                        )
                    with c2:
                        st.metric(
                            "🧾 Reste achat après imputation",
                            f"{max(0, sol_a - mt):,.0f} F"
                        )
                    with c3:
                        reste_deviendra_dette = max(0, sol_a - mt)
                        st.metric(
                            "⚠️ Deviendra dette normale",
                            f"{reste_deviendra_dette:,.0f} F",
                            help="Ce montant sera à régler via le circuit standard (Tab Règlement des Dettes)"
                        )

                    if mt < sol_a:
                        st.info(
                            f"💡 **{sol_a - mt:,.0f} FCFA** resteront dus au fournisseur et basculeront "
                            f"automatiquement dans **🧾 Achats → 💸 Règlement des Dettes**."
                        )

                    if st.form_submit_button("🔗 Valider l'imputation", type="primary", use_container_width=True):
                        if mt <= 0:
                            st.error("❌ Montant invalide.")
                        elif mt > mt_max:
                            st.error(f"❌ Dépasse le maximum ({mt_max:,.0f} F).")
                        else:
                            try:
                                existing = fetch_one("""
                                    SELECT id FROM imputations_prefinancements
                                    WHERE id_prefinancement=%s AND id_achat=%s
                                """, (id_p, id_a))
                                if existing:
                                    st.error("❌ Imputation déjà existante pour ce couple.")
                                else:
                                    ref_mvt = f"MVT-IMP-{id_p}-{id_a}-{datetime.now().strftime('%Y%m%d%H%M%S')}"
                                    with conn.cursor() as cur:
                                        cur.execute("""
                                            INSERT INTO imputations_prefinancements
                                            (id_prefinancement, id_achat, montant_impute)
                                            VALUES (%s,%s,%s)
                                        """, (id_p, id_a, mt))
                                        cur.execute("""
                                            INSERT INTO mouvements_prefinancements
                                            (id_prefinancement, type_mouvement, montant, reference_operation,
                                             id_achat, commentaire)
                                            VALUES (%s,'IMPUTATION',%s,%s,%s,%s)
                                        """, (id_p, mt, ref_mvt, id_a,
                                              comm or f"Imputation sur achat #{id_a}"))
                                        conn.commit()
                                    new_s = _update_statut_prefin(id_p)
                                    log_action(f"Imputation {id_p}→{id_a} : {mt:,.0f} FCFA")
                                    st.success(f"✅ Imputé {mt:,.0f} FCFA · Statut : {new_s}")
                                    st.balloons()
                                    st.rerun()
                            except Exception as e:
                                conn.rollback()
                                st.error(f"❌ {e}")

    # ================================================================
    # TAB 4 : JOURNAL
    # ================================================================
    with tab4:
        st.markdown("### 📜 Journal des mouvements de préfinancement")

        jc1, jc2, jc3 = st.columns(3)
        with jc1:
            filtres_t = st.multiselect("Type", ["VERSEMENT","IMPUTATION","REMBOURSEMENT","ANNULATION_IMPUTATION"],
                                       default=["VERSEMENT","IMPUTATION","REMBOURSEMENT"])
        with jc2:
            filtres_ref = st.text_input("Référence", placeholder="PREF-2026...")
        with jc3:
            per = st.date_input("Période", value=(date.today()-timedelta(days=90), date.today()), key="jr_pref")

        q = """
            SELECT mp.id, pf.reference, f.nom, mp.type_mouvement, mp.montant,
                   mp.reference_operation, a.numero_de_lot,
                   TO_CHAR(mp.date_operation,'DD/MM/YYYY HH24:MI'), mp.commentaire, mp.cree_par
            FROM mouvements_prefinancements mp
            JOIN prefinancements_fournisseurs pf ON mp.id_prefinancement = pf.id
            JOIN fournisseurs f ON pf.id_fournisseur = f.id
            LEFT JOIN achats a ON mp.id_achat = a.id
            WHERE 1=1
        """
        p = []
        if filtres_t:
            q += f" AND mp.type_mouvement IN ({','.join(['%s']*len(filtres_t))})"
            p.extend(filtres_t)
        if filtres_ref:
            q += " AND pf.reference ILIKE %s"; p.append(f"%{filtres_ref}%")
        if isinstance(per, tuple) and len(per) == 2:
            q += " AND mp.date_operation >= %s AND mp.date_operation <= %s"
            p.extend([per[0].strftime("%Y-%m-%d 00:00:00"), per[1].strftime("%Y-%m-%d 23:59:59")])
        q += " ORDER BY mp.date_operation DESC LIMIT 500"

        df_j = get_dataframe_from_query(q, p)
        if df_j.empty:
            st.info("ℹ️ Aucun mouvement.")
        else:
            tot_v = df_j[df_j['type_mouvement']=='VERSEMENT']['montant'].sum()
            tot_i = df_j[df_j['type_mouvement']=='IMPUTATION']['montant'].sum()
            tot_r = df_j[df_j['type_mouvement']=='REMBOURSEMENT']['montant'].sum()
            jk1, jk2, jk3, jk4 = st.columns(4)
            jk1.metric("📋 Mouvements", len(df_j))
            jk2.metric("💸 Versements", f"{tot_v:,.0f} F")
            jk3.metric("🔗 Imputations", f"{tot_i:,.0f} F")
            jk4.metric("↩️ Remboursements", f"{tot_r:,.0f} F")

            df_d = df_j.rename(columns={
                'reference':'Préfinancement', 'nom':'Fournisseur', 'type_mouvement':'Type',
                'montant':'Montant', 'reference_operation':'Réf. Op.', 'numero_de_lot':'Lot',
                'to_char':'Date', 'commentaire':'Commentaire', 'cree_par':'Opérateur'
            })
            # Renommer dynamiquement la colonne de date (nom PostgreSQL variable)
            date_cols = [c for c in df_d.columns if 'Date' in str(c) or 'to_char' in str(c)]
            if date_cols:
                df_d = df_d.rename(columns={date_cols[0]: 'Date'})

            st.dataframe(df_d, use_container_width=True, hide_index=True,
                         column_config={"Montant": st.column_config.NumberColumn(format="%d FCFA")})

            st.download_button("📥 Exporter CSV",
                               df_d.to_csv(index=False).encode('utf-8'),
                               f"journal_prefinancements_{datetime.now().strftime('%Y%m%d')}.csv",
                               "text/csv", use_container_width=True)

elif choix == "👥 Clients":
    st.title("👥 Répertoire des Clients Internationaux")
    tab1, tab2, tab3, tab4 = st.tabs(["➕ Ajouter", "📝 Modifier", "🗑️ Supprimer", "📊 Liste des Clients"])

    # --- TAB 1 : AJOUTER ---
    with tab1:
        with st.form("add_c", clear_on_submit=True):
            st.subheader("📝 Informations Générales")
            c1, c2, c3, c4 = st.columns(4)
            nom = c1.text_input("Nom de l'Entreprise / Client *")
            email = c2.text_input("Email *")
            tel = c3.text_input("Téléphone *")
            langue = c4.selectbox("Langue Facture", ["fr", "en"], help="Détermine la langue du PDF généré")

            st.subheader("📍 Localisation")
            c5, c6, c7, c8 = st.columns(4)
            pays = c5.text_input("Pays", value="Cameroun")
            ville = c6.text_input("Ville")
            code_postal = c7.text_input("Zip / Code Postal")
            adresse_complete = c8.text_input("Adresse complète (Rue, Bâtiment)")

            st.subheader("⚖️ Informations Légales & Financières")
            c9, c10, c11, c12 = st.columns(4)
            devise = c9.selectbox("Devise de facturation", ["XAF", "EUR", "USD", "GBP"])
            condition = c10.text_input("Condition de paiement", value="30 jours net")
            rccm = c11.text_input("RCCM / Numéro d'Enregistrement")
            nui = c12.text_input("NUI / Tax ID / TVA Intra")

            st.info("💡 L'email et le NUI/Tax ID sont cruciaux pour les expéditions internationales.")
            
            if st.form_submit_button("✅ Enregistrer le Client", use_container_width=True):
                if nom and tel and email:
                    with conn.cursor() as cur:
                        cur.execute(
                            """INSERT INTO clients 
                            (nom, email, telephone, ville, rccm, tva_intra, adresse_complete, pays, code_postal, devise_preferee, condition_paiement, langue_facture, date_ajout) 
                            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                            (nom, email, tel, ville, rccm, nui, adresse_complete, pays, code_postal, devise, condition, langue, datetime.now().strftime("%Y-%m-%d"))
                        )
                        conn.commit()
                    log_action(f"Ajout client international: {nom}")
                    st.success(f"Client {nom} enregistré avec succès !")
                    st.rerun()
                else:
                    st.error("❌ Le Nom, l'Email et le Téléphone sont obligatoires.")

    # --- TAB 2 : MODIFIER ---
    with tab2:
        c_list = fetch_all("SELECT id, nom FROM clients")
        if c_list:
            dict_edit_c = {f"{c[1]} (ID: {c[0]})": c[0] for c in c_list}
            chosen_c = st.selectbox("Sélectionner le client à modifier", list(dict_edit_c.keys()))
            id_to_edit = dict_edit_c[chosen_c]

            current_vals = fetch_one(
                """SELECT nom, email, telephone, ville, rccm, tva_intra, adresse_complete, pays, 
                          code_postal, devise_preferee, condition_paiement, langue_facture 
                   FROM clients WHERE id=%s""",
                (id_to_edit,)
            )

            with st.form("edit_c_form"):
                st.subheader("📝 Informations Générales")
                e1, e2, e3, e4 = st.columns(4)
                m_nom = e1.text_input("Nom", value=current_vals[0] or "")
                m_email = e2.text_input("Email", value=current_vals[1] or "")
                m_tel = e3.text_input("Téléphone", value=current_vals[2] or "")
                
                langue_idx = 0 if current_vals[11] not in ["fr", "en"] else ["fr", "en"].index(current_vals[11])
                m_langue = e4.selectbox("Langue facture", ["fr", "en"], index=langue_idx)

                st.subheader("📍 Localisation")
                e5, e6, e7, e8 = st.columns(4)
                m_pays = e5.text_input("Pays", value=current_vals[7] or "Cameroun")
                m_ville = e6.text_input("Ville", value=current_vals[3] or "")
                m_code_postal = e7.text_input("Code postal", value=current_vals[8] or "")
                m_adresse_complete = e8.text_input("Adresse complète", value=current_vals[6] or "")

                st.subheader("⚖️ Informations Légales & Financières")
                e9, e10, e11, e12 = st.columns(4)
                
                devise_opts = ["XAF", "EUR", "USD", "GBP"]
                devise_idx = 0 if current_vals[9] not in devise_opts else devise_opts.index(current_vals[9])
                m_devise = e9.selectbox("Devise préférée", devise_opts, index=devise_idx)
                
                m_condition = e10.text_input("Condition de paiement", value=current_vals[10] or "30 jours net")
                m_rccm = e11.text_input("RCCM / Numéro d'Enregistrement", value=current_vals[4] or "")
                m_nui = e12.text_input("NUI / Tax ID / TVA Intra", value=current_vals[5] or "")

                if st.form_submit_button("🔄 Mettre à jour le Client", use_container_width=True):
                    with conn.cursor() as cur:
                        cur.execute(
                            """UPDATE clients SET 
                               nom=%s, email=%s, telephone=%s, ville=%s, rccm=%s, tva_intra=%s, adresse_complete=%s, 
                               pays=%s, code_postal=%s, devise_preferee=%s, condition_paiement=%s, langue_facture=%s 
                               WHERE id=%s""",
                            (m_nom, m_email, m_tel, m_ville, m_rccm, m_nui, m_adresse_complete, 
                             m_pays, m_code_postal, m_devise, m_condition, m_langue, id_to_edit)
                        )
                        conn.commit()
                    log_action(f"Modification client ID {id_to_edit}")
                    st.success("✅ Client mis à jour avec succès !")
                    st.rerun()
        else:
            st.info("Aucun client enregistré.")

    # --- TAB 3 : SUPPRIMER ---
    with tab3:
        c_list = fetch_all("SELECT id, nom FROM clients")
        if c_list:
            dict_del_c = {f"{c[1]} (ID: {c[0]})": c[0] for c in c_list}
            to_del = st.selectbox("Sélectionner le client à supprimer", list(dict_del_c.keys()))
            id_to_del = dict_del_c[to_del]

            if st.button("❌ Supprimer définitivement", type="primary"):
                row = fetch_one("SELECT COUNT(*) FROM ventes WHERE id_client=%s", (id_to_del,))
                has_ventes = row[0] if row else 0
                if has_ventes > 0:
                    st.error("⚠️ Impossible de supprimer : ce client possède des factures de ventes.")
                else:
                    with conn.cursor() as cur:
                        cur.execute("DELETE FROM clients WHERE id=%s", (id_to_del,))
                        conn.commit()
                    log_action(f"Suppression client ID {id_to_del}")
                    st.success("✅ Client supprimé !")
                    st.rerun()
        else:
            st.info("Aucun client à supprimer.")

    # --- TAB 4 : LISTE ---
    with tab4:
        st.subheader("📊 Base de données Clients")
        st.write("Voici la liste complète des clients enregistrés dans le système.")
        
        # Bouton pour forcer le rechargement des données
        if st.button("🔄 Rafraîchir la liste", use_container_width=True):
            st.rerun()

        # Récupération et affichage des données
        df_clients = get_dataframe_from_query(
            """SELECT id as ID, nom as Nom, email as Email, telephone as Téléphone, 
                      ville as Ville, pays as Pays, tva_intra as NUI, 
                      devise_preferee as Devise, langue_facture as Langue 
               FROM clients ORDER BY id DESC"""
        )
        
        if not df_clients.empty:
            st.dataframe(df_clients, use_container_width=True, hide_index=True)
        else:
            st.info("Aucun client enregistré pour le moment.")
            
elif choix == "🏗️ Prestataires & Transitaires":
    st.title("🏗️ Prestataires & Transitaires")
    st.caption("Répertoire + Génération des contrats de transport routier conformes OHADA")

    t1, t2, t3 = st.tabs([
        "🏢 Prestataires",
        "🚢 Transitaires",
        "📝 Contrats de Transport"
    ])

    # ------------------------------------------------------------------
    # Fonction CRUD générique (CORRIGÉE pour les dates)
    # ------------------------------------------------------------------
    def gerer_p_t(table_name, tab_object):
        with tab_object:
            items = fetch_all(f"SELECT id, nom FROM {table_name}")
            sub1, sub2, sub3 = st.tabs(["➕ Ajouter", "📝 Modifier", "🗑️ Supprimer"])

            with sub1:
                with st.form(f"add_{table_name}"):
                    nom = st.text_input("Nom *")
                    c1, c2 = st.columns(2)
                    nui = c1.text_input("NUI")
                    rccm = c2.text_input("RCCM")
                    c3, c4 = st.columns(2)
                    tel = c3.text_input("Telephone")
                    bp = c4.text_input("Boite Postale (BP)")
                    if st.form_submit_button("Enregistrer"):
                        if nom:
                            try:
                                with conn.cursor() as cur:
                                    # 🔧 FIX : Format de date YYYY-MM-DD pour PostgreSQL
                                    date_aujourdhui = datetime.now().strftime("%Y-%m-%d")
                                    
                                    cur.execute(
                                        f"INSERT INTO {table_name} "
                                        f"(nom, nui, rccm, telephone, bp, date_ajout) "
                                        f"VALUES (%s,%s,%s,%s,%s,%s)",
                                        (nom, nui, rccm, tel, bp, date_aujourdhui)
                                    )
                                    conn.commit()
                                log_action(f"Ajout {table_name} {nom}")
                                st.success("Ajouté !")
                                st.rerun()
                            except Exception as e:
                                conn.rollback()
                                st.error(f"❌ Erreur lors de l'ajout : {e}")
                        else:
                            st.error("Le nom est obligatoire.")

            with sub2:
                if items:
                    dict_items = {f"{i[1]} (ID: {i[0]})": i[0] for i in items}
                    chosen_item = st.selectbox(
                        "Sélectionner l'élément à modifier",
                        list(dict_items.keys()), key=f"sel_mod_{table_name}"
                    )
                    id_m = dict_items[chosen_item]
                    curr = fetch_one(
                        f"SELECT nom, nui, rccm, telephone, bp FROM {table_name} WHERE id=%s",
                        (id_m,)
                    )
                    with st.form(f"form_mod_{table_name}"):
                        m_nom = st.text_input("Nom", value=curr[0] if curr else "")
                        m_nui = st.text_input("NUI", value=curr[1] if curr else "")
                        m_rccm = st.text_input("RCCM", value=curr[2] if curr else "")
                        m_tel = st.text_input("Telephone", value=curr[3] if curr else "")
                        m_bp = st.text_input("BP", value=curr[4] if curr else "")
                        if st.form_submit_button("Appliquer les modifications"):
                            try:
                                with conn.cursor() as cur:
                                    cur.execute(
                                        f"UPDATE {table_name} SET nom=%s, nui=%s, rccm=%s, "
                                        f"telephone=%s, bp=%s WHERE id=%s",
                                        (m_nom, m_nui, m_rccm, m_tel, m_bp, id_m)
                                    )
                                    conn.commit()
                                log_action(f"Modification {table_name} ID {id_m}")
                                st.success("Modifié !")
                                st.rerun()
                            except Exception as e:
                                conn.rollback()
                                st.error(f"❌ Erreur : {e}")
                else:
                    st.info("Aucune donnée disponible.")

            with sub3:
                if items:
                    dict_del = {f"{i[1]} (ID: {i[0]})": i[0] for i in items}
                    chosen_del = st.selectbox(
                        "Sélectionner l'élément à supprimer",
                        list(dict_del.keys()), key=f"sel_del_{table_name}"
                    )
                    id_d = dict_del[chosen_del]
                    if st.button("❌ Supprimer", type="primary", key=f"btn_del_{table_name}"):
                        try:
                            with conn.cursor() as cur:
                                cur.execute(f"DELETE FROM {table_name} WHERE id=%s", (id_d,))
                                conn.commit()
                            log_action(f"Suppression {table_name} ID {id_d}")
                            st.success("Supprimé !")
                            st.rerun()
                        except Exception as e:
                            conn.rollback()
                            st.error(f"❌ Erreur : {e}")
                else:
                    st.info("Aucune donnée à supprimer.")

            st.divider()
            df_res = get_dataframe_from_query(
                f"SELECT id, nom as Nom, nui as NUI, rccm as RCCM, "
                f"telephone as Tel, bp as BP FROM {table_name}"
            )
            st.dataframe(df_res, use_container_width=True)

    gerer_p_t("prestataires", t1)
    gerer_p_t("transitaires", t2)

    # ==================================================================
    # TAB 3 : CONTRATS DE TRANSPORT
    # ==================================================================
    with t3:
        st.markdown("### 📝 Contrats de Transport Routier (Modèle FCC / OHADA)")
        st.caption(
            "Générez un contrat de transport routier de marchandises conforme à "
            "l'Acte uniforme OHADA du 22 mars 2003 — utilisable pour tous vos "
            "transporteurs."
        )

        sub_create, sub_list = st.tabs([
            "➕ Nouveau contrat",
            "📋 Suivi & téléchargement"
        ])

        # ------------------------------------------------------------------
        # SOUS-ONGLET 1 : CRÉATION D'UN CONTRAT
        # ------------------------------------------------------------------
        with sub_create:
            prestataires_dispo = fetch_all(
                "SELECT id, nom, telephone, nui FROM prestataires ORDER BY nom"
            )

            if not prestataires_dispo:
                st.warning(
                    "⚠️ Aucun prestataire/transporteur enregistré. "
                    "Ajoutez-en d'abord dans l'onglet **🏢 Prestataires**."
                )
            else:
                dict_prestataires = {f"{p[1]} (ID: {p[0]})": p for p in prestataires_dispo}

                # --- Numéro de contrat auto ---
                try:
                    year = datetime.now().year
                    row = fetch_one(
                        "SELECT COALESCE(MAX(CAST(split_part(numero_contrat, '/', 4) AS INTEGER)), 0) + 1 "
                        "FROM contrats_transport WHERE numero_contrat ~ %s",
                        (f"^(TRANSF|TRANSP)/FCC/{year}/[0-9]+$",)
                    )
                    next_num = row[0] if row else 1
                    num_contrat_auto = f"{PREFIXE_CONTRAT_TRANSPORT}/FCC/{year}/{next_num:03d}"
                except Exception:
                    num_contrat_auto = f"{PREFIXE_CONTRAT_TRANSPORT}/FCC/{datetime.now().year}/001"
                    
                # --- En-tête ---
                col_info1, col_info2, col_info3 = st.columns(3)
                with col_info1:
                    st.text_input("📋 N° Contrat (auto)", value=num_contrat_auto,
                                  disabled=True, key="tc_num")
                with col_info2:
                    date_signature = st.date_input("📅 Date de signature",
                                                   value=date.today(), key="tc_date")
                with col_info3:
                    lieu_signature = st.text_input("📍 Lieu de signature",
                                                   value="Douala", key="tc_lieu")

                # --- Transporteur ---
                prestataire_choisi = st.selectbox(
                    "🚛 Transporteur (prestataire) *",
                    list(dict_prestataires.keys()),
                    key="tc_prestataire"
                )
                infos_p = dict_prestataires[prestataire_choisi]
                id_prestataire = infos_p[0]
                prestataire_nom = infos_p[1]
                prestataire_tel = infos_p[2] or "N/A"
                prestataire_nui = infos_p[3] or "N/A"

                st.info(
                    f"🚛 **{prestataire_nom}** — Tél : {prestataire_tel} — NUI : {prestataire_nui}"
                )

                transporteur_cni = st.text_input(
                    "🆔 CNI du transporteur (optionnel)",
                    placeholder="Ex: 20200226100510884",
                    key="tc_cni"
                )

                termes_paiement = st.text_area(
                    "💳 Termes de paiement *",
                    value="70 % au chargement, 30 % après déchargement au lieu de la livraison.",
                    height=70,
                    key="tc_termes"
                )

                st.divider()
                st.markdown("### 🗺️ Lignes de transport (points de prise en charge)")

                nb_lignes = st.number_input(
                    "Nombre de lignes de transport",
                    min_value=1, max_value=20, value=1, step=1,
                    key="tc_nb_lignes"
                )

                lignes_data = []
                for i in range(int(nb_lignes)):
                    with st.expander(f"🚚 Ligne {i+1}", expanded=(i == 0)):
                        c1, c2, c3 = st.columns(3)
                        with c1:
                            marchandise = st.text_input(
                                "Marchandise",
                                value="Fèves de Cacao",
                                key=f"tc_march_{i}"
                            )
                            lieu_prise = st.text_input(
                                "Lieu de prise en charge",
                                value="",
                                placeholder="Ex: OBALA",
                                key=f"tc_lieu_prise_{i}"
                            )
                        with c2:
                            colis = st.text_input(
                                "Colis / poids net",
                                placeholder="Ex: 35 TONNES",
                                key=f"tc_colis_{i}"
                            )
                            prix_tonne = st.number_input(
                                "Prix (FCFA/Tonne)",
                                min_value=0.0, step=500.0, value=0.0,
                                key=f"tc_prix_{i}"
                            )
                        with c3:
                            destinataire = st.text_input(
                                "Destinataire",
                                value="FRIENDS CAMEROON COMMODITIES (FCC)",
                                key=f"tc_dest_{i}"
                            )
                            lieu_livraison = st.text_input(
                                "Lieu de livraison",
                                value="NEALIKO PAD",
                                key=f"tc_livr_{i}"
                            )

                        valeur_declaree = st.text_input(
                            "Valeur déclarée",
                            value="Cf. Lettre de voiture",
                            key=f"tc_valeur_{i}"
                        )

                        lignes_data.append({
                            "marchandise": marchandise,
                            "lieu_prise_en_charge": lieu_prise,
                            "colis_poids_net": colis,
                            "prix_par_tonne": prix_tonne,
                            "destinataire": destinataire,
                            "lieu_livraison": lieu_livraison,
                            "valeur_declaree": valeur_declaree,
                        })

                st.divider()

                # --- Calcul du montant estimé ---
                montant_estime = 0.0
                for l in lignes_data:
                    try:
                        import re as _re
                        m = _re.search(r'(\d+(?:[\.,]\d+)?)', str(l['colis_poids_net']))
                        if m:
                            tonnage = float(m.group(1).replace(',', '.'))
                            montant_estime += tonnage * float(l['prix_par_tonne'])
                    except Exception:
                        pass

                col_btn1, col_btn2 = st.columns(2)

                with col_btn1:
                    if st.button("💾 Enregistrer le contrat",
                                 use_container_width=True, type="primary"):
                        if not termes_paiement.strip():
                            st.error("❌ Les termes de paiement sont obligatoires.")
                        else:
                            try:
                                cni_final = transporteur_cni.strip() or "N/A"
                                with conn.cursor() as cur:
                                    cur.execute("""
                                        INSERT INTO contrats_transport
                                        (numero_contrat, id_prestataire, date_signature,
                                         lieu_signature, statut, termes_paiement, created_by,
                                         transporteur_cni)
                                        VALUES (%s, %s, %s, %s, 'EN_ATTENTE', %s, %s, %s)
                                        RETURNING id
                                    """, (
                                        num_contrat_auto, id_prestataire,
                                        date_signature.strftime('%Y-%m-%d'),
                                        lieu_signature, termes_paiement,
                                        st.session_state.get('username', 'Agent'),
                                        cni_final
                                    ))
                                    id_contrat = cur.fetchone()[0]

                                    for ligne in lignes_data:
                                        cur.execute("""
                                            INSERT INTO contrats_transport_lignes
                                            (id_contrat, marchandise, lieu_prise_en_charge,
                                             colis_poids_net, prix_par_tonne, destinataire,
                                             lieu_livraison, valeur_declaree)
                                            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                                        """, (
                                            id_contrat,
                                            ligne['marchandise'],
                                            ligne['lieu_prise_en_charge'],
                                            ligne['colis_poids_net'],
                                            ligne['prix_par_tonne'],
                                            ligne['destinataire'],
                                            ligne['lieu_livraison'],
                                            ligne['valeur_declaree']
                                        ))

                                    cur.execute("""
                                        INSERT INTO documents_generes
                                        (type_doc, reference, montant, demandeur,
                                         description, statut)
                                        VALUES ('contrat_transport', %s, %s, %s, %s, 'EN_ATTENTE')
                                    """, (
                                        num_contrat_auto,
                                        montant_estime,
                                        st.session_state.get('username', 'Agent'),
                                        f"Contrat transport avec {prestataire_nom} — "
                                        f"{len(lignes_data)} ligne(s) — Estimation {montant_estime:,.0f} FCFA"
                                    ))
                                    conn.commit()

                                log_action(
                                    f"Création contrat transport {num_contrat_auto} "
                                    f"avec {prestataire_nom}"
                                )
                                st.success(
                                    f"✅ Contrat **{num_contrat_auto}** créé et transmis "
                                    f"à la Direction pour validation."
                                )
                                st.balloons()
                                st.rerun()
                            except Exception as e:
                                conn.rollback()
                                st.error(f"❌ Erreur lors de l'enregistrement : {e}")

                with col_btn2:
                    if st.button("👁️ Aperçu PDF (avant validation)",
                                 use_container_width=True):
                        data_pdf = {
                            "num": num_contrat_auto,
                            "date_signature": date_signature.strftime('%d/%m/%Y'),
                            "lieu_signature": lieu_signature,
                            "termes_paiement": termes_paiement,
                            "transporteur_nom": prestataire_nom,
                            "transporteur_cni": transporteur_cni.strip() or "N/A",
                            "transporteur_nui": prestataire_nui,
                            "transporteur_telephone": prestataire_tel,
                        }
                        try:
                            pdf_bytes = generer_contrat_transport_pdf(data_pdf, lignes_data)
                            st.success("✅ Aperçu généré !")
                            st.download_button(
                                "📥 Télécharger l'aperçu PDF",
                                data=pdf_bytes,
                                file_name=f"{num_contrat_auto.replace('/', '_')}_apercu.pdf",
                                mime="application/pdf",
                                use_container_width=True,
                                key="tc_apercu_dl"
                            )
                        except Exception as e:
                            st.error(f"❌ Erreur de génération PDF : {e}")

        # ------------------------------------------------------------------
        # SOUS-ONGLET 2 : SUIVI & TÉLÉCHARGEMENT
        # ------------------------------------------------------------------
        with sub_list:
            st.markdown("### 📋 Contrats de transport existants")

            df_contrats = get_dataframe_from_query("""
                SELECT
                    ct.id,
                    ct.numero_contrat          AS "N° Contrat",
                    p.nom                       AS "Transporteur",
                    ct.date_signature           AS "Date Signature",
                    ct.lieu_signature           AS "Lieu",
                    ct.statut                   AS "Statut",
                    ct.signataire               AS "Signataire",
                    COUNT(ctl.id)               AS "Nb Lignes"
                FROM contrats_transport ct
                LEFT JOIN prestataires p ON ct.id_prestataire = p.id
                LEFT JOIN contrats_transport_lignes ctl ON ctl.id_contrat = ct.id
                GROUP BY ct.id, p.nom
                ORDER BY ct.id DESC
            """)

            if df_contrats.empty:
                st.info("ℹ️ Aucun contrat de transport enregistré.")
            else:
                k1, k2, k3 = st.columns(3)
                k1.metric("📋 Total contrats", len(df_contrats))
                k2.metric("✅ Validés",
                          len(df_contrats[df_contrats['Statut'] == 'VALIDE']))
                k3.metric("⏳ En attente",
                          len(df_contrats[df_contrats['Statut'] == 'EN_ATTENTE']))

                st.dataframe(df_contrats, use_container_width=True, hide_index=True)

                st.divider()
                st.markdown("#### 🖨️ Télécharger un contrat")

                dict_contrats = {
                    f"{row['N° Contrat']} — {row['Transporteur']} ({row['Statut']})": row['id']
                    for _, row in df_contrats.iterrows()
                }

                choix_contrat = st.selectbox(
                    "Sélectionner le contrat :",
                    list(dict_contrats.keys()),
                    key="tc_download_select"
                )
                id_contrat_sel = dict_contrats[choix_contrat]

                row_ref = fetch_one(
                    "SELECT numero_contrat, statut FROM contrats_transport WHERE id = %s",
                    (id_contrat_sel,)
                )
                if not row_ref:
                    st.error("❌ Contrat introuvable.")
                else:
                    num_sel, statut_sel = row_ref
                    pdf_signe = None
                    if statut_sel == "VALIDE":
                        res = fetch_one(
                            "SELECT fichier_pdf FROM documents_generes "
                            "WHERE reference = %s AND type_doc = 'contrat_transport' AND statut = 'VALIDE'",
                            (num_sel,)
                        )
                        if res and res[0]:
                            pdf_signe = bytes(res[0])

                    if pdf_signe:
                        st.success("✅ Contrat authentifié disponible (cachet + QR code).")
                        st.download_button(
                            "📥 Télécharger le contrat signé",
                            data=pdf_signe,
                            file_name=f"{num_sel.replace('/', '_')}_signe.pdf",
                            mime="application/pdf",
                            type="primary",
                            use_container_width=True,
                            key=f"tc_dl_signe_{id_contrat_sel}"
                        )
                    else:
                        st.info("ℹ️ Contrat non validé : seul un brouillon (sans cachet) est disponible.")
                        if st.button("📄 Générer le brouillon", use_container_width=True,
                                     key="tc_gen_pdf_btn"):
                            data_pdf, lignes_pdf, _ = charger_contrat_transport(num_sel)
                            try:
                                pdf_bytes = generer_contrat_transport_pdf(data_pdf, lignes_pdf)
                                st.download_button(
                                    "⬇️ Télécharger le brouillon",
                                    data=pdf_bytes,
                                    file_name=f"{num_sel.replace('/', '_')}_brouillon.pdf",
                                    mime="application/pdf",
                                    use_container_width=True,
                                    key=f"tc_dl_{id_contrat_sel}"
                                )
                            except Exception as e:
                                st.error(f"❌ Erreur de génération : {e}")
    
elif choix == "📦 Mouvements de Stock":

    # =========================================================
    # EN-TÊTE
    # =========================================================
    st.markdown("""
        <style>
            .stock-header {
                background: linear-gradient(135deg, #0F172A 0%, #1E293B 60%, #334155 100%);
                padding: 2rem 2.5rem;
                border-radius: 20px;
                margin-bottom: 2rem;
                border: 1px solid #475569;
                box-shadow: 0 20px 40px -10px rgba(15,23,42,0.5);
            }
            .stock-header h1 {
                color: #F8FAFC !important;
                font-size: 2rem;
                font-weight: 800;
                margin: 0 !important;
                letter-spacing: -0.5px;
            }
            .stock-header p {
                color: #94A3B8 !important;
                margin: 0.4rem 0 0 0;
                font-size: 1rem;
            }
        </style>
        <div class="stock-header">
            <h1>📦 Mouvements de Stock</h1>
            <p>Suivi du stock réel par magasin et par lot · Entrées, sorties et ajustements</p>
        </div>
    """, unsafe_allow_html=True)

    # =========================================================
    # HELPERS
    # =========================================================
    def _fmt_kg(v):
        try:
            return f"{float(v):,.2f}".replace(",", " ")
        except (ValueError, TypeError):
            return "0,00"

    def _safe_float(v):
        try:
            return float(v) if v is not None else 0.0
        except (ValueError, TypeError):
            return 0.0

    # =========================================================
    # SECTION 1 : KPI — source unique de vérité : SQL_STOCK_MAGASINS
    # =========================================================
    try:
        df_k = get_dataframe_from_query(SQL_STOCK_MAGASINS)
        if not df_k.empty:
            stock_actuel = float(
                pd.to_numeric(df_k["stock_actuel"], errors="coerce").fillna(0).sum()
            )
        else:
            stock_actuel = 0.0

        total_entrees = _safe_float(get_single_value(
            "SELECT COALESCE(SUM(poids_net_payable), 0) FROM stock_par_magasin"
        ))
        total_sorties = _safe_float(get_single_value(
            "SELECT COALESCE(SUM(quantite_kg), 0) FROM ventes "
            "WHERE statut_livraison = 'Livré'"
        ))
        total_ajust = _safe_float(get_single_value(
            "SELECT COALESCE(SUM(quantite_kg), 0) FROM ajustements_stock_magasin"
        ))

        c1, c2, c3 = st.columns(3)
        c1.metric(
            "📦 Stock Physique Actuel", f"{_fmt_kg(stock_actuel)} kg",
            help="Somme des stocks de tous les magasins (entrées + transferts − livraisons + ajustements)"
        )
        c2.metric(
            "📥 Total Entrées (historique)", f"{_fmt_kg(total_entrees)} kg",
            help="Cumul des poids nets payables"
        )
        c3.metric(
            "🚛 Total Sorties (historique)", f"{_fmt_kg(total_sorties)} kg",
            help="Cumul des ventes livrées"
        )

        # Contrôle de cohérence
        ecart_global = (total_entrees - total_sorties + total_ajust) - stock_actuel
        if abs(ecart_global) > 1:
            st.warning(
                f"⚠️ Incohérence de {_fmt_kg(ecart_global)} kg entre "
                f"(entrées − sorties + ajustements) et le stock calculé. "
                f"Vérifiez les transferts entre magasins."
            )
    except Exception as e:
        st.error(f"❌ Erreur calcul KPI : {e}")

    st.divider()

    # =========================================================
    # SECTION 2 : BILAN QUALITATIF
    # =========================================================
    st.markdown("### ⚖️ Bilan Qualitatif Global")

    try:
        bilan = fetch_one("""
            SELECT
                COALESCE(SUM(NULLIF(TRIM(poids_net::text), '')::numeric), 0) AS net_recu,
                COALESCE(SUM(poids_net_paye), 0)                             AS net_payable
            FROM achats
            WHERE poids_net_paye IS NOT NULL
        """)

        if bilan:
            net_recu = _safe_float(bilan[0])
            net_payable = _safe_float(bilan[1])
            refactions = max(0.0, net_recu - net_payable)
            taux_refact = (refactions / net_recu * 100) if net_recu > 0 else 0.0

            st.markdown(f"""
| Indicateur | Valeur |
| :--- | :--- |
| **Poids Net Reçu (historique)** | {_fmt_kg(net_recu)} kg |
| **Poids Net Payable (historique)** | {_fmt_kg(net_payable)} kg |
| **Total Réfactions** | -{_fmt_kg(refactions)} kg |
| **Taux de réfaction global** | {taux_refact:.2f} % |
""")

            if taux_refact > 5:
                st.warning(
                    f"⚠️ Le taux de réfaction global est élevé ({taux_refact:.2f}%). "
                    f"Vérifiez la qualité des lots."
                )
    except Exception as e:
        st.error(f"❌ Erreur bilan qualitatif : {e}")

    st.divider()

    # =========================================================
    # SECTION 3 : STOCK PAR MAGASIN (fiable)
    # =========================================================
    st.markdown("### 🏢 Stock par magasin")

    try:
        df_mag = get_dataframe_from_query(SQL_STOCK_MAGASINS)
        if df_mag.empty:
            st.info("ℹ️ Aucun magasin enregistré.")
        else:
            df_mag["stock_actuel"] = pd.to_numeric(
                df_mag["stock_actuel"], errors="coerce"
            ).fillna(0.0)
            df_mag["capacite_kg"] = pd.to_numeric(
                df_mag["capacite_kg"], errors="coerce"
            ).fillna(0.0)

            st.dataframe(
                df_mag[["nom", "emplacement", "capacite_kg", "stock_actuel"]].rename(columns={
                    "nom": "Magasin",
                    "emplacement": "Zone",
                    "capacite_kg": "Capacité (kg)",
                    "stock_actuel": "STOCK DISPO (kg)",
                }),
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Capacité (kg)": st.column_config.NumberColumn(format="%.0f"),
                    "STOCK DISPO (kg)": st.column_config.NumberColumn(format="%.2f"),
                },
            )

        sorties_sans_lot = _safe_float(get_single_value("""
            SELECT COALESCE(SUM(quantite_kg), 0) FROM ventes
            WHERE statut_livraison = 'Livré'
              AND (numero_lot_source IS NULL
                   OR numero_lot_source NOT IN (SELECT numero_lot FROM stock_par_magasin))
        """))
        if sorties_sans_lot > 0:
            st.info(
                f"ℹ️ {_fmt_kg(sorties_sans_lot)} kg de sorties ne sont pas rattachés à un lot. "
                f"Ils sont bien déduits du stock du magasin, mais pas du détail par lot ci-dessous."
            )
    except Exception as e:
        st.error(f"❌ Erreur stock par magasin : {e}")

    st.divider()

    # =========================================================
    # SECTION 4 : DÉTAIL PAR LOT (indicatif)
    # =========================================================
    st.markdown("### 📋 Détail par lot (indicatif)")
    st.caption(
        "Le stock réel fait foi au niveau du magasin (tableau ci-dessus). "
        "Le « Reste du lot » est indicatif : il dépend du rattachement des ventes à un lot."
    )

    df_stock = get_dataframe_from_query("""
        SELECT
            spm.id,
            spm.magasin,
            spm.numero_lot,
            spm.poids_brut_recu,
            spm.poids_net_recu,
            spm.refaction,
            spm.poids_net_payable,
            COALESCE((
                SELECT SUM(v.quantite_kg)
                FROM ventes v
                WHERE v.numero_lot_source = spm.numero_lot
                  AND v.statut_livraison = 'Livré'
            ), 0) AS quantite_livree,
            spm.quantite_transferee_in,
            spm.quantite_transferee_out,
            (
                spm.poids_net_payable
                + spm.quantite_transferee_in
                - spm.quantite_transferee_out
                - COALESCE((
                    SELECT SUM(v.quantite_kg)
                    FROM ventes v
                    WHERE v.numero_lot_source = spm.numero_lot
                      AND v.statut_livraison = 'Livré'
                ), 0)
            ) AS reste_lot,
            spm.date_derniere_maj
        FROM stock_par_magasin spm
        WHERE spm.poids_net_payable > 0
        ORDER BY spm.magasin, reste_lot DESC
    """)

    if df_stock.empty:
        st.info("ℹ️ Aucun lot enregistré pour le moment.")
    else:
        df_stock.columns = [str(c).strip().lower() for c in df_stock.columns]
        for col in ['poids_brut_recu', 'poids_net_recu', 'refaction',
                    'poids_net_payable', 'quantite_livree',
                    'quantite_transferee_in', 'quantite_transferee_out',
                    'reste_lot']:
            if col in df_stock.columns:
                df_stock[col] = pd.to_numeric(df_stock[col], errors='coerce').fillna(0.0)

        # Filtres
        with st.container(border=True):
            fc1, fc2 = st.columns(2)
            magasins_dispo = ["Tous"] + sorted(df_stock['magasin'].dropna().unique().tolist())
            filtre_magasin = fc1.selectbox("🏢 Magasin", magasins_dispo, key="stock_v3_magasin")
            filtre_lot = fc2.text_input("🔍 Rechercher un lot", placeholder="LOT-2026...", key="stock_v3_lot")

        df_aff = df_stock.copy()
        if filtre_magasin != "Tous":
            df_aff = df_aff[df_aff['magasin'] == filtre_magasin]
        if filtre_lot:
            df_aff = df_aff[df_aff['numero_lot'].str.contains(filtre_lot, case=False, na=False)]

        if df_aff.empty:
            st.warning("Aucun lot ne correspond à ces filtres.")
        else:
            k1, k2, k3 = st.columns(3)
            k1.metric("📦 Lots affichés", f"{len(df_aff)}")
            k2.metric("🏪 Reste total des lots", f"{_fmt_kg(df_aff['reste_lot'].sum())} kg")
            k3.metric("💰 Net payable", f"{_fmt_kg(df_aff['poids_net_payable'].sum())} kg")

            # Anomalies : lots avec reste négatif (sur-livraison)
            nb_negatifs = int((df_aff['reste_lot'] < -0.01).sum())
            if nb_negatifs > 0:
                st.warning(
                    f"⚠️ {nb_negatifs} lot(s) ont un reste négatif : "
                    f"les livraisons dépassent le poids reçu. Vérifiez le rattachement des ventes."
                )

            df_show = df_aff.rename(columns={
                'magasin': 'Magasin',
                'numero_lot': 'N° Lot',
                'poids_brut_recu': 'Brut Reçu (kg)',
                'poids_net_recu': 'Net Reçu (kg)',
                'refaction': 'Réfaction (kg)',
                'poids_net_payable': 'Net Payable (kg)',
                'quantite_livree': 'Livré (kg)',
                'quantite_transferee_in': 'Transf. + (kg)',
                'quantite_transferee_out': 'Transf. − (kg)',
                'reste_lot': 'Reste du lot (kg)',
                'date_derniere_maj': 'Dernière MAJ',
            })

            cols_affichage = [
                'Magasin', 'N° Lot', 'Brut Reçu (kg)', 'Net Reçu (kg)',
                'Réfaction (kg)', 'Net Payable (kg)', 'Livré (kg)',
                'Transf. + (kg)', 'Transf. − (kg)', 'Reste du lot (kg)',
                'Dernière MAJ',
            ]
            df_show = df_show[[c for c in cols_affichage if c in df_show.columns]]

            st.dataframe(
                df_show,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Brut Reçu (kg)": st.column_config.NumberColumn(format="%.2f"),
                    "Net Reçu (kg)": st.column_config.NumberColumn(format="%.2f"),
                    "Réfaction (kg)": st.column_config.NumberColumn(format="%.2f"),
                    "Net Payable (kg)": st.column_config.NumberColumn(format="%.2f"),
                    "Livré (kg)": st.column_config.NumberColumn(format="%.2f"),
                    "Transf. + (kg)": st.column_config.NumberColumn(format="%.2f"),
                    "Transf. − (kg)": st.column_config.NumberColumn(format="%.2f"),
                    "Reste du lot (kg)": st.column_config.NumberColumn(format="%.2f"),
                    "Dernière MAJ": st.column_config.DatetimeColumn(format="DD/MM/YYYY HH:mm"),
                },
            )

            ce1, ce2 = st.columns(2)
            with ce1:
                st.download_button(
                    "📥 Exporter CSV",
                    df_show.to_csv(index=False).encode('utf-8'),
                    f"stock_par_lot_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
                    "text/csv",
                    use_container_width=True,
                )
            with ce2:
                try:
                    st.download_button(
                        "📥 Exporter Excel",
                        convertir_df_excel(df_show),
                        f"stock_par_lot_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
                        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        use_container_width=True,
                    )
                except Exception:
                    pass

    st.divider()

    # =========================================================
    # SECTION 5 : CORRECTION DU STOCK
    # =========================================================
    st.info(
        "🔧 Pour corriger un stock (recomptage, perte, écart terrain), utilisez "
        "**🏪 Magasins → ⚙️ Paramètres → Corriger le stock**. "
        "C'est le seul ajustement pris en compte dans le calcul du stock."
    )

    st.divider()

    # =========================================================
    # SECTION 6 : HISTORIQUE DES MOUVEMENTS
    # =========================================================
    st.markdown("### 📜 Historique des mouvements")

    with st.container(border=True):
        col_f1, col_f2, col_f3 = st.columns(3)
        mags_hist = [row[0] for row in fetch_all(
            "SELECT DISTINCT magasin_destination FROM stock "
            "WHERE magasin_destination IS NOT NULL ORDER BY 1"
        )]
        f_magasin = col_f1.selectbox("🏢 Magasin", ["Tous"] + mags_hist, key="hist_v3_magasin")
        f_type = col_f2.selectbox("🔄 Type", ["Tous", "Entrée", "Sortie"], key="hist_v3_type")
        f_periode = col_f3.date_input(
            "📅 Période",
            value=(date.today() - timedelta(days=30), date.today()),
            key="hist_v3_periode",
        )

    q_hist = (
        "SELECT id, date, type, quantite_kg, origine, magasin_destination, "
        "fournisseur, commentaire FROM stock WHERE 1=1"
    )
    p_hist = []
    if f_magasin != "Tous":
        q_hist += " AND magasin_destination = %s"
        p_hist.append(f_magasin)
    if f_type != "Tous":
        q_hist += " AND type = %s"
        p_hist.append(f_type)
    if isinstance(f_periode, tuple) and len(f_periode) == 2:
        q_hist += " AND date >= %s AND date <= %s"
        p_hist.extend([
            f_periode[0].strftime("%Y-%m-%d"),
            f_periode[1].strftime("%Y-%m-%d 23:59:59"),
        ])
    q_hist += " ORDER BY date DESC LIMIT 500"

    df_hist = get_dataframe_from_query(q_hist, p_hist)

    if df_hist.empty:
        st.info("Aucun mouvement sur cette période.")
    else:
        st.dataframe(
            df_hist,
            use_container_width=True,
            hide_index=True,
            column_config={
                "id": st.column_config.NumberColumn("ID", width="small"),
                "date": st.column_config.DatetimeColumn(format="DD/MM/YYYY HH:mm"),
                "quantite_kg": st.column_config.NumberColumn(format="%.2f kg"),
                "type": st.column_config.TextColumn("Type", width="small"),
            },
        )
# ==============================================================================
# 1. CODE DE L'ONGLET CONTRATS
# ==============================================================================
elif choix == "📝 Contrats":
    
    # EN-TÊTE CLEAN
    st.title("📝 Gestion & Suivi des Contrats")
    st.write("")  # Petit espace

    fournisseurs = fetch_all("SELECT id, nom FROM fournisseurs")

    if not fournisseurs:
        st.warning("⚠️ Veuillez d'abord enregistrer un fournisseur dans la section dédiée.")
        st.stop()

    dict_f = {f[1]: f[0] for f in fournisseurs}

    tab1, tab2, tab3 = st.tabs(["➕ Créer un Contrat", "📋 Suivi & Exécution", "📚 Historique & Archives"])

    # ==========================================================================
    # TAB 1 : CRÉATION D'UN CONTRAT
    # ==========================================================================
    with tab1:
        path_pdf = None
        contrat_genere = False

        try:
            next_id_row = fetch_one("SELECT COALESCE(MAX(id), 0) + 1 FROM contrats")
            next_id = next_id_row[0] if next_id_row else 1
        except Exception:
            next_id = 1
        
        num_c_auto = f"FCC-{datetime.now().strftime('%Y%m%d')}-{next_id:04d}"
        
        magasins_enregistres = fetch_all("SELECT nom FROM magasins")
        lieux_disponibles = [m[0] for m in magasins_enregistres] if magasins_enregistres else ["Douala-PAD-SOGECAF", "Douala"]

        # Dans le TAB 1 de l'onglet Contrats, juste avant `with st.form("form_contrat", border=True):
        
        termes_paie = [
            "100% Livraison",
            "Avance 50% / 50% Livraison",
            "Avance 80% / 20% Livraison",
            "100% à la signature",
            "Autre (saisie manuelle)",
        ]
        
        termes_choix = st.selectbox(
            "💳 Termes de Paiement (modèle)",
            termes_paie,
            key="termes_choix_contrat"
        )
        
        if termes_choix == "Autre (saisie manuelle)":
            termes_saisi = st.text_area(
                "✍️ Saisir les termes de paiement *",
                placeholder=(
                    "Ex: Avance 40% à la signature, 40% à la livraison en magasin, "
                    "20% à 30 jours après réception du bordereau d'analyse."
                ),
                height=100,
                key="termes_manuels_contrat",
                help="Ces termes seront repris tels quels dans le PDF du contrat."
            )
        else:
            termes_saisi = ""
        
        termes = (
            termes_saisi.strip()
            if termes_choix == "Autre (saisie manuelle)"
            else termes_choix
        )
        
        # ============================================================
        # FORMULAIRE CONTRAT
        # ============================================================
        
        with st.form("form_contrat", border=True):
        
            st.subheader("📋 1. Informations Générales")
        
            col1, col2 = st.columns(2)
        
            f_nom = col1.selectbox(
                "🏢 Fournisseur",
                list(dict_f.keys())
            )
        
            col2.text_input(
                "N° Contrat (Automatique)",
                value=num_c_auto,
                disabled=True
            )
        
            date_c = col1.date_input(
                "📅 Date de signature",
                value=date.today()
            )
        
            date_delai = col2.date_input(
                "🚨 Date limite (Échéance)",
                value=date.today() + timedelta(days=30)
            )
        
            st.divider()
        
            st.subheader("💰 2. Logistique & Finances")
        
            col3, col4 = st.columns(2)
        
            qte = col3.number_input(
                "⚖️ Quantité prévue (kg)",
                0.0,
                step=500.0
            )
        
            pu = col4.number_input(
                "💵 Prix unitaire (FCFA/kg)",
                0.0,
                step=50.0
            )
        
            lieu = col3.selectbox(
                "📍 Lieu de livraison",
                lieux_disponibles
            )
        
            provenance = col4.text_input(
                "🌍 Provenance du cacao (ex: Sud, Centre...)"
            )
        
            st.write("")
        
            submit = st.form_submit_button(
                "✅ Enregistrer & Générer le Contrat",
                use_container_width=True,
                type="primary"
            )
        
            if submit:
        
                if not termes or not str(termes).strip():
                    st.error(
                        "❌ Veuillez renseigner les termes de paiement "
                        "(modèle ou saisie manuelle)."
                    )
                    st.stop()
        
                if qte <= 0 or pu <= 0:
                    st.error(
                        "❌ La quantité prévue et le prix unitaire "
                        "doivent être supérieurs à 0."
                    )
                    st.stop()

                if not termes or not str(termes).strip():
                    st.error("❌ Veuillez renseigner les termes de paiement (modèle ou saisie manuelle).")
                    st.stop()
                if qte <= 0 or pu <= 0:
                    st.error("❌ La quantité prévue et le prix unitaire doivent être supérieurs à 0.")
                else:
                    # ⚠️ FORMAT ISO pour la base de données (YYYY-MM-DD)
                    date_c_db = date_c.strftime("%Y-%m-%d")
                    delai_str = date_delai.strftime("%Y-%m-%d")
            
                    # ⚠️ FORMAT FRANÇAIS pour l'affichage PDF (DD/MM/YYYY)
                    date_c_pdf = date_c.strftime("%d/%m/%Y")
                    delai_pdf = date_delai.strftime("%d/%m/%Y")
            
                    with conn.cursor() as cur:
                        cur.execute(
                            """
                            INSERT INTO contrats
                            (id_fournisseur, numero_contrat, date_signature,
                             lieu_livraison, quantite_prevue,
                             prix_unitaire, delai_livraison, provenance, termes_de_paiement, statut)
                            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s, 'Actif')
                            RETURNING id""",
                            (dict_f[f_nom], num_c_auto, date_c_db, lieu, qte, pu, delai_str, provenance, termes)
                        )
                        id_contrat = cur.fetchone()[0]
                        conn.commit()
                    log_action(f"Création contrat {num_c_auto} avec {f_nom}")
                    st.success(f"🎉 Contrat {num_c_auto} enregistré avec succès !")
            
                    # Formatage PDF (utilise les variables en français)
                    path_pdf = generer_contrat_pdf({
                        "num": num_c_auto,
                        "date": date_c_pdf,
                        "fournisseur": f_nom,
                        "lieu": lieu,
                        "qte": qte,
                        "pu": pu,
                        "delai": delai_pdf,
                        "provenance": provenance,
                        "termes_de_paiement": termes
                    })
                    contrat_genere = True

                    montant_total = float(qte) * float(pu)

                    # Insertion du contrat dans le circuit de validation
                    with conn.cursor() as cur:
                        cur.execute("""
                            INSERT INTO documents_generes (type_doc, reference, montant, demandeur, description, statut)
                            VALUES (%s, %s, %s, %s, %s, 'EN_ATTENTE')
                            RETURNING id""", (
                            'contrat',
                            num_c_auto,
                            montant_total,
                            st.session_state.get('username', 'Agent'),
                            f"Contrat Achat avec {f_nom} ({qte} kg × {pu} XAF - Lieu: {lieu}, Provenance: {provenance})"
                        ))
                        conn.commit()

                    log_action(f"Contrat d'achat N°{num_c_auto} soumis pour validation Direction")
                    st.success(f"📥 Contrat N°{num_c_auto} transmis avec succès à la Direction pour validation !")

    # ==========================================================================
    # TAB 2 : SUIVI & EXÉCUTION
    # ==========================================================================
    with tab2:
        query_contrats = """
            SELECT
                c.id, f.nom AS "Fournisseur", c.numero_contrat AS "N° Contrat",
                c.date_signature AS "Date Signature", c.lieu_livraison AS "Lieu Livraison",
                c.quantite_prevue AS "Qte Prévue (kg)", c.prix_unitaire AS "PU",
                c.delai_livraison AS "Délai Livraison", c.provenance AS "Provenance",
                c.termes_de_paiement AS "Termes de Paiement", c.statut AS "Statut BDD",
                COALESCE((
    SELECT SUM(COALESCE(NULLIF(TRIM(poids_net::text), '')::numeric, 0))
    FROM achats 
    WHERE numero_contrat = c.numero_contrat
), 0) AS "Qte Livrée (kg)"
            FROM contrats c
            JOIN fournisseurs f ON c.id_fournisseur = f.id
            ORDER BY c.id DESC
        """
        df_base = get_dataframe_from_query(query_contrats)

        if df_base.empty:
            st.info("ℹ️ Aucun contrat actif pour le moment.")
        else:
            def calculer_statut(row):
                statut_bdd = row['Statut BDD']
                if statut_bdd == 'Annule':
                    return "❌ Annulé", "Résilié", 0.0
                
                qte_prevue = float(row['Qte Prévue (kg)'])
                qte_livree = float(row['Qte Livrée (kg)'])
                progression = min(qte_livree / qte_prevue, 1.0) if qte_prevue > 0 else 1.0
                
                delai_str = str(row['Délai Livraison'])
                delai_date = None
                for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
                    try:
                        delai_date = datetime.strptime(delai_str, fmt).date()
                        break
                    except ValueError:
                        pass
                
                aujourd_hui = date.today()
                is_depasse = delai_date and (delai_date < aujourd_hui)
                
                if not delai_date:
                    info_temps = "Invalide"
                else:
                    diff = delai_date - aujourd_hui
                    if diff.days < 0:
                        info_temps = f"🚨 -{abs(diff.days)}j"
                    elif diff.days == 0:
                        info_temps = "⏳ Auj."
                    else:
                        info_temps = f"⏳ +{diff.days}j"

                if qte_livree >= qte_prevue:
                    statut_final = "🟢 Soldé"
                elif is_depasse:
                    statut_final = "🔴 En retard"
                elif qte_livree > 0:
                    statut_final = "🔄 En cours"
                else:
                    statut_final = "⏳ Non livré"
                    
                return statut_final, info_temps, progression

            resultats = df_base.apply(calculer_statut, axis=1)
            df_base['Statut'] = [r[0] for r in resultats]
            df_base['Suivi Temps'] = [r[1] for r in resultats]
            df_base['Taux Remplissage'] = [r[2] for r in resultats]
            
            # 🔧 Normalisation : psycopg2 renvoie Decimal → colonnes object → soustraction cassée
            df_base['Qte Prévue (kg)'] = pd.to_numeric(
                df_base['Qte Prévue (kg)'], errors='coerce'
            ).fillna(0.0).astype(float)
            
            df_base['Qte Livrée (kg)'] = pd.to_numeric(
                df_base['Qte Livrée (kg)'], errors='coerce'
            ).fillna(0.0).astype(float)
            
            df_base['Taux Remplissage'] = pd.to_numeric(
                df_base['Taux Remplissage'], errors='coerce'
            ).fillna(0.0).astype(float)
            
            df_base['Reste à Livrer (kg)'] = (
                df_base['Qte Prévue (kg)'] - df_base['Qte Livrée (kg)']
            ).clip(lower=0)

            with st.container(border=True):
                k1, k2, k3, k4 = st.columns(4)
                k1.metric("Total Contrats", len(df_base))
                k2.metric("🟢 Soldés", len(df_base[df_base['Statut'] == "🟢 Soldé"]))
                k3.metric("🔄 En Cours", len(df_base[df_base['Statut'] == "🔄 En cours"]))
                k4.metric("🚨 En Retard", len(df_base[df_base['Statut'] == "🔴 En retard"]))

            c_f1, c_f2 = st.columns([1, 2], vertical_alignment="center")
            filtre_statut = c_f1.multiselect("Filtrer (Statut)", df_base['Statut'].unique(), default=df_base['Statut'].unique())
            recherche = c_f2.text_input("🔍 Chercher un Contrat / Fournisseur", "").strip().lower()

            df_affiche = df_base[df_base['Statut'].isin(filtre_statut)]
            if recherche:
                df_affiche = df_affiche[
                    df_affiche["N° Contrat"].str.lower().str.contains(recherche, na=False) |
                    df_affiche['Fournisseur'].str.lower().str.contains(recherche, na=False)
                ]

            df_visuel = df_affiche[["N° Contrat", "Fournisseur", "Date Signature", "Taux Remplissage", "Qte Prévue (kg)", "Reste à Livrer (kg)", "Statut", "Suivi Temps"]].copy()
            
            st.dataframe(
                df_visuel,
                column_config={
                    "N° Contrat": st.column_config.TextColumn("Contrat"),
                    "Taux Remplissage": st.column_config.ProgressColumn("Progrès", format="%.1f%%", min_value=0.0, max_value=1.0),
                    "Qte Prévue (kg)": st.column_config.NumberColumn("Cible (kg)", format="%d"),
                    "Reste à Livrer (kg)": st.column_config.NumberColumn("Reste (kg)", format="%d"),
                },
                use_container_width=True, hide_index=True
            )

            with st.expander("🛠️ Actions & Détails d'un contrat", expanded=False):
                col_ex1, col_ex2 = st.columns(2)
                col_ex1.download_button("📥 Exporter CSV", convertir_df_csv(df_affiche), "contrats.csv", "text/csv")
                try:
                    import openpyxl
                    col_ex2.download_button("📥 Exporter Excel", convertir_df_excel(df_affiche), "contrats.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
                except ImportError:
                    pass
                
                st.divider()
                st.markdown("#### 🔍 Inspecter ou Modifier un Contrat")
                
                select_contrat = st.selectbox(
                    "Sélectionnez le contrat :", df_base.values.tolist(),
                    format_func=lambda x: f"{x[2]} | {x[1]} ({x[5]:,.0f} kg ciblés)"
                )

                if select_contrat:
                    c_id, c_fourn, c_num, c_statut_actuel = select_contrat[0], select_contrat[1], select_contrat[2], select_contrat[10]
                    ligne_c = df_base[df_base['id'] == c_id].iloc[0]

                    st.info(f"**Progression actuelle :** {ligne_c['Qte Livrée (kg)']:,.0f} kg reçus sur {ligne_c['Qte Prévue (kg)']:,.0f} kg ({ligne_c['Statut']})")

                    df_achats_lies = get_dataframe_from_query("""
                        SELECT date AS "Date", quantite_kg AS "Qte (kg)", prix_unitaire AS "Prix", (quantite_kg * prix_unitaire) AS "Total"
                        FROM achats WHERE numero_contrat = %s ORDER BY id DESC
                    """, (c_num,))

                    if df_achats_lies.empty:
                        st.warning("⚠️ Aucun lot physique réceptionné pour ce contrat.")
                    else:
                        st.dataframe(df_achats_lies, use_container_width=True, hide_index=True)

                    col_a1, col_a2 = st.columns(2)
                    if c_statut_actuel == 'Actif':
                        if col_a1.button("❌ Résilier ce Contrat", key=f"annul_{c_id}"):
                            with conn.cursor() as cur:
                                cur.execute("UPDATE contrats SET statut = 'Annule' WHERE id = %s", (c_id,))
                                conn.commit()
                            st.rerun()
                    else:
                        if col_a2.button("🔄 Réactiver ce Contrat", key=f"react_{c_id}"):
                            with conn.cursor() as cur:
                                cur.execute("UPDATE contrats SET statut = 'Actif' WHERE id = %s", (c_id,))
                                conn.commit()
                            st.rerun()

    # ==========================================================================
    # TAB 3 : HISTORIQUE & RÉGÉNÉRATION PDF
    # ==========================================================================
    with tab3:
        query_hist = """
            SELECT 
                c.id,
                c.numero_contrat AS "N° Contrat",
                f.nom AS "Fournisseur",
                c.date_signature AS "Date Signature",
                c.quantite_prevue AS "Quantité (kg)",
                c.prix_unitaire AS "Prix (FCFA)",
                c.statut AS "Statut"
            FROM contrats c
            JOIN fournisseurs f ON c.id_fournisseur = f.id
            ORDER BY c.id DESC
        """
        df_hist = get_dataframe_from_query(query_hist)
        
        if not df_hist.empty:
            st.subheader("📚 Base de données complète")
            st.dataframe(df_hist, use_container_width=True, hide_index=True)
            
            st.write("")
            with st.container(border=True):
                st.subheader("🖨️ Imprimer un Contrat")
                
                liste_contrats = {}
                for _, row in df_hist.iterrows():
                    statut = row['Statut']
                    icone = "⏳" if statut == "EN_ATTENTE" else "✅" if statut == "VALIDE" else "❌"
                    liste_contrats[row['id']] = f"{icone} {row['N° Contrat']} - {row['Fournisseur']} ({statut})"
                
                selected_id = st.selectbox(
                    "Sélectionnez le contrat à réimprimer :",
                    options=list(liste_contrats.keys()),
                    format_func=lambda x: liste_contrats[x]
                )
                
                contrat_row = df_hist[df_hist['id'] == selected_id].iloc[0]
                num_contrat = contrat_row['N° Contrat']
                statut_selectionne = contrat_row['Statut']
                
                pdf_bytes = None
                if statut_selectionne == "VALIDE":
                    res = fetch_one(
                        "SELECT fichier_pdf FROM documents_generes WHERE reference = %s AND type_doc = 'contrat' AND statut = 'VALIDE'",
                        (num_contrat,)
                    )
                    if res and res[0]:
                        pdf_bytes = bytes(res[0])  # ← conversion explicite
                                
                if pdf_bytes:
                    st.success("✅ Document authentifié disponible (avec QR code et code de vérification).")
                    st.download_button(
                        label="📄 Télécharger le Contrat Authentifié",
                        data=pdf_bytes,
                        file_name=f"{num_contrat}_signe.pdf",
                        mime="application/pdf",
                        type="primary",
                        use_container_width=True
                    )
                else:
                    if statut_selectionne == "VALIDE":
                        st.warning("⚠️ Le PDF authentifié n'a pas été stocké lors de la validation. Vous pouvez régénérer un brouillon (sans QR code) ou re-valider le contrat.")
                    else:
                        st.info("ℹ️ Ce contrat n'est pas encore validé. Seul un brouillon est disponible.")
                    
                    if st.button("📄 Générer le Brouillon", use_container_width=True):
                        pdf_brut = regenerer_contrat(selected_id)
                        if pdf_brut:
                            st.download_button(
                                label="⬇️ Télécharger le Brouillon",
                                data=pdf_brut,
                                file_name=f"{num_contrat}_brouillon.pdf",
                                mime="application/pdf"
                            )
                        else:
                            st.error("❌ Erreur lors de la génération du brouillon.")
        else:
            st.info("Aucun contrat dans l'historique.")       
# ==============================================================================
# MODULE GESTION DES SACS DE JUTE
# ==============================================================================
elif choix == "🎒 Mouvements de Sacs":
    
    # ---------------------------------------------------------
    # EN-TÊTE
    # ---------------------------------------------------------
    st.title("🎒 Gestion des Sacs de Jute")
    st.caption("Suivi des sacs NEUF (export) et BROUSSIN (tout venant) — Entrées, transferts, exports, casses et inventaires.")
    st.divider()
    
    # ---------------------------------------------------------
    # FONCTIONS UTILITAIRES
    # ---------------------------------------------------------
    def get_stock_sacs(id_magasin=None, code_sac=None):
        """Retourne le stock de sacs (global ou filtré)."""
        query = """
            SELECT COALESCE(SUM(quantite), 0)
            FROM mouvements_sacs
            WHERE 1=1
        """
        params = []
        if id_magasin is not None:
            query += " AND id_magasin = %s"
            params.append(id_magasin)
        if code_sac is not None:
            query += " AND code_sac = %s"
            params.append(code_sac)
        return get_single_value_raw(query, tuple(params) if params else None)
    
    def get_single_value_raw(query, params=None):
        """Variante de get_single_value avec paramètres."""
        with conn.cursor() as cur:
            if params:
                cur.execute(query, params)
            else:
                cur.execute(query)
            row = cur.fetchone()
            return row[0] if row and row[0] is not None else 0
    
    def generer_reference_mouvement():
        """Génère un UUID court pour lier les 2 lignes d'un transfert."""
        import uuid
        return str(uuid.uuid4())[:8].upper()
    
    # ---------------------------------------------------------
    # RÉCUPÉRATION DES DONNÉES DE BASE
    # ---------------------------------------------------------
    types_sacs_db = fetch_all("""
        SELECT code, libelle, categorie, seuil_alerte, actif
        FROM types_sacs
        WHERE actif = TRUE
        ORDER BY categorie, code
    """)
    dict_types_sacs = {t[0]: {"libelle": t[1], "categorie": t[2], "seuil": t[3]} for t in types_sacs_db}
    
    magasins_db = fetch_all("SELECT id, nom FROM magasins ORDER BY nom")
    dict_magasins = {m[0]: m[1] for m in magasins_db}
    dict_magasins_inv = {m[1]: m[0] for m in magasins_db}
    
    if not dict_types_sacs or not dict_magasins:
        st.error("❌ Configurez au moins un type de sac et un magasin avant de continuer.")
        st.stop()
    
    # ---------------------------------------------------------
    # 4 SOUS-ONGLETS
    # ---------------------------------------------------------
    sub1, sub2, sub3, sub4 = st.tabs([
        "➕ Saisie d'un Mouvement",
        "📊 État des Stocks",
        "📜 Journal Complet",
        "🔢 Inventaire Physique"
    ])
    
    # =====================================================================
    # SOUS-ONGLET 1 : SAISIE D'UN MOUVEMENT
    # =====================================================================
    with sub1:
        st.markdown("### ➕ Enregistrer un mouvement de sacs")
        
        type_flux = st.radio(
            "Type d'opération",
            ["💰 Achat / Approvisionnement", 
             "🔄 Transfert entre Magasins",
             "🚢 Export (Sortie)",
             "💥 Casse",
             "🕳️ Perte",
             "♻️ Réforme"],
            horizontal=False,
            key="sac_type_flux"
        )
        
        with st.form("form_mouvement_sac", clear_on_submit=True):
            
            # ============ CHAMPS COMMUNS ============
            c1, c2 = st.columns(2)
            with c1:
                code_sac_choisi = st.selectbox(
                    "🏷️ Type de sac *",
                    list(dict_types_sacs.keys()),
                    format_func=lambda c: f"{dict_types_sacs[c]['libelle']} [{dict_types_sacs[c]['categorie']}]"
                )
            with c2:
                magasin_choisi = st.selectbox(
                    "🏢 Magasin concerné *",
                    list(dict_magasins.keys()),
                    format_func=lambda i: dict_magasins[i]
                )
            
            # ============ CHAMPS SPÉCIFIQUES ============
            
            # ----- ACHAT -----
            if type_flux == "💰 Achat / Approvisionnement":
                st.info("💡 Enregistrement d'un approvisionnement en sacs vides (stock initial ou réapprovisionnement).")
                c3, c4 = st.columns(2)
                quantite = c3.number_input("Quantité (nombre de sacs) *", min_value=1, step=1, key="sac_qte_achat")
                prix_unit = c4.number_input("Prix unitaire (FCFA)", min_value=0.0, step=100.0, value=0.0, key="sac_pu_achat")
                numero_camion = st.text_input("N° Camion / Bon de livraison", key="sac_camion_achat")
                motif = st.text_area("Observations", height=60, key="sac_motif_achat")
            
            # ----- TRANSFERT -----
            elif type_flux == "🔄 Transfert entre Magasins":
                st.info("💡 Le stock sera débité du magasin source et crédité au magasin destination (2 écritures liées).")
                magasin_dest_id = st.selectbox(
                    "🏢 Magasin de destination *",
                    [mid for mid in dict_magasins.keys() if mid != magasin_choisi],
                    format_func=lambda i: dict_magasins[i]
                )
                stock_source = get_stock_sacs(id_magasin=magasin_choisi, code_sac=code_sac_choisi)
                st.caption(f"📊 Stock actuel du magasin source : **{stock_source}** sacs")
                c3, c4 = st.columns(2)
                quantite = c3.number_input(
                    "Quantité à transférer *",
                    min_value=1,
                    max_value=max(1, stock_source),
                    step=1,
                    key="sac_qte_transfert"
                )
                numero_camion = c4.text_input("N° Camion / Transporteur", key="sac_camion_transfert")
                motif = st.text_area("Observations", height=60, key="sac_motif_transfert")
            
            # ----- EXPORT -----
            elif type_flux == "🚢 Export (Sortie)":
                st.info("💡 Sortie définitive des sacs (vendus avec la marchandise à l'export). Le prix est imputé dans la facture client.")
                stock_dispo = get_stock_sacs(id_magasin=magasin_choisi, code_sac=code_sac_choisi)
                st.caption(f"📊 Stock actuel : **{stock_dispo}** sacs")
                
                # Sélection de la vente liée
                ventes_en_cours = fetch_all("""
                    SELECT v.id, v.client_nom, v.numero_commande_client, v.poids_net
                    FROM ventes v
                    WHERE v.statut_livraison IN ('En attente d''expédition', 'Livré')
                    ORDER BY v.id DESC LIMIT 100
                """)
                if ventes_en_cours:
                    dict_ventes = {
                        v[0]: f"INV-{v[0]:04d} | {v[1]} | P.O. {v[2] or 'N/A'} | {v[3]:,.0f} kg"
                        for v in ventes_en_cours
                    }
                    id_vente_lie = st.selectbox(
                        "🔗 Vente liée (optionnel)",
                        [None] + list(dict_ventes.keys()),
                        format_func=lambda x: "— Aucune —" if x is None else dict_ventes[x]
                    )
                else:
                    id_vente_lie = None
                    st.warning("Aucune vente récente trouvée.")
                
                c3, c4 = st.columns(2)
                quantite = c3.number_input(
                    "Quantité de sacs exportés *",
                    min_value=1,
                    max_value=max(1, stock_dispo),
                    step=1,
                    key="sac_qte_export"
                )
                numero_camion = c4.text_input("N° Camion", key="sac_camion_export")
                numero_lot = st.text_input("N° Lot concerné", key="sac_lot_export")
                motif = st.text_area("Observations", height=60, key="sac_motif_export")
            
            # ----- CASSE / PERTE / REFORME -----
            else:
                if type_flux == "💥 Casse":
                    message = "💥 Sacs déchirés, inutilisables suite à un accident."
                elif type_flux == "🕳️ Perte":
                    message = "🕳️ Sacs disparus (vol, intempérie, transport)."
                else:
                    message = "♻️ Sacs retirés définitivement du service (usure, qualité insuffisante)."
                st.warning(message)
                
                stock_dispo = get_stock_sacs(id_magasin=magasin_choisi, code_sac=code_sac_choisi)
                st.caption(f"📊 Stock actuel : **{stock_dispo}** sacs")
                
                c3, c4 = st.columns(2)
                quantite = c3.number_input(
                    "Quantité *",
                    min_value=1,
                    max_value=max(1, stock_dispo),
                    step=1,
                    key=f"sac_qte_{type_flux[:5]}"
                )
                numero_camion = c4.text_input("N° Camion (si pertinent)", key=f"sac_camion_{type_flux[:5]}")
                
                motif = st.text_area(
                    "📝 Motif obligatoire *",
                    height=80,
                    placeholder="Détaillez la raison (ex: camion accidenté, contrôle qualité, etc.)",
                    key=f"sac_motif_{type_flux[:5]}"
                )
            
            st.markdown("<br>", unsafe_allow_html=True)
            submit_mouvement = st.form_submit_button(
                "✅ Enregistrer le mouvement",
                type="primary",
                use_container_width=True
            )
            
            # ============ TRAITEMENT ============
            if submit_mouvement:
                
                # Validations
                erreur = None
                if type_flux in ["💥 Casse", "🕳️ Perte", "♻️ Réforme"] and (not motif or not motif.strip()):
                    erreur = "❌ Le motif est obligatoire pour ce type de mouvement."
                elif "quantite" in dir() and quantite <= 0:
                    erreur = "❌ La quantité doit être supérieure à 0."
                elif type_flux != "💰 Achat / Approvisionnement":
                    stock_check = get_stock_sacs(id_magasin=magasin_choisi, code_sac=code_sac_choisi)
                    if stock_check < quantite:
                        erreur = f"❌ Stock insuffisant dans **{dict_magasins[magasin_choisi]}** : {stock_check} sacs disponibles, {quantite} demandés."
                
                if erreur:
                    st.error(erreur)
                else:
                    try:
                        date_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        utilisateur = st.session_state.get('username', 'Agent')
                        
                        with conn.cursor() as cur:
                            
                            # ---- ACHAT ----
                            if type_flux == "💰 Achat / Approvisionnement":
                                cur.execute("""
                                    INSERT INTO mouvements_sacs
                                    (date, type_mouvement, code_sac, quantite, id_magasin,
                                     numero_camion, motif, utilisateur)
                                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                                """, (
                                    date_now, 'ACHAT', code_sac_choisi, quantite, magasin_choisi,
                                    numero_camion or None, motif or f"Achat de {quantite} sacs",
                                    utilisateur
                                ))
                                log_action(f"🎒 ACHAT sacs : +{quantite} {code_sac_choisi} → {dict_magasins[magasin_choisi]}")
                            
                            # ---- TRANSFERT (2 lignes) ----
                            elif type_flux == "🔄 Transfert entre Magasins":
                                ref = generer_reference_mouvement()
                                # Ligne 1 : sortie du magasin source
                                cur.execute("""
                                    INSERT INTO mouvements_sacs
                                    (date, type_mouvement, code_sac, quantite, id_magasin,
                                     reference_mouvement, numero_camion, motif, utilisateur)
                                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                                """, (
                                    date_now, 'TRANSFERT_SORTIE', code_sac_choisi, -quantite, magasin_choisi,
                                    ref, numero_camion or None,
                                    f"Transfert vers {dict_magasins[magasin_dest_id]} - {motif or ''}",
                                    utilisateur
                                ))
                                # Ligne 2 : entrée dans le magasin destination
                                cur.execute("""
                                    INSERT INTO mouvements_sacs
                                    (date, type_mouvement, code_sac, quantite, id_magasin,
                                     reference_mouvement, numero_camion, motif, utilisateur)
                                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                                """, (
                                    date_now, 'TRANSFERT_ENTREE', code_sac_choisi, quantite, magasin_dest_id,
                                    ref, numero_camion or None,
                                    f"Transfert depuis {dict_magasins[magasin_choisi]} - {motif or ''}",
                                    utilisateur
                                ))
                                log_action(f"🎒 TRANSFERT sacs : {quantite} {code_sac_choisi} de {dict_magasins[magasin_choisi]} → {dict_magasins[magasin_dest_id]} (réf {ref})")
                            
                            # ---- EXPORT ----
                            elif type_flux == "🚢 Export (Sortie)":
                                cur.execute("""
                                    INSERT INTO mouvements_sacs
                                    (date, type_mouvement, code_sac, quantite, id_magasin,
                                     id_vente, numero_camion, numero_lot, motif, utilisateur)
                                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                                """, (
                                    date_now, 'EXPORT', code_sac_choisi, -quantite, magasin_choisi,
                                    id_vente_lie, numero_camion or None, numero_lot or None,
                                    motif or f"Export de {quantite} sacs",
                                    utilisateur
                                ))
                                log_action(f"🎒 EXPORT sacs : -{quantite} {code_sac_choisi} depuis {dict_magasins[magasin_choisi]}")
                            
                            # ---- CASSE / PERTE / REFORME ----
                            else:
                                type_code = {"💥 Casse": "CASSE", "🕳️ Perte": "PERTE", "♻️ Réforme": "REFORME"}[type_flux]
                                cur.execute("""
                                    INSERT INTO mouvements_sacs
                                    (date, type_mouvement, code_sac, quantite, id_magasin,
                                     numero_camion, motif, utilisateur)
                                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                                """, (
                                    date_now, type_code, code_sac_choisi, -quantite, magasin_choisi,
                                    numero_camion or None, motif.strip(),
                                    utilisateur
                                ))
                                log_action(f"🎒 {type_code} sacs : -{quantite} {code_sac_choisi} à {dict_magasins[magasin_choisi]} — {motif[:50]}")
                        
                        conn.commit()
                        st.success(f"✅ Mouvement **{type_flux}** enregistré avec succès !")
                        st.balloons()
                        st.rerun()
                    
                    except Exception as e:
                        conn.rollback()
                        st.error(f"❌ Erreur lors de l'enregistrement : {e}")
    
    
    # =====================================================================
    # SOUS-ONGLET 2 : ÉTAT DES STOCKS
    # =====================================================================
    with sub2:
        st.markdown("### 📊 État des stocks de sacs")
        
        # Calcul global
        stock_global_neuf = get_stock_sacs(code_sac="SAC_NEUF_60")
        stock_global_broussin = get_stock_sacs(code_sac="SAC_BROUSSIN_60")
        
        # KPI globaux
        col_g1, col_g2 = st.columns(2)
        with col_g1:
            with st.container(border=True):
                st.markdown(f"""
                    <div style="text-align:center;">
                        <div style="font-size:14px; color:#94a3b8; letter-spacing:1px;">🟢 SACS NEUF (EXPORT)</div>
                        <div style="font-size:42px; font-weight:800; color:#10b981; margin:8px 0;">{stock_global_neuf:,}</div>
                        <div style="font-size:12px; color:#64748b;">Total global tous magasins</div>
                    </div>
                """, unsafe_allow_html=True)
        with col_g2:
            with st.container(border=True):
                st.markdown(f"""
                    <div style="text-align:center;">
                        <div style="font-size:14px; color:#94a3b8; letter-spacing:1px;">🟤 SACS BROUSSIN (TV)</div>
                        <div style="font-size:42px; font-weight:800; color:#d97706; margin:8px 0;">{stock_global_broussin:,}</div>
                        <div style="font-size:12px; color:#64748b;">Total global tous magasins</div>
                    </div>
                """, unsafe_allow_html=True)
        
        st.divider()
        
        # Détail par magasin
        st.markdown("#### 🏢 Détail par magasin")
        
        df_stock_magasin = get_dataframe_from_query("""
            SELECT 
                m.id AS id_magasin,
                m.nom AS "Magasin",
                COALESCE(SUM(CASE WHEN ms.code_sac = 'SAC_NEUF_60' THEN ms.quantite ELSE 0 END), 0) AS "Sacs Neuf",
                COALESCE(SUM(CASE WHEN ms.code_sac = 'SAC_BROUSSIN_60' THEN ms.quantite ELSE 0 END), 0) AS "Sacs Broussin",
                COALESCE(SUM(ms.quantite), 0) AS "Total"
            FROM magasins m
            LEFT JOIN mouvements_sacs ms ON ms.id_magasin = m.id
            GROUP BY m.id, m.nom
            ORDER BY m.nom
        """)
        
        # 🔧 SÉCURITÉ DÉFENSIVE : normalise les noms de colonnes au cas où
        # PostgreSQL aurait baissé la casse sur certains alias mal quotés
        df_stock_magasin.columns = [str(c).strip() for c in df_stock_magasin.columns]
        renommage_secours = {
            "magasin": "Magasin",
            "sacs neuf": "Sacs Neuf",
            "sacs broussin": "Sacs Broussin",
            "total": "Total",
        }
        df_stock_magasin = df_stock_magasin.rename(columns=renommage_secours)
        
        if df_stock_magasin.empty:
            st.info("Aucun magasin enregistré.")
        else:
            for _, row in df_stock_magasin.iterrows():
                stock_neuf = int(row['Sacs Neuf'])
                stock_broussin = int(row['Sacs Broussin'])
                seuil_neuf = dict_types_sacs.get("SAC_NEUF_60", {}).get("seuil", 380)
                
                # Statut couleur
                if stock_neuf <= seuil_neuf:
                    statut_color = "#ef4444"
                    statut_icon = "🔴"
                    statut_txt = f"CRITIQUE (seuil : {seuil_neuf})"
                elif stock_neuf <= seuil_neuf * 2:
                    statut_color = "#f59e0b"
                    statut_icon = "🟡"
                    statut_txt = f"Vigilance (seuil : {seuil_neuf})"
                else:
                    statut_color = "#10b981"
                    statut_icon = "🟢"
                    statut_txt = f"OK (seuil : {seuil_neuf})"
                
                with st.container(border=True):
                    cc1, cc2, cc3, cc4 = st.columns([2, 1, 1, 2])
                    with cc1:
                        st.markdown(f"**🏢 {row['Magasin']}**")
                    with cc2:
                        st.markdown(
                            f"<div style='text-align:center;'>"
                            f"<div style='font-size:11px; color:#64748b;'>NEUF</div>"
                            f"<div style='font-size:22px; font-weight:700; color:#10b981;'>{stock_neuf:,}</div>"
                            f"</div>",
                            unsafe_allow_html=True
                        )
                    with cc3:
                        st.markdown(
                            f"<div style='text-align:center;'>"
                            f"<div style='font-size:11px; color:#64748b;'>BROUSSIN</div>"
                            f"<div style='font-size:22px; font-weight:700; color:#d97706;'>{stock_broussin:,}</div>"
                            f"</div>",
                            unsafe_allow_html=True
                        )
                    with cc4:
                        st.markdown(
                            f"<div style='text-align:right; color:{statut_color}; font-weight:600; font-size:13px;'>"
                            f"{statut_icon} {statut_txt}"
                            f"</div>",
                            unsafe_allow_html=True
                        )
            
            # Bouton d'export
            st.markdown("<br>", unsafe_allow_html=True)
            col_exp1, col_exp2 = st.columns(2)
            with col_exp1:
                st.download_button(
                    "📥 Exporter CSV",
                    df_stock_magasin.to_csv(index=False).encode('utf-8'),
                    f"stock_sacs_{datetime.now().strftime('%Y%m%d')}.csv",
                    "text/csv",
                    use_container_width=True
                )
        
        st.divider()
        
        # Graphique d'évolution 30j
        st.markdown("#### 📈 Évolution des mouvements (30 derniers jours)")
        
        df_evol = get_dataframe_from_query("""
            SELECT 
                DATE(date) AS jour,
                COALESCE(SUM(CASE WHEN quantite > 0 THEN quantite ELSE 0 END), 0) AS entrees,
                COALESCE(SUM(CASE WHEN quantite < 0 THEN -quantite ELSE 0 END), 0) AS sorties
            FROM mouvements_sacs
            WHERE date >= CURRENT_DATE - INTERVAL '30 days'
            GROUP BY DATE(date)
            ORDER BY DATE(date)
        """)
        
        if not df_evol.empty:
            fig_sacs = go.Figure()
            fig_sacs.add_trace(go.Bar(
                x=df_evol['jour'], y=df_evol['entrees'],
                name="Entrées", marker_color="#10b981"
            ))
            fig_sacs.add_trace(go.Bar(
                x=df_evol['jour'], y=-df_evol['sorties'],
                name="Sorties", marker_color="#ef4444"
            ))
            fig_sacs.update_layout(
                barmode='relative',
                template="plotly_white",
                height=350,
                margin=dict(l=20, r=20, t=30, b=20),
                xaxis_title="Date",
                yaxis_title="Nombre de sacs",
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
            )
            st.plotly_chart(fig_sacs, use_container_width=True, key="graph_sacs_evolution")
        else:
            st.info("Aucun mouvement sur les 30 derniers jours.")
    
    
    # =====================================================================
    # SOUS-ONGLET 3 : JOURNAL COMPLET
    # =====================================================================
    with sub3:
        st.markdown("### 📜 Journal des mouvements de sacs")
        
        # Filtres
        with st.container(border=True):
            f1, f2, f3, f4 = st.columns(4)
            with f1:
                filtre_magasin = st.selectbox(
                    "🏢 Magasin",
                    ["Tous"] + list(dict_magasins.values()),
                    key="filtre_journal_magasin"
                )
            with f2:
                filtre_code = st.selectbox(
                    "🏷️ Type de sac",
                    ["Tous"] + list(dict_types_sacs.keys()),
                    format_func=lambda c: "Tous" if c == "Tous" else dict_types_sacs[c]['libelle'],
                    key="filtre_journal_code"
                )
            with f3:
                types_disponibles = [
                    "ACHAT", "TRANSFERT_SORTIE", "TRANSFERT_ENTREE",
                    "EXPORT", "CASSE", "PERTE", "REFORME",
                    "INVENTAIRE_PLUS", "INVENTAIRE_MOINS"
                ]
                filtre_type = st.selectbox(
                    "⚙️ Type mouvement",
                    ["Tous"] + types_disponibles,
                    key="filtre_journal_type"
                )
            with f4:
                filtre_periode = st.date_input(
                    "📅 Période",
                    value=(date.today() - timedelta(days=30), date.today()),
                    key="filtre_journal_periode"
                )
        
        # Construction de la requête
        query_journal = """
            SELECT 
                ms.id,
                TO_CHAR(ms.date, 'DD/MM/YYYY HH24:MI') AS "Date",
                ms.type_mouvement AS "Type",
                ms.code_sac AS "Sac",
                ms.quantite AS "Quantité",
                m.nom AS "Magasin",
                ms.numero_camion AS "Camion",
                ms.numero_lot AS "Lot",
                ms.motif AS "Motif",
                ms.utilisateur AS "Utilisateur"
            FROM mouvements_sacs ms
            JOIN magasins m ON ms.id_magasin = m.id
            WHERE 1=1
        """
        params_journal = []
        
        if filtre_magasin != "Tous":
            query_journal += " AND m.nom = %s"
            params_journal.append(filtre_magasin)
        if filtre_code != "Tous":
            query_journal += " AND ms.code_sac = %s"
            params_journal.append(filtre_code)
        if filtre_type != "Tous":
            query_journal += " AND ms.type_mouvement = %s"
            params_journal.append(filtre_type)
        if isinstance(filtre_periode, tuple) and len(filtre_periode) == 2:
            start_d, end_d = filtre_periode
            query_journal += " AND ms.date >= %s AND ms.date <= %s"
            params_journal.extend([
                start_d.strftime("%Y-%m-%d 00:00:00"),
                end_d.strftime("%Y-%m-%d 23:59:59")
            ])
        
        query_journal += " ORDER BY ms.date DESC LIMIT 500"
        
        df_journal = get_dataframe_from_query(query_journal, params_journal)
        
        if df_journal.empty:
            st.info("Aucun mouvement trouvé pour ces critères.")
        else:
            # Métriques
            total_entrees = df_journal[df_journal["Quantité"] > 0]["Quantité"].sum()
            total_sorties = abs(df_journal[df_journal["Quantité"] < 0]["Quantité"].sum())
            
            m1, m2, m3 = st.columns(3)
            m1.metric("📊 Mouvements", len(df_journal))
            m2.metric("➕ Entrées", f"{int(total_entrees):,} sacs")
            m3.metric("➖ Sorties", f"{int(total_sorties):,} sacs")
            
            # Tableau avec coloration
            st.dataframe(
                df_journal,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Quantité": st.column_config.NumberColumn(
                        "Quantité",
                        format="%d",
                        help="Positif = entrée, Négatif = sortie"
                    ),
                    "Sac": st.column_config.TextColumn("Type de sac", width="small"),
                    "Date": st.column_config.TextColumn("Date", width="small"),
                }
            )
            
            # Export
            col_e1, col_e2 = st.columns(2)
            with col_e1:
                st.download_button(
                    "📥 Exporter le journal (CSV)",
                    df_journal.to_csv(index=False).encode('utf-8'),
                    f"journal_sacs_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
                    "text/csv",
                    use_container_width=True
                )
            with col_e2:
                try:
                    st.download_button(
                        "📥 Exporter (Excel)",
                        convertir_df_excel(df_journal),
                        f"journal_sacs_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
                        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        use_container_width=True
                    )
                except NameError:
                    pass
    
    
    # =====================================================================
    # SOUS-ONGLET 4 : INVENTAIRE PHYSIQUE
    # =====================================================================
    with sub4:
        st.markdown("### 🔢 Inventaire physique des sacs")
        st.caption("Comparez le stock théorique (issu des mouvements) avec le stock physique compté sur le terrain.")
        
        with st.container(border=True):
            inv_c1, inv_c2 = st.columns(2)
            with inv_c1:
                inv_magasin = st.selectbox(
                    "🏢 Magasin à inventorier *",
                    list(dict_magasins.keys()),
                    format_func=lambda i: dict_magasins[i],
                    key="inv_magasin"
                )
            with inv_c2:
                inv_code = st.selectbox(
                    "🏷️ Type de sac *",
                    list(dict_types_sacs.keys()),
                    format_func=lambda c: dict_types_sacs[c]['libelle'],
                    key="inv_code"
                )
            
            # Calcul du stock théorique
            stock_theorique = get_stock_sacs(id_magasin=inv_magasin, code_sac=inv_code)
            
            st.markdown("---")
            info1, info2 = st.columns(2)
            with info1:
                st.metric("📚 Stock Théorique (base ERP)", f"{stock_theorique} sacs")
            with info2:
                stock_physique = st.number_input(
                    "🔍 Stock Physique (compté) *",
                    min_value=0,
                    value=int(stock_theorique),
                    step=1,
                    key="inv_stock_physique"
                )
            
            ecart = stock_physique - stock_theorique
            if ecart == 0:
                st.success(f"✅ Aucun écart — Le stock théorique correspond au physique ({stock_theorique} sacs).")
            elif ecart > 0:
                st.warning(f"⚠️ Écart POSITIF : **+{ecart}** sacs (stock physique > théorique)")
            else:
                st.error(f"⚠️ Écart NÉGATIF : **{ecart}** sacs (stock physique < théorique)")
            
            # Motif obligatoire si écart
            motif_inventaire = ""
            if ecart != 0:
                motif_inventaire = st.text_area(
                    "📝 Motif de l'ajustement *",
                    placeholder="Expliquez la cause de l'écart (erreur de saisie, perte non enregistrée, etc.)",
                    height=80,
                    key="inv_motif"
                )
            
            st.markdown("<br>", unsafe_allow_html=True)
            valider_inv = st.button(
                "✅ Valider et Ajuster le Stock",
                type="primary",
                use_container_width=True,
                disabled=(ecart == 0),
                key="btn_valider_inventaire"
            )
            
            if valider_inv:
                if not motif_inventaire.strip():
                    st.error("❌ Veuillez renseigner le motif de l'ajustement.")
                else:
                    try:
                        date_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        utilisateur = st.session_state.get('username', 'Agent')
                        type_ajust = 'INVENTAIRE_PLUS' if ecart > 0 else 'INVENTAIRE_MOINS'
                        
                        with conn.cursor() as cur:
                            cur.execute("""
                                INSERT INTO mouvements_sacs
                                (date, type_mouvement, code_sac, quantite, id_magasin, motif, utilisateur)
                                VALUES (%s, %s, %s, %s, %s, %s, %s)
                            """, (
                                date_now, type_ajust, inv_code, ecart, inv_magasin,
                                f"Inventaire physique ({stock_physique} sacs) — {motif_inventaire.strip()}",
                                utilisateur
                            ))
                            conn.commit()
                        
                        log_action(f"🎒 INVENTAIRE sacs : {dict_magasins[inv_magasin]} — {inv_code} → {ecart:+d} sacs — {motif_inventaire[:50]}")
                        st.success(f"✅ Inventaire validé ! Stock ajusté de **{ecart:+d}** sacs.")
                        st.rerun()
                    
                    except Exception as e:
                        conn.rollback()
                        st.error(f"❌ Erreur lors de l'inventaire : {e}")
        
        # Historique des inventaires
        st.divider()
        st.markdown("#### 📜 Historique des derniers inventaires")
        
        df_inv = get_dataframe_from_query("""
            SELECT 
                TO_CHAR(ms.date, 'DD/MM/YYYY HH24:MI') AS "Date",
                m.nom AS "Magasin",
                ms.code_sac AS "Sac",
                ms.quantite AS "Ajustement",
                ms.motif AS "Motif",
                ms.utilisateur AS "Opérateur"
            FROM mouvements_sacs ms
            JOIN magasins m ON ms.id_magasin = m.id
            WHERE ms.type_mouvement IN ('INVENTAIRE_PLUS', 'INVENTAIRE_MOINS')
            ORDER BY ms.date DESC LIMIT 20
        """)
        
        if df_inv.empty:
            st.info("Aucun inventaire enregistré.")
        else:
            st.dataframe(df_inv, use_container_width=True, hide_index=True)
            
elif choix == "🏪 Magasins":
    # En-tête stylisé
    st.markdown("<h1 style='text-align: center; color: #8B4513;'>🏭 Centre Logistique & Entrepôts</h1>", unsafe_allow_html=True)
    st.caption("Gérez les flux de marchandises, générez vos documents de transport et surveillez vos capacités.")
    st.divider()
    
    # --- TABLEAU DE BORD EXPRESS ---
    total_magasins = get_single_value("SELECT COUNT(*) FROM magasins", 0)
    
    # 🆕 Source unique de vérité : stock_par_magasin + ventes
    df_stock_mag = get_dataframe_from_query(SQL_STOCK_MAGASINS)
    stock_physique_total = float(pd.to_numeric(df_stock_mag["stock_actuel"], errors="coerce").fillna(0).sum()) if not df_stock_mag.empty else 0.0
    total_stock_sortie = float(get_single_value(
        "SELECT COALESCE(SUM(quantite_kg),0) FROM ventes WHERE statut_livraison='Livré'", 0))
    
    col_stat1, col_stat2, col_stat3 = st.columns(3)
    col_stat1.metric(label="🏗️ Magasins Actifs", value=total_magasins)
    col_stat2.metric(label="📦 Stock Physique Total", value=f"{stock_physique_total:,.0f} kg")
    col_stat3.metric(label="🔄 Rotations (Sorties)", value=f"{total_stock_sortie:,.0f} kg")
    
    st.write("")

    # --- Initialisation de la session pour les documents PDF ---
    if "br_pret" not in st.session_state:
        st.session_state.br_pret = False
        st.session_state.data_br = {}
        st.session_state.pdf_bytes_br = None
        
    if "bl_pret" not in st.session_state:
        st.session_state.bl_pret = False
        st.session_state.data_bl = {}
        st.session_state.pdf_bytes_bl = None
        
   # Création des onglets
    
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📥 1. RÉCEPTION (BR)", 
        "📤 2. EXPÉDITION (BL)", 
        "📊 3. ÉTAT DES STOCKS", 
        "⚙️ 4. PARAMÈTRES",
        "🧪 UNITE D'ANALYSE"
    ])
    
    # =====================================================================
    # ---- ONGLET 1 : RÉCEPTION (ENTRÉE)
    # =====================================================================
    with tab1:
        st.subheader("📥 Validation des Entrées")
    
        # Affichage du dernier BR généré
        if st.session_state.get("br_pret") and st.session_state.get("pdf_bytes_br"):
            with st.container(border=True):
                st.success(
                    f"🎉 Réception validée ! Le Bon de Réception N° "
                    f"**{st.session_state['data_br'].get('num_br')}** est prêt à être imprimé."
                )
                st.download_button(
                    label="🖨️ IMPRIMER LE BON DE RÉCEPTION (BR)",
                    data=st.session_state["pdf_bytes_br"],
                    file_name=f"Bon_Reception_{st.session_state['data_br'].get('num_br')}.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                    type="primary",
                    key="dl_br_top"
                )
    
        # ============================================================
        # CHARGEMENT DES DONNÉES NÉCESSAIRES
        # ============================================================
        # Magasins
        magasins_liste = fetch_all("SELECT nom FROM magasins")
        liste_noms_magasins = [m[0] for m in magasins_liste] if magasins_liste else []
    
        if not liste_noms_magasins:
            st.error("❌ Aucun magasin enregistré. Créez-en un dans l'onglet ⚙️ PARAMÈTRES.")
            st.stop()
    
        # Fournisseurs
        fournisseurs_dispo = fetch_all("SELECT id, nom FROM fournisseurs ORDER BY nom")
        dict_f = {f[1]: f[0] for f in fournisseurs_dispo} if fournisseurs_dispo else {}
    
        if not dict_f:
            st.error("❌ Aucun fournisseur enregistré. Créez-en un dans 🤝 Fournisseurs.")
            st.stop()
    
        
        # ============================================================
        contrats_dispo = fetch_all("""
            SELECT
                c.id,
                c.numero_contrat,
                f.nom,
                f.id,
                c.prix_unitaire,
                c.provenance,
                c.quantite_prevue,
                COALESCE(SUM(a.quantite_kg), 0) AS quantite_recue
            FROM contrats c
            JOIN fournisseurs f
                ON f.id = c.id_fournisseur
            LEFT JOIN achats a
                ON a.id_contrat = c.id
            WHERE c.statut IN ('Actif', 'VALIDE')
            GROUP BY
                c.id,
                c.numero_contrat,
                f.nom,
                f.id,
                c.prix_unitaire,
                c.provenance,
                c.quantite_prevue
            HAVING
                COALESCE(c.quantite_prevue, 0)
                - COALESCE(SUM(a.quantite_kg), 0) > 0.01
            ORDER BY c.id DESC
        """)
        
        dict_c = {
            f"Contrat {c[1]} — {c[2]} | "
            f"Reste : {float(c[6] - c[7]):,.0f} kg": c
            for c in contrats_dispo
        } if contrats_dispo else {}
        


    
        # ============================================================
        # ÉTAPE 1 : CHOISIR LE MODE (Contrat OU Spot)
        # ============================================================
        with st.container(border=True):
            mode_reception = st.radio(
                "📋 Type de réception",
                ["📜 Réception liée à un contrat", "🛒 Réception sans contrat (Spot)"],
                horizontal=True,
                key="mode_reception_br"
            )
    
            id_du_contrat = None
            ncc = "ACHAT-SPOT"
            nom_f = ""
            id_f = None
            pu_defaut = 0.0
            prov_defaut = ""
            num_lot_final = ""
            choix_lot = "✨ Ouvrir un NOUVEAU lot"
    
            if mode_reception == "📜 Réception liée à un contrat":
                if not dict_c:
                    st.warning(
                        "⚠️ Aucun contrat actif. "
                        "Basculez en mode Spot ou créez un contrat dans 📝 Contrats."
                    )
                    st.stop()
    
                c_sel = st.selectbox("📌 Contrat d'origine *", list(dict_c.keys()))
                infos_c = dict_c[c_sel]
                (
                    id_du_contrat, ncc, nom_f, id_f, pu_defaut, prov_defaut
                ) = (
                    infos_c[0], infos_c[1], infos_c[2], infos_c[3],
                    infos_c[4], infos_c[5]
                )
    
                st.write("---")
                choix_lot = st.radio(
                    "Action sur la marchandise :",
                    ["✨ Ouvrir un NOUVEAU lot", "🔄 Compléter un lot existant"],
                    horizontal=True,
                    key="choix_lot_pesee"
                )
    
                lots_ouverts = fetch_all("""
                    SELECT numero_de_lot, quantite_kg, nombre_de_sacs 
                    FROM achats 
                    WHERE numero_contrat = %s AND statut = 'En attente de facturation'
                """, (ncc,))
    
                if choix_lot == "🔄 Compléter un lot existant":
                    if not lots_ouverts:
                        st.info(
                            "💡 Aucun lot en cours pour ce contrat. "
                            "Création d'un nouveau lot initiée."
                        )
                        choix_lot = "✨ Ouvrir un NOUVEAU lot"
                    else:
                        dict_lots = {
                            f"📦 Lot {l[0]} (Actuel : {l[1]} kg / {l[2]} sacs)": l[0]
                            for l in lots_ouverts
                        }
                        num_lot_final = dict_lots[
                            st.selectbox(
                                "Sélectionner le lot à compléter *",
                                list(dict_lots.keys())
                            )
                        ]
    
            else:  # Réception Spot
                st.info(
                    "💡 Réception **sans contrat préalable** (achat spot). "
                    "Le prix unitaire sera saisi plus tard lors de la facturation."
                )
    
                f_selectionne = st.selectbox(
                    "🏢 Fournisseur *",
                    list(dict_f.keys()),
                    key="spot_fournisseur_br"
                )
                nom_f = f_selectionne
                id_f = dict_f[f_selectionne]
                ncc = "ACHAT-SPOT"
                id_du_contrat = None
                pu_defaut = 0.0
    
                # Numéro de lot auto pour spot
                try:
                    dernier_lot_spot = fetch_one("""
                        SELECT numero_de_lot FROM achats 
                        WHERE numero_de_lot LIKE 'LOT-SPOT-%%' 
                        ORDER BY id DESC LIMIT 1
                    """)
                    if dernier_lot_spot and dernier_lot_spot[0]:
                        parts = dernier_lot_spot[0].split('-')
                        suffix = int(parts[-1]) + 1
                        num_lot_final = (
                            f"LOT-SPOT-{datetime.now().strftime('%Y%m%d')}-{suffix:04d}"
                        )
                    else:
                        num_lot_final = (
                            f"LOT-SPOT-{datetime.now().strftime('%Y%m%d')}-0001"
                        )
                except Exception:
                    num_lot_final = (
                        f"LOT-SPOT-{datetime.now().strftime('%Y%m%d')}-{id_f:04d}"
                    )
    
                st.caption(f"📦 N° de lot qui sera créé : **{num_lot_final}**")
    
        # ============================================================
        # ÉTAPE 2 : FORMULAIRE DE PESÉE
        # ============================================================
        with st.form("form_reception_br"):
            st.markdown("#### ⚖️ Paramètres de Pesée & Logistique")
    
            c1, c2, c3, c4, c5, c6 = st.columns(6)
            p_brut = c1.number_input("Poids Brut Camion (kg)", min_value=0.0, step=10.0)
            p_net = c2.number_input("Poids Net Livré (kg) *", min_value=0.0, step=10.0)
            n_sacs = c3.number_input("Nombre de sacs *", min_value=0, step=1)
            poids_net_declarer = c4.number_input(
                "Poids Net déclaré", min_value=0.0, step=10.0
            )
            ecart_de_poids = poids_net_declarer - p_net
            st.write(f"**Écart de poids :** {ecart_de_poids} kg")
            nature_produit = c5.text_input("Nature du Produit *", value="Cacao")
            centre_de_achat = c6.text_input("Centre de l'achat")
    
            c7, c8, c9 = st.columns(3)
            num_camion = c7.text_input("Immatriculation Camion *")
            chauffeur_nom = c8.text_input("Nom du Chauffeur *")
            provenance = c9.text_input(
                "Zone de Provenance",
                value=prov_defaut if prov_defaut else ""
            )
    
            mag_dest = st.selectbox(
                "🏪 Magasin de déchargement *",
                liste_noms_magasins
            )
    
            submit_br = st.form_submit_button(
                "📥 Valider la Réception & Générer le BR",
                use_container_width=True,
                type="primary"
            )
    
            if submit_br:
                # Validations
                if p_net <= 0 or n_sacs <= 0 or not mag_dest or not num_camion or not chauffeur_nom:
                    st.error("❌ Veuillez remplir tous les champs obligatoires (*).")
                elif mode_reception == "🛒 Réception sans contrat (Spot)" and id_f is None:
                    st.error("❌ Sélectionnez un fournisseur pour la réception spot.")
                else:
                    date_reception = datetime.now().strftime("%Y-%m-%d %H:%M")
                    num_br_genere = f"BR-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    
                    # Déterminer le lot final
                    if mode_reception == "📜 Réception liée à un contrat":
                        if choix_lot == "✨ Ouvrir un NOUVEAU lot":
                            dernier_lot = fetch_one("""
                                SELECT numero_de_lot FROM achats 
                                WHERE numero_de_lot LIKE 'LOT-%%' 
                                AND numero_de_lot NOT LIKE 'LOT-SPOT-%%'
                                ORDER BY id DESC LIMIT 1
                            """)
                            if dernier_lot and dernier_lot[0]:
                                try:
                                    parts = dernier_lot[0].split('-')
                                    if len(parts) == 3:
                                        suffix = int(parts[2]) + 1
                                        num_lot_final = (
                                            f"LOT-{datetime.now().strftime('%Y%m%d')}-"
                                            f"{suffix:04d}"
                                        )
                                    else:
                                        num_lot_final = (
                                            f"LOT-{datetime.now().strftime('%Y%m%d')}-0001"
                                        )
                                except Exception:
                                    num_lot_final = (
                                        f"LOT-{datetime.now().strftime('%Y%m%d')}-0001"
                                    )
                            else:
                                num_lot_final = (
                                    f"LOT-{datetime.now().strftime('%Y%m%d')}-0001"
                                )
                        # Sinon num_lot_final est déjà rempli (compléter lot existant)
    
                    try:
                        with conn.cursor() as cur:
                            # =============================================
                            # CAS 1 : NOUVEAU LOT (Contrat ou Spot)
                            # =============================================
                            if choix_lot == "✨ Ouvrir un NOUVEAU lot" or mode_reception == "🛒 Réception sans contrat (Spot)":
                                cur.execute("""
                                    INSERT INTO achats 
                                    (date, numero_de_lot, id_fournisseur, id_contrat, numero_contrat, 
                                     poids_brut, poids_net, nombre_de_sacs, quantite_kg, 
                                     statut, numero_br)
                                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, 
                                            'En attente de facturation', %s)
                                    RETURNING id
                                """, (
                                    date_reception, num_lot_final, id_f, id_du_contrat, ncc,
                                    p_brut, p_net, n_sacs, p_net, num_br_genere
                                ))
                                id_achat = cur.fetchone()[0]
    
                            # =============================================
                            # CAS 2 : COMPLÉTER UN LOT EXISTANT
                            # =============================================
                            else:
                                row = fetch_one("""
                                    SELECT id FROM achats 
                                    WHERE numero_de_lot = %s 
                                    AND statut = 'En attente de facturation'
                                """, (num_lot_final,))
                                if row:
                                    id_achat = row[0]
                                else:
                                    # Sécurité : création si pas trouvé
                                    cur.execute("""
                                        INSERT INTO achats 
                                        (date, numero_de_lot, id_fournisseur, numero_contrat, 
                                         poids_brut, poids_net, nombre_de_sacs, quantite_kg, 
                                         statut, numero_br)
                                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 
                                                'En attente de facturation', %s)
                                        RETURNING id
                                    """, (
                                        date_reception, num_lot_final, id_f, ncc,
                                        p_brut, p_net, n_sacs, p_net, num_br_genere
                                    ))
                                    id_achat = cur.fetchone()[0]
    
                                # Incrément des poids cumulés
                                p_brut_num = float(p_brut or 0)
                                p_net_num = float(p_net or 0)
                                n_sacs_num = int(n_sacs or 0)
    
                                cur.execute("""
                                    UPDATE achats
                                    SET poids_brut = (
                                            COALESCE(NULLIF(TRIM(poids_brut::text), ''), '0')::numeric + %s
                                        )::text,
                                        poids_net = (
                                            COALESCE(NULLIF(TRIM(poids_net::text), ''), '0')::numeric + %s
                                        )::text,
                                        quantite_kg = COALESCE(quantite_kg::numeric, 0) + %s,
                                        nombre_de_sacs = COALESCE(nombre_de_sacs::numeric, 0)::integer + %s
                                    WHERE numero_de_lot = %s
                                      AND statut = 'En attente de facturation'
                                """, (
                                    p_brut_num, p_net_num, p_net_num, n_sacs_num,
                                    num_lot_final
                                ))
    
                            # =============================================
                            # INSERTION DANS STOCK
                            # =============================================
                            commentaire = f"Réception du lot {num_lot_final} - {ncc}"
                            cur.execute("""
                                INSERT INTO stock (
                                    date, type, quantite_kg, origine, 
                                    fournisseur, id_contrat, magasin_destination, 
                                    commentaire, id_achat, numero_camion, provenance
                                )
                                VALUES (%s, 'Entrée', %s, 'Achat', %s, %s, %s, %s, %s, %s, %s)
                            """, (
                                date_reception, p_net, nom_f, id_du_contrat,
                                mag_dest, commentaire, id_achat, num_camion, provenance
                            ))
    
                            conn.commit()
    
                        # =============================================
                        # GÉNÉRATION DU PDF BR
                        # =============================================
                        data_br = {
                            "num_br": num_br_genere,
                            "date": date_reception,
                            "magasin": mag_dest,
                            "numero_lot": num_lot_final,
                            "fournisseur": nom_f,
                            "provenance": provenance,
                            "poids_brut": p_brut,
                            "poids_net": p_net,
                            "poids_net_declarer": poids_net_declarer,
                            "ecart_de_poids": ecart_de_poids,
                            "sacs": n_sacs,
                            "camion": num_camion,
                            "chauffeur": chauffeur_nom,
                            "numero_contrat": ncc,
                            "nature_produit": nature_produit,
                            "centre_achat": centre_de_achat,
                        }
    
                        pdf_path_br = generer_bon_reception_pdf(data_br)
                        with open(pdf_path_br, "rb") as f:
                            pdf_bytes = f.read()
                        os.remove(pdf_path_br)
    
                        st.session_state["data_br"] = data_br
                        st.session_state["pdf_bytes_br"] = pdf_bytes
                        st.session_state["br_pret"] = True
    
                        log_action(
                            f"Réception BR {num_br_genere} — Lot {num_lot_final} — "
                            f"{p_net} kg ({nom_f}) — {mag_dest}"
                        )
    
                        st.toast(
                            f"✅ BR {num_br_genere} créé ! Statut : En attente de facturation.",
                            icon="🎉"
                        )
                        st.rerun()
    
                    except Exception as e:
                        conn.rollback()
                        st.error(f"❌ Erreur : {e}") 
   
    # =====================================================================
    # ---- ONGLET 2 : EXPÉDITION (SORTIE)
    # =====================================================================
    with tab2:
        st.subheader("📤 Ordre d'Expédition & Bon de Livraison")
        
        if st.session_state.get("bl_pret") and st.session_state.get("pdf_bytes_bl"):
            with st.container(border=True):
                num_bl_affiches = st.session_state.get("data_bl", {}).get("num_bl", "Généré")
                st.success(f"🎉 Expédition validée ! Le BL N° **{num_bl_affiches}** est prêt.")
                st.download_button(
                    label="🖨️ IMPRIMER LE BORDEREAU DE LIVRAISON (BL)",
                    data=st.session_state["pdf_bytes_bl"],
                    file_name=f"Bordereau_Livraison_{num_bl_affiches}.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                    type="primary",
                    key="dl_bl_top"
                )

        ventes_en_attente = fetch_all("""
            SELECT v.id, v.client_nom, v.quantite_kg, m.nom 
            FROM ventes v
            JOIN magasins m ON v.id_magasin = m.id
            WHERE v.statut_livraison = 'En attente d''expédition'
        """)

        with st.container(border=True):
            if not ventes_en_attente:
                st.success("✅ Super ! Aucune commande en attente d'expédition pour le moment.")
            else:
                dict_ventes = {f"Commande N°{v[0]} : {v[2]} kg pour {v[1]} (Départ : {v[3]})": v for v in ventes_en_attente}
                vente_choisie = st.selectbox("📦 Sélectionner la commande à expédier :", list(dict_ventes.keys()))
                v_data = dict_ventes[vente_choisie]
                id_vente_sel = v_data[0]
                client_sel = v_data[1]
                poids_a_sortir = v_data[2]
                magasin_depart = v_data[3]
                
                with st.form("form_expedition_bl"):
                    st.markdown("#### 📦 1. Quantités et Destination")
                    st.info(f"📍 **Magasin :** {magasin_depart} | 👤 **Client :** {client_sel} | ⚖️ **Poids net vendu :** {poids_a_sortir} kg")
                    
                    col1, col2 = st.columns(2)
                    sacs_sortis = col1.number_input("Nombre de sacs chargés *", min_value=1, step=1)
                    destination = col2.text_input("Lieu de livraison / Usine *", value=client_sel)

                    st.markdown("#### 🔬 2. Analyse de Qualité")
                    col4, col5, col6 = st.columns(3)
                    taux_humidite = col4.number_input("Taux d'humidité (%) *", min_value=0.0, step=0.1, value=7.5)
                    taux_moisissure = col5.number_input("Taux de moisissure (%) *", min_value=0.0, step=0.1, value=1.0)
                    nature_produit = col6.text_input("Nature du Produit", value="CACAO GRADE 1")

                    st.markdown("#### 🚚 3. Détails du Transport")
                    col7, col8 = st.columns(2)
                    camion_bl = col7.text_input("Immatriculation du Camion *")
                    chauffeur_bl = col8.text_input("Nom du chauffeur *")
                    
                    submit_bl = st.form_submit_button("🖨️ Valider la Sortie (Déstocker) & Générer le BL", use_container_width=True)
                    
                    
                    if submit_bl:
                        if not destination or not camion_bl or not chauffeur_bl:
                            st.error("❌ Veuillez remplir tous les champs obligatoires (*).")
                        else:
                            # Vérification du stock disponible
                            df_st = get_dataframe_from_query(SQL_STOCK_MAGASINS)
                            ligne_mag = df_st[df_st["nom"] == magasin_depart]
                            stock_dispo = float(ligne_mag["stock_actuel"].iloc[0]) if not ligne_mag.empty else 0.0
    
                            if poids_a_sortir > stock_dispo:
                                st.error(f"❌ Impossible d'expédier ! Stock insuffisant dans {magasin_depart} (Disponible : {stock_dispo:,.0f} kg).")
                            else:
                                date_sortie = datetime.now().strftime("%Y-%m-%d %H:%M")
                                num_bl_genere = f"BL-{datetime.now().strftime('%Y%m%d')}-{id_vente_sel:04d}"
                                
                                with conn.cursor() as cur:
                                    # 1. On crée la sortie de stock physique
                                    cur.execute("""
                                        INSERT INTO stock (date, type, quantite_kg, origine, magasin_destination, commentaire) 
                                        VALUES (%s, 'Sortie', %s, 'Expédition', %s, %s)
                                    """, (date_sortie, poids_a_sortir, magasin_depart, f"Livraison Vente N°{id_vente_sel} (Camion: {camion_bl})"))
                                    
                                    # 2. On crée le BL
                                    cur.execute("""
                                        INSERT INTO bons_livraison (id_vente, date_creation, quantite_a_livrer, statut)
                                        VALUES (%s, %s, %s, %s)
                                    """, (id_vente_sel, date_sortie, poids_a_sortir, 'Validé'))
                                    
                                    # 3. On met à jour le statut de la vente
                                    cur.execute("UPDATE ventes SET statut_livraison = 'Livré' WHERE id = %s", (id_vente_sel,))
                                    conn.commit()
                                    
                                    # 4. On synchronise le stock par magasin (votre fonction existante)
                                    lot_vente = fetch_one(
                                        "SELECT numero_lot_source FROM ventes WHERE id = %s",
                                        (id_vente_sel,)
                                    )
                                    if lot_vente and lot_vente[0]:
                                        sync_stock_apres_vente(lot_vente[0], poids_a_sortir)
                                        

                                data_bl = {
                                    "num_bl": num_bl_genere,
                                    "date": date_sortie,
                                    "magasin_depart": magasin_depart,
                                    "destination": destination,
                                    "poids_net": poids_a_sortir,
                                    "sacs": sacs_sortis,
                                    "taux_humidite": taux_humidite,
                                    "taux_moisissure": taux_moisissure,
                                    "nature": nature_produit,
                                    "camion": camion_bl,
                                    "chauffeur": chauffeur_bl
                                }

                                pdf_path = generer_bordereau_livraison_pdf(data_bl)
                                with open(pdf_path, "rb") as f:
                                    pdf_bytes = f.read()

                                if 'get_stock_actuel' in globals():
                                    get_stock_actuel.clear()

                                st.session_state["data_bl"] = data_bl
                                st.session_state["pdf_bytes_bl"] = pdf_bytes
                                st.session_state["bl_pret"] = True
                                st.toast("✅ Sortie validée avec succès !", icon="🚀")
                                st.rerun()

    # =====================================================================
    # ---- ONGLET 3 : ÉTAT DES STOCKS
    # =====================================================================
    with tab3:
        st.subheader("📊 Inventaire détaillé par lot")

        df_magasins = get_dataframe_from_query(SQL_STOCK_MAGASINS)
        
        if not df_magasins.empty:
            cols_jauges = st.columns(min(len(df_magasins), 4))
            for idx, row in df_magasins.iterrows():
                with cols_jauges[idx % 4]:
                    cap_kg = float(row['capacite_kg']) if pd.notnull(row['capacite_kg']) else 0.0
                    stock_actuel = float(row['stock_actuel']) if pd.notnull(row['stock_actuel']) else 0.0
                    if cap_kg > 0:
                        percent = max(0.0, min(stock_actuel / cap_kg, 1.0))
                        color = "🔴 Rempli" if percent > 0.9 else "🟡 Modéré" if percent > 0.6 else "🟢 Espace disponible"
                        st.metric(f"🏢 {row['nom']}", f"{stock_actuel:,.0f} kg")
                        st.progress(percent)
                        st.caption(f"{color} ({cap_kg:,.0f} kg max)")
                    else:
                        st.metric(f"🏢 {row['nom']}", f"{stock_actuel:,.0f} kg")
                        st.caption("Capacité non définie")
            st.divider()

        st.markdown("#### 📋 Détail des réceptions par lot")

        query_detail = """
        SELECT
            a.id AS id_achat,
            a.numero_de_lot AS "Lot",
            TO_CHAR(a.date, 'YYYY-MM-DD HH24:MI') AS "Date_Reception",
            f.nom AS "Fournisseur",
            s.numero_camion AS "Camion",
            s.provenance AS "Provenance",
            a.nombre_de_sacs AS "Sacs",
            a.poids_brut AS "Poids_Brut",
            a.poids_net AS "Poids_Net",
            s.refaction AS "Refaction",
            a.poids_net_paye AS "Poids_Net_Payable",
            m.nom AS "Magasin",
            a.statut AS "Statut_Facturation",
            aq.taux_humidite AS "Humidite",
            aq.statut_qualite AS "Qualite",
            s.quantite_kg AS "Quantite_Stock"
        FROM stock s
        JOIN achats a ON s.id_achat = a.id
        JOIN fournisseurs f ON a.id_fournisseur = f.id
        LEFT JOIN analyses_qualite aq ON a.id = aq.id_achat
        LEFT JOIN magasins m ON s.magasin_destination = m.nom
        WHERE s.type = 'Entrée'
        AND s.quantite_kg > 0
        ORDER BY a.date DESC
        """
        df_detail = get_dataframe_from_query(query_detail)

        if df_detail.empty:
            st.info("Aucun lot en stock pour le moment.")
        else:
            col_f1, col_f2, col_f3 = st.columns(3)
            magasins_list = df_detail['Magasin'].dropna().unique().tolist()
            magasin_filter = col_f1.selectbox("🏢 Filtrer par magasin", ["Tous"] + magasins_list, key="magasin_inventaire_filter")
            fournisseurs_list = df_detail['Fournisseur'].unique().tolist()
            fourn_filter = col_f2.selectbox("🏢 Filtrer par fournisseur", ["Tous"] + fournisseurs_list, key="magasin_inventaire_fournisseur")
            search = col_f3.text_input("🔍 Recherche (lot, camion, provenance)", "", key="magasin_inventaire_search")

            df_filtre = df_detail.copy()
            if magasin_filter != "Tous":
                df_filtre = df_filtre[df_filtre['Magasin'] == magasin_filter]
            if fourn_filter != "Tous":
                df_filtre = df_filtre[df_filtre['Fournisseur'] == fourn_filter]
            if search:
                mask = (
                    df_filtre['Lot'].str.contains(search, case=False, na=False) |
                    df_filtre['Camion'].str.contains(search, case=False, na=False) |
                    df_filtre['Provenance'].str.contains(search, case=False, na=False)
                )
                df_filtre = df_filtre[mask]

            if df_filtre.empty:
                st.warning("Aucun résultat pour ces critères.")
            else:
                total_kgs = df_filtre['Poids_Net_Payable'].sum()
                total_sacs = df_filtre['Sacs'].sum()
                col_m1, col_m2, col_m3 = st.columns(3)
                col_m1.metric("📦 Lots en stock", len(df_filtre))
                col_m2.metric("⚖️ Poids total payable", f"{total_kgs:,.2f} kg")
                col_m3.metric("🛍️ Nombre total de sacs", f"{total_sacs:,.0f}")

                st.divider()

                st.dataframe(
                    df_filtre,
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "id_achat": st.column_config.NumberColumn("ID", width="small"),
                        "Lot": st.column_config.TextColumn("Lot"),
                        "Date_Reception": st.column_config.DatetimeColumn("Date réception", format="DD/MM/YYYY HH:mm"),
                        "Fournisseur": st.column_config.TextColumn("Fournisseur"),
                        "Camion": st.column_config.TextColumn("Camion"),
                        "Provenance": st.column_config.TextColumn("Provenance"),
                        "Sacs": st.column_config.NumberColumn("Sacs", format="%d"),
                        "Poids_Brut": st.column_config.NumberColumn("Poids brut (kg)", format="%.2f"),
                        "Poids_Net": st.column_config.NumberColumn("Poids net (kg)", format="%.2f"),
                        "Refaction": st.column_config.NumberColumn("Réfaction (kg)", format="%.2f"),
                        "Poids_Net_Payable": st.column_config.NumberColumn("Net payable (kg)", format="%.2f"),
                        "Magasin": st.column_config.TextColumn("Magasin"),
                        "Statut": st.column_config.TextColumn("Statut facturation"),
                        "Humidite": st.column_config.NumberColumn("Humidité (%)", format="%.1f"),
                        "Qualite": st.column_config.TextColumn("Qualité"),
                    }
                )

                col_exp1, col_exp2 = st.columns(2)
                with col_exp1:
                    st.download_button(
                        "📥 Exporter CSV",
                        df_filtre.to_csv(index=False).encode('utf-8'),
                        "stock_detaille.csv",
                        "text/csv",
                        use_container_width=True
                    )
                with col_exp2:
                    try:
                        st.download_button(
                            "📥 Exporter Excel",
                            convertir_df_excel(df_filtre),
                            "stock_detaille.xlsx",
                            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                            use_container_width=True
                        )
                    except NameError:
                        pass

    # =====================================================================
    # ---- ONGLET 4 : PARAMÈTRES
    # =====================================================================
    with tab4:
        st.subheader("⚙️ Configuration des Sites")
        with st.expander("🔧 CORRIGER LE STOCK D'UN MAGASIN (manuel)", expanded=True):
            df_corr = get_dataframe_from_query(SQL_STOCK_MAGASINS)
            if df_corr.empty:
                st.info("Aucun magasin.")
            else:
                df_corr["stock_actuel"] = pd.to_numeric(df_corr["stock_actuel"], errors="coerce").fillna(0.0)
                dict_corr = {f"{r['nom']} — ERP : {r['stock_actuel']:,.0f} kg": (int(r['id']), r['nom'], float(r['stock_actuel']))
                             for _, r in df_corr.iterrows()}
                choix_corr = st.selectbox("Magasin à corriger", list(dict_corr.keys()), key="corr_mag_sel")
                id_mag_c, nom_mag_c, stock_erp = dict_corr[choix_corr]

                with st.form("form_corr_stock_magasin", clear_on_submit=True):
                    st.info(f"Stock actuel dans l'ERP : **{stock_erp:,.0f} kg**")
                    nouveau_stock = st.number_input("Stock RÉEL du magasin (kg) *", min_value=0.0,
                                                    value=max(0.0, stock_erp), step=100.0)
                    motif_c = st.text_input("Motif *", placeholder="Ex: Recomptage physique du 05/11")
                    ecart_c = nouveau_stock - stock_erp
                    st.caption(f"Écart qui sera appliqué : **{ecart_c:+,.0f} kg**")

                    if st.form_submit_button("✅ Appliquer la correction", type="primary", use_container_width=True):
                        if not motif_c.strip():
                            st.error("❌ Le motif est obligatoire.")
                        elif abs(ecart_c) < 0.01:
                            st.info("Aucun écart, rien à corriger.")
                        else:
                            try:
                                with conn.cursor() as cur:
                                    cur.execute("""
                                        INSERT INTO ajustements_stock_magasin
                                        (id_magasin, quantite_kg, stock_avant, stock_apres, motif, utilisateur)
                                        VALUES (%s,%s,%s,%s,%s,%s)
                                    """, (id_mag_c, ecart_c, stock_erp, nouveau_stock,
                                          motif_c.strip(), st.session_state.get('username', 'Agent')))
                                    conn.commit()
                                log_action(f"🔧 Correction stock {nom_mag_c} : {stock_erp:,.0f} → {nouveau_stock:,.0f} kg ({motif_c[:40]})")
                                st.success(f"✅ {nom_mag_c} : stock fixé à {nouveau_stock:,.0f} kg")
                                st.rerun()
                            except Exception as e:
                                conn.rollback()
                                st.error(f"❌ {e}")

            with st.expander("📜 Historique des corrections"):
                df_hc = get_dataframe_from_query("""
                    SELECT TO_CHAR(a.date_ajustement,'DD/MM/YYYY HH24:MI') AS "Date", m.nom AS "Magasin",
                           a.stock_avant AS "Avant", a.stock_apres AS "Après",
                           a.quantite_kg AS "Écart", a.motif AS "Motif", a.utilisateur AS "Par"
                    FROM ajustements_stock_magasin a JOIN magasins m ON m.id = a.id_magasin
                    ORDER BY a.id DESC LIMIT 50
                """)
                st.dataframe(df_hc, use_container_width=True, hide_index=True) if not df_hc.empty else st.caption("Aucune correction.")
        with st.expander("➕ CRÉER UNE NOUVELLE ZONE DE STOCKAGE", expanded=False):
            with st.form("form_magasin", clear_on_submit=True):
                nom_magasin = st.text_input("Nom de l'Entrepôt / Magasin *")
                emplacement = st.text_input("Ville ou Zone (ex: Zone Portuaire)")
                capacite = st.number_input("Capacité maximale (en kg)", min_value=0.0, step=1000.0)
                responsable = st.text_input("Gestionnaire attitré")
                
                submitted = st.form_submit_button("💾 Enregistrer le Magasin", use_container_width=True)
                if submitted:
                    if not nom_magasin:
                        st.error("❌ Le nom du magasin est obligatoire.")
                    else:
                        date_now = datetime.now().strftime("%Y-%m-%d %H:%M")
                        with conn.cursor() as cur:
                            cur.execute("""
                                INSERT INTO magasins (nom, emplacement, capacite_kg, responsable, date_ajout)
                                VALUES (%s, %s, %s, %s, %s)
                            """, (nom_magasin, emplacement, capacite, responsable, date_now))
                            conn.commit()
                        st.toast(f"✅ L'entrepôt '{nom_magasin}' est opérationnel !", icon="🏗️")
                        st.rerun()
                        
        with st.expander("📝 ADMINISTRER LES SITES EXISTANTS", expanded=False):
            magasins_liste_mod = fetch_all("SELECT id, nom FROM magasins")
            
            if not magasins_liste_mod:
                st.info("Aucune donnée disponible.")
            else:
                dict_m = {f"{m[1]} (Réf: {m[0]})": m[0] for m in magasins_liste_mod}
                choix_m = st.selectbox("Sélectionner le site à modifier", list(dict_m.keys()))
                id_selectionne = dict_m[choix_m]
                
                magasin_data = fetch_one("SELECT nom, emplacement, capacite_kg, responsable FROM magasins WHERE id = %s", (id_selectionne,))
                
                if magasin_data:
                    val_nom = magasin_data[0] if magasin_data[0] is not None else ""
                    val_empl = magasin_data[1] if magasin_data[1] is not None else ""
                    val_cap = float(magasin_data[2]) if magasin_data[2] is not None else 0.0
                    val_resp = magasin_data[3] if magasin_data[3] is not None else ""

                    with st.form("form_edit_magasin"):
                        new_nom = st.text_input("Nom", value=val_nom)
                        new_empl = st.text_input("Emplacement", value=val_empl)
                        new_cap = st.number_input("Capacité maximale (kg)", min_value=0.0, step=1000.0, value=val_cap)
                        new_resp = st.text_input("Responsable", value=val_resp)
                        
                        col_btn1, col_btn2 = st.columns(2)
                        btn_modifier = col_btn1.form_submit_button("🔄 Mettre à jour", use_container_width=True)
                        btn_supprimer = col_btn2.form_submit_button("🗑️ Supprimer le site", use_container_width=True)
                        
                        if btn_modifier:
                            if not new_nom:
                                st.error("❌ Le nom ne peut pas être vide.")
                            else:
                                try:
                                    with conn.cursor() as cur:
                        
                                        # 1. Récupérer l'ancien nom
                                        cur.execute("SELECT nom FROM magasins WHERE id = %s", (id_selectionne,))
                                        row = cur.fetchone()
                                        ancien_nom = row[0] if row else None
                        
                                        if ancien_nom and ancien_nom != new_nom:
                                            # =========================================================
                                            # RENOMMAGE : il faut désactiver la FK le temps de l'opération
                                            # =========================================================
                        
                                            # Étape A : supprimer la contrainte (instantané)
                                            cur.execute(
                                                "ALTER TABLE stock "
                                                "DROP CONSTRAINT IF EXISTS stock_magasin_destination_fkey"
                                            )
                        
                                            # Étape B : mettre à jour les références dans stock
                                            cur.execute(
                                                "UPDATE stock SET magasin_destination = %s "
                                                "WHERE magasin_destination = %s",
                                                (new_nom, ancien_nom)
                                            )
                        
                                            # Étape C : mettre à jour le magasin
                                            cur.execute("""
                                                UPDATE magasins
                                                SET nom = %s, emplacement = %s,
                                                    capacite_kg = %s, responsable = %s
                                                WHERE id = %s
                                            """, (new_nom, new_empl, new_cap, new_resp, id_selectionne))
                        
                                            # Étape D : recréer la contrainte avec ON UPDATE CASCADE
                                            #            + NOT VALID (pas de scan de la table = pas de timeout)
                                            cur.execute("""
                                                ALTER TABLE stock
                                                ADD CONSTRAINT stock_magasin_destination_fkey
                                                FOREIGN KEY (magasin_destination)
                                                REFERENCES magasins(nom)
                                                ON UPDATE CASCADE
                                                ON DELETE RESTRICT
                                                NOT VALID
                                            """)
                        
                                        else:
                                            # Pas de changement de nom → simple update
                                            cur.execute("""
                                                UPDATE magasins
                                                SET nom = %s, emplacement = %s,
                                                    capacite_kg = %s, responsable = %s
                                                WHERE id = %s
                                            """, (new_nom, new_empl, new_cap, new_resp, id_selectionne))
                        
                                        conn.commit()
                        
                                    st.toast("✅ Mise à jour effectuée.", icon="👍")
                                    st.rerun()
                        
                                except Exception as e:
                                    conn.rollback()
                                    st.error(f"❌ Erreur lors de la mise à jour : {e}")
                                
                        if btn_supprimer:
                            with conn.cursor() as cur:
                                cur.execute("DELETE FROM magasins WHERE id = %s", (id_selectionne,))
                                conn.commit()
                            st.toast("✅ Site supprimé définitivement.", icon="🗑️")
                            st.rerun()

    # =====================================================================
    # ---- ONGLET 5 : UNITÉ D'ANALYSE
    # =====================================================================
    with tab5:
        st.subheader("🧪 Unité d'Analyse Qualité Cacao")

        if "analyse_pdf_bytes" not in st.session_state:
            st.session_state.analyse_pdf_bytes = None
            st.session_state.analyse_pdf_name = None
            st.session_state.analyse_last_ref = None

        if st.session_state.analyse_pdf_bytes:
            with st.container(border=True):
                st.success(
                    f"✅ Dernier bulletin généré pour la référence "
                    f"**{st.session_state.analyse_last_ref or 'N/A'}** — prêt à imprimer."
                )
                st.download_button(
                    label="📥 Télécharger le Bulletin d'Analyse (PDF)",
                    data=st.session_state.analyse_pdf_bytes,
                    file_name=st.session_state.analyse_pdf_name or "Bulletin_Analyse.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                    type="primary",
                    key="dl_analyse_pdf_top",
                )
                if st.button("🗑️ Effacer l'aperçu PDF", key="clear_analyse_pdf"):
                    st.session_state.analyse_pdf_bytes = None
                    st.session_state.analyse_pdf_name = None
                    st.session_state.analyse_last_ref = None
                    st.rerun()

        st.divider()

        def get_lots_analysables(type_analyse):
            if type_analyse == "TV":
                return fetch_all("""
                    SELECT 
                        a.id,
                        a.numero_de_lot,
                        a.numero_contrat,
                        f.nom AS fournisseur,
                        COALESCE(a.poids_brut::numeric, 0) AS poids_brut,
                        COALESCE(a.poids_net::numeric, 0) AS poids_net,
                        COALESCE(a.poids_net_paye, 0) AS poids_net_paye,
                        COALESCE(a.nombre_de_sacs, 0) AS nb_sacs,
                        a.date,
                        a.numero_br
                    FROM achats a
                    JOIN fournisseurs f ON a.id_fournisseur = f.id
                    WHERE a.statut = 'En attente de facturation'
                    AND NOT EXISTS (
                        SELECT 1
                        FROM analyses_qualite aq
                        WHERE aq.id_achat = a.id
                            AND aq.type_analyse = 'TV'
                            AND aq.statut_qualite IS NOT NULL
                    )
                    ORDER BY a.date DESC
                """)
            elif type_analyse == "Export":
                return fetch_all("""
                    SELECT 
                        v.id AS id_vente,
                        v.client_nom AS client,
                        v.quantite_kg AS quantite_vendue,
                        v.date_vente,
                        v.total,
                        v.devise,
                        v.incoterm,
                        v.port_embarquement,
                        v.port_dechargement,
                        v.termes_paiement,
                        m.nom AS magasin,
                        COALESCE((
                            SELECT fichier_pdf FROM documents_generes
                            WHERE type_doc = 'facture_vente'
                            AND reference = 'INV-' || LPAD(v.id::text, 4, '0')
                            AND statut = 'VALIDE'
                        ), NULL) AS facture_validee,
                        v.id_magasin
                    FROM ventes v
                    JOIN magasins m ON v.id_magasin = m.id
                    WHERE v.statut_livraison = 'En attente d''expédition'
                    AND NOT EXISTS (
                        SELECT 1 FROM analyses_qualite aq
                        WHERE aq.id_vente = v.id AND aq.type_analyse = 'Export'
                        AND aq.statut_qualite IS NOT NULL
                    )
                    ORDER BY v.id DESC
                """)
            return []

        sub_new, sub_hist = st.tabs(["🆕 Nouvelle Analyse", "📚 Historique des analyses"])

        with sub_new:
            type_bulletin = st.radio(
                "Type de bulletin",
                ["Tout Venant (TV)", "Export"],
                horizontal=True,
                key="type_bulletin_analyse",
                help="TV = contrôle réception magasin. Export = bulletin complet pour client / douane.",
            )
            is_export = (type_bulletin == "Export")

            lots_a_analyser = get_lots_analysables("Export" if is_export else "TV")

            if not lots_a_analyser:
                st.success("✅ Tous les éléments éligibles ont déjà été analysés.")
            else:
                if is_export:
                    dict_lots = {}

                    for v in lots_a_analyser:
                        id_vente = v[0]
                        client = v[1]
                        qte = float(v[2] or 0)
                        date_vente = v[3]

                        # Conversion sécurisée de la date
                        if date_vente is None:
                            date_vente_str = "N/A"
                        elif hasattr(date_vente, "strftime"):
                            date_vente_str = date_vente.strftime("%Y-%m-%d")
                        else:
                            date_vente_str = str(date_vente)[:10]

                        total = float(v[4] or 0)
                        devise = v[5]
                        incoterm = v[6]
                        port_emb = v[7]
                        port_decharg = v[8]
                        termes = v[9]
                        magasin = v[10]
                        facture_validee = v[11]
                        id_magasin = v[12]

                        # Une vente sans facture validée n'est pas analysable
                        if facture_validee is None:
                            continue

                        # IMPORTANT : utiliser date_vente_str et non date_vente[:10]
                        label = (
                            f"Vente N°{id_vente:04d} — {client} | "
                            f"{qte:,.0f} kg | {date_vente_str}"
                        )

                        dict_lots[label] = {
                            "id_vente": id_vente,
                            "client": client,
                            "quantite_vendue": qte,
                            "date_vente": date_vente,
                            "date_vente_str": date_vente_str,
                            "total": total,
                            "devise": devise,
                            "incoterm": incoterm,
                            "port_embarquement": port_emb,
                            "port_dechargement": port_decharg,
                            "termes_paiement": termes,
                            "magasin": magasin,
                            "id_magasin": id_magasin,
                            "facture_validee": facture_validee,
                        }
                else:
                    dict_lots = {}
                    for lot in lots_a_analyser:
                        label = f"Lot {lot[1]} — {lot[3]} | Net: {float(lot[5] or 0):,.0f} kg | Contrat: {lot[2] or 'N/A'}"
                        dict_lots[label] = {
                            "id_achat": lot[0],
                            "num_lot": lot[1],
                            "num_contrat": lot[2],
                            "fournisseur": lot[3],
                            "poids_brut": float(lot[4] or 0),
                            "poids_net": float(lot[5] or 0),
                            "poids_net_paye": float(lot[6] or 0),
                            "nb_sacs": int(lot[7] or 0),
                            "date_reception": lot[8],
                            "numero_br": lot[9] if len(lot) > 9 else None,
                        }

                if not dict_lots:
                    st.warning("Aucun élément éligible après filtrage.")
                else:
                    selection = st.selectbox(
                        "📦 Sélectionnez l'élément à analyser",
                        list(dict_lots.keys()),
                        key="sel_lot_analyse",
                    )
                    infos = dict_lots[selection]

                    if is_export:
                        id_reference = infos["id_vente"]
                        client_fournisseur = infos["client"]
                        reference_contrat = f"INV-{id_reference:04d}"
                        numero_bulletin = f"BA-EXP-{id_reference:04d}"
                        poids_net_base = infos["quantite_vendue"]
                        poids_brut = poids_net_base
                        infos_vente = infos
                    else:
                        id_reference = infos["id_achat"]
                        client_fournisseur = infos["fournisseur"]
                        reference_contrat = infos["num_contrat"]
                        numero_bulletin = infos['numero_br'] if infos.get('numero_br') else f"BR-{infos['num_lot']}"
                        poids_net_base = infos["poids_net"] if infos["poids_net"] > 0 else infos["poids_brut"]
                        poids_brut = infos["poids_brut"]

                    if is_export:
                        date_aff = infos.get('date_vente_str', str(infos['date_vente'])[:10])
                        st.markdown(
                            f"**Vente N°{infos['id_vente']:04d}** &nbsp;|&nbsp; "
                            f"**Client :** {infos['client']} &nbsp;|&nbsp; "
                            f"**Quantité :** {poids_net_base:,.2f} kg &nbsp;|&nbsp; "
                            f"**Date :** {date_aff}"
                        )
                    else:
                        st.markdown(
                            f"**Lot :** `{infos['num_lot']}` &nbsp;|&nbsp; "
                            f"**Fournisseur :** {infos['fournisseur']} &nbsp;|&nbsp; "
                            f"**Contrat :** {infos['num_contrat'] or 'N/A'} &nbsp;|&nbsp; "
                            f"**Poids Net réception :** {poids_net_base:,.2f} kg"
                        )

                    st.markdown("---")
                    st.markdown("### 🔬 Saisie de l'échantillon (calculs en direct)")

                    poids_total = st.number_input(
                        "Poids Total Échantillon (g)",
                        min_value=1.0,
                        value=2000.0,
                        step=10.0,
                        key="an_poids_total",
                    )

                    st.markdown("**1. Tamisage, Fèves Plates & Corps Étrangers**")
                    c1, c2, c3 = st.columns(3)
                    with c1:
                        p_debris = st.number_input("Débris Tamisage (g)", min_value=0.0, value=0.0, step=0.01, key="an_debris")
                        t_debris = (p_debris / poids_total * 100) if poids_total > 0 else 0.0
                        st.caption(f"Taux : **{t_debris:.2f} %**")
                    with c2:
                        p_plates = st.number_input("Fèves Plates (g)", min_value=0.0, value=0.0, step=0.01, key="an_plates")
                        t_plates = (p_plates / poids_total * 100) if poids_total > 0 else 0.0
                        st.caption(f"Taux : **{t_plates:.2f} %**")
                    with c3:
                        p_etrangers = st.number_input("Corps Étrangers (g)", min_value=0.0, value=0.0, step=0.01, key="an_etrangers")
                        t_etrangers = (p_etrangers / poids_total * 100) if poids_total > 0 else 0.0
                        st.caption(f"Taux : **{t_etrangers:.2f} %**")

                    st.markdown("**2. Matière Dérivée du Cacao (MDC)**")
                    mc1, mc2, mc3 = st.columns(3)
                    with mc1:
                        p_crabots = st.number_input("Crabots (g)", min_value=0.0, value=0.0, step=0.01, key="an_crabots")
                        t_crabots = (p_crabots / poids_total * 100) if poids_total > 0 else 0.0
                        st.caption(f"Taux : **{t_crabots:.2f} %**")
                    with mc2:
                        p_brisees = st.number_input("Fèves Brisées (g)", min_value=0.0, value=0.0, step=0.01, key="an_brisees")
                        t_brisees = (p_brisees / poids_total * 100) if poids_total > 0 else 0.0
                        st.caption(f"Taux : **{t_brisees:.2f} %**")
                    with mc3:
                        p_frag = st.number_input("Fragments / Coques (g)", min_value=0.0, value=0.0, step=0.01, key="an_frag")
                        t_frag = (p_frag / poids_total * 100) if poids_total > 0 else 0.0
                        st.caption(f"Taux : **{t_frag:.2f} %**")

                    st_mdc_poids = p_crabots + p_brisees + p_frag
                    st_mdc_taux = (st_mdc_poids / poids_total * 100) if poids_total > 0 else 0.0
                    st.info(f"**Sous-Total MDC :** {st_mdc_poids:.2f} g  |  **{st_mdc_taux:.2f} %**")

                    st.markdown("**3. Humidité & Épreuve à la Coupe**")
                    humidite = st.number_input(
                        "Taux d'Humidité (%)",
                        min_value=0.0, max_value=100.0, value=8.0, step=0.1,
                        key="an_humidite"
                    )

                    st.markdown("**Épreuve à la coupe (3 x 100 fèves) — Saisir les décomptes pour chaque coupe**")
                    defauts = [
                        ("Moisissures", "moisies"),
                        ("Ardoises", "ardoisees"),
                        ("Mitées", "mitees"),
                        ("Germées", "germees"),
                        ("Violettes", "violettes"),
                        ("White spots", "white_spots"),
                    ]
                    valeurs_c = {}
                    moyennes = {}
                    for label, key in defauts:
                        cols = st.columns(3)
                        with cols[0]:
                            c1 = st.number_input(f"{label} C1", min_value=0, max_value=100, value=0, step=1, key=f"an_{key}_c1")
                        with cols[1]:
                            c2 = st.number_input(f"{label} C2", min_value=0, max_value=100, value=0, step=1, key=f"an_{key}_c2")
                        with cols[2]:
                            c3 = st.number_input(f"{label} C3", min_value=0, max_value=100, value=0, step=1, key=f"an_{key}_c3")
                        moyenne = (c1 + c2 + c3) / 3
                        st.caption(f"Moyenne : {moyenne:.1f} %")
                        valeurs_c[f"{key}_c1"] = c1
                        valeurs_c[f"{key}_c2"] = c2
                        valeurs_c[f"{key}_c3"] = c3
                        moyennes[key] = moyenne

                    pct_moisies = moyennes['moisies']
                    pct_ardoisees = moyennes['ardoisees']
                    pct_mitees = moyennes['mitees']
                    pct_germees = moyennes['germees']
                    pct_violettes = moyennes['violettes']
                    pct_white_spots = moyennes['white_spots']

                    st.markdown("**Grainage**")
                    feves_600g = st.number_input(
                        "Nombre de fèves dans 600 g (pour le grainage)",
                        min_value=0, value=0, step=1, key="an_feves_600"
                    )
                    feves_100g = (feves_600g / 6.0) if feves_600g else 0.0
                    st.caption(f"≈ **{feves_100g:.1f}** fèves / 100 g")
                    if feves_100g > 120:
                        st.error("⚠️ GRAINAGE > 120 fèves/100g → REJET AUTOMATIQUE")

                    if is_export:
                        st.markdown("**Compléments Export (organoleptique)**")
                        col_odeur, col_rem = st.columns(2)
                        with col_odeur:
                            contamination_odeur = st.selectbox(
                                "Odeur / Contamination",
                                ["Conforme", "Typique", "Moisi", "Fumé/Hammy", "Autre"],
                                key="an_odeur"
                            )
                        with col_rem:
                            remarques = st.text_input("Remarques", key="an_remarques")
                    else:
                        contamination_odeur = "Conforme"
                        remarques = ""

                    analyste = st.text_input("Nom de l'analyste *", key="an_analyste")

                    deductions = calculer_refractions_avec_coeff(
                        poids_net=poids_net_base,
                        humidite=humidite,
                        taux_debris=t_debris,
                        taux_etrangers=t_etrangers,
                        taux_plates=t_plates,
                        taux_mdc=st_mdc_taux,
                    )
                    ref_humidite = deductions['réfactions_détaillées'].get('humidite', 0.0)
                    ref_debris = deductions['réfactions_détaillées'].get('debris', 0.0)
                    ref_etrangers = deductions['réfactions_détaillées'].get('etrangers', 0.0)
                    ref_plates = deductions['réfactions_détaillées'].get('plates', 0.0)
                    ref_mdc = deductions['réfactions_détaillées'].get('mdc', 0.0)
                    total_ref = deductions['total_réfaction']
                    poids_net_paye = deductions['poids_net_payable']

                    if (humidite > 12.0 or pct_moisies > 12.0 or pct_ardoisees > 12.0 or
                        t_debris > 5.0 or t_etrangers > 5.0 or t_plates > 10.0 or
                        (pct_mitees + pct_germees + t_crabots + t_brisees + t_frag) > 10.0):
                        statut_qualite = "REJETE"
                    elif (humidite > 8.0 or t_debris > 1.5 or t_etrangers > 0.75 or
                        (t_crabots + t_brisees + t_frag) > 3.0):
                        statut_qualite = "REFACTURE"
                    else:
                        statut_qualite = "CONFORME"

                    decision = determiner_statut_qualite(
                        humidite=humidite,
                        taux_debris=t_debris,
                        taux_etrangers=t_etrangers,
                        taux_mdc=st_mdc_taux,
                        moisies=pct_moisies,
                        ardoisees=pct_ardoisees,
                        grainage=feves_100g,
                        contamination=contamination_odeur,
                    )
                    statut_qualite = decision["statut"]

                    st.markdown("---")
                    st.subheader("⚖️ Résultats & Réfactions (temps réel)")
                    col_r1, col_r2, col_r3 = st.columns(3)
                    col_r1.metric("Poids Net Base", f"{poids_net_base:,.2f} kg")
                    col_r2.metric("Total Réfactions", f"- {total_ref:,.2f} kg")
                    col_r3.metric("POIDS NET PAYABLE", f"{poids_net_paye:,.2f} kg", delta=statut_qualite)
                    # ============================================================
                    # 🔧 AJUSTEMENT MANUEL DU POIDS NET PAYABLE (négociation gré à gré)
                    # ============================================================
                    st.markdown("---")
                    st.markdown("### ✍️ Ajustement manuel du Poids Net Payable")
                    st.caption(
                        "Si un accord a été trouvé avec le cabinet d'expertise ou le fournisseur "
                        "en dehors du barème automatique, saisissez ici le poids net payable retenu."
                    )
                    
                    col_auto, col_manu = st.columns(2)
                    
                    with col_auto:
                        st.metric(
                            "Poids Net Payable (calcul auto)",
                            f"{poids_net_paye:,.2f} kg",
                            delta=f"{total_ref:,.2f} kg de réfaction"
                        )
                    
                    with col_manu:
                        poids_net_paye_ajuste = st.number_input(
                            "Poids Net Payable retenu après négociation (kg) *",
                            min_value=0.0,
                            max_value=float(poids_net_base),
                            value=float(poids_net_paye),
                            step=10.0,
                            key="an_poids_net_paye_ajuste",
                            help="Valeur par défaut = calcul automatique. Modifiez-la si un accord amiable a été trouvé."
                        )
                    
                    # Recalcul du total de réfaction en fonction de l'ajustement
                    total_ref_ajuste = poids_net_base - poids_net_paye_ajuste
                    ecart_negociation = poids_net_paye_ajuste - poids_net_paye
                    
                    if abs(ecart_negociation) > 0.01:
                        st.warning(
                            f"⚠️ Écart avec le calcul automatique : **{ecart_negociation:+,.2f} kg** "
                            f"(réfaction totale retenue : {total_ref_ajuste:,.2f} kg au lieu de {total_ref:,.2f} kg)"
                        )
                    
                    # Motif de l'ajustement (obligatoire si écart)
                    motif_ajustement = ""
                    if abs(ecart_negociation) > 0.01:
                        motif_ajustement = st.text_area(
                            "📝 Motif de l'ajustement (négociation, accord amiable, expertise contradictoire...) *",
                            key="an_motif_ajustement",
                            height=70,
                            placeholder="Ex: Accord avec SGS sur réfaction forfaitaire de 1.5% suite à expertise contradictoire du 15/01/2026."
                        )
                        if not motif_ajustement.strip():
                            st.info("💡 Le motif est obligatoire pour valider un ajustement manuel.")
                    
                    # On remplace les variables utilisées plus bas
                    poids_net_paye_final = poids_net_paye_ajuste
                    total_ref_final = total_ref_ajuste

                    with st.expander("📋 Détail des réfactions appliquées"):
                        st.write("**Déductions :**")
                        for label, val in deductions['réfactions_détaillées'].items():
                            if val > 0:
                                st.write(f"- {label} : {val:,.2f} kg")
                        if total_ref == 0:
                            st.write("Aucune réfaction appliquée.")
                        st.write(f"**Total :** {total_ref:,.2f} kg")
                        st.write(f"**Poids net payable :** {poids_net_paye:,.2f} kg")

                    st.markdown("---")
                    if st.button(
                        "💾 Valider l'Analyse et Générer le Bulletin",
                        type="primary",
                        use_container_width=True,
                        key="btn_valider_analyse",
                    ):
                        if not analyste or not analyste.strip():
                            st.error("❌ Le nom de l'analyste est obligatoire.")
                        elif poids_total <= 0:
                            st.error("❌ Poids d'échantillon invalide.")
                        else:
                            try:
                                with conn.cursor() as cur:
                                    if is_export:
                                        data_analyse = {
                                            "id_vente": infos["id_vente"],
                                            "id_achat": None,
                                            "numero_br": numero_bulletin,
                                            "contrat_no": f"INV-{infos['id_vente']:04d}",
                                            "origine_ex": infos["client"],
                                            "vendeur": infos["client"],
                                            "poids_total_echantillon": poids_total,
                                            "poids_debris_tamisage": p_debris,
                                            "taux_debris_tamisage": t_debris,
                                            "poids_feves_plates": p_plates,
                                            "taux_feves_plates": t_plates,
                                            "poids_corps_etrangers": p_etrangers,
                                            "taux_corps_etrangers": t_etrangers,
                                            "poids_crabots": p_crabots,
                                            "taux_crabots": t_crabots,
                                            "poids_feves_brisees": p_brisees,
                                            "taux_feves_brisees": t_brisees,
                                            "poids_fragments_coques": p_frag,
                                            "taux_fragments_coques": t_frag,
                                            "poids_sous_total_mdc": st_mdc_poids,
                                            "taux_sous_total_mdc": st_mdc_taux,
                                            "taux_humidite": humidite,
                                            "feves_moisies_pct": pct_moisies,
                                            "feves_ardoisees_pct": pct_ardoisees,
                                            "feves_mitees_pct": pct_mitees,
                                            "feves_germees_pct": pct_germees,
                                            "feves_violettes_pct": pct_violettes,
                                            "white_spots_pct": pct_white_spots,
                                            "contamination_odeur": contamination_odeur,
                                            "remarques": remarques,
                                            "analyste": analyste.strip(),
                                            "statut_qualite": statut_qualite,
                                            "feves_moisies_c1": valeurs_c['moisies_c1'],
                                            "feves_moisies_c2": valeurs_c['moisies_c2'],
                                            "feves_moisies_c3": valeurs_c['moisies_c3'],
                                            "feves_ardoisees_c1": valeurs_c['ardoisees_c1'],
                                            "feves_ardoisees_c2": valeurs_c['ardoisees_c2'],
                                            "feves_ardoisees_c3": valeurs_c['ardoisees_c3'],
                                            "feves_mitees_c1": valeurs_c['mitees_c1'],
                                            "feves_mitees_c2": valeurs_c['mitees_c2'],
                                            "feves_mitees_c3": valeurs_c['mitees_c3'],
                                            "feves_germees_c1": valeurs_c['germees_c1'],
                                            "feves_germees_c2": valeurs_c['germees_c2'],
                                            "feves_germees_c3": valeurs_c['germees_c3'],
                                            "feves_violettes_c1": valeurs_c['violettes_c1'],
                                            "feves_violettes_c2": valeurs_c['violettes_c2'],
                                            "feves_violettes_c3": valeurs_c['violettes_c3'],
                                            "white_spots_c1": valeurs_c['white_spots_c1'],
                                            "white_spots_c2": valeurs_c['white_spots_c2'],
                                            "white_spots_c3": valeurs_c['white_spots_c3'],
                                            "feves_dans_600g": feves_600g,
                                            "feves_pour_100g": feves_100g,
                                            "type_analyse": 'Export'
                                        }
                                        insert_dict(cur, "analyses_qualite", data_analyse)
                                    else:
                                        data_analyse = {
                                            "id_achat": infos["id_achat"],
                                            "id_vente": None,
                                            "numero_br": numero_bulletin,
                                            "contrat_no": infos["num_contrat"],
                                            "origine_ex": infos["fournisseur"],
                                            "vendeur": infos["fournisseur"],
                                            "poids_total_echantillon": poids_total,
                                            "poids_debris_tamisage": p_debris,
                                            "taux_debris_tamisage": t_debris,
                                            "poids_feves_plates": p_plates,
                                            "taux_feves_plates": t_plates,
                                            "poids_corps_etrangers": p_etrangers,
                                            "taux_corps_etrangers": t_etrangers,
                                            "poids_crabots": p_crabots,
                                            "taux_crabots": t_crabots,
                                            "poids_feves_brisees": p_brisees,
                                            "taux_feves_brisees": t_brisees,
                                            "poids_fragments_coques": p_frag,
                                            "taux_fragments_coques": t_frag,
                                            "poids_sous_total_mdc": st_mdc_poids,
                                            "taux_sous_total_mdc": st_mdc_taux,
                                            "taux_humidite": humidite,
                                            "feves_moisies_pct": pct_moisies,
                                            "feves_ardoisees_pct": pct_ardoisees,
                                            "feves_mitees_pct": pct_mitees,
                                            "feves_germees_pct": pct_germees,
                                            "feves_violettes_pct": pct_violettes,
                                            "white_spots_pct": pct_white_spots,
                                            "contamination_odeur": contamination_odeur,
                                            "remarques": remarques,
                                            "analyste": analyste.strip(),
                                            "statut_qualite": statut_qualite,
                                            "feves_moisies_c1": valeurs_c['moisies_c1'],
                                            "feves_moisies_c2": valeurs_c['moisies_c2'],
                                            "feves_moisies_c3": valeurs_c['moisies_c3'],
                                            "feves_ardoisees_c1": valeurs_c['ardoisees_c1'],
                                            "feves_ardoisees_c2": valeurs_c['ardoisees_c2'],
                                            "feves_ardoisees_c3": valeurs_c['ardoisees_c3'],
                                            "feves_mitees_c1": valeurs_c['mitees_c1'],
                                            "feves_mitees_c2": valeurs_c['mitees_c2'],
                                            "feves_mitees_c3": valeurs_c['mitees_c3'],
                                            "feves_germees_c1": valeurs_c['germees_c1'],
                                            "feves_germees_c2": valeurs_c['germees_c2'],
                                            "feves_germees_c3": valeurs_c['germees_c3'],
                                            "feves_violettes_c1": valeurs_c['violettes_c1'],
                                            "feves_violettes_c2": valeurs_c['violettes_c2'],
                                            "feves_violettes_c3": valeurs_c['violettes_c3'],
                                            "white_spots_c1": valeurs_c['white_spots_c1'],
                                            "white_spots_c2": valeurs_c['white_spots_c2'],
                                            "white_spots_c3": valeurs_c['white_spots_c3'],
                                            "feves_dans_600g": feves_600g,
                                            "feves_pour_100g": feves_100g,
                                            "type_analyse": 'TV'
                                        }
                                        insert_dict(cur, "analyses_qualite", data_analyse)
                                        # Mise à jour de l'achat et du stock
                                        if abs(ecart_negociation) > 0.01 and not motif_ajustement.strip():
                                            st.error("❌ Veuillez renseigner le motif de l'ajustement manuel.")
                                            st.stop()
                                        
                                        cur.execute("""
                                            UPDATE achats
                                            SET poids_net_paye = %s,
                                                quantite_kg = %s,
                                                deductions = %s,
                                                libelle_deductions = %s
                                            WHERE id = %s
                                        """, (
                                            poids_net_paye_final, 
                                            poids_net_paye_final, 
                                            total_ref_final,
                                            f"Ajustement manuel analyse : {motif_ajustement.strip()}" if ecart_negociation > 0.01 else "Réfaction calcul auto",
                                            infos["id_achat"]
                                        ))
                                        
                                        cur.execute("""
                                            UPDATE stock
                                            SET refaction = %s
                                            WHERE id_achat = %s
                                        """, (total_ref_final, infos["id_achat"]))

                                    conn.commit()

                                nom_fichier = f"Bulletin_{'Export' if is_export else 'TV'}_{numero_bulletin}.pdf"
                                try:
                                    data_analyse.update({
                                        "numero_lot": infos.get("num_lot") if not is_export else None,
                                        "poids_brut_receptionne": poids_brut,
                                        "poids_net_reception": poids_net_base,
                                        "fournisseur": infos["fournisseur"] if not is_export else infos.get("FRIENDS CAMEROON COMM0DITIES"),
                                        "poids_total": poids_total,
                                        "p_debris": p_debris, "t_debris": t_debris,
                                        "p_plates": p_plates, "t_plates": t_plates,
                                        "p_etrangers": p_etrangers, "t_etrangers": t_etrangers,
                                        "p_crabots": p_crabots, "t_crabots": t_crabots,
                                        "p_brisees": p_brisees, "t_brisees": t_brisees,
                                        "p_frag": p_frag, "t_frag": t_frag,
                                        "st_mdc_poids": st_mdc_poids, "st_mdc_taux": st_mdc_taux,
                                        "humidite": humidite,
                                        "pct_moisies": pct_moisies, "pct_ardoisees": pct_ardoisees,
                                        "pct_mitees": pct_mitees, "pct_germees": pct_germees,
                                        "pct_violettes": pct_violettes, "pct_white_spots": pct_white_spots,
                                        "type_bulletin": type_bulletin,
                                        "ref_humidite": ref_humidite, "ref_debris": ref_debris,
                                        "ref_etrangers": ref_etrangers, "ref_plates": ref_plates,
                                        "ref_mdc": ref_mdc, "total_ref": total_ref_final,
                                        "poids_net_paye": poids_net_paye_final,
                                        "coeff_applique": deductions.get('coeff_applique', 0.0),
                                        "plafond_applique": deductions.get('plafond_applique', 0),
                                        "plafond_pourcentage": deductions.get('plafond_pourcentage', 0.0),
                                    })

                                    # 🔧 Alias pour compatibilité avec generer_bulletin_analyse_cacao_pdf
                                    data_analyse.update({
                                        "moisies_c1":   valeurs_c['moisies_c1'],
                                        "moisies_c2":   valeurs_c['moisies_c2'],
                                        "moisies_c3":   valeurs_c['moisies_c3'],
                                        "ardoisees_c1": valeurs_c['ardoisees_c1'],
                                        "ardoisees_c2": valeurs_c['ardoisees_c2'],
                                        "ardoisees_c3": valeurs_c['ardoisees_c3'],
                                        "mitees_c1":    valeurs_c['mitees_c1'],
                                        "mitees_c2":    valeurs_c['mitees_c2'],
                                        "mitees_c3":    valeurs_c['mitees_c3'],
                                        "germees_c1":   valeurs_c['germees_c1'],
                                        "germees_c2":   valeurs_c['germees_c2'],
                                        "germees_c3":   valeurs_c['germees_c3'],
                                        "violettes_c1": valeurs_c['violettes_c1'],
                                        "violettes_c2": valeurs_c['violettes_c2'],
                                        "violettes_c3": valeurs_c['violettes_c3'],
                                        # white_spots déjà aligné
                                    
                                        # Moyennes (au cas où le PDF utilise ce format)
                                        "moisies_pct":   pct_moisies,
                                        "ardoisees_pct": pct_ardoisees,
                                        "mitees_pct":    pct_mitees,
                                        "germees_pct":   pct_germees,
                                        "violettes_pct": pct_violettes,
                                    })
                                    resultat_pdf = generer_bulletin_analyse_cacao_pdf(data_analyse, nom_fichier)
                                    if isinstance(resultat_pdf, tuple):
                                        pdf_path, pdf_bytes = resultat_pdf
                                    else:
                                        pdf_path = resultat_pdf
                                        pdf_bytes = None
                                    if pdf_bytes is None or len(pdf_bytes) == 0:
                                        st.warning("⚠️ Analyse enregistrée, mais le PDF du bulletin n'a pas été généré correctement.")
                                        logging.error(f"PDF analyse vide pour {numero_bulletin}. Résultat fonction : {type(resultat_pdf)}")
                                    else:
                                        st.session_state.analyse_pdf_bytes = pdf_bytes
                                        st.session_state.analyse_pdf_name = nom_fichier
                                        st.session_state.analyse_last_ref = numero_bulletin
                                        st.success(f"📄 Bulletin {numero_bulletin} généré avec succès.")
                                        st.download_button(
                                            label="📥 Télécharger le Bulletin d'Analyse (PDF)",
                                            data=pdf_bytes,
                                            file_name=nom_fichier,
                                            mime="application/pdf",
                                            use_container_width=True,
                                            type="primary",
                                            key=f"download_bulletin_analyse_{numero_bulletin}"
                                        )
                                except Exception as pdf_error:
                                    logging.exception(f"Erreur génération PDF analyse {numero_bulletin}: {pdf_error}")
                                    st.warning(f"⚠️ Analyse enregistrée, mais impossible de générer le bulletin PDF : {pdf_error}")

                                log_action(f"Analyse {type_bulletin} validée — Réf {numero_bulletin} — Net payable {poids_net_paye:.2f} kg — {statut_qualite}")
                                st.toast(f"✅ Analyse enregistrée — Net payable {poids_net_paye:,.2f} kg", icon="🧪")

                            except Exception as e:
                                conn.rollback()
                                st.error(f"❌ Erreur lors de l'enregistrement : {e}")
                                logging.error(f"Erreur analyse qualité: {e}")

                    somme_defauts = (t_debris + t_plates + t_etrangers + t_crabots + t_brisees + t_frag +
                                    pct_moisies + pct_ardoisees + pct_mitees + pct_germees)
                    if somme_defauts > 100.0:
                        st.error(f"❌ La somme des taux de défauts ({somme_defauts:.2f}%) dépasse 100%. Veuillez vérifier vos saisies.")
                        st.stop()

        with sub_hist:
            st.markdown("#### 📚 Analyses déjà enregistrées")
            try:
                df_hist = get_dataframe_from_query("""
                    SELECT
                        aq.id,
                        aq.type_analyse AS "Type",
                        aq.numero_br AS "N° Bulletin",
                        COALESCE(ach.numero_de_lot, 'VENTE-' || LPAD(aq.id_vente::text, 4, '0')) AS "Lot/Vente",
                        aq.contrat_no AS "Contrat/Facture",
                        aq.origine_ex AS "Fournisseur/Client",
                        aq.taux_debris_tamisage AS "Débris %",
                        aq.taux_feves_plates AS "Plates %",
                        aq.taux_feves_brisees AS "Brisées %",
                        aq.taux_fragments_coques AS "Fragments %",
                        aq.taux_humidite AS "Humidité %",
                        aq.feves_moisies_pct AS "Moisies %",
                        aq.feves_ardoisees_pct AS "Ardoisées %",
                        aq.taux_corps_etrangers AS "Corps Étr. %",
                        aq.feves_mitees_pct AS "Mitées %",
                        aq.feves_germees_pct AS "Germées %",
                        aq.feves_violettes_pct AS "Violettes %",
                        aq.white_spots_pct AS "White Spots %",
                        aq.statut_qualite AS "Statut",
                        aq.analyste AS "Analyste",
                        aq.date_analyse AS "Date Analyse"
                    FROM analyses_qualite aq
                    LEFT JOIN achats ach ON aq.id_achat = ach.id
                    ORDER BY aq.id DESC
                    LIMIT 100
                """)
                if df_hist.empty:
                    st.info("Aucune analyse enregistrée pour le moment.")
                else:
                    st.dataframe(df_hist, use_container_width=True, hide_index=True)
            except Exception as e:
                st.error(f"Impossible de charger l'historique : {e}")
                
elif choix == "👑 Espace Direction":
    # --- En-tête premium ---
    st.markdown(
        """
        <div style="
            background: linear-gradient(135deg, #1e1b4b, #0f172a);
            border-radius: 16px;
            padding: 26px 30px;
            margin-bottom: 20px;
            border: 1px solid #312e81;
        ">
            <div style="font-size: 26px; font-weight: 800; color: #f8fafc;">
                👑 Espace Direction
            </div>
            <div style="font-size: 14px; color: #a5b4fc; margin-top: 2px;">
                Validation & cachets officiels
            </div>
            <div style="font-size: 13px; color: #94a3b8; margin-top: 8px;">
                Gestion centralisée des signatures électroniques et validation des actes officiels de l'entreprise.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # --- RÉCUPÉRATION DYNAMIQUE DES RÔLES ENREGISTRÉS ---
    try:
        roles_existants = [row[0] for row in fetch_all("SELECT DISTINCT role_signataire FROM cachets_direction ORDER BY role_signataire")]
    except Exception as e:
        st.warning(f"Impossible de charger les rôles : {e}")
        roles_existants = []

    if not roles_existants:
        roles_existants = ["DG", "DGD", "DAF", "DRH", "DSI"]

    tab_valide, tab_archives, tab_cachets, tab_verif = st.tabs([
        "⏳ À valider",
        "📚 Historique",
        "🖋️ Cachets officiels",
        "🔐 Authenticité"
    ])

    # =========================================================================
    # ONGLET 1 : DOCUMENTS EN ATTENTE DE VALIDATION
    # =========================================================================
    with tab_valide:
        try:
            df_attente = get_dataframe_from_query("""
                SELECT id, type_doc, reference, montant, demandeur, description, date_creation 
                FROM documents_generes 
                WHERE statut = 'EN_ATTENTE' 
                ORDER BY date_creation DESC
            """)
        except Exception as e:
            st.error(f"❌ Erreur de lecture de la base de données : {e}")
            df_attente = pd.DataFrame()

        if df_attente.empty:
            st.markdown(
                """
                <div style="
                    background: linear-gradient(135deg, #052e16, #0f172a);
                    border: 1px solid #166534;
                    border-radius: 14px;
                    padding: 24px;
                    text-align: center;
                ">
                    <div style="font-size: 32px;">🎉</div>
                    <div style="font-size: 15px; color: #86efac; font-weight: 600; margin-top: 6px;">
                        Aucun document en attente
                    </div>
                    <div style="font-size: 13px; color: #94a3b8; margin-top: 2px;">
                        La corbeille de validation est parfaitement à jour.
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )
        else:
            col_kpi1, col_kpi2 = st.columns([1, 3])
            with col_kpi1:
                st.markdown(
                    f"""
                    <div style="
                        background: linear-gradient(135deg, #451a03, #0f172a);
                        border: 1px solid #92400e;
                        border-radius: 14px;
                        padding: 18px;
                        text-align: center;
                    ">
                        <div style="font-size: 28px; font-weight: 800; color: #fbbf24;">{len(df_attente)}</div>
                        <div style="font-size: 12px; color: #fcd34d; margin-top: 2px;">Document(s) à valider</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
            st.markdown("<br>", unsafe_allow_html=True)

            type_traduit_map = {
                'contrat': ('📜', 'Contrat'),
                'bon_paiement': ('📄', 'Bon de Paiement'),
                'bon_caisse': ('💵', 'Bon de Caisse (Acompte)'),
                'engagement_dette': ('📝', 'Engagement de Dette'),
                'facture_vente': ('🧾', 'Facture de Vente'),
                'reglement_dette': ('💳', 'Règlement de Dette'),
                'contrat_transport': ('🚛', 'Contrat Transport')
            }

            for row in df_attente.to_dict('records'):
                doc_type = row['type_doc']
                doc_ref = row['reference']
                icone, libelle = type_traduit_map.get(row['type_doc'], ('📌', row['type_doc'].upper()))
                montant_affiche = f"{row['montant']:,.0f}" if pd.notnull(row['montant']) else "0"
                titre_carte = f"{icone} {libelle} — Réf: {row['reference']} · {montant_affiche} FCFA"

                with st.expander(titre_carte, expanded=False):
                    with st.container(border=True):

                        # -----------------------------------------------------
                        # 1. PRÉ-GÉNÉRATION DU PDF (Aperçu corrigé)
                        # -----------------------------------------------------
                        pdf_bytes = None
                        doc_type = row['type_doc']
                        doc_ref = row['reference']

                        try:
                            import re # On s'assure que 're' est importé
                            
                            # CAS 1 : CONTRAT
                            if doc_type == 'contrat':
                                row_contrat = fetch_one("""
                                    SELECT 
                                        c.*,
                                        f.nom AS fournisseur,
                                        f.telephone, f.ville, f.adresse, 
                                        f.Rccm AS rccm, f.NUI AS nui, f.numero_de_compte AS compte
                                    FROM contrats c
                                    LEFT JOIN fournisseurs f ON c.id_fournisseur = f.id
                                    WHERE c.numero_contrat = %s
                                """, (doc_ref,))
                                if row_contrat:
                                    df_contrat = get_dataframe_from_query("""
                                        SELECT 
                                            c.*,
                                            f.nom AS fournisseur,
                                            f.telephone, f.ville, f.adresse, 
                                            f.Rccm AS rccm, f.NUI AS nui, f.numero_de_compte AS compte
                                        FROM contrats c
                                        LEFT JOIN fournisseurs f ON c.id_fournisseur = f.id
                                        WHERE c.numero_contrat = %s
                                    """, (doc_ref,))
                                    if not df_contrat.empty:
                                        data_contrat = df_contrat.iloc[0].to_dict()
                                        data_contrat["num"] = data_contrat.get("numero_contrat", doc_ref)
                                        data_contrat["qte"] = data_contrat.get("quantite_prevue", data_contrat.get("quantite", 0))
                                        data_contrat["pu"] = data_contrat.get("prix_unitaire", 0)
                                        data_contrat["delai"] = data_contrat.get("delai_livraison", "N/A")
                                        data_contrat["lieu"] = data_contrat.get("lieu_livraison", "N/A")
                                        data_contrat["date"] = datetime.now().strftime("%d/%m/%Y")
                                        data_contrat["date_signature"] = "En attente de validation"
                                        data_contrat["signataire"] = "Direction (Non signé)"
                                        res = generer_contrat_pdf(data_contrat)
                                        pdf_bytes = res[1] if isinstance(res, tuple) else res

                            # CAS 2 : BON DE CAISSE / PAIEMENT / ACOMPTE / ENGAGEMENT DETTE
                            elif doc_type in ['bon_caisse', 'bon_paiement', 'acompte', 'engagement_dette', 'reglement_dette']:
                                
                                # 🆕 CAS SPÉCIAL : BON DE PAIEMENT POUR PRÉFINANCEMENT
                                if doc_ref.startswith("PAY-PREF-"):
                                    ref_pref = doc_ref.replace("PAY-", "")
                                    pref_data = fetch_one("""
                                        SELECT pf.id, f.nom, pf.montant_accorde, pf.numero_contrat, pf.observations,
                                               c.quantite_prevue, c.prix_unitaire
                                        FROM prefinancements_fournisseurs pf
                                        JOIN fournisseurs f ON pf.id_fournisseur = f.id
                                        LEFT JOIN contrats c ON pf.numero_contrat = c.numero_contrat
                                        WHERE pf.reference = %s
                                    """, (ref_pref,))
                                    
                                    if pref_data:
                                        # On calcule la valeur du contrat pour l'affichage
                                        qte_contrat = float(pref_data[5] or 0)
                                        pu_contrat = float(pref_data[6] or 0)
                                        valeur_contrat = qte_contrat * pu_contrat
                                        
                                        data_p = {
                                            "num_paiement": doc_ref,
                                            "date": datetime.now().strftime('%d/%m/%Y'),
                                            "fournisseur": pref_data[1],
                                            "num_lot": "N/A - PREFINANCEMENT",
                                            "num_contrat": pref_data[3] or "Avance Générale",
                                            "quantite_kg": qte_contrat,   # Récupéré du contrat
                                            "prix_unitaire": pu_contrat,  # Récupéré du contrat
                                            "total": float(pref_data[2]), # Montant du préfinancement
                                            "poids_net": qte_contrat,     # Récupéré du contrat
                                            "deductions": 0.0,
                                            "libelle_deductions": "Aucune",
                                            "versement": float(pref_data[2]),
                                            "reste": 0.0,
                                            "mode_reglement": "Virement bancaire",
                                            "observations": pref_data[4] or "",
                                            "code_verification": "APERCU-TEMP", 
                                            "code_verif": "APERCU-TEMP"
                                        }
                                        res = generer_bon_paiement_pdf(data_p, type_document='bon_paiement')
                                        pdf_bytes = res[1] if isinstance(res, tuple) else res
                                # CAS NORMAL : ACHAT CLASSIQUE
                                else:
                                    match = re.search(r'PAY-(\d+)-', doc_ref)
                                    if match:
                                        id_achat = int(match.group(1))
                                        achat_row = fetch_one("""
                                            SELECT a.id, a.date, f.nom AS fournisseur, 
                                                a.numero_de_lot AS num_lot, a.quantite_kg, 
                                                a.prix_unitaire, a.total, 
                                                a.montant_avance AS versement, 
                                                (a.total - a.montant_avance) AS reste, 
                                                a.statut, a.numero_contrat, 
                                                a.poids_brut, a.poids_net, 
                                                f.numero_de_compte AS compte,
                                                a.deductions, a.libelle_deductions
                                            FROM achats a
                                            LEFT JOIN fournisseurs f ON a.id_fournisseur = f.id
                                            WHERE a.id = %s
                                        """, (id_achat,))

                                        if achat_row:
                                            data_p = {
                                                "id": achat_row[0],
                                                "date": achat_row[1],
                                                "fournisseur": achat_row[2],
                                                "num_lot": achat_row[3],
                                                "quantite_kg": achat_row[4],
                                                "prix_unitaire": achat_row[5],
                                                "total": achat_row[6],
                                                "versement": achat_row[7],
                                                "reste": achat_row[8],
                                                "statut": achat_row[9],
                                                "num_contrat": achat_row[10],
                                                "poids_brut": achat_row[11],
                                                "poids_net": achat_row[12],
                                                "compte": achat_row[13],
                                                "deductions": achat_row[14],
                                                "libelle_deductions": achat_row[15]
                                            }
                                            if 'code_verification' in row:
                                                data_p['code_verification'] = row['code_verification']
                                            res = generer_bon_paiement_pdf(data_p, type_document=doc_type)
                                            pdf_bytes = res[1] if isinstance(res, tuple) else res

                            elif doc_type == 'contrat_transport':
                                data_pdf, lignes_pdf, _sig = charger_contrat_transport(doc_ref)
                                if data_pdf:
                                    pdf_bytes = generer_contrat_transport_pdf(
                                        data_pdf, lignes_pdf, cachet_blob=None
                                    )
                                    
                            # CAS 3 : FACTURE DE VENTE
                            elif doc_type == 'facture_vente':
                                match = re.search(r"INV-(\d+)", doc_ref)
                                if match:
                                    id_vente = int(match.group(1))
                                    row_vente = fetch_one("""
                                        SELECT v.id, v.date_vente, c.nom, c.email, c.pays, c.nui, 
                                               v.quantite_kg, v.prix_unitaire, v.total, v.devise,
                                               v.incoterm, v.port_embarquement, v.port_dechargement, v.termes_paiement
                                        FROM ventes v
                                        JOIN clients c ON v.id_client = c.id
                                        WHERE v.id = %s
                                    """, (id_vente,))
                                    if row_vente:
                                        df_vente = get_dataframe_from_query("""
                                            SELECT v.id, v.date_vente, c.nom, c.email, c.pays, c.nui, 
                                                   v.quantite_kg, v.prix_unitaire, v.total, v.devise,
                                                   v.incoterm, v.port_embarquement, v.port_dechargement, v.termes_paiement
                                            FROM ventes v
                                            JOIN clients c ON v.id_client = c.id
                                            WHERE v.id = %s
                                        """, (id_vente,))
                                        if not df_vente.empty:
                                            data_vente = df_vente.iloc[0].to_dict()
                                            client_info = {
                                                "nom": data_vente['nom'],
                                                "email": data_vente['email'],
                                                "pays": data_vente['pays'],
                                                "nui": data_vente['nui']
                                            }
                                            nom_fichier = generer_pdf_international(
                                                id_doc=data_vente['id'],
                                                date_str=data_vente['date_vente'].strftime('%Y-%m-%d'),
                                                client=client_info,
                                                qte=data_vente['quantite_kg'],
                                                pu=data_vente['prix_unitaire'],
                                                total=data_vente['total'],
                                                devise=data_vente['devise'],
                                                incoterm=data_vente['incoterm'],
                                                port_depart=data_vente['port_embarquement'],
                                                port_arrivee=data_vente['port_dechargement'] or "",
                                                condition_paiement=data_vente['termes_paiement'],
                                                banque_nom="", banque_swift="", banque_iban="",
                                                cachet_blob=None
                                            )
                                            if nom_fichier and os.path.exists(nom_fichier):
                                                with open(nom_fichier, "rb") as f:
                                                    pdf_bytes = f.read()
                                                os.remove(nom_fichier)

                        except Exception as e:
                            st.error(f"❌ Erreur lors de la préparation du document : {e}")

                        # -----------------------------------------------------
                        # 2. INFORMATIONS & BOUTONS D'ACTION
                        # -----------------------------------------------------
                        c_info, c_action = st.columns([3, 2])

                        with c_info:
                            st.markdown(
                                f"""
                                <div style="
                                    background: #1e293b;
                                    border-radius: 10px;
                                    padding: 14px 16px;
                                    border: 1px solid #334155;
                                ">
                                    <div style="font-size: 13px; color: #94a3b8; margin-bottom: 8px;">
                                        👤 <b style="color:#e2e8f0;">Émis par :</b> {row['demandeur']}
                                    </div>
                                    <div style="font-size: 13px; color: #94a3b8; margin-bottom: 8px;">
                                        📅 <b style="color:#e2e8f0;">Date de demande :</b> {row['date_creation']}
                                    </div>
                                    <div style="font-size: 13px; color: #94a3b8;">
                                        📝 <b style="color:#e2e8f0;">Objet :</b> {row['description']}
                                    </div>
                                </div>
                                """,
                                unsafe_allow_html=True
                            )

                        with c_action:
                            st.markdown("**🖋️ Validation Direction**")

                            role_signataire = st.selectbox(
                                "Apposer le cachet de :",
                                roles_existants,
                                key=f"role_{row['id']}"
                            )
                            
                            motif_rejet = st.text_area(
                                    "Motif du rejet (si rejet)",
                                    placeholder="Précisez la raison du rejet...",
                                    key=f"motif_{row['id']}",
                                    help="Ce champ est facultatif si vous validez, mais obligatoire pour rejeter."
                                )
                            
                            col_b1, col_b2 = st.columns(2)

                            with col_b1:
                                if st.button("✅ Valider", key=f"btn_sign_{row['id']}", type="primary", use_container_width=True):
                                    try:
                                        # 1. Récupération du cachet
                                        cachet_blob = None
                                        if role_signataire:
                                            res_cachet = fetch_one(
                                                "SELECT fichier_cachet FROM cachets_direction WHERE role_signataire = %s",
                                                (role_signataire,)
                                            )
                                            if res_cachet:
                                                cachet_blob = res_cachet[0]  # bytes

                                        code_verif = generer_code_verification()
                                        pdf_bytes = None
                                        doc_type = row['type_doc']
                                        doc_ref = row['reference']

                                        # =====================================================
                                        # 2. TOUJOURS régénérer le PDF avec le cachet
                                        # =====================================================
                                        if doc_type == 'contrat':
                                            df_contrat = get_dataframe_from_query("""
                                                SELECT c.*, f.nom AS fournisseur, f.telephone, f.ville, f.adresse,
                                                       f.Rccm, f.NUI, f.numero_de_compte
                                                FROM contrats c
                                                LEFT JOIN fournisseurs f ON c.id_fournisseur = f.id
                                                WHERE c.numero_contrat = %s
                                            """, (doc_ref,))
                                            if not df_contrat.empty:
                                                data_contrat = df_contrat.iloc[0].to_dict()
                                                data_contrat["num"] = data_contrat.get("numero_contrat", doc_ref)
                                                data_contrat["qte"] = data_contrat.get("quantite_prevue", data_contrat.get("quantite", 0))
                                                data_contrat["pu"] = data_contrat.get("prix_unitaire", 0)
                                                data_contrat["delai"] = data_contrat.get("delai_livraison", "N/A")
                                                data_contrat["lieu"] = data_contrat.get("lieu_livraison", "N/A")
                                                data_contrat["date"] = datetime.now().strftime("%d/%m/%Y")
                                                data_contrat["date_signature"] = datetime.now().strftime("%d/%m/%Y à %H:%M")
                                                data_contrat["signataire"] = role_signataire
                                                res = generer_contrat_pdf(data_contrat, cachet_blob=cachet_blob)
                                                pdf_bytes = res[1] if isinstance(res, tuple) else res
                                                
                                        elif doc_type == "contrat_transport":
                                            data_pdf, lignes_pdf, _ = charger_contrat_transport(doc_ref)
                                        
                                            if not data_pdf:
                                                raise ValueError(
                                                    f"Contrat de transport introuvable : {doc_ref}"
                                                )
                                        
                                            pdf_bytes = generer_contrat_transport_pdf(
                                                data_pdf,
                                                lignes_pdf,
                                                cachet_blob=cachet_blob
                                            )
                                        
                                            if not pdf_bytes:
                                                raise ValueError(
                                                    f"Le PDF du contrat {doc_ref} n'a pas été généré."
                                                )

                                        elif doc_type in ['bon_caisse', 'bon_paiement', 'engagement_dette', 'acompte']:
                                            
                                            # 🆕 GESTION PRE-FINANCEMENT LORS DE LA VALIDATION
                                            if doc_ref.startswith("PAY-PREF-"):
                                                ref_pref = doc_ref.replace("PAY-", "")
                                                
                                                # ✅ On ajoute la jointure avec la table 'contrats' pour récupérer 'quantite_prevue' et 'prix_unitaire'
                                                pref_data = fetch_one("""
                                                    SELECT pf.id, f.nom, pf.montant_accorde, pf.numero_contrat, pf.observations,
                                                           c.quantite_prevue, c.prix_unitaire, f.numero_de_compte AS compte
                                                    FROM prefinancements_fournisseurs pf
                                                    JOIN fournisseurs f ON pf.id_fournisseur = f.id
                                                    LEFT JOIN contrats c ON pf.numero_contrat = c.numero_contrat
                                                    WHERE pf.reference = %s
                                                """, (ref_pref,))
                                                
                                                if pref_data:
                                                    data_p = {
                                                        "num_paiement": doc_ref,
                                                        "date": datetime.now().strftime('%d/%m/%Y'),
                                                        "fournisseur": pref_data[1],
                                                        "num_lot": "N/A (Préfinancement)",
                                                        "num_contrat": pref_data[3] or "Avance Générale",
                                                        "quantite_kg": float(pref_data[5] or 0),  # ✅ Récupéré du contrat
                                                        "prix_unitaire": float(pref_data[6] or 0), # ✅ Récupéré du contrat
                                                        "total": float(pref_data[2]),
                                                        "poids_net": float(pref_data[5] or 0),     # ✅ Récupéré du contrat
                                                        "deductions": 0.0,
                                                        "libelle_deductions": "Aucune",
                                                        "versement": float(pref_data[2]),
                                                        "reste": 0.0,
                                                        "mode_reglement": "Virement bancaire",
                                                        "code_verification": code_verif,
                                                        "code_verif": code_verif,
                                                        "observations": pref_data[4] or "",        # ✅ Ajouté pour afficher les observations
                                                        "num_compte": pref_data[7] or "N/A"
                                                    }
                                                    
                                                    res = generer_bon_paiement_pdf(
                                                        data_p,
                                                        type_document=doc_type,
                                                        cachet_blob=cachet_blob
                                                    )
                                                    pdf_bytes = res[1] if isinstance(res, tuple) else res
                                            
                                            # CAS NORMAL (ACHAT)
                                            else:
                                                df_p = get_dataframe_from_query("""
                                                    SELECT a.id, a.date, f.nom AS fournisseur, a.numero_de_lot AS num_lot,
                                                           a.quantite_kg, a.prix_unitaire, a.total, a.montant_avance AS versement,
                                                           (a.total - a.montant_avance) AS reste, a.statut, a.numero_contrat,
                                                           a.poids_brut, a.poids_net, f.numero_de_compte AS compte,
                                                           a.deductions, a.libelle_deductions
                                                    FROM achats a
                                                    LEFT JOIN fournisseurs f ON a.id_fournisseur = f.id
                                                    WHERE a.numero_de_lot = %s OR CAST(a.id AS TEXT) = %s OR %s LIKE '%%' || a.numero_de_lot || '%%'
                                                    ORDER BY a.id DESC LIMIT 1
                                                """, (doc_ref, doc_ref, doc_ref))
                                                if not df_p.empty:
                                                    data_p = df_p.iloc[0].to_dict()
                                                    data_p["num_paiement"] = doc_ref
                                                    data_p["total"] = float(data_p.get("total") or 0.0)
                                                    data_p["versement"] = float(data_p.get("versement") or 0.0)
                                                    data_p["reste"] = float(data_p.get("reste") or 0.0)
                                                    data_p["quantite_kg"] = float(data_p.get("quantite_kg") or 0.0)
                                                    data_p["prix_unitaire"] = float(data_p.get("prix_unitaire") or 0.0)
                                                    data_p["poids_net"] = float(data_p.get("poids_net") or 0.0)
                                                    data_p["code_verification"] = code_verif
                                                    data_p["code_verif"] = code_verif
                                                    res = generer_bon_paiement_pdf(
                                                        data_p,
                                                        type_document=doc_type,
                                                        cachet_blob=cachet_blob
                                                    )
                                                    pdf_bytes = res[1] if isinstance(res, tuple) else res

                                        elif doc_type == 'reglement_dette':
                                            match = re.search(r"REG-(\d+)-", doc_ref)
                                            if match:
                                                id_achat = int(match.group(1))
                                                df_p = get_dataframe_from_query("""
                                                    SELECT a.id, a.date, f.nom AS fournisseur, a.numero_de_lot AS num_lot,
                                                           a.quantite_kg, a.prix_unitaire, a.total, a.montant_avance,
                                                           a.numero_contrat, a.poids_brut, a.poids_net, f.numero_de_compte AS compte,
                                                           a.deductions, a.libelle_deductions
                                                    FROM achats a
                                                    LEFT JOIN fournisseurs f ON a.id_fournisseur = f.id
                                                    WHERE a.id = %s
                                                """, (id_achat,))
                                                if not df_p.empty:
                                                    data_p = df_p.iloc[0].to_dict()
                                                    data_p["num_paiement"] = doc_ref
                                                    montant_regle = float(row['montant'] or 0.0)
                                                    total_achat = float(data_p.get("total") or 0.0)
                                                    avance_actuelle = float(data_p.get("montant_avance") or 0.0)
                                                    avance_avant = max(0.0, avance_actuelle - montant_regle)
                                                    dette_initiale = max(0.0, total_achat - avance_avant)
                                                    data_p["dette_initiale"] = dette_initiale
                                                    data_p["montant_regle"] = montant_regle
                                                    data_p["versement"] = montant_regle
                                                    data_p["reste"] = max(0.0, dette_initiale - montant_regle)
                                                    res = generer_bon_paiement_pdf(data_p, type_document='reglement_dette')
                                                    pdf_bytes = res[1] if isinstance(res, tuple) else res

                                        elif doc_type == 'facture_vente':
                                            match = re.search(r"INV-(\d+)", doc_ref)
                                            if match:
                                                id_vente = int(match.group(1))
                                                df_vente = get_dataframe_from_query("""
                                                    SELECT v.id, v.date_vente, c.nom, c.email, c.pays, c.nui,
                                                           v.quantite_kg, v.prix_unitaire, v.total, v.devise,
                                                           v.incoterm, v.port_embarquement, v.port_dechargement, v.termes_paiement
                                                    FROM ventes v
                                                    JOIN clients c ON v.id_client = c.id
                                                    WHERE v.id = %s
                                                """, (id_vente,))
                                                if not df_vente.empty:
                                                    data_vente = df_vente.iloc[0].to_dict()
                                                    client_info = {
                                                        "nom": data_vente['nom'],
                                                        "email": data_vente['email'],
                                                        "pays": data_vente['pays'],
                                                        "nui": data_vente['nui']
                                                    }
                                                    nom_fichier = generer_pdf_international(
                                                        id_doc=data_vente['id'],
                                                        date_str=data_vente['date_vente'].strftime('%Y-%m-%d'),
                                                        client=client_info,
                                                        qte=data_vente['quantite_kg'],
                                                        pu=data_vente['prix_unitaire'],
                                                        total=data_vente['total'],
                                                        devise=data_vente['devise'],
                                                        incoterm=data_vente['incoterm'],
                                                        port_depart=data_vente['port_embarquement'],
                                                        port_arrivee=data_vente['port_dechargement'] or "",
                                                        condition_paiement=data_vente['termes_paiement'],
                                                        banque_nom="", banque_swift="", banque_iban="",
                                                        cachet_blob=cachet_blob
                                                    )
                                                    if nom_fichier and os.path.exists(nom_fichier):
                                                        with open(nom_fichier, "rb") as f:
                                                            pdf_bytes = f.read()
                                                        os.remove(nom_fichier)

                                    
                                        # 3. GÉNÉRATION DU CODE + APPLICATION DU QR CODE
                                        # =====================================================
                                        code_verif = generer_code_verification()
                                        
                                        # On s'assure que pdf_bytes existe
                                        if not pdf_bytes:
                                            raise Exception("Le PDF de base n'a pas été généré correctement.")
                                        
                                        # Application du QR code selon le type de document
                                        if doc_type == 'contrat_transport':
                                            g = _geometrie_transport()
                                            pdf_bytes_final = apposer_qr_sur_pdf(
                                                pdf_bytes, code_verif, row['reference'],
                                                x_qr=g["qr_x_pt"], y_qr=g["qr_y_pt"],
                                                largeur_qr=g["qr_size_pt"]
                                            )
                                        elif doc_type in ['bon_paiement', 'bon_caisse', 'engagement_dette', 'reglement_dette', 'acompte']:
                                            # Coordonnées spécifiques pour les bons de paiement (en haut à droite)
                                            pdf_bytes_final = apposer_qr_sur_pdf(
    pdf_bytes, code_verif, row['reference'], **QR_BON_PAIEMENT
)
                                        else:
                                            pdf_bytes_final = apposer_qr_sur_pdf(pdf_bytes, code_verif, row['reference'])
                                        
                                        # Calcul du hash APRÈS avoir apposé le QR code
                                        hash_final = calculer_hash_pdf(pdf_bytes_final)

                                        # 4. MISE À JOUR EN BASE
                                        # =====================================================
                                        with conn.cursor() as cur:
                                            cur.execute("""
                                                UPDATE documents_generes
                                                SET statut = 'VALIDE',
                                                  signataire = %s,
                                                  date_signature = CURRENT_TIMESTAMP,
                                                  pdf_hash = %s,
                                                  code_verification = %s,
                                                  fichier_pdf = %s
                                                WHERE id = %s
                                            """, (role_signataire, hash_final, code_verif, pdf_bytes_final, row['id']))
                                            
                                            if doc_type == "contrat_transport":
                                                cur.execute("""
                                                    UPDATE contrats_transport
                                                    SET statut = 'VALIDE',
                                                        signataire = %s,
                                                        date_signature = CURRENT_TIMESTAMP
                                                    WHERE numero_contrat = %s
                                                """, (role_signataire, doc_ref))
                                                
                                            if row['type_doc'] == 'contrat':
                                                cur.execute("""
                                                    UPDATE contrats
                                                    SET statut = 'VALIDE', signataire = %s, date_signature = CURRENT_TIMESTAMP
                                                    WHERE numero_contrat = %s
                                                """, (role_signataire, row['reference']))
                                                
                                            if row['type_doc'] == 'bon_paiement' and row['reference'].startswith('PAY-PREF-'):
                                                ref_pref = row['reference'].replace('PAY-', '')
                                                cur.execute("""
                                                    UPDATE prefinancements_fournisseurs
                                                    SET statut = 'VALIDE',
                                                        valide_par = %s,
                                                        date_validation = CURRENT_TIMESTAMP
                                                    WHERE reference = %s
                                                """, (role_signataire, ref_pref))
                                                
                                            conn.commit()
                                            
                                        st.toast(f"✅ Document {row['reference']} validé et authentifié (code: {code_verif})", icon="✅")
                                        st.rerun()

                                    except Exception as e:
                                        try:
                                            conn.rollback()
                                        except Exception:
                                            pass
                                    
                                        logging.exception(
                                            "Erreur validation document %s",
                                            row.get("reference", "inconnue")
                                        )
                                    
                                        st.error(
                                            f"❌ Échec de validation : {e}"
                                        )



                            with col_b2:
                                if st.button("❌ Rejeter", key=f"btn_reject_{row['id']}", use_container_width=True):
                                    if not motif_rejet.strip():
                                        st.error("❌ Veuillez indiquer un motif pour le rejet.")
                                    else:
                                        try:
                                            with conn.cursor() as cur:
                                                nouvelle_description = f"{row['description']} (REJETÉ : {motif_rejet.strip()})"
                                                cur.execute("""
                                                    UPDATE documents_generes
                                                    SET statut = 'REJETE',
                                                        signataire = %s,
                                                        date_signature = CURRENT_TIMESTAMP,
                                                        description = %s
                                                    WHERE id = %s
                                                """, (role_signataire, nouvelle_description, row['id']))

                                                if row['type_doc'] == 'contrat':
                                                    cur.execute("""
                                                        UPDATE contrats
                                                        SET statut = 'ANNULE', signataire = %s
                                                        WHERE numero_contrat = %s
                                                    """, (role_signataire, row['reference']))
                                                    
                                                # 🆕 Si on rejette un préfinancement
                                                if row['type_doc'] == 'bon_paiement' and row['reference'].startswith('PAY-PREF-'):
                                                    ref_pref = row['reference'].replace('PAY-', '')
                                                    cur.execute("""
                                                        UPDATE prefinancements_fournisseurs
                                                        SET statut = 'ANNULE'
                                                        WHERE reference = %s
                                                    """, (ref_pref,))

                                                conn.commit()

                                            log_action(f"Document {row['reference']} rejeté par {role_signataire} - Motif : {motif_rejet.strip()}")
                                            st.toast(f"❌ Document {row['reference']} rejeté.", icon="❌")
                                            st.rerun()

                                        except Exception as e:
                                            st.error(f"Erreur lors du rejet : {e}")

                        # -----------------------------------------------------
                        # 3. ZONE D'APERÇU DU DOCUMENT
                        # -----------------------------------------------------
                        st.divider()
                        st.markdown("**👁️ Aperçu du document avant validation**")

                        if pdf_bytes:
                            afficher_pdf(pdf_bytes)
                        else:
                            st.info("ℹ️ Aperçu non disponible pour ce document.")

    # =========================================================================
    # ONGLET 2 : ARCHIVES ET HISTORIQUE
    # =========================================================================
    with tab_archives:
        st.markdown("#### 📂 Historique des actes traités")

        try:
            df_valides = get_dataframe_from_query("""
                SELECT type_doc as "Type", reference as "Référence", montant as "Montant (FCFA)", 
                       demandeur as "Demandeur", statut as "Statut", signataire as "Signataire", 
                       date_signature as "Date Traitement"
                FROM documents_generes 
                WHERE statut != 'EN_ATTENTE' 
                ORDER BY date_signature DESC
            """)

            if df_valides.empty:
                st.info("ℹ️ Aucun historique disponible pour le moment.")
            else:
                filtre_ref = st.text_input(
                    "🔎 Filtrer par référence ou demandeur",
                    placeholder="Tapez une référence ou un nom..."
                )
                if filtre_ref:
                    df_valides = df_valides[
                        df_valides["Référence"].str.contains(filtre_ref, case=False, na=False) |
                        df_valides["Demandeur"].str.contains(filtre_ref, case=False, na=False)
                    ]

                col_a1, col_a2, col_a3 = st.columns(3)
                with col_a1:
                    st.metric("📄 Total traités", len(df_valides))
                with col_a2:
                    nb_valides = (df_valides["Statut"] == "VALIDE").sum()
                    st.metric("✅ Validés", int(nb_valides))
                with col_a3:
                    nb_rejetes = (df_valides["Statut"] == "REJETE").sum()
                    st.metric("❌ Rejetés", int(nb_rejetes))

                st.markdown("<br>", unsafe_allow_html=True)

                st.dataframe(
                    df_valides,
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "Montant (FCFA)": st.column_config.NumberColumn(format="%d FCFA")
                    }
                )
        except Exception as e:
            st.error(f"❌ Erreur lors du chargement des archives : {e}")

    # =========================================================================
    # ONGLET 3 : GESTION DYNAMIQUE DES CACHETS
    # =========================================================================
    with tab_cachets:
        st.markdown("#### ⚙️ Configurer les cachets numériques")
        st.caption("Gérez ici les tampons officiels de l'entreprise (Format requis : **PNG avec fond transparent**).")

        with st.container(border=True):
            st.markdown("**➕ Enregistrer un nouveau cachet / tampon**")
            with st.form("form_upload_cachet", clear_on_submit=True):
                col_form1, col_form2 = st.columns(2)

                with col_form1:
                    nouveau_role = st.text_input(
                        "Titre du signataire *",
                        placeholder="Ex: DG, DGA, DRH, DAF..."
                    )
                with col_form2:
                    fichier_upload = st.file_uploader(
                        "Image du cachet (PNG transparent) *",
                        type=["png"]
                    )

                submit_cachet = st.form_submit_button(
                    "💾 Enregistrer le cachet",
                    type="primary",
                    use_container_width=True
                )

                if submit_cachet:
                    if not nouveau_role:
                        st.error("❌ Veuillez renseigner le titre du signataire.")
                    elif not fichier_upload:
                        st.error("❌ Veuillez sélectionner un fichier PNG.")
                    else:
                        role_propre = nouveau_role.strip().upper()
                        img_bytes = fichier_upload.read()

                        try:
                            with conn.cursor() as cur:
                                cur.execute("DELETE FROM cachets_direction WHERE role_signataire = %s", (role_propre,))
                                cur.execute("""
                                    INSERT INTO cachets_direction (role_signataire, fichier_cachet)
                                    VALUES (%s, %s)
                                """, (role_propre, img_bytes))
                                conn.commit()
                            st.toast(f"✅ Cachet du rôle '{role_propre}' enregistré !", icon="✅")
                            st.rerun()
                        except Exception as e:
                            st.error(f"❌ Erreur lors de l'enregistrement : {e}")

        st.divider()
        st.markdown("#### 🏛️ Répertoire des cachets actifs")

        try:
            cachets_enregistres = fetch_all("SELECT role_signataire, fichier_cachet FROM cachets_direction ORDER BY role_signataire")

            if not cachets_enregistres:
                st.info("ℹ️ Aucun cachet n'est encore enregistré dans le système.")
            else:
                colonnes_grille = st.columns(3)
                for index, (role, img_blob) in enumerate(cachets_enregistres):
                    with colonnes_grille[index % 3]:
                        with st.container(border=True):
                            st.markdown(
                                f"""
                                <div style="text-align:center; font-size:15px; font-weight:700; color:#f8fafc; margin-bottom:8px;">
                                    🛡️ {role}
                                </div>
                                """,
                                unsafe_allow_html=True
                            )

                            if img_blob:
                                # Convertir le blob en bytes si nécessaire (memoryview -> bytes)
                                if isinstance(img_blob, memoryview):
                                    img_bytes = img_blob.tobytes()
                                else:
                                    img_bytes = img_blob
                                # Utiliser io.BytesIO pour afficher l'image
                                import io
                                try:
                                    st.image(io.BytesIO(img_bytes), use_container_width=True)
                                except Exception as e:
                                    st.warning(f"Impossible d'afficher l'image pour {role}: {e}")
                            else:
                                st.warning("⚠️ Fichier image manquant")

                            st.markdown("<br>", unsafe_allow_html=True)
                            if st.button("🗑️ Retirer", key=f"del_cachet_{role}", use_container_width=True):
                                try:
                                    with conn.cursor() as cur:
                                        cur.execute("DELETE FROM cachets_direction WHERE role_signataire = %s", (role,))
                                        conn.commit()
                                    st.toast(f"🗑️ Cachet '{role}' supprimé.")
                                    st.rerun()
                                except Exception as e:
                                    st.error(f"Erreur de suppression : {e}")
        except Exception as e:
            st.error(f"❌ Impossible de charger le répertoire des cachets : {e}")

    # =========================================================================
    # ONGLET 4 : VÉRIFICATION D'AUTHENTICITÉ
    # =========================================================================
    with tab_verif:
        st.markdown("#### 🔍 Vérifier l'authenticité d'un document")
        st.caption("Entrez la référence et le code de vérification imprimés sur le document (à côté du QR code).")

        col_v1, col_v2 = st.columns(2)
        with col_v1:
            ref_saisie = st.text_input("Référence du document", placeholder="Ex: CONTRAT-2026-014")
        with col_v2:
            code_saisi = st.text_input("Code de vérification", placeholder="Ex: A1B2C3D4").strip().upper()

        if st.button("🔎 Vérifier", type="primary"):
            if not ref_saisie or not code_saisi:
                st.warning("⚠️ Veuillez renseigner la référence et le code.")
            else:
                try:
                    resultat = fetch_one("""
                        SELECT type_doc, reference, montant, demandeur, signataire, date_signature, code_verification, statut
                        FROM documents_generes
                        WHERE reference = %s
                    """, (ref_saisie.strip(),))

                    if not resultat:
                        st.error("❌ Aucun document trouvé avec cette référence.")
                    elif resultat[6] != code_saisi:
                        st.error("🚫 Code de vérification incorrect. Ce document pourrait être falsifié ou modifié.")
                    else:
                        st.success("✅ Document authentique et non modifié.")
                        montant_format = f"{resultat[2]:,.0f}" if resultat[2] is not None else "0"
                        st.markdown(
                            f"""
                            - **Type :** {resultat[0]}
                            - **Référence :** {resultat[1]}
                            - **Montant :** {montant_format} FCFA
                            - **Demandeur :** {resultat[3]}
                            - **Validé par :** {resultat[4]}
                            - **Date de signature :** {resultat[5]}
                            - **Statut :** {resultat[7]}
                            """
                        )
                except Exception as e:
                    st.error(f"❌ Erreur lors de la vérification : {e}")
                    
elif choix == "⚙️ Administration & Backup":
    # --- En-tête de page ---
    st.markdown(
        """
        <div style="
            background: linear-gradient(135deg, #1e293b, #0f172a);
            border-radius: 16px;
            padding: 24px 28px;
            margin-bottom: 20px;
            border: 1px solid #334155;
        ">
            <div style="font-size: 26px; font-weight: 800; color: #f8fafc;">
                ⚙️ Administration & Backup
            </div>
            <div style="font-size: 14px; color: #94a3b8; margin-top: 4px;">
                Zone réservée aux administrateurs · Sauvegarde, journal d'activité et gestion des comptes
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )
    st.warning("🔒 Zone réservée aux Administrateurs.")

    # --- Onglets principaux : Sauvegarde | Journal | Comptes ---
    tab_backup, tab_logs, tab_email = st.tabs([
        "💾 Sauvegarde",
        "📋 Journal d'activité",
        "📧 Alertes Email"
    ])

    # ---- ONGLET 1 : SAUVEGARDE ----
    with tab_backup:
        st.markdown("#### 💾 Copie de sauvegarde de la base de données")
        st.caption("Téléchargez une copie complète et horodatée de votre base de données.")

        st.info("ℹ️ Avec la migration vers Supabase, la sauvegarde se fait via l'interface de Supabase (Settings > Database > Backups).")
        st.info("💡 Vous pouvez aussi utiliser `pg_dump` pour exporter votre base PostgreSQL.")

        if os.path.exists("gestion_cacao.db"):
            taille_mo = os.path.getsize("gestion_cacao.db") / (1024 * 1024)
            date_maj = datetime.fromtimestamp(os.path.getmtime("gestion_cacao.db")).strftime("%d/%m/%Y à %H:%M")

            col_info1, col_info2, col_info3 = st.columns(3)
            with col_info1:
                st.metric("📦 Taille", f"{taille_mo:.2f} Mo")
            with col_info2:
                st.metric("🕒 Dernière modification", date_maj)
            with col_info3:
                st.metric("📁 Format", "SQLite (.db)")

            st.markdown("<br>", unsafe_allow_html=True)

            with open("gestion_cacao.db", "rb") as f:
                st.download_button(
                    "☁️ Exporter l'intégralité de la base de données",
                    f.read(),
                    f"backup_gestion_cacao_{datetime.now().strftime('%Y%m%d_%H%M')}.db",
                    use_container_width=True,
                    type="primary"
                )
        else:
            st.info("💡 Aucun fichier SQLite local trouvé. La base de données est désormais hébergée sur Supabase.")

    # ---- ONGLET 2 : JOURNAL ----
    with tab_logs:
        st.markdown("#### 📋 Journal des actions récentes")
        st.caption("Les 50 dernières actions enregistrées dans le système.")

        logs_df = get_dataframe_from_query("SELECT * FROM logs ORDER BY id DESC LIMIT 50")

        if not logs_df.empty:
            st.dataframe(logs_df, use_container_width=True, hide_index=True)
        else:
            st.info("Aucune action enregistrée pour le moment.")

    # --- SÉCURITÉ COMPLÉMENTAIRE POUR LA GESTION DES DROITS ---
    if st.session_state.role == "Admin":
        st.divider()
        st.markdown(
            """
            <div style="font-size: 20px; font-weight: 700; color: #f8fafc; margin-bottom: 4px;">
                👥 Gestion Avancée des Comptes & Permissions
            </div>
            <div style="font-size: 13px; color: #94a3b8; margin-bottom: 16px;">
                Contrôle d'accès basé sur les rôles (RBAC)
            </div>
            """,
            unsafe_allow_html=True
        )

        tab_creer, tab_gerer = st.tabs(["➕ Créer un utilisateur", "⚙️ Gérer les comptes existants"])

        ONGLETS_DISPONIBLES = [
            "🏠 Tableau de Bord",
            "📦 Mouvements de Stock",
            "🎒 Mouvements de Sacs", 
            "🧾 Achats (Entrees)",
            "🛍️ Ventes (Sorties)",
            "👥 Clients",
            "🤝 Fournisseurs",
            "💰 Préfinancement Fournisseurs",
            "🏗️ Prestataires & Transitaires",
            "📝 Contrats",
            "🏪 Magasins",
            "👑 Espace Direction",
            "⚙️ Administration & Backup"
        ]

        # ---- SOUS-ONGLET 1 : CRÉATION AVEC PERMISSIONS ----
        with tab_creer:
            st.markdown("##### 🆕 Nouveau compte utilisateur")

            with st.form("form_nouvel_utilisateur", clear_on_submit=True):
                col1, col2 = st.columns(2)
                with col1:
                    nouvel_identifiant = st.text_input(
                        "🔑 Identifiant de connexion",
                        placeholder="ex: acheteur_nord"
                    )
                    nom_affichage = st.text_input(
                        "🪪 Nom complet / Libellé",
                        placeholder="ex: Acheteur Grand-Nord"
                    )
                with col2:
                    nouveau_mdp = st.text_input("🔒 Mot de passe initial", type="password")
                    nouveau_role = st.selectbox("🎖️ Rôle sur l'application", ["Employe", "Admin"])

                st.markdown("**🔑 Limiter les onglets accessibles :**")
                onglets_selectionnes = st.multiselect(
                    "Cochez les onglets autorisés pour cet utilisateur",
                    options=ONGLETS_DISPONIBLES,
                    default=["🏠 Tableau de Bord", "📦 Mouvements de Stock", "🧾 Achats (Entrees)"],
                    label_visibility="collapsed"
                )

                st.markdown("<br>", unsafe_allow_html=True)
                bouton_creer = st.form_submit_button(
                    "✅ Créer l'utilisateur avec restrictions",
                    use_container_width=True,
                    type="primary"
                )

            if bouton_creer:
                if not nouvel_identifiant or not nouveau_mdp or not nom_affichage:
                    st.error("❌ Veuillez remplir tous les champs du formulaire.")
                elif not onglets_selectionnes:
                    st.error("❌ Veuillez autoriser au moins un onglet d'accès.")
                else:
                    hash_mdp_neuf = hashlib.sha256(nouveau_mdp.encode()).hexdigest()
                    permissions_str = ",".join(onglets_selectionnes)

                    try:
                        with conn.cursor() as cur:
                            cur.execute("""
                                INSERT INTO utilisateurs (username, password_hash, role, label, permissions)
                                VALUES (%s, %s, %s, %s, %s)
                            """, (nouvel_identifiant.strip(), hash_mdp_neuf, nouveau_role, nom_affichage.strip(), permissions_str))
                            conn.commit()
                        st.success(f"✅ Le compte pour '{nom_affichage}' a été créé avec ses droits spécifiques !")
                        st.rerun()
                    except Exception as e:
                        if "duplicate key" in str(e).lower() or "unique constraint" in str(e).lower():
                            st.error("❌ Cet identifiant existe déjà. Veuillez en choisir un autre.")
                        else:
                            st.error(f"❌ Erreur lors de l'enregistrement : {e}")

        # ---- SOUS-ONGLET 2 : MODIFIER / SUPPRIMER UN COMPTE ----
        with tab_gerer:
            utilisateurs_existants = fetch_all("SELECT username, role, label, permissions FROM utilisateurs")
            dict_users = {f"{u[2]} ({u[0]} - {u[1]})": u for u in utilisateurs_existants}

            if dict_users:
                st.markdown("##### 🔍 Sélection du compte")
                user_selected_label = st.selectbox(
                    "Sélectionnez le compte à modifier :",
                    list(dict_users.keys()),
                    label_visibility="collapsed"
                )
                user_data = dict_users[user_selected_label]

                u_username = user_data[0]
                u_role = user_data[1]
                u_label = user_data[2]
                u_permissions_raw = user_data[3]

                role_color = "#ef4444" if u_role == "Admin" else "#22c55e"
                st.markdown(
                    f"""
                    <div style="
                        display: inline-block;
                        background: {role_color}22;
                        color: {role_color};
                        border: 1px solid {role_color}55;
                        border-radius: 20px;
                        padding: 4px 14px;
                        font-size: 12px;
                        font-weight: 700;
                        margin: 8px 0 16px 0;
                    ">
                        {'🔴' if u_role == 'Admin' else '🟢'} {u_role}
                    </div>
                    """,
                    unsafe_allow_html=True
                )

                if u_permissions_raw:
                    u_perms_list = [p.strip() for p in u_permissions_raw.split(",") if p.strip() in ONGLETS_DISPONIBLES]
                else:
                    if u_role == "Admin":
                        u_perms_list = ONGLETS_DISPONIBLES.copy()
                    else:
                        u_perms_list = [o for o in ONGLETS_DISPONIBLES if o != "⚙️ Administration & Backup"]

                with st.form(f"form_modif_utilisateur_{u_username}"):
                    st.markdown(f"**⚙️ Paramètres du compte : `{u_username}`**")
                    col_m1, col_m2 = st.columns(2)
                    with col_m1:
                        nouveau_lbl = st.text_input("🪪 Nom complet / Libellé", value=u_label)
                        nouveau_r = st.selectbox("🎖️ Rôle", ["Employe", "Admin"], index=0 if u_role == "Employe" else 1)
                    with col_m2:
                        nouveau_mdp_edit = st.text_input(
                            "🔒 Nouveau mot de passe",
                            type="password",
                            placeholder="Laisser vide pour inchangé"
                        )

                    st.markdown("**🔒 Ajuster les onglets accessibles :**")
                    nouvelles_perms = st.multiselect(
                        "Onglets autorisés",
                        options=ONGLETS_DISPONIBLES,
                        default=u_perms_list,
                        label_visibility="collapsed"
                    )

                    st.markdown("<br>", unsafe_allow_html=True)
                    col_btn_edit1, col_btn_edit2 = st.columns(2)
                    with col_btn_edit1:
                        bouton_enregistrer_modif = st.form_submit_button(
                            "💾 Enregistrer les modifications",
                            use_container_width=True,
                            type="primary"
                        )
                    with col_btn_edit2:
                        is_self = (st.session_state.get("username_id") == u_username or u_username == "ADG")
                        bouton_supprimer = st.form_submit_button(
                            "🗑️ Supprimer définitivement le compte",
                            use_container_width=True,
                            disabled=is_self
                        )

                    if is_self:
                        st.caption("⚠️ Ce compte est protégé et ne peut pas être supprimé (compte connecté ou compte fondateur).")

                if bouton_enregistrer_modif:
                    if not nouveau_lbl:
                        st.error("❌ Le nom complet ne peut pas être vide.")
                    elif not nouvelles_perms:
                        st.error("❌ L'utilisateur doit avoir accès à au moins un onglet.")
                    else:
                        perms_str = ",".join(nouvelles_perms)
                        try:
                            with conn.cursor() as cur:
                                if nouveau_mdp_edit:
                                    hash_nouveau_mdp = hashlib.sha256(nouveau_mdp_edit.encode()).hexdigest()
                                    cur.execute("""
                                        UPDATE utilisateurs 
                                        SET label = %s, role = %s, password_hash = %s, permissions = %s
                                        WHERE username = %s
                                    """, (nouveau_lbl.strip(), nouveau_r, hash_nouveau_mdp, perms_str, u_username))
                                else:
                                    cur.execute("""
                                        UPDATE utilisateurs 
                                        SET label = %s, role = %s, permissions = %s
                                        WHERE username = %s
                                    """, (nouveau_lbl.strip(), nouveau_r, perms_str, u_username))
                                conn.commit()
                            log_action(f"Modification utilisateur {u_username} (Rôle: {nouveau_r}, Perms: {perms_str})")
                            st.success(f"✅ Compte '{u_username}' mis à jour avec succès !")
                            st.rerun()
                        except Exception as e:
                            st.error(f"❌ Erreur lors de la mise à jour : {e}")

                if bouton_supprimer:
                    try:
                        with conn.cursor() as cur:
                            cur.execute("DELETE FROM utilisateurs WHERE username = %s", (u_username,))
                            conn.commit()
                        log_action(f"Suppression du compte utilisateur {u_username}")
                        st.success(f"🗑️ Le compte `{u_username}` a été supprimé.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Erreur lors de la suppression : {e}")
            else:
                st.info("Aucun compte utilisateur trouvé.")
    # ---- ONGLET 3 : ALERTES EMAIL ----
    with tab_email:
        st.markdown("#### 📧 Gestion des alertes email")
        st.caption("Envoi automatique d'un récapitulatif quotidien des contrats à surveiller.")

        cfg_email = _email_config()

        # --- Statut de la configuration ---
        col_status1, col_status2 = st.columns(2)
        with col_status1:
            if cfg_email.get("enabled"):
                st.success("✅ **Module email activé**")
            else:
                st.error("❌ **Module email désactivé** — Configurez les secrets")
        with col_status2:
            nb_dest = len(cfg_email.get("recipients", []))
            if nb_dest > 0:
                st.info(f"📬 **{nb_dest} destinataire(s) configuré(s)**")
            else:
                st.warning("⚠️ Aucun destinataire configuré")

        if cfg_email.get("recipients"):
            with st.expander("👁️ Voir les destinataires"):
                for r in cfg_email["recipients"]:
                    st.markdown(f"- `{r}`")

        st.divider()

        # --- Aperçu des alertes actuelles ---
        st.markdown("##### 🔍 Aperçu des alertes à envoyer")
        try:
            alertes_actuelles = collecter_alertes_contrats()

            if not alertes_actuelles:
                st.success("🎉 Aucune alerte à envoyer — Tous les contrats sont dans les temps.")
            else:
                nb_critiques = sum(1 for a in alertes_actuelles if a["urgence"] == "critical")

                m1, m2, m3 = st.columns(3)
                m1.metric("📋 Total alertes", len(alertes_actuelles))
                m2.metric("🔴 Critiques", nb_critiques)
                m3.metric("🟠 À surveiller", len(alertes_actuelles) - nb_critiques)

                with st.expander("📄 Voir le détail des alertes", expanded=False):
                    for a in alertes_actuelles:
                        icone = "🔴" if a["urgence"] == "critical" else "🟠"
                        st.markdown(
                            f"{icone} **{a['numero']}** — {a['fournisseur']} — "
                            f"{a['qte_livree']:,.0f}/{a['qte_prevue']:,.0f} kg — "
                            f"*{a['motif']}*"
                        )
        except Exception as e:
            st.error(f"Erreur collecte alertes : {e}")
            alertes_actuelles = []

        st.divider()

        # --- Bouton d'envoi manuel ---
        st.markdown("##### 🚀 Envoi manuel")
        st.caption("Force l'envoi d'un email immédiat, même si un email a déjà été envoyé aujourd'hui.")

        col_btn1, col_btn2 = st.columns(2)

        with col_btn1:
            if st.button("📧 Envoyer les alertes maintenant", type="primary", use_container_width=True):
                if not alertes_actuelles:
                    st.info("ℹ️ Aucune alerte à envoyer.")
                else:
                    with st.spinner("Envoi en cours..."):
                        res = envoyer_alertes_contrats("contrats_manuel")
                    if res["success"]:
                        st.success(f"✅ Email envoyé ! {res['nb_alertes']} alerte(s) transmise(s).")
                        st.rerun()
                    else:
                        st.error(f"❌ {res['message']}")

        with col_btn2:
            if st.button("🧪 Envoyer un email de test", use_container_width=True):
                test_html = f"""
                <html><body style="font-family:Arial; padding:20px;">
                    <h2>✅ Test email ERP FCC</h2>
                    <p>Ceci est un email de test envoyé depuis votre ERP.</p>
                    <p>Si vous recevez ce message, la configuration email fonctionne ! 🎉</p>
                    <p style="color:#64748B; font-size:12px;">
                        Envoyé le {datetime.now().strftime('%d/%m/%Y à %H:%M')}
                    </p>
                </body></html>
                """
                with st.spinner("Envoi du test..."):
                    ok, err = envoyer_email_html(
                        "🧪 Test ERP FCC",
                        test_html,
                        cfg_email.get("recipients", [])
                    )
                if ok:
                    st.success("✅ Email de test envoyé ! Vérifiez votre boîte de réception.")
                else:
                    st.error(f"❌ Échec : {err}")

        st.divider()

        # --- Historique des envois ---
        st.markdown("##### 📋 Historique des envois (10 derniers)")
        try:
            df_email_log = get_dataframe_from_query("""
                SELECT
                    TO_CHAR(date_envoi, 'DD/MM/YYYY HH24:MI') AS "Date",
                    type_alerte AS "Type",
                    nb_alertes AS "Alertes",
                    statut AS "Statut",
                    destinataires AS "Destinataires",
                    message_erreur AS "Erreur"
                FROM email_alerts_log
                ORDER BY date_envoi DESC
                LIMIT 10
            """)
            if df_email_log.empty:
                st.info("ℹ️ Aucun email envoyé pour le moment.")
            else:
                st.dataframe(df_email_log, use_container_width=True, hide_index=True)
        except Exception as e:
            st.warning(f"Impossible de charger l'historique : {e}")
                
# FIN DE L'APPLICATION
# ==========================================
