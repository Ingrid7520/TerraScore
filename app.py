import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

from data_engine import generate_producers, get_zone_climate, score_label, recommend_credit
from styles import CSS, FA_CDN

# ─────────────────────────── Page config ────────────────────────────────────
st.set_page_config(
    page_title="TerraScore | Outil IMF",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded",
)
st.markdown(FA_CDN, unsafe_allow_html=True)
st.markdown(CSS, unsafe_allow_html=True)

# ─────────────────────────── Session state ──────────────────────────────────
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "df" not in st.session_state:
    st.session_state.df = generate_producers()

df: pd.DataFrame = st.session_state.df

# ════════════════════════════════════════════════════════════════════════════
#  AUTH  (un seul type d'utilisateur : agent IMF)
# ════════════════════════════════════════════════════════════════════════════
IMF_USERS = {
    "imf@terrascore.ci": "imf123",
}

def login_page():
    with st.sidebar:
        st.markdown("""
        <div class='sb-logo'>
          <div class='logo-icon'><i class='fa-solid fa-seedling' style='color:white'></i></div>
          <div class='logo-name'>TerraScore</div>
          <div class='logo-sub'>Outil IMF · Filière Riz · Côte d'Ivoire</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("""
    <div class='login-wrapper'>
      <div class='login-card'>
        <div class='lc-icon'><i class='fa-solid fa-seedling'></i></div>
        <h2>TerraScore</h2>
        <p class='lc-sub'>
          Moteur de scoring hybride IA · Filière Riz · Côte d'Ivoire<br>
          <span style='font-size:.8rem;opacity:.7'>Réservé aux agents des Institutions de Microfinance (IMF)</span>
        </p>
        <div style='margin-bottom:1.4rem;display:flex;gap:.5rem;justify-content:center;flex-wrap:wrap'>
          <span class='demo-pill'><i class='fa-solid fa-mobile-screen'></i> Signaux Mobile Money</span>
          <span class='demo-pill'><i class='fa-solid fa-satellite'></i> Indice climatique GPS</span>
          <span class='demo-pill'><i class='fa-solid fa-gauge-high'></i> TerraScore hybride</span>
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    _, col, _ = st.columns([1, 1.2, 1])
    with col:
        st.markdown("<div style='height:.8rem'></div>", unsafe_allow_html=True)
        with st.form("login_form"):
            email = st.text_input("Email agent IMF", placeholder="imf@terrascore.ci")
            pwd   = st.text_input("Mot de passe", type="password")
            submitted = st.form_submit_button("Se connecter", use_container_width=True)
        if submitted:
            if IMF_USERS.get(email) == pwd:
                st.session_state.logged_in = True
                st.rerun()
            else:
                st.error("Identifiants incorrects.")
        with st.expander("Compte de démonstration"):
            st.code("imf@terrascore.ci  /  imf123", language=None)


# ════════════════════════════════════════════════════════════════════════════
#  SIDEBAR
# ════════════════════════════════════════════════════════════════════════════
def sidebar():
    with st.sidebar:
        st.markdown("""
        <div class='sb-logo'>
          <div class='logo-icon'><i class='fa-solid fa-seedling' style='color:white'></i></div>
          <div class='logo-name'>TerraScore</div>
          <div class='logo-sub'>Outil IMF · Filière Riz · Côte d'Ivoire</div>
        </div>
        <div class='role-badge'>
          <div class='rb-icon' style='background:#1e40af22'>
            <i class='fa-solid fa-building-columns' style='color:#1e40af'></i>
          </div>
          <div>
            <div class='rb-label'>Connecté en tant que</div>
            <div class='rb-name'>Agent IMF</div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        st.divider()
        st.markdown(
            "<span style='font-size:.72rem;font-weight:700;letter-spacing:.07em;"
            "text-transform:uppercase;color:#64748b'>Filtres portefeuille</span>",
            unsafe_allow_html=True
        )
        all_types  = ["Tous"] + sorted(df["type_client"].unique().tolist())
        type_sel   = st.selectbox("Type de client", options=all_types)
        all_zones  = sorted(df["zone"].unique().tolist())
        zones_sel  = st.multiselect("Zones", options=all_zones, default=all_zones)
        saison_sel = st.selectbox("Saison", options=["Toutes"] + df["saison"].unique().tolist())

        st.divider()
        if st.button("Déconnexion", use_container_width=True):
            st.session_state.logged_in = False
            st.rerun()
        st.markdown(
            "<div style='text-align:center;margin-top:.5rem;font-size:.68rem;color:#475569'>"
            "RARM Challenge 2026 · RIMRAE</div>",
            unsafe_allow_html=True
        )
        return type_sel, zones_sel, saison_sel


def apply_filters(type_sel, zones_sel, saison_sel):
    mask = df["zone"].isin(zones_sel)
    if saison_sel != "Toutes":
        mask &= df["saison"] == saison_sel
    if type_sel != "Tous":
        mask &= df["type_client"] == type_sel
    return df[mask].copy()


# ════════════════════════════════════════════════════════════════════════════
#  HELPERS UI
# ════════════════════════════════════════════════════════════════════════════
def kpi_card(value, label, color="#1e40af", icon="fa-solid fa-chart-line"):
    formatted = f"{value:,}" if isinstance(value, (int, float)) else str(value)
    return (
        f"<div class='kpi-card' style='--kpi-color:{color}'>"
        f"<i class='{icon} kpi-icon'></i>"
        f"<div class='kpi-label'>{label}</div>"
        f"<div class='kpi-value'>{formatted}</div>"
        f"</div>"
    )


def score_badge(s: int) -> str:
    if s >= 70:   cls, txt = "score-green",  "Excellent"
    elif s >= 50: cls, txt = "score-yellow", "Acceptable"
    elif s >= 35: cls, txt = "score-orange", "Risqué"
    else:         cls, txt = "score-red",    "Très risqué"
    return f"<span class='score-pill {cls}'>{s}/100 · {txt}</span>"


def gauge_chart(value: int, title: str = "TerraScore") -> go.Figure:
    color = "#22c55e" if value >= 70 else "#f59e0b" if value >= 50 else "#f97316" if value >= 35 else "#ef4444"
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=value,
        delta={"reference": 50, "valueformat": ".0f"},
        title={"text": title, "font": {"size": 16, "family": "Plus Jakarta Sans"}},
        gauge={
            "axis": {"range": [0, 100], "tickfont": {"size": 10}},
            "bar": {"color": color, "thickness": .25},
            "bgcolor": "white", "borderwidth": 0,
            "steps": [
                {"range": [0,  35], "color": "#fee2e2"},
                {"range": [35, 50], "color": "#ffedd5"},
                {"range": [50, 70], "color": "#fef9c3"},
                {"range": [70,100], "color": "#d1fae5"},
            ],
            "threshold": {"line": {"color": color, "width": 4}, "thickness": .75, "value": value},
        },
    ))
    fig.update_layout(height=210, margin=dict(l=20, r=20, t=40, b=5),
                      font_family="Plus Jakarta Sans", paper_bgcolor="rgba(0,0,0,0)")
    return fig


def _plt(fig):
    fig.update_layout(
        font_family="Plus Jakarta Sans",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0.015)",
        margin=dict(t=40, b=10, l=10, r=10),
    )
    return fig


# ════════════════════════════════════════════════════════════════════════════
#  PIPELINE EXPLAINER  (affiché en haut du dashboard)
# ════════════════════════════════════════════════════════════════════════════
def pipeline_banner():
    st.markdown("""
    <div style='display:flex;gap:.6rem;margin-bottom:1.4rem;flex-wrap:wrap'>
      <div style='flex:1;min-width:180px;background:#fff;border-radius:14px;padding:1rem 1.1rem;
                  border:1px solid #e2e8f0;box-shadow:0 1px 4px rgba(0,0,0,.05)'>
        <div style='display:flex;align-items:center;gap:.5rem;margin-bottom:.5rem'>
          <div style='width:32px;height:32px;border-radius:9px;background:#1e40af18;
                      display:flex;align-items:center;justify-content:center'>
            <i class='fa-solid fa-mobile-screen' style='color:#1e40af;font-size:.95rem'></i>
          </div>
          <span style='font-weight:700;font-size:.85rem;color:#0f172a'>Module 1</span>
        </div>
        <div style='font-size:.78rem;color:#64748b;line-height:1.5'>
          <b style='color:#1e40af'>Score Financier</b><br>
          Flux Mobile Money · Ponctualité remboursements · Récurrence intrants · Nb IMF actives
        </div>
      </div>
      <div style='display:flex;align-items:center;color:#94a3b8;font-size:1.2rem'>
        <i class='fa-solid fa-arrow-right'></i>
      </div>
      <div style='flex:1;min-width:180px;background:#fff;border-radius:14px;padding:1rem 1.1rem;
                  border:1px solid #e2e8f0;box-shadow:0 1px 4px rgba(0,0,0,.05)'>
        <div style='display:flex;align-items:center;gap:.5rem;margin-bottom:.5rem'>
          <div style='width:32px;height:32px;border-radius:9px;background:#05966918;
                      display:flex;align-items:center;justify-content:center'>
            <i class='fa-solid fa-satellite' style='color:#059669;font-size:.95rem'></i>
          </div>
          <span style='font-weight:700;font-size:.85rem;color:#0f172a'>Module 2</span>
        </div>
        <div style='font-size:.78rem;color:#64748b;line-height:1.5'>
          <b style='color:#059669'>Risque Climatique</b><br>
          NDVI Sentinel-2 · Pluviométrie CHIRPS · Coordonnées GPS parcelle/zone
        </div>
      </div>
      <div style='display:flex;align-items:center;color:#94a3b8;font-size:1.2rem'>
        <i class='fa-solid fa-arrow-right'></i>
      </div>
      <div style='flex:1;min-width:180px;background:linear-gradient(120deg,#1e40af,#059669);
                  border-radius:14px;padding:1rem 1.1rem;box-shadow:0 4px 16px rgba(30,64,175,.2)'>
        <div style='display:flex;align-items:center;gap:.5rem;margin-bottom:.5rem'>
          <div style='width:32px;height:32px;border-radius:9px;background:rgba(255,255,255,.2);
                      display:flex;align-items:center;justify-content:center'>
            <i class='fa-solid fa-gauge-high' style='color:white;font-size:.95rem'></i>
          </div>
          <span style='font-weight:700;font-size:.85rem;color:white'>Module 3</span>
        </div>
        <div style='font-size:.78rem;color:rgba(255,255,255,.85);line-height:1.5'>
          <b style='color:white'>TerraScore Hybride</b><br>
          Score financier modulé par le facteur de risque climatique + détection surendettement croisé
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════════════════
#  VUE PRINCIPALE IMF
# ════════════════════════════════════════════════════════════════════════════
def view_imf(filtered: pd.DataFrame):
    st.markdown("""
    <div class='ts-header'>
      <h1><i class='fa-solid fa-building-columns'></i> TerraScore — Tableau de bord IMF</h1>
      <p>Évaluation de solvabilité de vos clients · Filière riz · Côte d'Ivoire</p>
    </div>""", unsafe_allow_html=True)

    pipeline_banner()

    # ── KPIs portefeuille ──────────────────────────────────────────────────
    n_total     = len(filtered)
    n_alert     = int(filtered["surendette"].sum())
    ts_moy      = int(filtered["terrascore"].mean())
    encours_tot = int(filtered["encours_imf"].sum())
    n_eligible  = int((filtered["terrascore"] >= 50).sum())

    st.markdown(
        "<div class='kpi-grid'>" +
        kpi_card(n_total,    "Clients évalués",           "#1e40af", "fa-solid fa-users") +
        kpi_card(n_eligible, "Éligibles au crédit (≥50)", "#059669", "fa-solid fa-circle-check") +
        kpi_card(n_alert,    "Alertes surendettement",    "#dc2626", "fa-solid fa-triangle-exclamation") +
        kpi_card(ts_moy,     "TerraScore moyen",          "#7c3aed", "fa-solid fa-gauge-high") +
        kpi_card(f"{encours_tot/1_000_000:.1f}M FCFA", "Encours total portefeuille", "#0891b2", "fa-solid fa-coins") +
        "</div>", unsafe_allow_html=True
    )

    tab1, tab2, tab3, tab4 = st.tabs([
        "  Portefeuille clients  ",
        "  Fiche client  ",
        "  Carte des risques  ",
        "  Alertes surendettement  ",
    ])

    # ════════════════════════════════════════════════════════════════════
    # TAB 1 — Portefeuille
    # ════════════════════════════════════════════════════════════════════
    with tab1:
        col_s, col_f = st.columns([3, 1])
        with col_s:
            search = st.text_input("Rechercher", placeholder="Nom, zone, type…")
        with col_f:
            only_alert = st.toggle("Alertes surendettement", False)

        view = filtered.copy()
        if search:
            view = view[
                view["nom"].str.contains(search, case=False) |
                view["zone"].str.contains(search, case=False) |
                view["type_client"].str.contains(search, case=False)
            ]
        if only_alert:
            view = view[view["surendette"]]

        disp = view[["uid","nom","type_client","zone","terrascore",
                     "score_financier","facteur_risque","nb_imf","surendette","saison"]].copy()
        disp.columns = ["ID","Nom","Type","Zone","TerraScore",
                        "Score Fin.","Risque Clim.","Nb IMF","⚠️ Surendetté","Saison"]
        disp["TerraScore"]    = disp["TerraScore"].apply(lambda x: f"{x}/100")
        disp["Risque Clim."]  = disp["Risque Clim."].apply(lambda x: f"{x:.0%}")
        disp["⚠️ Surendetté"] = disp["⚠️ Surendetté"].apply(lambda x: "⚠️ OUI" if x else "—")
        st.dataframe(disp, use_container_width=True, hide_index=True, height=340)

        col_a, col_b = st.columns(2)
        with col_a:
            fig_hist = px.histogram(
                view, x="terrascore", nbins=20, color="type_client",
                labels={"terrascore": "TerraScore", "type_client": "Type"},
                title="Distribution des TerraScores par type de client",
                color_discrete_map={"Producteur":"#1e40af","Commerçant":"#059669","Industriel":"#7c3aed"}
            )
            fig_hist.add_vline(x=50, line_dash="dash", line_color="#f59e0b",
                               annotation_text="Seuil éligibilité")
            fig_hist.add_vline(x=35, line_dash="dot", line_color="#ef4444",
                               annotation_text="Seuil risque élevé")
            st.plotly_chart(_plt(fig_hist), use_container_width=True)

        with col_b:
            zone_agg = filtered.groupby("zone").agg(
                ts_moy=("terrascore","mean"),
                nb=("uid","count"),
                n_alert=("surendette","sum"),
            ).reset_index().sort_values("ts_moy")
            fig_zone = px.bar(
                zone_agg, x="ts_moy", y="zone", orientation="h",
                color="ts_moy", color_continuous_scale="RdYlGn",
                text=zone_agg["nb"].apply(lambda x: f"{x} clients"),
                labels={"ts_moy":"TerraScore moyen","zone":"Zone"},
                title="TerraScore moyen par zone géographique"
            )
            fig_zone.update_traces(textposition="inside")
            st.plotly_chart(_plt(fig_zone), use_container_width=True)

        # Matrice Score Financier × Risque Climatique
        st.markdown(
            "<div class='section-title'><i class='fa-solid fa-chart-scatter'></i>"
            " Matrice solvabilité — Score Financier vs Risque Climatique</div>",
            unsafe_allow_html=True
        )
        fig_mat = px.scatter(
            filtered, x="score_financier", y="facteur_risque",
            color="terrascore", size="superficie_ha",
            color_continuous_scale="RdYlGn",
            hover_data=["nom","type_client","zone","nb_imf","surendette"],
            labels={"score_financier":"Score Financier (Module 1)",
                    "facteur_risque":"Risque Climatique (Module 2)",
                    "terrascore":"TerraScore"},
            title="Quadrants : Bon score / Risque faible = TerraScore élevé"
        )
        fig_mat.add_hline(y=0.5, line_dash="dot", line_color="#94a3b8",
                          annotation_text="Risque modéré")
        fig_mat.add_vline(x=50, line_dash="dot", line_color="#94a3b8",
                          annotation_text="Score acceptable")
        st.plotly_chart(_plt(fig_mat), use_container_width=True)

    # ════════════════════════════════════════════════════════════════════
    # TAB 2 — Fiche client
    # ════════════════════════════════════════════════════════════════════
    with tab2:
        clients = filtered["nom"].sort_values().tolist()
        selected = st.selectbox("Sélectionner un client", clients)
        row = filtered[filtered["nom"] == selected].iloc[0]

        # En-tête fiche
        tc_colors = {"Producteur":"#1e40af","Commerçant":"#059669","Industriel":"#7c3aed"}
        tc_icons  = {"Producteur":"fa-tractor","Commerçant":"fa-store","Industriel":"fa-industry"}
        tc = row["type_client"]
        tc_col = tc_colors.get(tc, "#334155")
        tc_ico = tc_icons.get(tc, "fa-user")
        st.markdown(f"""
        <div style='display:flex;align-items:center;gap:1rem;background:#fff;
                    border:1px solid #e2e8f0;border-radius:16px;padding:1.1rem 1.4rem;
                    margin-bottom:1rem;box-shadow:0 1px 4px rgba(0,0,0,.05)'>
          <div style='width:48px;height:48px;border-radius:13px;background:{tc_col}18;
                      display:flex;align-items:center;justify-content:center;flex-shrink:0'>
            <i class='fa-solid {tc_ico}' style='color:{tc_col};font-size:1.3rem'></i>
          </div>
          <div style='flex:1'>
            <div style='font-size:1.1rem;font-weight:800;color:#0f172a'>{row["nom"]}</div>
            <div style='font-size:.8rem;color:#64748b;margin-top:.1rem'>
              <span style='background:{tc_col}18;color:{tc_col};font-weight:700;
                           padding:.15rem .6rem;border-radius:20px;font-size:.75rem'>{tc}</span>
              &nbsp;·&nbsp;{row["zone"]}&nbsp;·&nbsp;{row["saison"]}
            </div>
          </div>
          <div style='text-align:right'>
            {score_badge(row["terrascore"])}
          </div>
        </div>
        """, unsafe_allow_html=True)

        col_g, col_d = st.columns([1, 2])
        with col_g:
            st.plotly_chart(gauge_chart(row["terrascore"]), use_container_width=True)
            if row["surendette"]:
                st.markdown("""
                <div class='alert-box alert-critical'>
                  <i class='fa-solid fa-triangle-exclamation'></i>
                  <div><b>Surendettement croisé détecté</b><br>
                  Cumul engagement multi-IMF + avance filière sur la même saison.
                  Capacité de remboursement compromise.</div>
                </div>""", unsafe_allow_html=True)

        with col_d:
            # Module 1 — Score financier
            st.markdown(
                "<div class='section-title'><i class='fa-solid fa-mobile-screen'></i>"
                " Module 1 — Signaux financiers comportementaux</div>",
                unsafe_allow_html=True
            )
            m1a, m1b = st.columns(2)
            m1a.metric("Score Financier", f"{row['score_financier']}/100")
            m1b.metric("Ponctualité remboursements", f"{row['ponctualite']:.0%}")
            m1a.metric("Flux MM entrants", f"{row['mobile_in']:,.0f} FCFA")
            m1b.metric("Flux MM sortants", f"{row['mobile_out']:,.0f} FCFA")
            m1a.metric("Récurrence intrants", f"{row['recurrence_intrants']:.0%}")
            m1b.metric("Diversification ventes", "Oui" if row['vente_diverse'] else "Non")
            m1a.metric("Nb IMF actives", row['nb_imf'])
            m1b.metric("Encours total IMF", f"{row['encours_imf']:,.0f} FCFA")

            # Module 2 — Risque climatique
            st.markdown(
                "<div class='section-title'><i class='fa-solid fa-satellite'></i>"
                " Module 2 — Indice de risque climatique (GPS)</div>",
                unsafe_allow_html=True
            )
            m2a, m2b, m2c = st.columns(3)
            m2a.metric("NDVI (Sentinel-2)", f"{row['ndvi']:.3f}",
                       delta="Sain" if row['ndvi'] >= 0.5 else "Stressé",
                       delta_color="normal" if row['ndvi'] >= 0.5 else "inverse")
            m2b.metric("Pluviométrie (CHIRPS)", f"{row['pluvio_mm']} mm",
                       delta=f"{row['pluvio_mm']-800:+.0f} mm vs seuil",
                       delta_color="normal" if row['pluvio_mm'] >= 800 else "inverse")
            m2c.metric("Facteur risque climatique", f"{row['facteur_risque']:.0%}",
                       delta_color="inverse")

            # Recommandation crédit
            st.markdown(
                "<div class='section-title'><i class='fa-solid fa-lightbulb'></i>"
                " Recommandation crédit TerraScore</div>",
                unsafe_allow_html=True
            )
            rec = recommend_credit(row)
            if rec["montant_fcfa"] > 0:
                r1, r2, r3 = st.columns(3)
                r1.metric("Montant recommandé", f"{rec['montant_fcfa']:,} FCFA")
                r2.metric("Taux annuel", f"{rec['taux_annuel_pct']}%")
                r3.metric("Durée", f"{rec['duree_mois']} mois")
                if row["surendette"]:
                    st.markdown("""
                    <div class='alert-box'>
                      <i class='fa-solid fa-circle-info'></i>
                      <div>Montant réduit de 50% — surendettement croisé détecté sur ce client.</div>
                    </div>""", unsafe_allow_html=True)
            else:
                st.markdown("""
                <div class='alert-box alert-critical'>
                  <i class='fa-solid fa-ban'></i>
                  <div><b>Crédit non recommandé.</b> TerraScore insuffisant (&lt;35).
                  Préconisation : accompagnement technique + réévaluation dans 3 mois.</div>
                </div>""", unsafe_allow_html=True)

    # ════════════════════════════════════════════════════════════════════
    # TAB 3 — Carte des risques
    # ════════════════════════════════════════════════════════════════════
    with tab3:
        zone_data = get_zone_climate(filtered)

        col_ka, col_kb = st.columns(2)
        with col_ka:
            ndvi_moy = filtered["ndvi"].mean()
            st.markdown(
                "<div class='kpi-grid'>" +
                kpi_card(f"{ndvi_moy:.3f}", "NDVI moyen (végétation)", "#059669", "fa-solid fa-leaf") +
                kpi_card(f"{filtered['pluvio_mm'].mean():.0f} mm", "Pluviométrie moy.", "#0891b2", "fa-solid fa-cloud-rain") +
                "</div>", unsafe_allow_html=True
            )
        with col_kb:
            risque_moy = filtered["facteur_risque"].mean()
            n_zones_critiques = int((zone_data["facteur_risque_moy"] > 0.5).sum())
            st.markdown(
                "<div class='kpi-grid'>" +
                kpi_card(f"{risque_moy:.0%}", "Risque climatique moyen", "#dc2626", "fa-solid fa-fire") +
                kpi_card(n_zones_critiques, "Zones à risque élevé (>50%)", "#f59e0b", "fa-solid fa-location-exclamation") +
                "</div>", unsafe_allow_html=True
            )

        fig_map = px.scatter_mapbox(
            zone_data, lat="lat", lon="lon",
            size="nb_producteurs",
            color="facteur_risque_moy",
            color_continuous_scale="RdYlGn_r",
            hover_name="zone",
            hover_data={
                "ndvi_moy":           ":.3f",
                "pluvio_moy":         ":.0f",
                "facteur_risque_moy": ":.0%",
                "terrascore_moy":     ":.0f",
                "nb_producteurs":     True,
                "lat": False, "lon": False,
            },
            zoom=5.5, center={"lat": 6.8, "lon": -5.5},
            mapbox_style="carto-positron",
            size_max=50,
            labels={"facteur_risque_moy": "Risque clim.", "nb_producteurs": "Clients"},
            title="Carte du risque climatique par zone — Filière riz"
        )
        fig_map.update_layout(height=480, margin=dict(t=40, b=0, l=0, r=0))
        st.plotly_chart(fig_map, use_container_width=True)

        col_c, col_d = st.columns(2)
        with col_c:
            fig_ndvi = px.bar(
                zone_data.sort_values("ndvi_moy"),
                x="ndvi_moy", y="zone", orientation="h",
                color="ndvi_moy", color_continuous_scale="Greens",
                title="NDVI moyen par zone (Sentinel-2)",
                labels={"ndvi_moy":"NDVI","zone":"Zone"}
            )
            fig_ndvi.add_vline(x=0.5, line_dash="dash", line_color="#1e40af",
                               annotation_text="Végétation saine")
            st.plotly_chart(_plt(fig_ndvi), use_container_width=True)
        with col_d:
            fig_pluv = px.bar(
                zone_data.sort_values("pluvio_moy"),
                x="pluvio_moy", y="zone", orientation="h",
                color="pluvio_moy", color_continuous_scale="Blues",
                title="Pluviométrie moyenne (CHIRPS, mm)",
                labels={"pluvio_moy":"Pluvio (mm)","zone":"Zone"}
            )
            fig_pluv.add_vline(x=800, line_dash="dash", line_color="#f59e0b",
                               annotation_text="Seuil critique riz")
            st.plotly_chart(_plt(fig_pluv), use_container_width=True)

    # ════════════════════════════════════════════════════════════════════
    # TAB 4 — Alertes surendettement croisé
    # ════════════════════════════════════════════════════════════════════
    with tab4:
        alerts = filtered[filtered["surendette"]].copy()

        if alerts.empty:
            st.markdown("""
            <div class='alert-box' style='background:#f0fdf4;border-color:#86efac;color:#14532d'>
              <i class='fa-solid fa-circle-check' style='color:#16a34a'></i>
              <div><b>Aucune alerte de surendettement croisé</b> détectée sur le périmètre filtré.</div>
            </div>""", unsafe_allow_html=True)
        else:
            st.markdown(
                f"<div class='alert-box alert-critical'>"
                f"<i class='fa-solid fa-triangle-exclamation'></i>"
                f"<div><b>{len(alerts)} client(s) en situation de surendettement croisé</b> détecté(s) —"
                f" engagement multi-IMF + avance filière cumulés sur la même saison.</div>"
                f"</div>",
                unsafe_allow_html=True
            )

            # Tableau alertes
            disp_a = alerts[[
                "uid","nom","type_client","zone","nb_imf","encours_imf",
                "avance_montant","terrascore","score_financier","facteur_risque","imf_source"
            ]].sort_values("terrascore").copy()
            disp_a.columns = ["ID","Nom","Type","Zone","Nb IMF","Encours (FCFA)",
                               "Avance filière (FCFA)","TerraScore","Score Fin.",
                               "Risque Clim.","IMF sources"]
            disp_a["TerraScore"]     = disp_a["TerraScore"].apply(lambda x: f"{x}/100")
            disp_a["Risque Clim."]   = disp_a["Risque Clim."].apply(lambda x: f"{x:.0%}")
            st.dataframe(disp_a, use_container_width=True, hide_index=True)

            # Graphiques
            col_e, col_f2 = st.columns(2)
            with col_e:
                fig_enc = px.bar(
                    alerts.sort_values("encours_imf", ascending=False).head(20),
                    x="nom", y="encours_imf",
                    color="terrascore", color_continuous_scale="RdYlGn",
                    title="Encours IMF — Top 20 clients alertés",
                    labels={"encours_imf":"Encours (FCFA)","nom":"Client","terrascore":"TerraScore"}
                )
                fig_enc.update_xaxes(tickangle=35)
                st.plotly_chart(_plt(fig_enc), use_container_width=True)
            with col_f2:
                fig_imf_dist = px.histogram(
                    alerts, x="nb_imf", color="type_client",
                    title="Distribution Nb IMF actives (clients alertés)",
                    labels={"nb_imf":"Nombre IMF actives","type_client":"Type"},
                    color_discrete_map={"Producteur":"#1e40af","Commerçant":"#059669","Industriel":"#7c3aed"}
                )
                st.plotly_chart(_plt(fig_imf_dist), use_container_width=True)

            # Scatter exposition totale
            alerts["exposition_totale"] = alerts["encours_imf"] + alerts["avance_montant"]
            fig_exp = px.scatter(
                alerts, x="terrascore", y="exposition_totale",
                color="facteur_risque", size="nb_imf",
                color_continuous_scale="RdYlGn_r",
                hover_data=["nom","type_client","zone","imf_source"],
                title="Exposition totale (Encours + Avance) vs TerraScore — Clients en alerte",
                labels={"terrascore":"TerraScore","exposition_totale":"Exposition totale (FCFA)",
                        "facteur_risque":"Risque climatique"}
            )
            fig_exp.add_vline(x=35, line_dash="dash", line_color="#ef4444",
                              annotation_text="Seuil critique")
            st.plotly_chart(_plt(fig_exp), use_container_width=True)


# ════════════════════════════════════════════════════════════════════════════
#  MAIN
# ════════════════════════════════════════════════════════════════════════════
def main():
    if not st.session_state.logged_in:
        login_page()
        return

    type_sel, zones_sel, saison_sel = sidebar()
    filtered = apply_filters(type_sel, zones_sel, saison_sel)
    view_imf(filtered)


if __name__ == "__main__":
    main()
