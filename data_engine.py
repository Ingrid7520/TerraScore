import numpy as np
import pandas as pd
import hashlib
import os
import random

np.random.seed(42)
random.seed(42)

# ── Paths ──────────────────────────────────────────────────────────────────
_HERE = os.path.dirname(os.path.abspath(__file__))
_PROD_FILE   = os.path.join(_HERE, "BASE DE DONNEES PRODUCTEURS  JEUNESSE (1).xlsx")
_PROBIT_FILE = os.path.join(_HERE, "Analyse Probit AC.xlsx")

IMF_NAMES    = ["UNACOOPEC-CI", "Advans CI", "Baobab+"]
SAISONS      = ["Grande Saison 2025", "Petite Saison 2025", "Grande Saison 2026"]
CLIENT_TYPES = ["Producteur", "Commerçant", "Industriel"]
# Weight of client type in portfolio: 60% producers, 30% traders, 10% industrials
CLIENT_WEIGHTS = [0.60, 0.30, 0.10]

def _hash_id(uid: str) -> str:
    return hashlib.sha256(uid.encode()).hexdigest()[:12]

def _parse_gps(x):
    try:
        parts = str(x).split(",")
        return float(parts[1]), float(parts[0])   # returns (lat, lon)
    except:
        return None, None

def _parse_superficie(x):
    try:
        if isinstance(x, (int, float)):
            v = float(x)
            return v if 0 < v < 100 else np.nan
        s = str(x).replace("\n", " ").replace(",", ".")
        nums = []
        for tok in s.split():
            try: nums.append(float(tok))
            except: pass
        vals = [v for v in nums if 0 < v < 100]
        return float(np.mean(vals)) if vals else np.nan
    except:
        return np.nan

def _load_probit() -> pd.DataFrame:
    try:
        return pd.read_excel(_PROBIT_FILE)
    except:
        return pd.DataFrame()

def generate_producers(n: int = None) -> pd.DataFrame:
    """Load real producer data + enrich with simulated financial/climate scores."""
    rng = np.random.default_rng(42)

    # ── 1. Load real data ──────────────────────────────────────────────────
    raw = pd.read_excel(_PROD_FILE, sheet_name="Fusion")
    raw.columns = [c.strip().replace("\n", " ") for c in raw.columns]

    raw["lat"], raw["lon"] = zip(*raw[
        "COORDONNEES GPS DE LA PARCELLE (LONGITUDE, LATITUDE)"
    ].apply(_parse_gps))

    raw["superficie_ha"] = raw["SUPERFICIE (Ha)"].apply(_parse_superficie)

    # Fill missing GPS with region-level centroid (Agneby-Tiassa ≈ Agboville)
    REGION_COORDS = {
        "AGNEBY-TIASSA": (5.94, -4.23),
        "BELIER":        (6.90, -4.85),
        "B\u00c9LIER":   (6.90, -4.85),
    }
    for idx, row in raw.iterrows():
        if pd.isna(row["lat"]):
            reg = str(row.get("REGION", "")).strip()
            base_lat, base_lon = REGION_COORDS.get(reg, (6.0, -4.5))
            raw.at[idx, "lat"] = base_lat + rng.uniform(-0.3, 0.3)
            raw.at[idx, "lon"] = base_lon + rng.uniform(-0.3, 0.3)

    raw["superficie_ha"] = raw["superficie_ha"].fillna(raw["superficie_ha"].median())
    raw["superficie_ha"] = raw["superficie_ha"].clip(0.05, 20)

    # ── 2. Load Probit data for behavioural calibration ───────────────────
    probit = _load_probit()
    if not probit.empty:
        probit.columns = [c.strip().replace("\n", " ") for c in probit.columns]
        p_respect      = probit["respect_contrat"].mean()          # ~0.75
        p_formation    = probit["formation_ac"].mean()             # training rate
        p_vente_autres = probit["vente_autres_acheteurs"].mean()   # market diversification
    else:
        p_respect = 0.72; p_formation = 0.40; p_vente_autres = 0.55

    # ── 3. Enrich each client ─────────────────────────────────────────────
    N = len(raw)
    rows = []
    for i, r in raw.iterrows():
        # Assign client type probabilistically (most are producers from real data)
        type_client = rng.choice(CLIENT_TYPES, p=CLIENT_WEIGHTS)
        uid  = f"CLI-{i+1:04d}"
        nom  = str(r.get("NOM ET PRENOMS", f"Client {i+1}")).strip()
        zone = str(r.get("SOUS-PREFECTURE", r.get("DEPARTEMENT", "Agboville"))).strip()
        zone = zone.rstrip()[:20]
        coop = str(r.get("NOM DE LA COOPERATIVE PARTENAIRE", "—")).strip()
        lat  = float(r["lat"])
        lon  = float(r["lon"])
        sup  = float(r["superficie_ha"])
        sexe_raw = r.get("SEXE  (1- M /  2 - F)", 1)
        sexe = 1 if (pd.isna(sexe_raw) or sexe_raw is None) else int(sexe_raw)
        age_raw = r.get("AGE", 38)
        age  = int(age_raw) if not pd.isna(age_raw) else int(rng.integers(25, 60))

        # ── Simulated financial signals ──────────────────────────────────
        # Signal 1 : Régularité flux Mobile Money (tous types)
        # Commerçants et industriels ont des flux plus élevés
        flux_scale = {"Producteur": 1.0, "Commerçant": 2.8, "Industriel": 6.5}[type_client]
        mobile_in   = rng.lognormal(11.2, 0.7) * flux_scale
        mobile_out  = mobile_in * rng.uniform(0.45, 0.92)
        ratio_flux  = min(mobile_out / max(mobile_in, 1), 1.0)   # sortants/entrants

        # Signal 2 : Ponctualité remboursements tontines/micro-crédits
        ponctualite = rng.beta(5 * p_respect, 2)

        # Signal 3 : Récurrence achats intrants (pertinent pour producteurs,
        #            proxy = régularité achats pro pour commerçants/industriels)
        recurrence_intrants = rng.beta(4 * p_formation + 1, 2)

        # Signal 4 : Diversification ventes / clients
        vente_diverse = rng.choice([0, 1], p=[1 - p_vente_autres, p_vente_autres])

        # Signal 5 : Engagement crédit multi-IMF
        nb_imf      = rng.choice([0, 1, 2, 3], p=[0.18, 0.47, 0.25, 0.10])
        encours_imf = nb_imf * rng.lognormal(10.4, 0.6) * flux_scale

        # Signal 6 : Avance reçue (lien filière)
        avance_ind     = rng.choice([0, 1], p=[0.35, 0.65])
        avance_montant = avance_ind * rng.lognormal(10.6, 0.5) * flux_scale

        # ── Climate signals (GPS-correlated) ─────────────────────────────
        # Commerçants & industriels ont une exposition climatique indirecte
        # (dépend de la santé de leur chaîne d'approvisionnement)
        clim_exposure = {"Producteur": 1.0, "Commerçant": 0.6, "Industriel": 0.4}[type_client]
        ndvi_base  = 0.55 + (lat - 5.9) * 0.08
        ndvi       = float(np.clip(rng.normal(ndvi_base, 0.08), 0.15, 0.92))
        pluvio_mm  = float(np.clip(rng.normal(920 + (lat - 5.9) * 40, 160), 300, 1600))
        risque_mkt = float(rng.uniform(0.05, 0.35)) + (0.15 if not vente_diverse else 0)

        # ══ MODULE 1 — Score financier (comportemental) ══════════════════
        # Basé sur signaux comportementaux Mobile Money + ponctualité + intrants
        score_fin_raw = (
            0.30 * ponctualite +
            0.20 * min(mobile_in / (250_000 * flux_scale), 1) +
            0.15 * recurrence_intrants +
            0.12 * (1 - min(encours_imf / (500_000 * flux_scale), 1)) +
            0.10 * vente_diverse +
            0.08 * (1 - ratio_flux * 0.5) +
            0.05 * min(sup / 5, 1) +
            rng.normal(0, 0.04)
        )
        score_financier = int(np.clip(score_fin_raw * 100, 5, 98))

        # ══ MODULE 2 — Facteur de risque climatique (GPS + NDVI + Pluvio) ═
        # Pour producteurs : impact direct. Pour commerçants/industriels : indirect
        facteur_risque_brut = float(np.clip(
            0.40 * (1 - ndvi) +
            0.30 * (1 - min(pluvio_mm / 1200, 1)) +
            0.30 * risque_mkt +
            rng.normal(0, 0.03),
            0.05, 0.95
        ))
        facteur_risque = float(np.clip(facteur_risque_brut * clim_exposure, 0.03, 0.90))

        # ══ MODULE 3 — TerraScore hybride ════════════════════════════════
        # Score financier modulé par le risque climatique
        terrascore = int(np.clip(
            score_financier * (1 - 0.50 * facteur_risque),
            5, 95
        ))

        # ══ Détection surendettement croisé ══════════════════════════════
        surendette = bool(
            (avance_ind == 1 and nb_imf >= 2) or
            (encours_imf > 400_000 * flux_scale and avance_montant > 100_000 * flux_scale)
        )

        imf_src = ", ".join(random.sample(IMF_NAMES, min(nb_imf, 3))) if nb_imf > 0 else "Aucun"

        rows.append(dict(
            uid=uid,
            hash_id=_hash_id(uid),
            nom=nom,
            type_client=type_client,
            zone=zone,
            coop=coop,
            lat=round(lat, 5),
            lon=round(lon, 5),
            sexe="Homme" if sexe == 1 else "Femme",
            age=age,
            filiere="Riz",
            superficie_ha=round(sup, 3),
            mobile_in=round(mobile_in),
            mobile_out=round(mobile_out),
            ratio_flux=round(ratio_flux, 3),
            ponctualite=round(ponctualite, 3),
            recurrence_intrants=round(recurrence_intrants, 3),
            vente_diverse=vente_diverse,
            avance_industrielle=avance_ind,
            avance_montant=round(avance_montant),
            nb_imf=nb_imf,
            encours_imf=round(encours_imf),
            imf_source=imf_src,
            ndvi=round(ndvi, 3),
            pluvio_mm=round(pluvio_mm),
            facteur_risque=round(facteur_risque, 3),
            score_financier=score_financier,
            terrascore=terrascore,
            surendette=surendette,
            saison=random.choice(SAISONS),
        ))

    return pd.DataFrame(rows)


# Alias kept for compatibility
generate_clients = generate_producers


def get_zone_climate(df: pd.DataFrame) -> pd.DataFrame:
    agg = df.groupby("zone").agg(
        ndvi_moy=("ndvi", "mean"),
        pluvio_moy=("pluvio_mm", "mean"),
        facteur_risque_moy=("facteur_risque", "mean"),
        nb_producteurs=("uid", "count"),
        terrascore_moy=("terrascore", "mean"),
        surendettes=("surendette", "sum"),
        encours_total=("encours_imf", "sum"),
        avances_total=("avance_montant", "sum"),
        superficie_totale=("superficie_ha", "sum"),
        lat=("lat", "mean"),
        lon=("lon", "mean"),
    ).reset_index()
    # Prime paramétrique simulée (FCFA/ha)
    agg["prime_parametrique"] = (agg["facteur_risque_moy"] * 85_000 + 15_000).astype(int)
    agg["indice_sinistre_pct"] = (agg["facteur_risque_moy"] * 60).round(1)
    return agg


def score_label(s: int) -> str:
    if s >= 70: return "Excellent"
    if s >= 50: return "Acceptable"
    if s >= 35: return "Risqué"
    return "Très risqué"


def recommend_credit(row: pd.Series) -> dict:
    ts = row["terrascore"]
    base = 300_000
    if ts >= 70:
        montant = int(row["mobile_in"] * 2.5)
        taux    = 12
        duree   = 12
    elif ts >= 50:
        montant = int(row["mobile_in"] * 1.5)
        taux    = 18
        duree   = 9
    elif ts >= 35:
        montant = int(row["mobile_in"] * 0.8)
        taux    = 24
        duree   = 6
    else:
        montant = 0
        taux    = None
        duree   = None
    montant = max(montant, base) if montant > 0 else 0
    if row["surendette"]:
        montant = int(montant * 0.5)
    return {"montant_fcfa": montant, "taux_annuel_pct": taux, "duree_mois": duree}
