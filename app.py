
# ========================================================
# FIDELITYIQ - CUSTOMER INTELLIGENCE PLATFORM
# Version 3.1 Enterprise — Refonte complète + Bug Fixes
# ========================================================

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime
import io
from auth import login_user, logout_user, create_default_user, check_permission
# ... tes autres imports
# ====================== IMPORTS ======================
# ====================== AUTHENTIFICATION ======================
create_default_user()

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.user_role = None

# Page de Login
if not st.session_state.logged_in:
    st.title("🔐 Connexion à FidélityIQ")
    st.markdown("### Enterprise Customer Intelligence Platform")

    with st.form("login_form"):
        username = st.text_input("Nom d'utilisateur")
        password = st.text_input("Mot de passe", type="password")
        submitted = st.form_submit_button("Se connecter")

        if submitted:
            if login_user(username, password):
                st.success(f"Bienvenue {username} !")
                st.rerun()
            else:
                st.error("Identifiants incorrects")

    st.stop()  # Arrête l'exécution du reste de l'app

# Ajoute un bouton Logout dans la sidebar
with st.sidebar:
    st.markdown(f"**Connecté en tant que :** {st.session_state.username} ({st.session_state.user_role})")
    if st.button("🚪 Déconnexion"):
        logout_user()
from config import settings
from database import db
from auth import login_user, create_default_user, logout_user
from data_manager import (
    load_data,
    get_data_summary,
    detect_anomalies,
    enrich_data,
    validate_uploaded_data
)
from segmentation import (
    segment_clients,
    get_segment_labels,
    get_segment_profiles,
    compute_radar_data,
    get_segment_info,
    get_vip_clients,
    evaluate_clustering
)
from churn_model import ChurnModel
from recommendation import RecommendationEngine
from reporting import export_excel_report, export_pdf_report
from analytics import analytics
from utils import calculate_ltv, detect_outliers, format_number

# ====================== INITIALISATION ======================
create_default_user()

st.set_page_config(
    page_title="FidélityIQ Enterprise",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ====================== DESIGN SYSTEM CSS ======================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&family=Bricolage+Grotesque:opsz,wght@12..96,300;12..96,400;12..96,600;12..96,800&display=swap');

    :root {
        --bg-base:        #08090d;
        --bg-surface:     #0e0f18;
        --bg-card:        #12131e;
        --bg-card-hover:  #171825;
        --border:         rgba(255,255,255,0.07);
        --border-accent:  rgba(200,255,0,0.3);
        --accent:         #c8ff00;
        --accent-dim:     rgba(200,255,0,0.10);
        --accent-glow:    rgba(200,255,0,0.25);
        --danger:         #ff4b6e;
        --warning:        #ffaa40;
        --success:        #00e5a0;
        --info:           #00b4ff;
        --text-primary:   #f0ece3;
        --text-secondary: #8b8ba8;
        --text-muted:     #4a4a60;
        --radius-sm:      8px;
        --radius-md:      14px;
        --radius-lg:      20px;
    }

    html, body, [class*="css"] {
        font-family: 'Space Grotesk', sans-serif !important;
        background: var(--bg-base) !important;
        color: var(--text-primary) !important;
    }
    .stApp { background: var(--bg-base) !important; }

    [data-testid="stSidebar"] {
        background: var(--bg-surface) !important;
        border-right: 1px solid var(--border) !important;
    }

    h1, h2, h3, h4 {
        font-family: 'Bricolage Grotesque', sans-serif !important;
        letter-spacing: -0.03em;
    }

    [data-testid="stMetric"] {
        background: var(--bg-card);
        border: 1px solid var(--border);
        border-radius: var(--radius-md);
        padding: 1.1rem 1.3rem;
    }
    [data-testid="stMetricLabel"] {
        color: var(--text-secondary) !important;
        font-size: 0.75rem !important;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        font-weight: 600;
    }
    [data-testid="stMetricValue"] {
        color: var(--text-primary) !important;
        font-size: 1.75rem !important;
        font-weight: 700;
        font-family: 'Bricolage Grotesque', sans-serif !important;
        letter-spacing: -0.04em;
    }

    .stButton > button {
        background: var(--accent) !important;
        color: #080a0d !important;
        font-weight: 700 !important;
        font-family: 'Space Grotesk', sans-serif !important;
        border: none !important;
        border-radius: var(--radius-sm) !important;
        height: 2.8rem;
        font-size: 0.9rem !important;
        width: 100%;
    }
    .stButton > button:hover {
        box-shadow: 0 0 24px var(--accent-glow) !important;
    }

    [data-testid="stDownloadButton"] button {
        background: transparent !important;
        border: 1px solid var(--accent) !important;
        color: var(--accent) !important;
        font-weight: 600 !important;
        border-radius: var(--radius-sm) !important;
        height: 2.6rem;
    }

    .stTabs [data-baseweb="tab-list"] {
        background: var(--bg-card);
        border-radius: var(--radius-sm);
        padding: 4px;
        gap: 2px;
        border: 1px solid var(--border);
    }
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        color: var(--text-secondary);
        border-radius: 6px;
        font-size: 0.85rem;
        font-weight: 500;
    }
    .stTabs [aria-selected="true"] {
        background: var(--accent-dim) !important;
        color: var(--accent) !important;
        font-weight: 600;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid var(--border) !important;
        border-radius: var(--radius-md) !important;
        overflow: hidden;
    }

    [data-baseweb="select"] > div {
        background: var(--bg-card) !important;
        border-color: var(--border) !important;
        border-radius: var(--radius-sm) !important;
    }

    .pill-tag {
        display: inline-block;
        background: var(--accent-dim);
        color: var(--accent);
        font-size: 0.7rem;
        font-weight: 700;
        letter-spacing: 0.14em;
        text-transform: uppercase;
        padding: 3px 12px;
        border-radius: 99px;
        border: 1px solid var(--border-accent);
        margin-bottom: 0.5rem;
    }

    .page-title {
        font-family: 'Bricolage Grotesque', sans-serif;
        font-size: 2.1rem;
        font-weight: 800;
        color: var(--text-primary);
        letter-spacing: -0.05em;
        line-height: 1.1;
        margin: 0.3rem 0 1.5rem;
    }

    .accent-divider {
        border: none;
        height: 2px;
        background: linear-gradient(90deg, var(--accent) 0%, transparent 80%);
        margin: 1.5rem 0 2rem;
    }

    .section-divider {
        border: none;
        height: 1px;
        background: var(--border);
        margin: 2rem 0;
    }

    .kpi-card {
        background: var(--bg-card);
        border: 1px solid var(--border);
        border-radius: var(--radius-md);
        padding: 1.4rem;
    }

    .insight-card {
        background: var(--bg-card);
        border: 1px solid var(--border);
        border-left: 4px solid var(--accent);
        border-radius: var(--radius-md);
        padding: 1rem 1.3rem;
        margin: 0.5rem 0;
    }
    .insight-card.danger  { border-left-color: var(--danger); }
    .insight-card.warning { border-left-color: var(--warning); }
    .insight-card.success { border-left-color: var(--success); }

    .client-profile-box {
        background: var(--bg-card);
        border: 1px solid var(--border);
        border-radius: var(--radius-lg);
        padding: 1.5rem;
    }

    .stat-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 0.5rem 0;
        border-bottom: 1px solid var(--border);
        font-size: 0.88rem;
    }
    .stat-row:last-child { border-bottom: none; }
    .stat-label { color: var(--text-secondary); }
    .stat-value { font-weight: 600; color: var(--text-primary); }

    .reco-card {
        background: var(--bg-card);
        border: 1px solid var(--border);
        border-radius: var(--radius-md);
        padding: 1rem;
        text-align: center;
        font-weight: 600;
        font-size: 0.88rem;
        margin-bottom: 0.6rem;
    }

    .sidebar-logo {
        font-family: 'Bricolage Grotesque', sans-serif;
        font-size: 1.55rem;
        font-weight: 800;
        color: var(--accent);
        letter-spacing: -0.04em;
        line-height: 1;
    }
    .sidebar-sub {
        font-size: 0.7rem;
        color: var(--text-muted);
        letter-spacing: 0.08em;
        text-transform: uppercase;
        margin-top: 3px;
    }

    #MainMenu, footer { visibility: hidden; }
    [data-testid="stHeader"] { background: transparent; }
</style>
""", unsafe_allow_html=True)


# ====================== UI HELPERS ======================
def pill(text):
    return f'<div class="pill-tag">{text}</div>'

def page_header(tag, title):
    st.markdown(pill(tag), unsafe_allow_html=True)
    st.markdown(f'<div class="page-title">{title}</div>', unsafe_allow_html=True)
    st.markdown('<hr class="accent-divider">', unsafe_allow_html=True)

def section_hr():
    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

def plotly_cfg():
    return dict(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family='Space Grotesk', color='#8b8ba8', size=11),
        margin=dict(l=10, r=10, t=40, b=10),
    )

COLORS = {"accent":"#c8ff00","danger":"#ff4b6e","warning":"#ffaa40",
          "success":"#00e5a0","info":"#00b4ff","purple":"#b580ff"}
SEG_COLORS = ["#c8ff00","#ffaa40","#ff4b6e","#00b4ff","#b580ff"]


# ====================== BUG FIX: fonctions manquantes dans app.py original ======================

def classify_customer_type(df: pd.DataFrame) -> pd.DataFrame:
    """Classifie les clients selon leur type comportemental — était appelée mais non définie."""
    df = df.copy()
    conditions = [df["RFM_Score"] >= 12, df["RFM_Score"] >= 8, df["RFM_Score"] >= 5]
    choices    = ["VIP", "Fidèle", "Régulier"]
    df["Customer_Type"] = np.select(conditions, choices, default="À Risque")
    return df

def get_at_risk_in_segment(df: pd.DataFrame, top_n: int = 15) -> pd.DataFrame:
    """Retourne les clients à risque par segment — était appelée mais non définie."""
    cols = [c for c in ["Client_ID","Segment_Label","Age","Depense","Frequence","Risque_Churn","RFM_Score"]
            if c in df.columns]
    return df[df["Risque_Churn"] > 0.5].nlargest(top_n, "Risque_Churn")[cols].reset_index(drop=True)




    # ====================== CHARGEMENT DES DONNÉES (VERSION CORRIGÉE) ======================
    # ====================== CHARGEMENT DES DONNÉES (VERSION FINALE CORRIGÉE) ======================
@st.cache_data(ttl=1800, show_spinner=False)
def get_full_data(source: str = "demo", file_name: str = None, file_bytes: bytes = None):
    """Charge les données et applique tout le pipeline de traitement"""
    
    if source == "upload" and file_bytes is not None:
        import io
        fake_file = io.BytesIO(file_bytes)
        fake_file.name = file_name
        df = load_data("upload", fake_file)
        print(f"✅ Upload chargé : {len(df)} clients")  # pour debug
    else:
        df = load_data("demo")
        print("✅ Données démo chargées")

    # ====================== PIPELINE COMPLET ======================
    df = enrich_data(df)
    df = segment_clients(df, n_clusters=3)
    
    # Churn Model - Entraînement sur les données actuelles
    churn_model = ChurnModel(model_type="random_forest")
    df = churn_model.fit_predict(df)
    
    # LTV + Classification
    df = calculate_ltv(df)
    df = classify_customer_type(df)

    # Recommandations
    engine = RecommendationEngine()
    df = engine.generate_purchase_history(df)

    return df, churn_model, engine

# ====================== SESSION STATE ======================
defaults = {
    "data_source": "demo",
    "file_name":   None,
    "file_bytes":  None,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v


# ====================== SIDEBAR ======================
with st.sidebar:
    st.markdown("""
    <div style="padding:0.5rem 0.2rem 1.2rem;">
        <div class="sidebar-logo">◈ FidélityIQ</div>
        <div class="sidebar-sub">Customer Intelligence v3.1</div>
    </div>
    """, unsafe_allow_html=True)

    src_label = "📂 Données Importées" if st.session_state.data_source == "upload" else "🔧 Données Démo"
    st.markdown(f"""
    <div style="background:rgba(200,255,0,0.06);border:1px solid rgba(200,255,0,0.18);
                border-radius:8px;padding:0.4rem 0.8rem;font-size:0.74rem;
                color:#c8ff00;margin-bottom:1rem;font-weight:600;">
        {src_label}
    </div>
    """, unsafe_allow_html=True)

    page = st.radio(
        "nav",
        [
            "🏠  Tableau de Bord",
            "📂  Gestion des Données",
            "🧩  Segmentation",
            "⚠️  Churn & Risque",
            "💡  Recommandations IA",
            "📊  Analytics & LTV",
            "📈  Rapports & Export",
        ],
        label_visibility="collapsed"
    )

    st.markdown('<hr style="border-color:rgba(255,255,255,0.06);margin:1rem 0;">', unsafe_allow_html=True)
    st.markdown('<div style="font-size:0.68rem;color:#4a4a60;text-align:center;">© 2026 FidélityIQ Enterprise</div>', unsafe_allow_html=True)


# ====================== CHARGEMENT ======================
with st.spinner("Chargement & modélisation en cours…"):
    data, churn_model, rec_engine = get_full_data(
        source     = st.session_state.data_source,
        file_name  = st.session_state.file_name,
        file_bytes = st.session_state.file_bytes,
    )


# ===================================================================
# PAGE : TABLEAU DE BORD
# ===================================================================
if page == "🏠  Tableau de Bord":
    page_header("DASHBOARD", "Vue d'ensemble — Fidélisation Client")

    total_clients  = len(data)
    avg_depense    = int(data["Depense"].mean())
    avg_freq       = round(data["Frequence"].mean(), 1)
    high_risk_n    = int((data["Risque_Churn"] > 0.7).sum())
    retention_rate = round((1 - (data["Risque_Churn"] > 0.5).sum() / total_clients) * 100, 1)
    total_revenue  = int(data["Depense"].sum())
    vip_count      = int((data["RFM_Score"] >= 13).sum()) if "RFM_Score" in data.columns else 0
    avg_ltv        = int(data["LTV"].mean()) if "LTV" in data.columns else 0

    r1 = st.columns(4)
    r1[0].metric("Total Clients",         f"{total_clients:,}")
    r1[1].metric("Dépense Moyenne",       f"{avg_depense:,} €")
    r1[2].metric("Taux de Rétention",     f"{retention_rate}%")
    r1[3].metric("LTV Moyen",             f"{avg_ltv:,} €")

    r2 = st.columns(4)
    r2[0].metric("Fréquence Moy.",        f"{avg_freq}x")
    r2[1].metric("Revenue Total",         f"{total_revenue:,} €")
    r2[2].metric("Clients Haut Risque",   high_risk_n,
                 delta=f"-{high_risk_n}", delta_color="inverse")
    r2[3].metric("Clients VIP (RFM≥13)", vip_count)

    section_hr()

    col_a, col_b = st.columns([1.5, 1])
    with col_a:
        st.markdown("#### Dépenses & Fréquence par Segment")
        fig_sc = px.scatter(data, x="Frequence", y="Depense",
                            color="Segment_Label", size="RFM_Score",
                            hover_data=["Client_ID","Risque_Churn"],
                            color_discrete_sequence=SEG_COLORS,
                            template="plotly_dark", height=360)
        fig_sc.update_layout(**plotly_cfg())
        st.plotly_chart(fig_sc, use_container_width=True)

    with col_b:
        st.markdown("#### Répartition Segments")
        fig_pie = px.pie(data, names="Segment_Label",
                         color="Segment_Label",
                         color_discrete_sequence=SEG_COLORS,
                         hole=0.55, template="plotly_dark", height=360)
        fig_pie.update_layout(**plotly_cfg())
        fig_pie.update_traces(textposition='outside', textfont_size=12)
        st.plotly_chart(fig_pie, use_container_width=True)

    col_c, col_d = st.columns(2)
    with col_c:
        st.markdown("#### Distribution des Dépenses par Segment")
        fig_box = px.box(data, x="Segment_Label", y="Depense",
                         color="Segment_Label",
                         color_discrete_sequence=SEG_COLORS,
                         template="plotly_dark", height=300)
        fig_box.update_layout(**plotly_cfg())
        st.plotly_chart(fig_box, use_container_width=True)

    with col_d:
        st.markdown("#### Distribution du Risque de Churn")
        fig_h = px.histogram(data, x="Risque_Churn", nbins=30,
                             color_discrete_sequence=[COLORS["accent"]],
                             template="plotly_dark", height=300)
        fig_h.add_vline(x=0.5, line_dash="dash", line_color=COLORS["danger"],
                        annotation_text="Seuil 50%", annotation_position="top right")
        fig_h.update_layout(**plotly_cfg())
        st.plotly_chart(fig_h, use_container_width=True)

    section_hr()
    st.markdown("#### 💡 Insights Automatiques")
    i1, i2, i3 = st.columns(3)
    pct_risk = round(high_risk_n / total_clients * 100, 1)
    with i1:
        st.markdown(f'<div class="insight-card danger"><strong style="color:#ff4b6e">{high_risk_n} clients ({pct_risk}%)</strong> présentent un risque de churn élevé. Action immédiate recommandée.</div>', unsafe_allow_html=True)
    with i2:
        top_seg = data.groupby("Segment_Label")["Depense"].mean().idxmax()
        top_avg = int(data.groupby("Segment_Label")["Depense"].mean().max())
        st.markdown(f'<div class="insight-card">Le segment <strong style="color:#c8ff00">{top_seg}</strong> génère la dépense moyenne la plus élevée : <strong>{top_avg:,} €</strong>.</div>', unsafe_allow_html=True)
    with i3:
        st.markdown(f'<div class="insight-card success"><strong style="color:#00e5a0">{vip_count} clients VIP</strong> (RFM ≥ 13) forment le cœur de valeur de votre base. Protégez-les en priorité.</div>', unsafe_allow_html=True)


# ===================================================================
# PAGE : GESTION DES DONNÉES
# ===================================================================
elif page == "📂  Gestion des Données":
    page_header("DATA MANAGEMENT", "Gestion & Exploration des Données")

    tab1, tab2, tab3, tab4 = st.tabs(["📤 Import", "📊 Résumé", "🔍 Exploration", "⚠️ Anomalies"])

    with tab1:
        col_l, col_r = st.columns(2)
        with col_l:
            st.markdown("#### Données de Démonstration")
            st.markdown('<p style="color:#8b8ba8;font-size:0.84rem;">250 clients simulés avec 3 profils comportementaux réalistes.</p>', unsafe_allow_html=True)
            if st.button("🔄 Charger Données Démo"):
                st.session_state.data_source = "demo"
                st.session_state.file_name   = None
                st.session_state.file_bytes  = None
                st.cache_data.clear()
                st.rerun()

        with col_r:
            st.markdown("#### Importer vos Données")
            st.markdown('<p style="color:#8b8ba8;font-size:0.84rem;">Colonnes requises : <code>Client_ID, Age, Depense, Frequence</code></p>', unsafe_allow_html=True)
            uploaded = st.file_uploader("CSV ou Excel", type=["csv","xlsx","xls"], label_visibility="collapsed")
            if uploaded:
                raw_bytes = uploaded.read()
                import io as _io
                try:
                    tmp_df = pd.read_csv(_io.BytesIO(raw_bytes)) if uploaded.name.endswith(".csv") \
                             else pd.read_excel(_io.BytesIO(raw_bytes))
                    valid, msg, report = validate_uploaded_data(tmp_df)
                    if valid:
                        st.session_state.data_source = "upload"
                        st.session_state.file_name   = uploaded.name
                        st.session_state.file_bytes  = raw_bytes
                        st.cache_data.clear()
                        st.success(f"✅ {len(tmp_df)} clients importés avec succès !")
                        st.rerun()
                    else:
                        st.error(f"❌ {msg}")
                        for err in report.get("errors", []):
                            st.markdown(f"• {err}")
                        for w in report.get("warnings", []):
                            st.warning(f"⚠️ {w}")
                except Exception as e:
                    st.error(f"Erreur lecture fichier : {e}")

    with tab2:
        summary = get_data_summary(data)
        c1, c2, c3 = st.columns(3)
        c1.metric("Total Clients",   summary["total_clients"])
        c2.metric("Dépense Moyenne", f"{summary['avg_depense']:,} €")
        c3.metric("Fréquence Moy.",  f"{summary['avg_frequence']}x")
        section_hr()
        sub1, sub2 = st.columns(2)
        with sub1:
            st.markdown("**Répartition par groupe d'âge**")
            age_df = pd.DataFrame(summary["age_groups"].items(), columns=["Groupe","Clients"])
            fig_age = px.bar(age_df, x="Groupe", y="Clients",
                             color_discrete_sequence=[COLORS["accent"]],
                             template="plotly_dark", height=280)
            fig_age.update_layout(**plotly_cfg())
            st.plotly_chart(fig_age, use_container_width=True)
        with sub2:
            st.markdown("**Répartition par valeur client**")
            val_df = pd.DataFrame(summary["value_distribution"].items(), columns=["Valeur","Clients"])
            fig_val = px.pie(val_df, names="Valeur", values="Clients",
                             color_discrete_sequence=SEG_COLORS,
                             hole=0.4, template="plotly_dark", height=280)
            fig_val.update_layout(**plotly_cfg())
            st.plotly_chart(fig_val, use_container_width=True)

    with tab3:
        fc1, fc2, fc3 = st.columns(3)
        seg_filter  = fc1.multiselect("Segment", data["Segment_Label"].unique(),
                                      default=list(data["Segment_Label"].unique()))
        age_range   = fc2.slider("Âge", int(data["Age"].min()), int(data["Age"].max()),
                                 (int(data["Age"].min()), int(data["Age"].max())))
        spend_range = fc3.slider("Dépense (€)", int(data["Depense"].min()), int(data["Depense"].max()),
                                  (int(data["Depense"].min()), int(data["Depense"].max())))
        filtered = data[
            (data["Segment_Label"].isin(seg_filter)) &
            (data["Age"].between(*age_range)) &
            (data["Depense"].between(*spend_range))
        ]
        st.markdown(f'<span style="color:#8b8ba8;font-size:0.85rem;">{len(filtered)} clients correspondants</span>', unsafe_allow_html=True)
        display_cols = [c for c in ["Client_ID","Age","Depense","Frequence","Recency",
                                     "Segment_Label","Risque_Churn","RFM_Score","LTV","Customer_Type"]
                        if c in filtered.columns]
        st.dataframe(filtered[display_cols], use_container_width=True, height=480)

    with tab4:
        anomalies = detect_anomalies(data)
        st.markdown(f"**{len(anomalies)} anomalies détectées** — rapport Dépense/Fréquence atypique")
        if not anomalies.empty:
            fig_anom = px.scatter(anomalies, x="Frequence", y="Depense",
                                  color_discrete_sequence=[COLORS["danger"]],
                                  hover_data=["Client_ID"],
                                  template="plotly_dark", height=300)
            fig_anom.update_layout(**plotly_cfg())
            st.plotly_chart(fig_anom, use_container_width=True)
            anom_cols = [c for c in ["Client_ID","Age","Depense","Frequence","Depense_per_Freq"]
                         if c in anomalies.columns]
            st.dataframe(anomalies[anom_cols].reset_index(drop=True), use_container_width=True)


# ===================================================================
# PAGE : SEGMENTATION
# ===================================================================
elif page == "🧩  Segmentation":
    page_header("RFM + ML CLUSTERING", "Segmentation Client Avancée")

    radar_data = compute_radar_data(data)
    fig_radar  = go.Figure()
    for i, (seg, values) in enumerate(radar_data["data"].items()):
        color = SEG_COLORS[i % len(SEG_COLORS)]
        fig_radar.add_trace(go.Scatterpolar(
            r=values + [values[0]],
            theta=radar_data["categories"] + [radar_data["categories"][0]],
            fill='toself', name=seg, line_color=color,
        ))
    fig_radar.update_layout(
        polar=dict(
            bgcolor='rgba(0,0,0,0)',
            radialaxis=dict(visible=True, range=[0,100], gridcolor='rgba(255,255,255,0.08)'),
            angularaxis=dict(gridcolor='rgba(255,255,255,0.08)')
        ),
        template="plotly_dark", height=480, **plotly_cfg()
    )
    st.plotly_chart(fig_radar, use_container_width=True)

    section_hr()
    col_v1, col_v2 = st.columns(2)
    with col_v1:
        st.markdown("#### Profils Détaillés par Segment")
        profiles = get_segment_profiles(data)
        # BUG FIX: .format() ne marche que sur numériques
        num_profiles = profiles.select_dtypes(include='number')
        st.dataframe(num_profiles.style.format("{:.2f}"), use_container_width=True)

    with col_v2:
        st.markdown("#### Top 10 Clients VIP (RFM)")
        vip = get_vip_clients(data, top_n=10)
        st.dataframe(vip.reset_index(drop=True), use_container_width=True)

    section_hr()
    st.markdown("#### Clients à Risque par Segment")
    at_risk = get_at_risk_in_segment(data)
    if not at_risk.empty:
        def _color_risk(val):
            if isinstance(val, float):
                if val > 0.7: return "color:#ff4b6e;font-weight:700"
                if val > 0.4: return "color:#ffaa40"
                return "color:#00e5a0"
            return ""
        st.dataframe(at_risk.style.map(_color_risk, subset=["Risque_Churn"]),
                     use_container_width=True, height=380)

    section_hr()
    with st.expander("🔬 Évaluation Qualité du Clustering (Silhouette Score)"):
        with st.spinner("Calcul en cours…"):
            eval_clust = evaluate_clustering(data)
        scores_df = pd.DataFrame(eval_clust["silhouette_scores"].items(),
                                 columns=["k (clusters)","Silhouette Score"])
        fig_sil = px.line(scores_df, x="k (clusters)", y="Silhouette Score",
                          markers=True, color_discrete_sequence=[COLORS["accent"]],
                          template="plotly_dark", height=280)
        fig_sil.update_layout(**plotly_cfg())
        st.plotly_chart(fig_sil, use_container_width=True)
        st.success(f"Nombre optimal recommandé : k={eval_clust['recommended_clusters']} (score={eval_clust['best_score']})")


# ===================================================================
# PAGE : CHURN & RISQUE
# ===================================================================
elif page == "⚠️  Churn & Risque":
    page_header("PRÉDICTION ML", "Churn & Risque Client")

    high_risk = data[data["Risque_Churn"] > 0.7]
    med_risk  = data[(data["Risque_Churn"] >= 0.3) & (data["Risque_Churn"] <= 0.7)]
    low_risk  = data[data["Risque_Churn"] < 0.3]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("🔴 Risque Élevé",  len(high_risk), f"{len(high_risk)/len(data):.1%}")
    c2.metric("🟡 Risque Moyen",  len(med_risk),  f"{len(med_risk)/len(data):.1%}")
    c3.metric("🟢 Risque Faible", len(low_risk),  f"{len(low_risk)/len(data):.1%}")
    c4.metric("Précision Modèle", f"{churn_model.accuracy:.1%}", "RandomForest")

    section_hr()
    col_table, col_feat = st.columns([1.5, 1])

    with col_table:
        st.markdown("#### Top 20 Clients à Risque Élevé")
        top_risk = data.nlargest(20, "Risque_Churn")[
            ["Client_ID","Age","Depense","Frequence","Segment_Label","Risque_Churn"]
        ].reset_index(drop=True)

        def _cr(val):
            if isinstance(val, float):
                if val > 0.7: return "background-color:#2a1020;color:#ff4b6e;font-weight:700"
                if val > 0.4: return "background-color:#1a1508;color:#ffaa40"
                return "background-color:#0a1a12;color:#00e5a0"
            return ""

        st.dataframe(top_risk.style.map(_cr, subset=["Risque_Churn"]),
                     use_container_width=True, height=440)

    with col_feat:
        st.markdown("#### Importance des Variables")
        feat_imp = churn_model.get_feature_importance()
        if not feat_imp.empty:
            fig_fi = px.bar(feat_imp, x="Importance", y="Variable", orientation="h",
                            color_discrete_sequence=[COLORS["accent"]],
                            template="plotly_dark", height=280)
            fig_fi.update_layout(**plotly_cfg())
            st.plotly_chart(fig_fi, use_container_width=True)

        st.markdown("#### Simulateur Individuel")
        with st.form("churn_pred"):
            sa, sb = st.columns(2)
            sim_age  = sa.number_input("Âge",        18,  90, 35)
            sim_dep  = sb.number_input("Dépense (€)", 0, 10000, 1500)
            sc_, sd  = st.columns(2)
            sim_freq = sc_.number_input("Fréquence",  1,  30,  8)
            sim_seg  = sd.selectbox("Segment", [0,1,2],
                                    format_func=lambda x: ["Premium","Régulier","Occasionnel"][x])
            go_sim   = st.form_submit_button("🔮 Calculer")
            if go_sim:
                risk  = churn_model.predict_single(sim_age, sim_dep, sim_freq, sim_seg)
                color = COLORS["danger"] if risk > 0.7 else (COLORS["warning"] if risk > 0.4 else COLORS["success"])
                label = "ÉLEVÉ" if risk > 0.7 else ("MOYEN" if risk > 0.4 else "FAIBLE")
                st.markdown(f"""
                <div style="background:rgba(0,0,0,0.3);border:1px solid {color}33;
                            border-left:4px solid {color};border-radius:12px;
                            padding:1rem 1.3rem;margin-top:0.5rem;text-align:center;">
                    <div style="font-size:0.72rem;color:#8b8ba8;text-transform:uppercase;letter-spacing:0.1em;">Risque de Churn</div>
                    <div style="font-size:2rem;font-weight:800;color:{color};font-family:'Bricolage Grotesque',sans-serif;">{risk:.1%}</div>
                    <div style="font-size:0.78rem;color:{color};font-weight:700;">Risque {label}</div>
                </div>
                """, unsafe_allow_html=True)

    section_hr()
    st.markdown("#### 🎯 Simulateur d'Impact Marketing")
    sim_c1, sim_c2 = st.columns(2)
    action_freq  = sim_c1.slider("Augmentation Fréquence (+x)",  0, 15,   0)
    action_spend = sim_c2.slider("Augmentation Dépense (+€)",    0, 3000, 0)

    if action_freq > 0 or action_spend > 0:
        sim_df = data.copy()
        sim_df["Frequence"] += action_freq
        sim_df["Depense"]   += action_spend
        sim_m  = ChurnModel()
        sim_df = sim_m.fit_predict(sim_df)
        saved  = max(0, int((data["Risque_Churn"] > 0.5).sum()) - int((sim_df["Risque_Churn"] > 0.5).sum()))
        new_ret = round((1 - (sim_df["Risque_Churn"] > 0.5).sum() / len(sim_df)) * 100, 1)
        rc1, rc2, rc3 = st.columns(3)
        rc1.metric("Clients sauvés",          f"+{saved}")
        rc2.metric("Nouveau taux de rétention", f"{new_ret}%")
        rc3.metric("Gain revenu estimé",       f"{action_spend * len(data):,} €")


# ===================================================================
# PAGE : RECOMMANDATIONS IA
# ===================================================================
elif page == "💡  Recommandations IA":
    page_header("ENGINE IA", "Recommandations Personnalisées")

    col_left, col_right = st.columns([1, 2])
    with col_left:
        st.markdown("#### Sélectionner un Client")
        client_id = st.selectbox("ID", sorted(data["Client_ID"].unique()), label_visibility="collapsed")
        client    = data[data["Client_ID"] == client_id].iloc[0]
        rv = client.get("Risque_Churn", 0)
        rl = "ÉLEVÉ" if rv > 0.7 else ("MOYEN" if rv > 0.4 else "FAIBLE")
        rc = COLORS["danger"] if rv > 0.7 else (COLORS["warning"] if rv > 0.4 else COLORS["success"])
        st.markdown(f"""
        <div class="client-profile-box" style="margin-top:0.8rem;">
            <div style="font-size:0.68rem;color:#8b8ba8;text-transform:uppercase;letter-spacing:0.1em;margin-bottom:0.8rem;">Client #{client_id}</div>
            <div class="stat-row"><span class="stat-label">Segment</span><span class="stat-value">{client.get('Segment_Label','N/A')}</span></div>
            <div class="stat-row"><span class="stat-label">Âge</span><span class="stat-value">{int(client.get('Age',0))} ans</span></div>
            <div class="stat-row"><span class="stat-label">Dépense</span><span class="stat-value">{int(client.get('Depense',0)):,} €</span></div>
            <div class="stat-row"><span class="stat-label">Fréquence</span><span class="stat-value">{int(client.get('Frequence',0))}x</span></div>
            <div class="stat-row"><span class="stat-label">RFM Score</span><span class="stat-value">{int(client.get('RFM_Score',0))}/15</span></div>
            <div class="stat-row"><span class="stat-label">LTV Estimé</span><span class="stat-value">{int(client.get('LTV',0)):,} €</span></div>
            <div class="stat-row">
                <span class="stat-label">Risque Churn</span>
                <span style="color:{rc};font-weight:700;font-size:0.82rem;">{rv:.1%} — {rl}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col_right:
        method = st.radio("Méthode", ["collaborative","popularity"], horizontal=True,
                          format_func=lambda x: "🤝 Collaboratif" if x == "collaborative" else "🌟 Popularité")
        reco = rec_engine.recommend(data, client_id, method=method, top_n=8)
        st.markdown("#### Produits Recommandés")
        if reco:
            rcols = st.columns(4)
            for i, prod in enumerate(reco):
                rcols[i % 4].markdown(f'<div class="reco-card">✨<br>{prod}</div>', unsafe_allow_html=True)
        else:
            st.info("Aucune recommandation disponible.")

        section_hr()
        st.markdown("#### Top Produits Globaux")
        global_stats = rec_engine.get_global_stats(data).head(10)
        fig_prod = px.bar(global_stats, x="Achats", y="Produit", orientation="h",
                          color_discrete_sequence=[COLORS["accent"]],
                          template="plotly_dark", height=300)
        fig_prod.update_layout(**plotly_cfg())
        st.plotly_chart(fig_prod, use_container_width=True)


# ===================================================================
# PAGE : ANALYTICS & LTV
# ===================================================================
elif page == "📊  Analytics & LTV":
    page_header("ADVANCED ANALYTICS", "Lifetime Value & Prédictions")

    with st.spinner("Entraînement modèle LTV…"):
        df_ltv, _ = analytics.predict_future_ltv(data)

    lc1, lc2, lc3, lc4 = st.columns(4)
    lc1.metric("LTV Moyen Réel",    f"{int(df_ltv['LTV'].mean()):,} €")
    lc2.metric("LTV Moyen Prédit",  f"{int(df_ltv['Predicted_LTV'].mean()):,} €")
    lc3.metric("LTV Max",           f"{int(df_ltv['LTV'].max()):,} €")
    lc4.metric("LTV Total Base",    f"{int(df_ltv['LTV'].sum()):,} €")

    section_hr()
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### LTV Réel vs Prédit (Top 50)")
        sample = df_ltv.nlargest(50, "LTV").reset_index(drop=True)
        fig_ltv = go.Figure()
        fig_ltv.add_trace(go.Bar(name="LTV Réel",   x=sample["Client_ID"].astype(str),
                                  y=sample["LTV"],           marker_color=COLORS["accent"]))
        fig_ltv.add_trace(go.Bar(name="LTV Prédit", x=sample["Client_ID"].astype(str),
                                  y=sample["Predicted_LTV"], marker_color=COLORS["info"]))
        fig_ltv.update_layout(barmode='group', template="plotly_dark", height=360, **plotly_cfg())
        st.plotly_chart(fig_ltv, use_container_width=True)

    with col2:
        st.markdown("#### LTV Moyen par Segment")
        ltv_seg = df_ltv.groupby("Segment_Label")[["LTV","Predicted_LTV"]].mean().reset_index()
        fig_sl  = px.bar(
            ltv_seg.melt(id_vars="Segment_Label", value_vars=["LTV","Predicted_LTV"]),
            x="Segment_Label", y="value", color="variable",
            barmode="group",
            color_discrete_sequence=[COLORS["accent"], COLORS["info"]],
            labels={"value":"LTV (€)","variable":"Type"},
            template="plotly_dark", height=360,
        )
        fig_sl.update_layout(**plotly_cfg())
        st.plotly_chart(fig_sl, use_container_width=True)

    section_hr()
    st.markdown("#### Données LTV — Top 30 Clients")
    # BUG FIX: exclure colonnes catégorielles incompatibles avec .style.format
    safe_cols = [c for c in ["Client_ID","Segment_Label","Depense","Frequence",
                               "Risque_Churn","LTV","Predicted_LTV"] if c in df_ltv.columns]
    st.dataframe(df_ltv[safe_cols].nlargest(30, "LTV").reset_index(drop=True),
                 use_container_width=True)


# ===================================================================
# PAGE : RAPPORTS & EXPORT
# ===================================================================
elif page == "📈  Rapports & Export":
    page_header("REPORTING", "Génération de Rapports Professionnels")

    kc1, kc2, kc3 = st.columns(3)
    kc1.metric("Clients dans le rapport",  len(data))
    kc2.metric("Segments analysés",        data["Segment_Label"].nunique())
    kc3.metric("Date de génération",       datetime.now().strftime("%d/%m/%Y %H:%M"))

    section_hr()
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        <div class="kpi-card" style="margin-bottom:1rem;">
            <div style="font-size:2rem;margin-bottom:0.5rem;">📊</div>
            <div style="font-weight:700;font-size:1rem;margin-bottom:0.3rem;">Rapport Excel Complet</div>
            <div style="color:#8b8ba8;font-size:0.8rem;">5 feuilles : Données · Segments · Top Risque · VIP · KPIs · Recommandations</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("📊 Générer Excel"):
            with st.spinner("Génération Excel…"):
                try:
                    excel_bytes = export_excel_report(data)
                    st.download_button(
                        "⬇️ Télécharger Excel",
                        excel_bytes,
                        f"FidélityIQ_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    )
                except Exception as e:
                    st.error(f"Erreur Excel : {e}")

    with col2:
        st.markdown("""
        <div class="kpi-card" style="margin-bottom:1rem;">
            <div style="font-size:2rem;margin-bottom:0.5rem;">📄</div>
            <div style="font-weight:700;font-size:1rem;margin-bottom:0.3rem;">Rapport PDF Exécutif</div>
            <div style="color:#8b8ba8;font-size:0.8rem;">Résumé exécutif · Analyse segments · Recommandations stratégiques</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("📄 Générer PDF"):
            with st.spinner("Génération PDF…"):
                try:
                    pdf_bytes = export_pdf_report(data)
                    st.download_button(
                        "⬇️ Télécharger PDF",
                        pdf_bytes,
                        f"FidélityIQ_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf",
                        mime="application/pdf"
                    )
                except Exception as e:
                    st.error(f"Erreur PDF : {e}")

    section_hr()
    st.markdown("#### 🎯 Recommandations Stratégiques")
    high_n = int((data["Risque_Churn"] > 0.7).sum())
    recs = [
        ("URGENT",  "danger",  f"Recontacter les {high_n} clients à haut risque avec des offres personnalisées"),
        ("HAUTE",   "warning", "Développer des offres cross-selling pour le segment Premium"),
        ("MOYENNE", "",        "Lancer une campagne de réactivation pour les Occasionnels"),
        ("BASSE",   "success", "Renforcer le programme de fidélité pour les Réguliers"),
    ]
    for prio, style, action in recs:
        cm = {"danger":"#ff4b6e","warning":"#ffaa40","success":"#00e5a0","":"#c8ff00"}[style]
        st.markdown(f"""
        <div class="insight-card {style}" style="display:flex;align-items:center;gap:1rem;">
            <span style="background:rgba(0,0,0,0.3);color:{cm};border:1px solid {cm}44;
                         padding:2px 10px;border-radius:99px;font-size:0.7rem;font-weight:700;white-space:nowrap;">{prio}</span>
            <span style="font-size:0.87rem;">{action}</span>
        </div>
        """, unsafe_allow_html=True)