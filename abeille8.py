#!/usr/bin/env python3
"""
ApiTrack Pro – Application de gestion apicole professionnelle
Streamlit + Python + SQLite
Fonctionnalités : IA multi-fournisseurs, QR codes, vocation des ruches,
questionnaire apiculteur (FR/EN/AR), pedigree, morphométrie, transhumance.
"""

import streamlit as st
import pandas as pd
import numpy as np
import sqlite3
import hashlib
import json
import os
import datetime
from pathlib import Path
import base64
import urllib.request
import urllib.parse
import re

import plotly.express as px
import plotly.graph_objects as go

try:
    import folium
    from streamlit_folium import st_folium
    FOLIUM_OK = True
except ImportError:
    FOLIUM_OK = False

try:
    import anthropic
    ANTHROPIC_OK = True
except ImportError:
    ANTHROPIC_OK = False

try:
    import cv2
    CV2_OK = True
except ImportError:
    CV2_OK = False

try:
    import qrcode
    from io import BytesIO as _BytesIO_QR
    QR_OK = True
except ImportError:
    QR_OK = False

try:
    from pyzbar.pyzbar import decode as qr_decode
    from PIL import Image as PILImage
    from io import BytesIO as _BytesIO_QRSCAN
    QR_SCAN_OK = True
except ImportError:
    QR_SCAN_OK = False


# ════════════════════════════════════════════════════════════════════════════
# TRADUCTIONS — FR / EN / AR
# ════════════════════════════════════════════════════════════════════════════
TRANSLATIONS = {
    "en": {
        "app_name": "ApiTrack Pro", "app_subtitle": "Beekeeping Management",
        "logout": "🚪 Logout", "langue": "🌐 Language",
        "nav_dashboard": "🏠 Dashboard", "nav_ruches": "🐝 My Hives",
        "nav_inspections": "🔍 Inspections", "nav_assistant_vocal": "🎤 Voice Assistant",
        "nav_traitements": "💊 Treatments", "nav_productions": "🍯 Productions",
        "nav_morpho": "🧬 AI Morphometry", "nav_carto": "🗺️ Mapping",
        "nav_scanner_cadre": "📸 Frame Scanner", "nav_transhumance": "🚚 Transhumance",
        "nav_pedigree": "🧬 Pedigree", "nav_meteo": "☀️ Weather & Nectar",
        "nav_genetique": "📊 Genetics", "nav_flore": "🌿 Melliferous Flora",
        "nav_alertes": "⚠️ Alerts", "nav_journal": "📋 Activity Log",
        "nav_admin": "⚙️ Administration",
        "nav_elevage_reines": "👑 Queen Rearing", "nav_cellules_royales": "🔬 Royal Cells",
        "nav_scanner_qr": "📱 QR Scanner", "nav_questionnaire": "📋 Beekeeper Questionnaire",
        "login_user": "Username", "login_pwd": "Password",
        "login_btn": "Sign In",
        "login_error": "Incorrect credentials. (Demo: admin / admin1234)",
        "login_hint": "admin / admin1234 for the demo",
        "login_subtitle": "Professional beekeeping management",
        "dashboard_title": "## 🏠 Dashboard",
        "dashboard_season": "Spring Season 2025",
        "metric_ruches": "🐝 Active Hives", "metric_miel": "🍯 Honey Harvested (kg)",
        "metric_insp": "🔍 Inspections (30d)", "metric_varroa": "⚠️ Critical Varroa",
        "chart_prod": "### 📈 Monthly Production (kg)",
        "chart_etat": "### 🐝 Hive Status",
        "alertes_actives": "### ⚠️ Active Alerts",
        "no_alert": "✅ No critical varroa alerts.",
        "ruches_title": "## 🐝 Hive Management",
        "tab_liste": "📋 Hive List", "tab_ajouter": "➕ Add a Hive",
        "export_csv": "⬇️ Export CSV",
        "supprimer_ruche": "### 🗑️ Delete a Hive",
        "choisir_ruche": "Choose the hive to delete",
        "btn_supprimer": "⚠️ Delete permanently",
        "nouvelle_ruche": "**New Hive**", "nom_ruche": "Name / Queen*",
        "race": "Race", "date_install": "Installation Date",
        "localisation_label": "Location", "btn_ajouter": "✅ Add Hive",
        "notes": "Notes",
        "insp_title": "## 🔍 Inspections",
        "tab_historique": "📋 History", "tab_nouvelle": "➕ New Inspection",
        "ruche_label": "Hive*", "date_label": "Date",
        "poids_label": "Weight (kg)", "cadres_label": "Nb Frames",
        "varroa_label": "Varroa (%)", "reine_vue_label": "Queen Seen",
        "comportement_label": "Behavior",
        "btn_enregistrer": "✅ Save Inspection",
        "evolution_varroa": "### 📈 Varroa Evolution",
        "pedigree_title": "## 🧬 Pedigree & Queen Selection",
        "tab_reines": "📋 Queen List",
        "tab_add_reine": "➕ Add Queen/Lineage",
        "tab_arbre": "🌳 Family Tree",
        "nouvelle_reine": "#### New Queen",
        "nom_reine": "Queen Name*", "ruche_associee": "Associated Hive",
        "date_naissance": "Estimated Birth Date",
        "mere": "Mother", "pere": "Father",
        "notes_perf": "Notes (characteristics, performances, etc.)",
        "btn_save_reine": "💾 Save Queen",
        "arbre_titre": "#### Family Tree (simplified view)",
        "no_reine": "No queens registered.",
        "no_genealogie": "No genealogy data available.",
        "success_reine": "✅ Queen '{}' saved.",
        "connexion_msg": "Sign In",
        "trait_title": "## 💊 Veterinary Treatments",
        "tab_encours": "📋 Ongoing & History",
        "tab_nouveau_trait": "➕ New Treatment",
        "prod_title": "## 🍯 Productions",
        "tab_recoltes": "🍯 Harvests", "tab_graphiques": "📊 Charts",
        "tab_nouvelle_rec": "➕ New Harvest",
        "meteo_title": "## ☀️ Weather & Nectar Flow — 7-day Forecast",
        "alerte_title": "## ⚠️ Alerts",
        "journal_title": "## 📋 Activity Log",
        "genetique_title": "## 📊 Genetics & Selection",
        "flore_title": "## 🌿 Melliferous Flora — Calendar",
        "scanner_title": "## 📸 Frame Scanner - AI Detection",
        "transhu_title": "## 🚚 Transhumance Prediction - Full Zone Analysis",
        "vocal_title": "## 🎤 Voice Inspection Assistant",
        "morpho_title": "## 🧬 AI Morphometry — Racial Classification",
        "carto_title": "## 🗺️ Mapping — Nectar Zones + AI Analysis",
        "admin_title": "## ⚙️ Administration",
        "tab_profil": "🏠 Apiary Profile", "tab_ia": "🤖 AI API Key",
        "tab_pwd": "🔐 Password", "tab_db": "💾 Database",
        "tab_import": "📂 Import CSV",
        "nom_rucher": "Apiary Name", "btn_sauvegarder": "💾 Save",
        "journal_vide": "Activity log is empty.",
        "no_trait": "No treatments registered.",
        "no_analyse": "No morphometric analyses registered.",
        "no_insp_vocale": "No voice inspections registered.",
        "no_analyse_cadre": "No frame analyses registered.",
        "no_transhu": "No transhumances planned.",
        "rechercher_ville": "#### 🔍 Search a City",
        "nom_ville_label": "City name",
        "centrer_btn": "📍 Center",
        "niveau_label": "🎓 User Level",
        "niveau_debutant": "🌱 Beginner",
        "niveau_intermediaire": "🐝 Intermediate",
        "niveau_expert": "🔬 Expert",
        "elevage_title": "## 👑 Queen & Drone Rearing",
        "cellules_title": "## 🔬 Royal Cell Tracking",
        "tab_elevage_reines": "👑 Queen Rearing",
        "tab_elevage_males": "♂️ Drone Rearing",
        "tab_cellules": "🔬 Royal Cells",
        "tab_generation": "🌳 Generations",
        "btn_add_cellule": "➕ Add Royal Cell",
        "stade_cellule": "Cell Stage",
        "date_greffe": "Grafting Date",
        "date_operculee": "Capping Date",
        "date_emergence": "Expected Emergence",
        "nb_cellules": "Number of Cells",
        "taux_acceptance": "Acceptance Rate (%)",
        "qualite_reine": "Queen Quality",
        "origine_reine": "Queen Origin",
        "methode_elevage": "Rearing Method",
        "ruche_eleveuse": "Starter/Finisher Hive",
        "ruche_donneuse": "Donor Hive",
        # QR
        "qr_titre": "## 📱 Scan a hive QR code",
        "qr_sous_titre": "Scan the tag on the hive to display its full record.",
        "qr_camera": "📷 Camera", "qr_importer": "🖼️ Upload image",
        "qr_take_photo": "Scan the QR code",
        "qr_upload": "Choose a QR photo",
        "qr_no_detect": "No QR code detected. Get closer or improve lighting.",
        "qr_detected": "✅ QR detected: `{code}`",
        "qr_not_recognized": "QR not recognized as an ApiTrack hive.",
        "qr_generer": "📱 Generate QR",
        "qr_download": "⬇️ Download QR (PNG)",
        "qr_introuvable": "❌ Hive ID {id} not found.",
        "qr_install_hint": "⚠️ Install `qrcode[pil]` + `pyzbar` + `pillow`",
        # Vocation
        "vocation_titre": "🎯 Hive vocation",
        "vocation_miel": "🍯 Honey", "vocation_pollen": "🌼 Pollen",
        "vocation_gelee": "👑 Royal jelly", "vocation_propolis": "🟤 Propolis",
        "vocation_non_definie": "_Vocation not set — click ✏️ in the hive list._",
        "env_titre": "🌍 Optimal environment",
        "env_paysage": "🌳 Landscape", "env_climat": "🌡️ Climate",
        "env_altitude": "⛰️ Altitude", "env_saison_pic": "🗓️ Production peak",
        "env_flore": "🌿 Associated flora",
        "env_editer_titre": "### ✏️ Edit vocation & environment",
        "env_save": "💾 Save", "env_saved": "✅ Vocation saved.",
        "env_choice_paysage": "🌳 Environment type",
        "env_choice_climat": "🌡️ Climate",
        "env_choice_altitude": "⛰️ Optimal altitude",
        "env_choice_saison": "🗓️ Production peak",
        "env_choice_flore": "🌿 Dominant melliferous flora",
        "env_section": "🌍 Optimal environment (most productive)",
        "vocation_section": "🎯 Hive vocation",
        # Questionnaire
        "q_title": "## 📋 Beekeeper Questionnaire",
        "q_subtitle": "Checkbox entry — one form per hive / colony",
        "q_tab_new": "➕ New questionnaire",
        "q_tab_list": "📋 Questionnaires",
        "q_tab_stats": "📊 Statistics",
        "q_type_label": "Questionnaire type",
        "q_type_miel": "Q1 — Wax · Propolis · Honey",
        "q_type_pollen": "Q2 — Wax · Propolis · Pollen",
        "q_type_gelee": "Q3 — Wax · Propolis · Royal Jelly",
        "q_fiche_n": "Form No.", "q_num_ruche": "Hive / colony No.",
        "q_lier_ruche": "Link to an existing hive (optional)",
        "q_none": "— None —",
        "q_q1_title": "**Q1. Production level (one box per product)**",
        "q_q1_cire": "Wax", "q_q1_propolis": "Propolis",
        "q_q1_miel": "Honey", "q_q1_pollen": "Pollen (trap)",
        "q_q1_gelee": "Royal jelly",
        "q_q1_faible_cire": "Low (< 0.5 kg)", "q_q1_moyen_cire": "Medium (0.5–1 kg)",
        "q_q1_fort_cire": "High (> 1 kg)",
        "q_q1_faible_propolis": "Low (< 50 g)", "q_q1_moyen_propolis": "Medium (50–150 g)",
        "q_q1_fort_propolis": "High (> 150 g)",
        "q_q1_faible_miel": "Low (< 10 kg)", "q_q1_moyen_miel": "Medium (10–20 kg)",
        "q_q1_fort_miel": "High (> 20 kg)",
        "q_q1_faible_pollen": "Low (< 1 kg)", "q_q1_moyen_pollen": "Medium (1–3 kg)",
        "q_q1_fort_pollen": "High (> 3 kg)",
        "q_q1_faible_gelee": "Low (< 100 g)", "q_q1_moyen_gelee": "Medium (100–300 g)",
        "q_q1_fort_gelee": "High (> 300 g)",
        "q_q1_qte_cire": "Estimated wax quantity (kg)",
        "q_q1_qte_propolis": "Estimated propolis quantity (g)",
        "q_q1_qte_produit3": "Estimated {produit} quantity (kg)",
        "q_q2_title": "**Q2. Overall disease resistance**",
        "q_q2_faible": "Low", "q_q2_moyenne": "Medium", "q_q2_forte": "High",
        "q_q2_pertes_title": "Colony losses (last 12 months)",
        "q_q2_pertes_lt10": "< 10%", "q_q2_pertes_10_30": "10–30%",
        "q_q2_pertes_gt30": "> 30%",
        "q_q3_title": "**Q3. Are strongest producers also most resistant?**",
        "q_q3_oui": "Yes", "q_q3_non": "No",
        "q_q3_aucune": "No relationship", "q_q3_ne_sait_pas": "Don't know",
        "q_q3_si_oui": "If yes, mainly for (multiple allowed)",
        "q_q4_title": "**Q4. Varroa: observed signs**",
        "q_q4_varroas_visibles": "Visible varroa on bees",
        "q_q4_chute_lange": "Heavy varroa drop on board",
        "q_q4_ailes_deformees": "Deformed wings, short abdomen",
        "q_q4_couvain_mosaique": "Patchy brood, pierced cappings",
        "q_q4_affaiblissement": "Sudden weakening in late summer",
        "q_q4_niveau_title": "Infestation level",
        "q_q4_absent": "Absent", "q_q4_faible": "Low",
        "q_q4_moyen": "Medium", "q_q4_fort": "High",
        "q_q5_title": "**Q5. Foulbrood: brood signs**",
        "q_q5_mosaique": "Irregular brood pattern",
        "q_q5_opercules": "Sunken, dark or pierced cappings",
        "q_q5_larve_filante": "Ropy larva (match test)",
        "q_q5_larves_jaunes": "Yellowish twisted larvae",
        "q_q5_odeur": "Unpleasant odour",
        "q_q5_ecailles": "Dry scales stuck in cells",
        "q_q6_title": "**Q6. Mummified larvae (chalkbrood)**",
        "q_q6_momies_blanches": "White hard mummies (chalk)",
        "q_q6_momies_grises": "Grey to black mummies",
        "q_q6_momies_plateau": "Mummies on board or entrance",
        "q_q6_printemps": "More frequent in spring / humidity",
        "q_q7_title": "**Q7. Deformed or abnormal brood**",
        "q_q7_larves_deformees": "Deformed or misplaced larvae",
        "q_q7_larves_sac": "Sac-like larvae, head raised",
        "q_q7_nymphes_mortes": "Dead pupae, chilled brood",
        "q_q7_cellules_vides": "Scattered empty cells",
        "q_q7_abeilles_malformees": "Deformed young bees",
        "q_q8_title": "**Q8. Hygienic behaviour**",
        "q_q8_faible": "Low — dead brood left over a week",
        "q_q8_moyen": "Medium — partial cleaning within days",
        "q_q8_fort": "High — cells cleaned in under 48 h",
        "q_q9_title": "**Q9. Treatments used**",
        "q_q9_aucun": "No treatment",
        "q_q9_chimiques": "Chemical (amitraz, fluvalinate…)",
        "q_q9_acides": "Organic acids (oxalic, formic)",
        "q_q9_thymol": "Thymol, essential oils, plants",
        "q_q9_autre": "Other (specify)",
        "q_q9_autre_label": "Specify treatment",
        "q_q9_nb_title": "Number of treatments per year",
        "q_q9_nb_0": "0", "q_q9_nb_1": "1", "q_q9_nb_2": "2", "q_q9_nb_3p": "3 or more",
        "q_q10_title": "**Q10. Colony aggressiveness**",
        "q_q10_douce": "Gentle", "q_q10_moyenne": "Medium",
        "q_q10_agressive": "Aggressive",
        "q_observations": "Beekeeper observations",
        "q_btn_save": "💾 Save questionnaire",
        "q_saved_ok": "✅ Questionnaire saved (form {fiche} / hive {ruche}).",
        "q_required_fiche": "⚠️ Form number and hive number required.",
        "q_no_data": "No questionnaire recorded yet.",
        "q_list_fiche": "Form", "q_list_ruche": "Hive",
        "q_list_type": "Type", "q_list_date": "Date",
        "q_list_q1_cire": "Q1 Wax", "q_list_q2": "Q2 Resistance",
        "q_list_q4": "Q4 Varroa", "q_list_q10": "Q10 Aggressiveness",
        "q_delete": "🗑️ Delete this questionnaire",
        "q_export_csv": "⬇️ Export CSV",
        "q_stats_title": "### 📊 Global statistics",
        "q_stats_total": "Total questionnaires",
        "q_stats_by_type": "Breakdown by type",
        "q_stats_production": "Production level distribution",
        "q_stats_resistance": "Resistance distribution",
        "q_stats_varroa": "Varroa level distribution",
    },
    "fr": {
        "app_name": "ApiTrack Pro", "app_subtitle": "Gestion Apicole",
        "logout": "🚪 Déconnexion", "langue": "🌐 Langue",
        "nav_dashboard": "🏠 Dashboard", "nav_ruches": "🐝 Mes ruches",
        "nav_inspections": "🔍 Inspections", "nav_assistant_vocal": "🎤 Assistant vocal",
        "nav_traitements": "💊 Traitements", "nav_productions": "🍯 Productions",
        "nav_morpho": "🧬 Morphométrie IA", "nav_carto": "🗺️ Cartographie",
        "nav_scanner_cadre": "📸 Scanner cadre", "nav_transhumance": "🚚 Transhumance",
        "nav_pedigree": "🧬 Pedigree", "nav_meteo": "☀️ Météo & Miellée",
        "nav_genetique": "📊 Génétique", "nav_flore": "🌿 Flore mellifère",
        "nav_alertes": "⚠️ Alertes", "nav_journal": "📋 Journal",
        "nav_admin": "⚙️ Administration",
        "nav_elevage_reines": "👑 Élevage reines", "nav_cellules_royales": "🔬 Cellules royales",
        "nav_scanner_qr": "📱 Scanner QR", "nav_questionnaire": "📋 Questionnaire apiculteur",
        "login_user": "Identifiant", "login_pwd": "Mot de passe",
        "login_btn": "Se connecter",
        "login_error": "Identifiants incorrects. (Démo : admin / admin1234)",
        "login_hint": "admin / admin1234 pour la démo",
        "login_subtitle": "Gestion apicole professionnelle",
        "dashboard_title": "## 🏠 Tableau de bord",
        "dashboard_season": "Saison printanière 2025",
        "metric_ruches": "🐝 Ruches actives", "metric_miel": "🍯 Miel récolté (kg)",
        "metric_insp": "🔍 Inspections (30j)", "metric_varroa": "⚠️ Varroa critique",
        "chart_prod": "### 📈 Production mensuelle (kg)",
        "chart_etat": "### 🐝 État des ruches",
        "alertes_actives": "### ⚠️ Alertes actives",
        "no_alert": "✅ Aucune alerte varroa critique en cours.",
        "ruches_title": "## 🐝 Gestion des ruches",
        "tab_liste": "📋 Liste des ruches", "tab_ajouter": "➕ Ajouter une ruche",
        "export_csv": "⬇️ Exporter CSV",
        "supprimer_ruche": "### 🗑️ Supprimer une ruche",
        "choisir_ruche": "Choisir la ruche à supprimer",
        "btn_supprimer": "⚠️ Supprimer définitivement",
        "nouvelle_ruche": "**Nouvelle ruche**", "nom_ruche": "Nom / Reine*",
        "race": "Race", "date_install": "Date d'installation",
        "localisation_label": "Localisation", "btn_ajouter": "✅ Ajouter la ruche",
        "notes": "Notes",
        "insp_title": "## 🔍 Inspections",
        "tab_historique": "📋 Historique", "tab_nouvelle": "➕ Nouvelle inspection",
        "ruche_label": "Ruche*", "date_label": "Date",
        "poids_label": "Poids (kg)", "cadres_label": "Nb cadres",
        "varroa_label": "Varroa (%)", "reine_vue_label": "Reine vue",
        "comportement_label": "Comportement",
        "btn_enregistrer": "✅ Enregistrer l'inspection",
        "evolution_varroa": "### 📈 Évolution du varroa",
        "pedigree_title": "## 🧬 Pedigree & Sélection des Reines",
        "tab_reines": "📋 Liste des reines",
        "tab_add_reine": "➕ Ajouter une reine/filiation",
        "tab_arbre": "🌳 Arbre généalogique",
        "nouvelle_reine": "#### Nouvelle reine",
        "nom_reine": "Nom de la reine*", "ruche_associee": "Ruche associée",
        "date_naissance": "Date de naissance estimée",
        "mere": "Mère", "pere": "Père",
        "notes_perf": "Notes (caractéristiques, performances, etc.)",
        "btn_save_reine": "💾 Enregistrer la reine",
        "arbre_titre": "#### Arbre généalogique (affichage simplifié)",
        "no_reine": "Aucune reine enregistrée.",
        "no_genealogie": "Aucune généalogie disponible.",
        "success_reine": "✅ Reine '{}' enregistrée.",
        "connexion_msg": "Connexion",
        "trait_title": "## 💊 Traitements vétérinaires",
        "tab_encours": "📋 En cours & historique",
        "tab_nouveau_trait": "➕ Nouveau traitement",
        "prod_title": "## 🍯 Productions",
        "tab_recoltes": "🍯 Récoltes", "tab_graphiques": "📊 Graphiques",
        "tab_nouvelle_rec": "➕ Nouvelle récolte",
        "meteo_title": "## ☀️ Météo & Miellée — Prévisions 7 jours",
        "alerte_title": "## ⚠️ Alertes",
        "journal_title": "## 📋 Journal d'activité",
        "genetique_title": "## 📊 Génétique & Sélection",
        "flore_title": "## 🌿 Flore mellifère — Calendrier",
        "scanner_title": "## 📸 Scanner de Cadre - Détection IA",
        "transhu_title": "## 🚚 Prédiction de Transhumance",
        "vocal_title": "## 🎤 Assistant Vocal d'Inspection",
        "morpho_title": "## 🧬 Morphométrie IA",
        "carto_title": "## 🗺️ Cartographie — Zones mellifères",
        "admin_title": "## ⚙️ Administration",
        "tab_profil": "🏠 Profil rucher", "tab_ia": "🤖 Clé API IA",
        "tab_pwd": "🔐 Mot de passe", "tab_db": "💾 Base de données",
        "tab_import": "📂 Import CSV",
        "nom_rucher": "Nom du rucher", "btn_sauvegarder": "💾 Sauvegarder",
        "journal_vide": "Le journal est vide.",
        "no_trait": "Aucun traitement enregistré.",
        "no_analyse": "Aucune analyse morphométrique enregistrée.",
        "no_insp_vocale": "Aucune inspection vocale enregistrée.",
        "no_analyse_cadre": "Aucune analyse enregistrée.",
        "no_transhu": "Aucune transhumance planifiée.",
        "rechercher_ville": "#### 🔍 Rechercher une ville",
        "nom_ville_label": "Nom de la ville",
        "centrer_btn": "📍 Centrer",
        "niveau_label": "🎓 Niveau utilisateur",
        "niveau_debutant": "🌱 Débutant",
        "niveau_intermediaire": "🐝 Intermédiaire",
        "niveau_expert": "🔬 Expert",
        "elevage_title": "## 👑 Élevage Reines & Mâles",
        "cellules_title": "## 🔬 Suivi Cellules Royales",
        "tab_elevage_reines": "👑 Élevage reines",
        "tab_elevage_males": "♂️ Élevage mâles",
        "tab_cellules": "🔬 Cellules royales",
        "tab_generation": "🌳 Générations",
        "btn_add_cellule": "➕ Ajouter cellule royale",
        "stade_cellule": "Stade de la cellule",
        "date_greffe": "Date de greffe",
        "date_operculee": "Date d'operculation",
        "date_emergence": "Émergence prévue",
        "nb_cellules": "Nombre de cellules",
        "taux_acceptance": "Taux d'acceptation (%)",
        "qualite_reine": "Qualité de la reine",
        "origine_reine": "Origine de la reine",
        "methode_elevage": "Méthode d'élevage",
        "ruche_eleveuse": "Ruche éleveuse",
        "ruche_donneuse": "Ruche donneuse",
        "qr_titre": "## 📱 Scanner un QR code de ruche",
        "qr_sous_titre": "Scannez l'étiquette collée sur la ruche pour afficher sa fiche complète.",
        "qr_camera": "📷 Caméra", "qr_importer": "🖼️ Importer une image",
        "qr_take_photo": "Scannez le QR code",
        "qr_upload": "Choisir une photo du QR code",
        "qr_no_detect": "Aucun QR code détecté. Rapprochez-vous ou améliorez l'éclairage.",
        "qr_detected": "✅ QR détecté : `{code}`",
        "qr_not_recognized": "QR non reconnu comme une ruche ApiTrack.",
        "qr_generer": "📱 Générer QR",
        "qr_download": "⬇️ Télécharger le QR (PNG)",
        "qr_introuvable": "❌ Ruche ID {id} introuvable.",
        "qr_install_hint": "⚠️ Installez `qrcode[pil]` + `pyzbar` + `pillow`",
        "vocation_titre": "🎯 Vocation de la ruche",
        "vocation_miel": "🍯 Miel", "vocation_pollen": "🌼 Pollen",
        "vocation_gelee": "👑 Gelée royale", "vocation_propolis": "🟤 Propolis",
        "vocation_non_definie": "_Vocation non définie — cliquez sur ✏️ dans la liste des ruches._",
        "env_titre": "🌍 Environnement optimal",
        "env_paysage": "🌳 Paysage", "env_climat": "🌡️ Climat",
        "env_altitude": "⛰️ Altitude", "env_saison_pic": "🗓️ Pic de production",
        "env_flore": "🌿 Flore associée",
        "env_editer_titre": "### ✏️ Éditer la vocation & l'environnement",
        "env_save": "💾 Enregistrer", "env_saved": "✅ Vocation enregistrée.",
        "env_choice_paysage": "🌳 Type d'environnement",
        "env_choice_climat": "🌡️ Climat",
        "env_choice_altitude": "⛰️ Altitude optimale",
        "env_choice_saison": "🗓️ Pic de production",
        "env_choice_flore": "🌿 Flore mellifère dominante",
        "env_section": "🌍 Environnement optimal (là où elle est la plus productive)",
        "vocation_section": "🎯 Vocation de la ruche",
        "q_title": "## 📋 Questionnaire apiculteur",
        "q_subtitle": "Saisie à cocher — une fiche par ruche / colonie",
        "q_tab_new": "➕ Nouveau questionnaire",
        "q_tab_list": "📋 Questionnaires",
        "q_tab_stats": "📊 Statistiques",
        "q_type_label": "Type de questionnaire",
        "q_type_miel": "Q1 — Cire · Propolis · Miel",
        "q_type_pollen": "Q2 — Cire · Propolis · Pollen",
        "q_type_gelee": "Q3 — Cire · Propolis · Gelée royale",
        "q_fiche_n": "Fiche n°", "q_num_ruche": "N° ruche / colonie",
        "q_lier_ruche": "Lier à une ruche existante (facultatif)",
        "q_none": "— Aucune —",
        "q_q1_title": "**Q1. Niveau de production (1 seule case par produit)**",
        "q_q1_cire": "Cire", "q_q1_propolis": "Propolis",
        "q_q1_miel": "Miel", "q_q1_pollen": "Pollen (trappe)",
        "q_q1_gelee": "Gelée royale",
        "q_q1_faible_cire": "Faible (< 0,5 kg)", "q_q1_moyen_cire": "Moyen (0,5 à 1 kg)",
        "q_q1_fort_cire": "Fort (> 1 kg)",
        "q_q1_faible_propolis": "Faible (< 50 g)", "q_q1_moyen_propolis": "Moyen (50 à 150 g)",
        "q_q1_fort_propolis": "Fort (> 150 g)",
        "q_q1_faible_miel": "Faible (< 10 kg)", "q_q1_moyen_miel": "Moyen (10 à 20 kg)",
        "q_q1_fort_miel": "Fort (> 20 kg)",
        "q_q1_faible_pollen": "Faible (< 1 kg)", "q_q1_moyen_pollen": "Moyen (1 à 3 kg)",
        "q_q1_fort_pollen": "Fort (> 3 kg)",
        "q_q1_faible_gelee": "Faible (< 100 g)", "q_q1_moyen_gelee": "Moyen (100 à 300 g)",
        "q_q1_fort_gelee": "Fort (> 300 g)",
        "q_q1_qte_cire": "Quantité estimée cire (kg)",
        "q_q1_qte_propolis": "Quantité estimée propolis (g)",
        "q_q1_qte_produit3": "Quantité estimée {produit} (kg)",
        "q_q2_title": "**Q2. Résistance générale aux maladies**",
        "q_q2_faible": "Faible", "q_q2_moyenne": "Moyenne", "q_q2_forte": "Forte",
        "q_q2_pertes_title": "Pertes de colonies (12 derniers mois)",
        "q_q2_pertes_lt10": "< 10 %", "q_q2_pertes_10_30": "10 à 30 %",
        "q_q2_pertes_gt30": "> 30 %",
        "q_q3_title": "**Q3. Les colonies productrices sont-elles les plus résistantes ?**",
        "q_q3_oui": "Oui", "q_q3_non": "Non",
        "q_q3_aucune": "Aucune relation observée", "q_q3_ne_sait_pas": "Ne sait pas",
        "q_q3_si_oui": "Si oui, surtout pour (plusieurs cases possibles)",
        "q_q4_title": "**Q4. Varroa : signes observés**",
        "q_q4_varroas_visibles": "Varroas visibles sur les abeilles",
        "q_q4_chute_lange": "Forte chute de varroas sur le lange",
        "q_q4_ailes_deformees": "Ailes déformées, abdomen raccourci",
        "q_q4_couvain_mosaique": "Couvain en mosaïque, opercules percés",
        "q_q4_affaiblissement": "Affaiblissement brutal en fin d'été",
        "q_q4_niveau_title": "Niveau d'infestation",
        "q_q4_absent": "Absent", "q_q4_faible": "Faible",
        "q_q4_moyen": "Moyen", "q_q4_fort": "Fort",
        "q_q5_title": "**Q5. Loque : signes sur le couvain**",
        "q_q5_mosaique": "Couvain en mosaïque",
        "q_q5_opercules": "Opercules affaissés, foncés ou percés",
        "q_q5_larve_filante": "Larve filante (test de l'allumette)",
        "q_q5_larves_jaunes": "Larves jaunâtres et tordues",
        "q_q5_odeur": "Odeur désagréable",
        "q_q5_ecailles": "Écailles sèches collées aux cellules",
        "q_q6_title": "**Q6. Larves momifiées (couvain plâtré)**",
        "q_q6_momies_blanches": "Momies blanches et dures (craie)",
        "q_q6_momies_grises": "Momies grises à noires",
        "q_q6_momies_plateau": "Momies sur le plateau ou à l'entrée",
        "q_q6_printemps": "Plus fréquentes au printemps / humidité",
        "q_q7_title": "**Q7. Couvain déformé ou anormal**",
        "q_q7_larves_deformees": "Larves déformées ou mal placées",
        "q_q7_larves_sac": "Larves en sac, tête relevée",
        "q_q7_nymphes_mortes": "Nymphes mortes, couvain refroidi",
        "q_q7_cellules_vides": "Cellules vides dispersées",
        "q_q7_abeilles_malformees": "Jeunes abeilles malformées",
        "q_q8_title": "**Q8. Comportement hygiénique**",
        "q_q8_faible": "Faible — couvain mort laissé > 1 semaine",
        "q_q8_moyen": "Moyen — nettoyage partiel en quelques jours",
        "q_q8_fort": "Fort — cellules nettoyées < 48 h",
        "q_q9_title": "**Q9. Traitements utilisés**",
        "q_q9_aucun": "Aucun traitement",
        "q_q9_chimiques": "Chimiques (amitraze, fluvalinate…)",
        "q_q9_acides": "Acides organiques (oxalique, formique)",
        "q_q9_thymol": "Thymol, huiles essentielles, plantes",
        "q_q9_autre": "Autre (à préciser)",
        "q_q9_autre_label": "Précisez le traitement",
        "q_q9_nb_title": "Nombre de traitements par an",
        "q_q9_nb_0": "0", "q_q9_nb_1": "1", "q_q9_nb_2": "2", "q_q9_nb_3p": "3 ou plus",
        "q_q10_title": "**Q10. Agressivité de la colonie**",
        "q_q10_douce": "Douce — peu de fumée, abeilles calmes",
        "q_q10_moyenne": "Moyenne — quelques piqûres, nerveuses",
        "q_q10_agressive": "Agressive — attaques en masse",
        "q_observations": "Observations ou remarques de l'apiculteur",
        "q_btn_save": "💾 Enregistrer le questionnaire",
        "q_saved_ok": "✅ Questionnaire enregistré (fiche {fiche} / ruche {ruche}).",
        "q_required_fiche": "⚠️ Le numéro de fiche et de ruche sont obligatoires.",
        "q_no_data": "Aucun questionnaire enregistré.",
        "q_list_fiche": "Fiche", "q_list_ruche": "Ruche",
        "q_list_type": "Type", "q_list_date": "Date",
        "q_list_q1_cire": "Q1 Cire", "q_list_q2": "Q2 Résistance",
        "q_list_q4": "Q4 Varroa", "q_list_q10": "Q10 Agressivité",
        "q_delete": "🗑️ Supprimer ce questionnaire",
        "q_export_csv": "⬇️ Exporter CSV",
        "q_stats_title": "### 📊 Statistiques globales",
        "q_stats_total": "Total questionnaires",
        "q_stats_by_type": "Répartition par type",
        "q_stats_production": "Répartition des niveaux de production",
        "q_stats_resistance": "Répartition de la résistance",
        "q_stats_varroa": "Répartition des niveaux de varroa",
    },
    "ar": {
        "app_name": "ApiTrack Pro", "app_subtitle": "إدارة النحل",
        "logout": "🚪 تسجيل الخروج", "langue": "🌐 اللغة",
        "nav_dashboard": "🏠 لوحة القيادة", "nav_ruches": "🐝 خلاياي",
        "nav_inspections": "🔍 التفتيشات", "nav_assistant_vocal": "🎤 المساعد الصوتي",
        "nav_traitements": "💊 العلاجات", "nav_productions": "🍯 الإنتاج",
        "nav_morpho": "🧬 القياس الشكلي", "nav_carto": "🗺️ الخرائط",
        "nav_scanner_cadre": "📸 مسح الإطار", "nav_transhumance": "🚚 الترحال",
        "nav_pedigree": "🧬 سجل الأنساب", "nav_meteo": "☀️ الطقس والرحيق",
        "nav_genetique": "📊 علم الوراثة", "nav_flore": "🌿 النباتات الرحيقية",
        "nav_alertes": "⚠️ التنبيهات", "nav_journal": "📋 السجل",
        "nav_admin": "⚙️ الإدارة",
        "nav_elevage_reines": "👑 تربية الملكات", "nav_cellules_royales": "🔬 الخلايا الملكية",
        "nav_scanner_qr": "📱 مسح QR", "nav_questionnaire": "📋 استبيان النحال",
        "login_user": "اسم المستخدم", "login_pwd": "كلمة المرور",
        "login_btn": "تسجيل الدخول",
        "login_error": "بيانات خاطئة. (تجريبي: admin / admin1234)",
        "login_hint": "admin / admin1234 للنسخة التجريبية",
        "login_subtitle": "إدارة النحل الاحترافية",
        "dashboard_title": "## 🏠 لوحة القيادة",
        "dashboard_season": "موسم الربيع 2025",
        "metric_ruches": "🐝 الخلايا النشطة", "metric_miel": "🍯 العسل المحصود (كغ)",
        "metric_insp": "🔍 التفتيشات (30 يوم)", "metric_varroa": "⚠️ فاروا حرجة",
        "chart_prod": "### 📈 الإنتاج الشهري (كغ)",
        "chart_etat": "### 🐝 حالة الخلايا",
        "alertes_actives": "### ⚠️ التنبيهات النشطة",
        "no_alert": "✅ لا توجد تنبيهات حرجة حالياً.",
        "ruches_title": "## 🐝 إدارة الخلايا",
        "tab_liste": "📋 قائمة الخلايا", "tab_ajouter": "➕ إضافة خلية",
        "export_csv": "⬇️ تصدير CSV",
        "supprimer_ruche": "### 🗑️ حذف خلية",
        "choisir_ruche": "اختر الخلية للحذف",
        "btn_supprimer": "⚠️ حذف نهائي",
        "nouvelle_ruche": "**خلية جديدة**", "nom_ruche": "الاسم / الملكة*",
        "race": "السلالة", "date_install": "تاريخ التركيب",
        "localisation_label": "الموقع", "btn_ajouter": "✅ إضافة الخلية",
        "notes": "ملاحظات",
        "insp_title": "## 🔍 التفتيشات",
        "tab_historique": "📋 السجل", "tab_nouvelle": "➕ تفتيش جديد",
        "ruche_label": "الخلية*", "date_label": "التاريخ",
        "poids_label": "الوزن (كغ)", "cadres_label": "عدد الأطر",
        "varroa_label": "فاروا (%)", "reine_vue_label": "الملكة مرئية",
        "comportement_label": "السلوك",
        "btn_enregistrer": "✅ حفظ التفتيش",
        "evolution_varroa": "### 📈 تطور الفاروا",
        "pedigree_title": "## 🧬 سجل الأنساب واختيار الملكات",
        "tab_reines": "📋 قائمة الملكات",
        "tab_add_reine": "➕ إضافة ملكة / نسب",
        "tab_arbre": "🌳 شجرة النسب",
        "nouvelle_reine": "#### ملكة جديدة",
        "nom_reine": "اسم الملكة*", "ruche_associee": "الخلية المرتبطة",
        "date_naissance": "تاريخ الميلاد التقريبي",
        "mere": "الأم", "pere": "الأب",
        "notes_perf": "ملاحظات (الخصائص، الأداء...)",
        "btn_save_reine": "💾 حفظ الملكة",
        "arbre_titre": "#### شجرة النسب (عرض مبسط)",
        "no_reine": "لا توجد ملكات مسجلة.",
        "no_genealogie": "لا توجد بيانات أنساب متاحة.",
        "success_reine": "✅ تم تسجيل الملكة '{}'.",
        "connexion_msg": "تسجيل الدخول",
        "trait_title": "## 💊 العلاجات البيطرية",
        "tab_encours": "📋 الجارية والسابقة",
        "tab_nouveau_trait": "➕ علاج جديد",
        "prod_title": "## 🍯 الإنتاج",
        "tab_recoltes": "🍯 الحصاد", "tab_graphiques": "📊 الرسوم البيانية",
        "tab_nouvelle_rec": "➕ حصاد جديد",
        "meteo_title": "## ☀️ الطقس والرحيق — توقعات 7 أيام",
        "alerte_title": "## ⚠️ التنبيهات",
        "journal_title": "## 📋 سجل النشاط",
        "genetique_title": "## 📊 علم الوراثة والانتقاء",
        "flore_title": "## 🌿 النباتات الرحيقية — التقويم",
        "scanner_title": "## 📸 مسح الإطار - الكشف بالذكاء الاصطناعي",
        "transhu_title": "## 🚚 التنبؤ بالترحال",
        "vocal_title": "## 🎤 المساعد الصوتي للتفتيش",
        "morpho_title": "## 🧬 القياس الشكلي بالذكاء الاصطناعي",
        "carto_title": "## 🗺️ الخرائط — المناطق الرحيقية",
        "admin_title": "## ⚙️ الإدارة",
        "tab_profil": "🏠 ملف المنحل", "tab_ia": "🤖 مفتاح الذكاء الاصطناعي",
        "tab_pwd": "🔐 كلمة المرور", "tab_db": "💾 قاعدة البيانات",
        "tab_import": "📂 استيراد CSV",
        "nom_rucher": "اسم المنحل", "btn_sauvegarder": "💾 حفظ",
        "journal_vide": "السجل فارغ.",
        "no_trait": "لا توجد علاجات مسجلة.",
        "no_analyse": "لا توجد تحليلات مسجلة.",
        "no_insp_vocale": "لا توجد تفتيشات صوتية مسجلة.",
        "no_analyse_cadre": "لا توجد تحليلات مسجلة.",
        "no_transhu": "لا توجد ترحالات مخططة.",
        "rechercher_ville": "#### 🔍 البحث عن مدينة",
        "nom_ville_label": "اسم المدينة",
        "centrer_btn": "📍 تمركز",
        "niveau_label": "🎓 مستوى المستخدم",
        "niveau_debutant": "🌱 مبتدئ",
        "niveau_intermediaire": "🐝 متوسط",
        "niveau_expert": "🔬 خبير",
        "elevage_title": "## 👑 تربية الملكات والذكور",
        "cellules_title": "## 🔬 متابعة الخلايا الملكية",
        "tab_elevage_reines": "👑 تربية الملكات",
        "tab_elevage_males": "♂️ تربية الذكور",
        "tab_cellules": "🔬 الخلايا الملكية",
        "tab_generation": "🌳 الأجيال",
        "btn_add_cellule": "➕ إضافة خلية ملكية",
        "stade_cellule": "مرحلة الخلية",
        "date_greffe": "تاريخ التطعيم",
        "date_operculee": "تاريخ الإغلاق",
        "date_emergence": "الخروج المتوقع",
        "nb_cellules": "عدد الخلايا",
        "taux_acceptance": "نسبة القبول (%)",
        "qualite_reine": "جودة الملكة",
        "origine_reine": "أصل الملكة",
        "methode_elevage": "طريقة التربية",
        "ruche_eleveuse": "الخلية المرباة",
        "ruche_donneuse": "الخلية المانحة",
        "qr_titre": "## 📱 مسح رمز QR لخلية",
        "qr_sous_titre": "امسح البطاقة الملصقة على الخلية لعرض ملفها الكامل.",
        "qr_camera": "📷 الكاميرا", "qr_importer": "🖼️ تحميل صورة",
        "qr_take_photo": "امسح رمز QR",
        "qr_upload": "اختر صورة رمز QR",
        "qr_no_detect": "لم يتم اكتشاف رمز QR.",
        "qr_detected": "✅ تم اكتشاف QR: `{code}`",
        "qr_not_recognized": "QR غير معروف كخلية ApiTrack.",
        "qr_generer": "📱 إنشاء QR",
        "qr_download": "⬇️ تنزيل QR (PNG)",
        "qr_introuvable": "❌ الخلية ID {id} غير موجودة.",
        "qr_install_hint": "⚠️ ثبّت `qrcode[pil]` + `pyzbar` + `pillow`",
        "vocation_titre": "🎯 مهنة الخلية",
        "vocation_miel": "🍯 عسل", "vocation_pollen": "🌼 حبوب لقاح",
        "vocation_gelee": "👑 غذاء ملكات", "vocation_propolis": "🟤 عكبر",
        "vocation_non_definie": "_لم تُحدد المهنة._",
        "env_titre": "🌍 البيئة المثالية",
        "env_paysage": "🌳 المنظر", "env_climat": "🌡️ المناخ",
        "env_altitude": "⛰️ الارتفاع", "env_saison_pic": "🗓️ ذروة الإنتاج",
        "env_flore": "🌿 النباتات المرتبطة",
        "env_editer_titre": "### ✏️ تحرير المهنة والبيئة",
        "env_save": "💾 حفظ", "env_saved": "✅ تم حفظ المهنة.",
        "env_choice_paysage": "🌳 نوع البيئة",
        "env_choice_climat": "🌡️ المناخ",
        "env_choice_altitude": "⛰️ الارتفاع المثالي",
        "env_choice_saison": "🗓️ ذروة الإنتاج",
        "env_choice_flore": "🌿 النباتات الرحيقية السائدة",
        "env_section": "🌍 البيئة المثالية",
        "vocation_section": "🎯 مهنة الخلية",
        "q_title": "## 📋 استبيان النحال",
        "q_subtitle": "إدخال بعلامات اختيار — استبيان واحد لكل خلية",
        "q_tab_new": "➕ استبيان جديد",
        "q_tab_list": "📋 الاستبيانات",
        "q_tab_stats": "📊 الإحصائيات",
        "q_type_label": "نوع الاستبيان",
        "q_type_miel": "Q1 — شمع · عكبر · عسل",
        "q_type_pollen": "Q2 — شمع · عكبر · حبوب لقاح",
        "q_type_gelee": "Q3 — شمع · عكبر · غذاء ملكات",
        "q_fiche_n": "رقم البطاقة", "q_num_ruche": "رقم الخلية",
        "q_lier_ruche": "ربط بخلية موجودة (اختياري)",
        "q_none": "— بدون —",
        "q_q1_title": "**س1. مستوى الإنتاج (خيار واحد لكل منتج)**",
        "q_q1_cire": "الشمع", "q_q1_propolis": "العكبر",
        "q_q1_miel": "العسل", "q_q1_pollen": "حبوب اللقاح",
        "q_q1_gelee": "غذاء الملكات",
        "q_q1_faible_cire": "ضعيف (< 0.5 كغ)", "q_q1_moyen_cire": "متوسط (0.5-1 كغ)",
        "q_q1_fort_cire": "قوي (> 1 كغ)",
        "q_q1_faible_propolis": "ضعيف (< 50 غ)", "q_q1_moyen_propolis": "متوسط (50-150 غ)",
        "q_q1_fort_propolis": "قوي (> 150 غ)",
        "q_q1_faible_miel": "ضعيف (< 10 كغ)", "q_q1_moyen_miel": "متوسط (10-20 كغ)",
        "q_q1_fort_miel": "قوي (> 20 كغ)",
        "q_q1_faible_pollen": "ضعيف (< 1 كغ)", "q_q1_moyen_pollen": "متوسط (1-3 كغ)",
        "q_q1_fort_pollen": "قوي (> 3 كغ)",
        "q_q1_faible_gelee": "ضعيف (< 100 غ)", "q_q1_moyen_gelee": "متوسط (100-300 غ)",
        "q_q1_fort_gelee": "قوي (> 300 غ)",
        "q_q1_qte_cire": "الكمية المقدرة من الشمع (كغ)",
        "q_q1_qte_propolis": "الكمية المقدرة من العكبر (غ)",
        "q_q1_qte_produit3": "الكمية المقدرة من {produit} (كغ)",
        "q_q2_title": "**س2. المقاومة العامة للأمراض**",
        "q_q2_faible": "ضعيفة", "q_q2_moyenne": "متوسطة", "q_q2_forte": "قوية",
        "q_q2_pertes_title": "فقدان المستعمرات (12 شهراً)",
        "q_q2_pertes_lt10": "< 10%", "q_q2_pertes_10_30": "10-30%",
        "q_q2_pertes_gt30": "> 30%",
        "q_q3_title": "**س3. هل المستعمرات المنتجة هي الأكثر مقاومة؟**",
        "q_q3_oui": "نعم", "q_q3_non": "لا",
        "q_q3_aucune": "لا توجد علاقة", "q_q3_ne_sait_pas": "لا يعرف",
        "q_q3_si_oui": "إذا نعم، خاصةً لـ (متعدد)",
        "q_q4_title": "**س4. الفاروا: العلامات**",
        "q_q4_varroas_visibles": "فاروا مرئي على النحل",
        "q_q4_chute_lange": "تساقط كثيف على اللوح",
        "q_q4_ailes_deformees": "أجنحة مشوهة",
        "q_q4_couvain_mosaique": "حضنة متفرقة",
        "q_q4_affaiblissement": "ضعف مفاجئ",
        "q_q4_niveau_title": "مستوى الإصابة",
        "q_q4_absent": "غائب", "q_q4_faible": "ضعيف",
        "q_q4_moyen": "متوسط", "q_q4_fort": "قوي",
        "q_q5_title": "**س5. التعفن: علامات الحضنة**",
        "q_q5_mosaique": "حضنة متفرقة",
        "q_q5_opercules": "أغطية منخفضة أو داكنة",
        "q_q5_larve_filante": "يرقة مطاطية",
        "q_q5_larves_jaunes": "يرقات صفراء ملتوية",
        "q_q5_odeur": "رائحة كريهة",
        "q_q5_ecailles": "قشور جافة",
        "q_q6_title": "**س6. يرقات محنطة (حضنة جيرية)**",
        "q_q6_momies_blanches": "مومياوات بيضاء",
        "q_q6_momies_grises": "مومياوات رمادية-سوداء",
        "q_q6_momies_plateau": "على اللوح",
        "q_q6_printemps": "أكثر في الربيع",
        "q_q7_title": "**س7. حضنة مشوهة**",
        "q_q7_larves_deformees": "يرقات مشوهة",
        "q_q7_larves_sac": "يرقات كيسية",
        "q_q7_nymphes_mortes": "عذارى ميتة",
        "q_q7_cellules_vides": "خلايا فارغة",
        "q_q7_abeilles_malformees": "نحل مشوه",
        "q_q8_title": "**س8. السلوك الصحي**",
        "q_q8_faible": "ضعيف",
        "q_q8_moyen": "متوسط",
        "q_q8_fort": "قوي",
        "q_q9_title": "**س9. العلاجات**",
        "q_q9_aucun": "بدون علاج",
        "q_q9_chimiques": "كيميائية",
        "q_q9_acides": "أحماض عضوية",
        "q_q9_thymol": "ثيمول، زيوت، نباتات",
        "q_q9_autre": "أخرى",
        "q_q9_autre_label": "حدد العلاج",
        "q_q9_nb_title": "عدد العلاجات/سنة",
        "q_q9_nb_0": "0", "q_q9_nb_1": "1", "q_q9_nb_2": "2", "q_q9_nb_3p": "3 أو أكثر",
        "q_q10_title": "**س10. عدوانية المستعمرة**",
        "q_q10_douce": "هادئة", "q_q10_moyenne": "متوسطة",
        "q_q10_agressive": "عدوانية",
        "q_observations": "ملاحظات النحال",
        "q_btn_save": "💾 حفظ الاستبيان",
        "q_saved_ok": "✅ تم الحفظ (بطاقة {fiche} / خلية {ruche}).",
        "q_required_fiche": "⚠️ رقم البطاقة والخلية مطلوبان.",
        "q_no_data": "لا توجد استبيانات.",
        "q_list_fiche": "البطاقة", "q_list_ruche": "الخلية",
        "q_list_type": "النوع", "q_list_date": "التاريخ",
        "q_list_q1_cire": "س1 شمع", "q_list_q2": "س2 مقاومة",
        "q_list_q4": "س4 فاروا", "q_list_q10": "س10 عدوانية",
        "q_delete": "🗑️ حذف هذا الاستبيان",
        "q_export_csv": "⬇️ تصدير CSV",
        "q_stats_title": "### 📊 إحصائيات عامة",
        "q_stats_total": "إجمالي الاستبيانات",
        "q_stats_by_type": "التوزيع حسب النوع",
        "q_stats_production": "توزيع مستويات الإنتاج",
        "q_stats_resistance": "توزيع المقاومة",
        "q_stats_varroa": "توزيع مستويات الفاروا",
    },
}


def get_lang():
    return st.session_state.get("langue", "fr")


def T(key):
    lang = get_lang()
    val = TRANSLATIONS[lang].get(key)
    if val is not None:
        return val
    val = TRANSLATIONS["en"].get(key)
    if val is not None:
        return val
    return TRANSLATIONS["fr"].get(key, key)


def inject_rtl_css():
    if get_lang() == "ar":
        st.markdown("""
        <style>
        .stApp, .main .block-container, [data-testid="stSidebar"],
        .stMarkdown, h1, h2, h3, h4, p, label {
            direction: rtl !important;
            text-align: right !important;
            font-family: 'Segoe UI', 'Arial', sans-serif !important;
        }
        .stButton > button, [data-testid="stFormSubmitButton"] button {
            direction: rtl !important;
        }
        </style>
        """, unsafe_allow_html=True)


st.set_page_config(
    page_title="ApiTrack Pro",
    page_icon="🐝",
    layout="wide",
    initial_sidebar_state="expanded",
)

DB_PATH = "apitrack.db"


def inject_css():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');
    :root {
        --gold: #F5A623; --gold-light: #FFD07A; --gold-dark: #C8820A;
        --bg-app: #0F1117; --bg-main: #161B27; --bg-card: #1E2535;
        --bg-card2: #252D40; --bg-input: #1A2030;
        --border: #2E3A52; --border-light: #3A4A66;
        --text-primary: #F0F4FF; --text-second: #A8B4CC;
        --text-muted: #6B7A99;
        --green: #34D399; --yellow: #FBD147; --red: #F87171; --blue: #60A5FA;
    }
    .stApp { background-color: var(--bg-app) !important; color: var(--text-primary) !important; font-family: 'Inter', sans-serif !important; }
    .main .block-container { padding: 1.5rem 2rem; max-width: 1400px; background: var(--bg-main) !important; }
    .stApp p, .stApp span, .stApp div, .stApp label, .stMarkdown, .stMarkdown p { color: var(--text-primary) !important; }
    [data-testid="stSidebar"] { background: #080C14 !important; border-right: 1px solid var(--border) !important; }
    [data-testid="stSidebar"] * { color: #C8D8F0 !important; }
    [data-testid="stSidebar"] button { background: transparent !important; color: #A8B4CC !important; border: none !important; text-align: left !important; font-size: 0.875rem !important; padding: 8px 12px !important; border-radius: 6px !important; transition: all 0.15s !important; }
    [data-testid="stSidebar"] button:hover { background: rgba(245,166,35,0.12) !important; color: var(--gold-light) !important; }
    h1, h2, h3, h4, h5, h6 { color: var(--text-primary) !important; font-family: 'Inter', sans-serif !important; font-weight: 600 !important; }
    h2 { font-size: 1.4rem !important; border-bottom: 1px solid var(--border); padding-bottom: 10px; margin-bottom: 16px; }
    h3 { font-size: 1.05rem !important; color: var(--gold-light) !important; }
    [data-testid="metric-container"] { background: var(--bg-card) !important; border: 1px solid var(--border) !important; border-top: 3px solid var(--gold) !important; border-radius: 10px !important; padding: 16px !important; }
    [data-testid="stMetricValue"] { color: var(--gold-light) !important; font-size: 2rem !important; font-weight: 700 !important; }
    [data-testid="stMetricLabel"] { color: var(--text-second) !important; font-size: 0.75rem !important; text-transform: uppercase !important; letter-spacing: 0.06em !important; }
    .stButton > button { background: var(--gold-dark) !important; color: #FFFFFF !important; border: none !important; border-radius: 8px !important; font-weight: 600 !important; font-size: 0.875rem !important; padding: 8px 18px !important; transition: all 0.15s !important; }
    .stButton > button:hover { background: var(--gold) !important; transform: translateY(-1px) !important; box-shadow: 0 4px 12px rgba(245,166,35,0.3) !important; }
    .stTextInput input, .stNumberInput input, .stTextArea textarea, [data-testid="stTextInput"] input, [data-testid="stNumberInput"] input { background: var(--bg-input) !important; color: var(--text-primary) !important; border: 1.5px solid var(--border-light) !important; border-radius: 8px !important; font-size: 0.9rem !important; }
    .stTextInput input:focus, .stNumberInput input:focus, .stTextArea textarea:focus { border-color: var(--gold) !important; box-shadow: 0 0 0 2px rgba(245,166,35,0.2) !important; }
    .stTextInput label, .stNumberInput label, .stTextArea label, .stSelectbox label, .stSlider label, .stCheckbox label, .stFileUploader label { color: var(--text-second) !important; font-weight: 500 !important; font-size: 0.875rem !important; }
    [data-testid="stSelectbox"] > div > div { background: var(--bg-input) !important; color: var(--text-primary) !important; border: 1.5px solid var(--border-light) !important; border-radius: 8px !important; }
    [data-testid="stSelectbox"] span, [data-testid="stSelectbox"] p { color: var(--text-primary) !important; }
    .stDataFrame, [data-testid="stDataFrame"] { border: 1px solid var(--border) !important; border-radius: 8px !important; overflow: hidden !important; }
    .stDataFrame table { background: var(--bg-card) !important; color: var(--text-primary) !important; }
    .stDataFrame thead th { background: var(--bg-card2) !important; color: var(--gold-light) !important; font-weight: 600 !important; font-size: 0.78rem !important; padding: 10px 12px !important; }
    .stDataFrame tbody td { color: var(--text-primary) !important; background: var(--bg-card) !important; border-bottom: 1px solid var(--border) !important; padding: 8px 12px !important; }
    [data-testid="stAlert"], .stAlert { border-radius: 8px !important; border-width: 1px !important; padding: 12px 16px !important; }
    [data-testid="stTabs"] [role="tablist"] { background: var(--bg-card) !important; border-bottom: 1px solid var(--border) !important; border-radius: 8px 8px 0 0 !important; padding: 4px 8px 0 !important; }
    [data-testid="stTabs"] button[role="tab"] { color: var(--text-second) !important; font-weight: 500 !important; font-size: 0.875rem !important; background: transparent !important; border: none !important; padding: 8px 16px !important; border-bottom: 2px solid transparent !important; }
    [data-testid="stTabs"] button[role="tab"][aria-selected="true"] { color: var(--gold) !important; border-bottom: 2px solid var(--gold) !important; font-weight: 600 !important; }
    [data-testid="stTabsContent"] { background: var(--bg-card) !important; border: 1px solid var(--border) !important; border-top: none !important; border-radius: 0 0 8px 8px !important; padding: 16px !important; }
    [data-testid="stExpander"] { background: var(--bg-card) !important; border: 1px solid var(--border) !important; border-radius: 8px !important; }
    [data-testid="stExpander"] summary { color: var(--text-primary) !important; font-weight: 500 !important; background: var(--bg-card) !important; }
    [data-testid="stFileUploader"] { background: var(--bg-input) !important; border: 1.5px dashed var(--border-light) !important; border-radius: 8px !important; }
    [data-testid="stDownloadButton"] button { background: var(--bg-card2) !important; color: var(--gold-light) !important; border: 1px solid var(--gold-dark) !important; border-radius: 8px !important; font-weight: 500 !important; }
    [data-testid="stDownloadButton"] button:hover { background: var(--gold-dark) !important; color: #FFFFFF !important; }
    .api-card { background: var(--bg-card); border: 1px solid var(--border); border-radius: 10px; padding: 16px; margin-bottom: 12px; color: var(--text-primary); }
    .api-card-title { font-size: 1rem; font-weight: 600; color: var(--gold-light); margin-bottom: 10px; padding-bottom: 8px; border-bottom: 1px solid var(--border); }
    .badge-ok { background:#0D2A1F; color:#6EE7B7; border:1px solid #1A5C3A; padding:3px 10px; border-radius:20px; font-size:0.72rem; font-weight:600; }
    .badge-warn { background:#2A200A; color:#FDE68A; border:1px solid #4A3A10; padding:3px 10px; border-radius:20px; font-size:0.72rem; font-weight:600; }
    .badge-crit { background:#2A0D0D; color:#FCA5A5; border:1px solid #5C1A1A; padding:3px 10px; border-radius:20px; font-size:0.72rem; font-weight:600; }
    [data-testid="stFormSubmitButton"] button { background: var(--gold-dark) !important; color: #FFFFFF !important; font-weight: 600 !important; border-radius: 8px !important; width: 100% !important; }
    [data-testid="stFormSubmitButton"] button:hover { background: var(--gold) !important; }
    ::-webkit-scrollbar { width: 8px; height: 8px; }
    ::-webkit-scrollbar-track { background: var(--bg-app); }
    ::-webkit-scrollbar-thumb { background: var(--border-light); border-radius: 4px; }
    ::-webkit-scrollbar-thumb:hover { background: var(--gold-dark); }
    .js-plotly-plot .plotly .main-svg { background: transparent !important; }
    </style>
    """, unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════════════════
# BASE DE DONNÉES
# ════════════════════════════════════════════════════════════════════════════
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    c = conn.cursor()
    c.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        email TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );
    CREATE TABLE IF NOT EXISTS ruches (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nom TEXT NOT NULL,
        race TEXT DEFAULT 'intermissa',
        date_installation TEXT,
        localisation TEXT,
        latitude REAL,
        longitude REAL,
        statut TEXT DEFAULT 'actif',
        notes TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );
    CREATE TABLE IF NOT EXISTS inspections (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ruche_id INTEGER REFERENCES ruches(id) ON DELETE CASCADE,
        date_inspection TEXT NOT NULL,
        poids_kg REAL,
        nb_cadres INTEGER,
        varroa_pct REAL,
        reine_vue INTEGER DEFAULT 1,
        comportement TEXT DEFAULT 'calme',
        notes TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );
    CREATE TABLE IF NOT EXISTS traitements (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ruche_id INTEGER REFERENCES ruches(id) ON DELETE CASCADE,
        date_debut TEXT NOT NULL,
        date_fin TEXT,
        produit TEXT,
        pathologie TEXT,
        dose TEXT,
        duree_jours INTEGER,
        statut TEXT DEFAULT 'en_cours',
        notes TEXT
    );
    CREATE TABLE IF NOT EXISTS recoltes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ruche_id INTEGER REFERENCES ruches(id) ON DELETE CASCADE,
        date_recolte TEXT NOT NULL,
        type_produit TEXT DEFAULT 'miel',
        quantite_kg REAL,
        humidite_pct REAL,
        ph REAL,
        hda_pct REAL,
        qualite TEXT DEFAULT 'A',
        notes TEXT
    );
    CREATE TABLE IF NOT EXISTS morph_analyses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ruche_id INTEGER REFERENCES ruches(id),
        date_analyse TEXT NOT NULL,
        longueur_aile_mm REAL,
        largeur_aile_mm REAL,
        indice_cubital REAL,
        glossa_mm REAL,
        tomentum INTEGER,
        pigmentation TEXT,
        race_probable TEXT,
        confiance_json TEXT,
        specialisation TEXT,
        notes TEXT
    );
    CREATE TABLE IF NOT EXISTS zones (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nom TEXT NOT NULL,
        type_zone TEXT DEFAULT 'nectar',
        latitude REAL,
        longitude REAL,
        superficie_ha REAL,
        flore_principale TEXT,
        ndvi REAL,
        potentiel TEXT DEFAULT 'modere',
        notes TEXT
    );
    CREATE TABLE IF NOT EXISTS journal (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
        action TEXT NOT NULL,
        details TEXT,
        utilisateur TEXT DEFAULT 'admin'
    );
    CREATE TABLE IF NOT EXISTS settings (
        key TEXT PRIMARY KEY,
        value TEXT
    );
    """)
    pwd_hash = hashlib.sha256("admin1234".encode()).hexdigest()
    c.execute("INSERT OR IGNORE INTO users (username, password_hash, email) VALUES (?, ?, ?)",
              ("admin", pwd_hash, "admin@apitrack.pro"))
    _insert_demo_data(c)
    conn.commit()
    conn.close()


def _insert_demo_data(c):
    c.execute("SELECT COUNT(*) FROM ruches")
    if c.fetchone()[0] > 0:
        return
    ruches_demo = [
        ("Zitoun A", "intermissa", "2023-03-15", "Zone Atlas Nord", 34.88, 1.32, "actif"),
        ("Sahara B", "sahariensis", "2023-04-01", "Zone Jujubiers", 34.85, 1.35, "actif"),
        ("Atlas C", "hybride", "2022-05-20", "Zone Cèdres", 34.90, 1.28, "actif"),
        ("Cedre D", "intermissa", "2023-02-10", "Zone Atlas Sud", 34.82, 1.31, "actif"),
        ("Cedre E", "intermissa", "2024-03-01", "Zone Atlas Nord", 34.89, 1.33, "actif"),
        ("Oued F", "intermissa", "2024-04-15", "Bord Oued", 34.87, 1.30, "actif"),
    ]
    for r in ruches_demo:
        c.execute("INSERT INTO ruches (nom, race, date_installation, localisation, latitude, longitude, statut) VALUES (?,?,?,?,?,?,?)", r)
    today = datetime.date.today()
    for i in [
        (1, str(today), 28.4, 12, 0.8, 1, "calme", "Excellent couvain"),
        (2, str(today - datetime.timedelta(days=1)), 25.6, 10, 1.2, 1, "calme", "RAS"),
        (3, str(today - datetime.timedelta(days=2)), 22.1, 9, 2.4, 0, "nerveuse", "Reine introuvable"),
        (4, str(today - datetime.timedelta(days=3)), 26.9, 11, 1.1, 1, "très calme", "Top productrice"),
        (6, str(today - datetime.timedelta(days=1)), 19.2, 7, 3.8, 1, "agressive", "Traitement urgent"),
    ]:
        c.execute("INSERT INTO inspections (ruche_id,date_inspection,poids_kg,nb_cadres,varroa_pct,reine_vue,comportement,notes) VALUES (?,?,?,?,?,?,?,?)", i)
    for r in [
        (1, "2025-03-01", "miel", 48.0, 17.2, 3.8, None, "A"),
        (2, "2025-03-01", "miel", 32.0, 17.8, 3.9, None, "A"),
        (1, "2025-01-15", "pollen", 4.5, None, None, None, "A"),
        (4, "2025-03-15", "gelée royale", 0.6, None, None, 2.1, "A+"),
        (1, "2024-09-01", "miel", 62.0, 17.0, 3.7, None, "A"),
    ]:
        c.execute("INSERT INTO recoltes (ruche_id,date_recolte,type_produit,quantite_kg,humidite_pct,ph,hda_pct,qualite) VALUES (?,?,?,?,?,?,?,?)", r)
    c.execute("""INSERT INTO morph_analyses (ruche_id,date_analyse,longueur_aile_mm,largeur_aile_mm,indice_cubital,glossa_mm,tomentum,pigmentation,race_probable,confiance_json,specialisation) VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
              (1, str(today), 9.2, 3.1, 2.3, 6.1, 2, "Noir", "intermissa",
               json.dumps([{"race":"intermissa","confiance":72},{"race":"sahariensis","confiance":18},{"race":"hybride","confiance":8},{"race":"ligustica","confiance":2},{"race":"carnica","confiance":0}]),
               "Production miel + propolis"))
    for z in [
        ("Forêt chênes-lièges", "nectar+pollen", 34.88, 1.31, 120.0, "Quercus suber", 0.72, "élevé"),
        ("Jujubiers Est", "nectar", 34.86, 1.34, 45.0, "Ziziphus lotus", 0.65, "élevé"),
        ("Lavande Sud", "pollen", 34.83, 1.30, 18.0, "Lavandula stoechas", 0.58, "modéré"),
        ("Romarin Ouest", "nectar+pollen", 34.89, 1.28, 30.0, "Rosmarinus officinalis", 0.61, "modéré"),
    ]:
        c.execute("INSERT INTO zones (nom,type_zone,latitude,longitude,superficie_ha,flore_principale,ndvi,potentiel) VALUES (?,?,?,?,?,?,?,?)", z)
    for j in [
        ("Initialisation base de données", "Données démo insérées", "système"),
        ("Inspection R07 critique", "Varroa 3.8% — alerte générée", "admin"),
        ("Récolte enregistrée", "48 kg miel toutes fleurs, ruche R01", "admin"),
        ("Morphométrie R01", "intermissa 72% — JSON sauvegardé", "admin"),
    ]:
        c.execute("INSERT INTO journal (action,details,utilisateur) VALUES (?,?,?)", j)
    c.execute("INSERT OR IGNORE INTO settings VALUES ('rucher_nom','Rucher de l Atlas')")
    c.execute("INSERT OR IGNORE INTO settings VALUES ('localisation','Tlemcen, Algérie')")
    c.execute("INSERT OR IGNORE INTO settings VALUES ('version','3.0.0')")


def init_db_v3():
    conn = get_db()
    c = conn.cursor()
    c.executescript("""
    CREATE TABLE IF NOT EXISTS comptabilite (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date_op TEXT NOT NULL,
        type_op TEXT NOT NULL CHECK(type_op IN ('recette','depense')),
        categorie TEXT NOT NULL, description TEXT,
        montant REAL NOT NULL, ruche_id INTEGER REFERENCES ruches(id),
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );
    CREATE TABLE IF NOT EXISTS taches (
        id INTEGER PRIMARY KEY AUTOINCREMENT, titre TEXT NOT NULL, description TEXT,
        ruche_id INTEGER REFERENCES ruches(id), date_echeance TEXT NOT NULL,
        priorite TEXT DEFAULT 'normale', statut TEXT DEFAULT 'en_attente',
        categorie TEXT DEFAULT 'inspection', created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );
    CREATE TABLE IF NOT EXISTS analyses_miel (
        id INTEGER PRIMARY KEY AUTOINCREMENT, ruche_id INTEGER REFERENCES ruches(id),
        date_analyse TEXT NOT NULL, humidite_pct REAL, conductivite_ms REAL,
        couleur TEXT, cristallisation TEXT, aromes TEXT, origine_florale TEXT,
        score_qualite INTEGER, label_propose TEXT, ia_analyse TEXT, notes TEXT
    );
    CREATE TABLE IF NOT EXISTS alertes_config (
        id INTEGER PRIMARY KEY AUTOINCREMENT, type_alerte TEXT NOT NULL,
        seuil REAL, actif INTEGER DEFAULT 1, description TEXT
    );
    """)
    conn.commit()
    conn.close()


def init_db_v4():
    conn = get_db()
    c = conn.cursor()
    c.executescript("""
    CREATE TABLE IF NOT EXISTS reines (
        id INTEGER PRIMARY KEY AUTOINCREMENT, nom TEXT NOT NULL,
        ruche_id INTEGER REFERENCES ruches(id) ON DELETE SET NULL,
        mere_id INTEGER REFERENCES reines(id) ON DELETE SET NULL,
        pere_id INTEGER REFERENCES reines(id) ON DELETE SET NULL,
        date_naissance TEXT, race TEXT, origine TEXT,
        qualite TEXT DEFAULT 'standard', notes TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );
    CREATE TABLE IF NOT EXISTS inspections_vocales (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ruche_id INTEGER REFERENCES ruches(id) ON DELETE CASCADE,
        date_inspection TEXT NOT NULL, texte_original TEXT, ia_analyse TEXT,
        varroa_pct REAL, nb_cadres INTEGER, reine_vue INTEGER,
        comportement TEXT, poids_kg REAL, notes TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );
    CREATE TABLE IF NOT EXISTS analyses_cadre (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ruche_id INTEGER REFERENCES ruches(id) ON DELETE CASCADE,
        date_analyse TEXT NOT NULL, image_base64 TEXT,
        nb_abeilles INTEGER, reine_detectee INTEGER, maladies_detectees TEXT,
        varroa_visible INTEGER, couvain_sain_pct REAL,
        recommandations TEXT, ia_reponse TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );
    CREATE TABLE IF NOT EXISTS transhumances (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ruche_id INTEGER REFERENCES ruches(id) ON DELETE CASCADE,
        date_depart TEXT, date_retour TEXT,
        latitude_dest REAL, longitude_dest REAL, lieu_dest TEXT,
        potentiel_miel TEXT, recommandation_ia TEXT,
        statut TEXT DEFAULT 'planifiee',
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );
    INSERT OR IGNORE INTO alertes_config (type_alerte, seuil, actif, description) VALUES
        ('varroa_critique', 3.0, 1, 'Alerte varroa >= 3%'),
        ('cadres_insuffisants', 5, 1, 'Moins de 5 cadres de couvain');
    CREATE TABLE IF NOT EXISTS elevage_reines (
        id INTEGER PRIMARY KEY AUTOINCREMENT, nom TEXT NOT NULL,
        ruche_donneuse_id INTEGER REFERENCES ruches(id) ON DELETE SET NULL,
        ruche_eleveuse_id INTEGER REFERENCES ruches(id) ON DELETE SET NULL,
        methode TEXT DEFAULT 'Doolittle',
        date_greffe TEXT, date_operculee TEXT, date_emergence TEXT,
        nb_cellules_greffees INTEGER DEFAULT 0,
        nb_cellules_acceptees INTEGER DEFAULT 0,
        qualite TEXT DEFAULT 'standard', statut TEXT DEFAULT 'en_cours',
        race TEXT, notes TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );
    CREATE TABLE IF NOT EXISTS cellules_royales (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        elevage_id INTEGER REFERENCES elevage_reines(id) ON DELETE CASCADE,
        ruche_id INTEGER REFERENCES ruches(id) ON DELETE SET NULL,
        numero INTEGER, stade TEXT DEFAULT 'oeuf',
        date_greffe TEXT, date_operculee TEXT, date_emergence TEXT,
        poids_mg REAL, longueur_mm REAL, qualite TEXT DEFAULT 'bonne',
        statut TEXT DEFAULT 'en_developpement',
        reine_resultante_id INTEGER REFERENCES reines(id),
        notes TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );
    CREATE TABLE IF NOT EXISTS elevage_males (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ruche_id INTEGER REFERENCES ruches(id) ON DELETE SET NULL,
        race TEXT, date_debut TEXT, nb_cadres_males INTEGER DEFAULT 0,
        qualite_sperme TEXT DEFAULT 'non_evalue',
        reine_inseminee_id INTEGER REFERENCES reines(id),
        notes TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );
    """)
    conn.commit()
    conn.close()


def init_db_v5():
    conn = get_db()
    c = conn.cursor()
    for ddl in [
        """CREATE TABLE IF NOT EXISTS elevage_reines (
            id INTEGER PRIMARY KEY AUTOINCREMENT, nom TEXT NOT NULL,
            ruche_donneuse_id INTEGER, ruche_eleveuse_id INTEGER,
            methode TEXT DEFAULT 'Doolittle',
            date_greffe TEXT, date_operculee TEXT, date_emergence TEXT,
            nb_cellules_greffees INTEGER DEFAULT 0,
            nb_cellules_acceptees INTEGER DEFAULT 0,
            qualite TEXT DEFAULT 'standard', statut TEXT DEFAULT 'en_cours',
            race TEXT, notes TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )""",
        """CREATE TABLE IF NOT EXISTS cellules_royales (
            id INTEGER PRIMARY KEY AUTOINCREMENT, elevage_id INTEGER,
            ruche_id INTEGER, numero INTEGER, stade TEXT DEFAULT 'oeuf',
            date_greffe TEXT, date_operculee TEXT, date_emergence TEXT,
            poids_mg REAL, longueur_mm REAL, qualite TEXT DEFAULT 'bonne',
            statut TEXT DEFAULT 'en_developpement',
            reine_resultante_id INTEGER, notes TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )""",
        """CREATE TABLE IF NOT EXISTS elevage_males (
            id INTEGER PRIMARY KEY AUTOINCREMENT, ruche_id INTEGER,
            race TEXT, date_debut TEXT, nb_cadres_males INTEGER DEFAULT 0,
            qualite_sperme TEXT DEFAULT 'non_evalue',
            reine_inseminee_id INTEGER, notes TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )""",
    ]:
        try:
            c.execute(ddl)
        except Exception:
            pass
    conn.commit()
    conn.close()


def init_db_v6():
    """Table des questionnaires apiculteurs (Q1/Q2/Q3)."""
    conn = get_db()
    c = conn.cursor()
    c.executescript("""
    CREATE TABLE IF NOT EXISTS questionnaires (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        type_q TEXT NOT NULL CHECK(type_q IN ('miel','pollen','gelee')),
        ruche_id INTEGER REFERENCES ruches(id) ON DELETE SET NULL,
        fiche_n TEXT NOT NULL,
        num_ruche TEXT NOT NULL,
        q1_cire TEXT, q1_cire_kg REAL,
        q1_propolis TEXT, q1_propolis_g REAL,
        q1_produit3 TEXT, q1_produit3_kg REAL,
        q2_resistance TEXT, q2_pertes TEXT,
        q3_correlation TEXT,
        q3_cire INTEGER DEFAULT 0, q3_propolis INTEGER DEFAULT 0, q3_produit3 INTEGER DEFAULT 0,
        q4_varroa_signes TEXT, q4_varroa_niveau TEXT,
        q5_loque_signes TEXT, q5_loque_niveau TEXT,
        q6_momies_signes TEXT, q6_momies_niveau TEXT,
        q7_couvain_signes TEXT, q7_couvain_niveau TEXT,
        q8_hygienique TEXT,
        q9_traitements TEXT, q9_autre TEXT, q9_nb_traitements TEXT,
        q10_agressivite TEXT,
        observations TEXT,
        date_creation TEXT DEFAULT CURRENT_TIMESTAMP
    );
    """)
    conn.commit()
    conn.close()


def ensure_columns():
    """Ajoute les colonnes manquantes sans casser les bases existantes."""
    conn = get_db()
    c = conn.cursor()
    cols = [
        ("cellules_royales", "numero", "INTEGER"),
        ("cellules_royales", "elevage_id", "INTEGER"),
        ("cellules_royales", "ruche_id", "INTEGER"),
        ("cellules_royales", "stade", "TEXT DEFAULT 'oeuf'"),
        ("cellules_royales", "date_greffe", "TEXT"),
        ("cellules_royales", "date_operculee", "TEXT"),
        ("cellules_royales", "date_emergence", "TEXT"),
        ("cellules_royales", "poids_mg", "REAL"),
        ("cellules_royales", "longueur_mm", "REAL"),
        ("cellules_royales", "qualite", "TEXT DEFAULT 'bonne'"),
        ("cellules_royales", "statut", "TEXT DEFAULT 'en_developpement'"),
        ("cellules_royales", "reine_resultante_id", "INTEGER"),
        ("cellules_royales", "notes", "TEXT"),
        ("elevage_reines", "race", "TEXT"),
        ("elevage_reines", "qualite", "TEXT DEFAULT 'standard'"),
        ("elevage_reines", "statut", "TEXT DEFAULT 'en_cours'"),
        ("elevage_reines", "nb_cellules_acceptees", "INTEGER DEFAULT 0"),
        ("elevage_males", "qualite_sperme", "TEXT DEFAULT 'non_evalue'"),
        ("reines", "qualite", "TEXT DEFAULT 'standard'"),
        ("reines", "origine", "TEXT"),
        # v6 — Vocation & environnement
        ("ruches", "vocation_miel",         "INTEGER DEFAULT 0"),
        ("ruches", "vocation_pollen",       "INTEGER DEFAULT 0"),
        ("ruches", "vocation_gelee",        "INTEGER DEFAULT 0"),
        ("ruches", "vocation_propolis",     "INTEGER DEFAULT 0"),
        ("ruches", "environnement_optimal", "TEXT"),
        ("ruches", "flore_associee",        "TEXT"),
        ("ruches", "saison_pic",            "TEXT"),
        ("ruches", "climat_optimal",        "TEXT"),
        ("ruches", "altitude_optimale_m",   "TEXT"),
    ]
    for table, col, col_type in cols:
        try:
            c.execute(f"PRAGMA table_info({table})")
            existing = [row[1] for row in c.fetchall()]
            if col not in existing:
                c.execute(f"ALTER TABLE {table} ADD COLUMN {col} {col_type}")
        except Exception:
            pass
    conn.commit()
    conn.close()


# ════════════════════════════════════════════════════════════════════════════
# AUTHENTIFICATION & UTILITAIRES
# ════════════════════════════════════════════════════════════════════════════
def check_login(username, password):
    conn = get_db()
    pwd_hash = hashlib.sha256(password.encode()).hexdigest()
    user = conn.execute("SELECT * FROM users WHERE username=? AND password_hash=?",
                        (username, pwd_hash)).fetchone()
    conn.close()
    return user


def login_page():
    col1, col2, col3 = st.columns([1, 1.2, 1])
    with col2:
        st.markdown("<br><br>", unsafe_allow_html=True)
        lang_opts = ["🇫🇷 Français", "🇬🇧 English", "🇩🇿 العربية"]
        lang_map = {"fr": 0, "en": 1, "ar": 2}
        idx = lang_map.get(get_lang(), 0)
        choice = st.selectbox("🌐", lang_opts, index=idx, key="lang_selector_login", label_visibility="collapsed")
        new_lang = "ar" if "العربية" in choice else ("en" if "English" in choice else "fr")
        if new_lang != get_lang():
            st.session_state["langue"] = new_lang
            st.rerun()
        st.markdown(f"""
        <div style='text-align:center;margin-bottom:24px'>
            <div style='font-size:3rem'>🐝</div>
            <h1 style='color:#F0F4FF;font-size:2rem;margin:8px 0 4px'>ApiTrack Pro</h1>
            <p style='color:#A8B4CC;font-size:.9rem'>{T('login_subtitle')}</p>
        </div>
        """, unsafe_allow_html=True)
        with st.form("login_form"):
            username = st.text_input(T("login_user"), placeholder="admin")
            password = st.text_input(T("login_pwd"), type="password", placeholder="••••••••")
            submitted = st.form_submit_button(T("login_btn"), use_container_width=True)
        if submitted:
            user = check_login(username, password)
            if user:
                st.session_state.logged_in = True
                st.session_state.username = username
                log_action("Connexion", f"Utilisateur {username} connecté")
                st.rerun()
            else:
                st.error(T("login_error"))
        st.markdown(f"<p style='text-align:center;font-size:.75rem;color:#A8B4CC;margin-top:16px'>{T('login_hint')}</p>", unsafe_allow_html=True)


def log_action(action, details="", user=None):
    u = user or st.session_state.get("username", "système")
    conn = get_db()
    conn.execute("INSERT INTO journal (action,details,utilisateur) VALUES (?,?,?)", (action, details, u))
    conn.commit()
    conn.close()


def status_badge(varroa):
    if varroa is None:
        return "N/A"
    if varroa >= 3.0:
        return "🔴 Critique"
    elif varroa >= 2.0:
        return "🟡 Surveiller"
    else:
        return "🟢 Bon"


def get_setting(key, default=""):
    conn = get_db()
    row = conn.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
    conn.close()
    return row[0] if row else default


# ════════════════════════════════════════════════════════════════════════════
# MOTEUR IA MULTI-FOURNISSEURS
# ════════════════════════════════════════════════════════════════════════════
IA_PROVIDERS = {
    "🤖 Claude (Anthropic)": {
        "key": "anthropic_api_key", "env": "ANTHROPIC_API_KEY",
        "url": "https://console.anthropic.com", "prefix": "sk-ant-",
        "models": ["claude-opus-4-5", "claude-haiku-4-5-20251001"],
        "default": "claude-opus-4-5",
        "quota": "~5$ crédits offerts", "vision": True, "type": "anthropic",
    },
    "🌟 Gemma 4 (Google AI Studio)": {
        "key": "google_api_key", "env": "GOOGLE_API_KEY",
        "url": "https://aistudio.google.com/app/apikey", "prefix": "AIzaSy",
        "models": ["gemini-2.0-flash", "gemma-4-31b-it", "gemini-1.5-flash"],
        "default": "gemini-2.0-flash",
        "quota": "Gratuit · 1 500 req/jour", "vision": True, "type": "google",
    },
    "⚡ Groq (Ultra-rapide)": {
        "key": "groq_api_key", "env": "GROQ_API_KEY",
        "url": "https://console.groq.com/keys", "prefix": "gsk_",
        "models": ["llama-3.3-70b-versatile", "llama-4-scout-17b-16e-instruct", "gemma2-9b-it"],
        "default": "llama-3.3-70b-versatile",
        "quota": "Gratuit · 30 RPM · 1 000 RPD", "vision": False,
        "type": "openai_compat", "base_url": "https://api.groq.com/openai/v1",
    },
    "🔀 OpenRouter": {
        "key": "openrouter_api_key", "env": "OPENROUTER_API_KEY",
        "url": "https://openrouter.ai/keys", "prefix": "sk-or-",
        "models": ["meta-llama/llama-4-maverick:free", "deepseek/deepseek-r1:free",
                   "google/gemma-3-27b-it:free", "qwen/qwen3-235b-a22b:free"],
        "default": "meta-llama/llama-4-maverick:free",
        "quota": "Gratuit · ~50 req/jour", "vision": False,
        "type": "openai_compat", "base_url": "https://openrouter.ai/api/v1",
    },
    "🇪🇺 Mistral AI": {
        "key": "mistral_api_key", "env": "MISTRAL_API_KEY",
        "url": "https://console.mistral.ai/api-keys", "prefix": "",
        "models": ["mistral-large-latest", "mistral-small-latest", "open-mistral-7b"],
        "default": "mistral-large-latest",
        "quota": "Gratuit · 1 req/s", "vision": False,
        "type": "openai_compat", "base_url": "https://api.mistral.ai/v1",
    },
    "🔍 Cohere": {
        "key": "cohere_api_key", "env": "COHERE_API_KEY",
        "url": "https://dashboard.cohere.com/api-keys", "prefix": "",
        "models": ["command-r-plus", "command-r", "command-a-03-2025"],
        "default": "command-r-plus",
        "quota": "Gratuit · 20 RPM · 1 000 req/mois", "vision": False, "type": "cohere",
    },
    "🇨🇳 Zhipu GLM": {
        "key": "zhipu_api_key", "env": "ZHIPU_API_KEY",
        "url": "https://open.bigmodel.cn/usercenter/apikeys", "prefix": "",
        "models": ["glm-4v-flash", "glm-4-flash", "glm-4-plus"],
        "default": "glm-4v-flash",
        "quota": "Gratuit", "vision": True,
        "type": "openai_compat", "base_url": "https://open.bigmodel.cn/api/paas/v4",
    },
    "🧠 Cerebras": {
        "key": "cerebras_api_key", "env": "CEREBRAS_API_KEY",
        "url": "https://cloud.cerebras.ai/platform", "prefix": "csk-",
        "models": ["llama-3.3-70b", "qwen3-235b", "llama-4-scout-17b"],
        "default": "llama-3.3-70b",
        "quota": "Gratuit · 30 RPM", "vision": False,
        "type": "openai_compat", "base_url": "https://api.cerebras.ai/v1",
    },
    "🤗 Hugging Face": {
        "key": "hf_api_key", "env": "HF_API_KEY",
        "url": "https://huggingface.co/settings/tokens", "prefix": "hf_",
        "models": ["mistralai/Mixtral-8x7B-Instruct-v0.1",
                   "meta-llama/Llama-3.3-70B-Instruct",
                   "Qwen/Qwen2.5-72B-Instruct"],
        "default": "mistralai/Mixtral-8x7B-Instruct-v0.1",
        "quota": "Gratuit · Serverless", "vision": False, "type": "huggingface",
    },
    "🐙 GitHub Models": {
        "key": "github_api_key", "env": "GITHUB_TOKEN",
        "url": "https://github.com/settings/tokens", "prefix": "github_pat_",
        "models": ["openai/gpt-4o", "openai/gpt-4.1",
                   "meta-llama/Llama-3.3-70B-Instruct",
                   "deepseek/DeepSeek-R1"],
        "default": "openai/gpt-4o",
        "quota": "Gratuit · 15 RPM · 150 req/jour", "vision": True,
        "type": "github_models", "base_url": "https://models.github.ai/inference",
        "note": "Fine-grained PAT avec permission models:read requis",
    },
}


def get_active_provider():
    return get_setting("ia_provider", list(IA_PROVIDERS.keys())[0])


def get_active_model():
    provider = get_active_provider()
    saved = get_setting("ia_model", "")
    if saved and saved in IA_PROVIDERS.get(provider, {}).get("models", []):
        return saved
    return IA_PROVIDERS.get(provider, {}).get("default", "")


def get_api_key_for_provider(provider_name):
    cfg = IA_PROVIDERS.get(provider_name, {})
    key = get_setting(cfg.get("key", ""), "")
    if not key:
        key = os.environ.get(cfg.get("env", ""), "")
    return key


def ia_call(prompt_text, image_bytes=None, json_mode=False):
    """Appel unifié vers le fournisseur IA actif."""
    import urllib.error
    provider_name = get_active_provider()
    model = get_active_model()
    api_key = get_api_key_for_provider(provider_name)
    cfg = IA_PROVIDERS.get(provider_name, {})
    ptype = cfg.get("type", "")
    if not api_key:
        return None
    try:
        if ptype == "anthropic" and ANTHROPIC_OK:
            client = anthropic.Anthropic(api_key=api_key)
            content = []
            if image_bytes and cfg.get("vision"):
                content.append({"type": "image",
                    "source": {"type": "base64", "media_type": "image/jpeg",
                               "data": base64.b64encode(image_bytes).decode()}})
            content.append({"type": "text", "text": prompt_text})
            resp = client.messages.create(model=model, max_tokens=2000,
                                          messages=[{"role": "user", "content": content}])
            return resp.content[0].text

        elif ptype == "google":
            parts = []
            if image_bytes and cfg.get("vision"):
                parts.append({"inline_data": {"mime_type": "image/jpeg",
                                              "data": base64.b64encode(image_bytes).decode()}})
            parts.append({"text": prompt_text})
            payload = json.dumps({"contents": [{"parts": parts}]}).encode()
            url = (f"https://generativelanguage.googleapis.com/v1beta/models/"
                   f"{model}:generateContent?key={api_key}")
            req = urllib.request.Request(url, data=payload,
                                         headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = json.loads(r.read())
            return data["candidates"][0]["content"]["parts"][0]["text"]

        elif ptype == "cohere":
            body = {"model": model,
                    "messages": [{"role": "user", "content": prompt_text}],
                    "max_tokens": 2000, "temperature": 0.3}
            if json_mode:
                body["response_format"] = {"type": "json_object"}
            payload = json.dumps(body).encode()
            req = urllib.request.Request("https://api.cohere.com/v2/chat",
                data=payload,
                headers={"Content-Type": "application/json",
                         "Authorization": f"Bearer {api_key}",
                         "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = json.loads(r.read())
            msg = data.get("message", {})
            content = msg.get("content", "")
            if isinstance(content, list) and content:
                return content[0].get("text", str(content))
            return str(content)

        elif ptype == "huggingface":
            body = {"model": model,
                    "messages": [{"role": "user", "content": prompt_text}],
                    "max_tokens": 1800, "temperature": 0.4, "stream": False}
            payload = json.dumps(body).encode()
            url = "https://api-inference.huggingface.co/v1/chat/completions"
            req = urllib.request.Request(url, data=payload,
                headers={"Content-Type": "application/json",
                         "Authorization": f"Bearer {api_key}"})
            with urllib.request.urlopen(req, timeout=90) as r:
                data = json.loads(r.read())
            if "choices" in data:
                return data["choices"][0]["message"]["content"]
            if isinstance(data, list):
                full = data[0].get("generated_text", "")
                if full.startswith(prompt_text):
                    return full[len(prompt_text):].strip()
                return full
            return str(data)

        elif ptype == "openai_compat":
            base_url = cfg.get("base_url", "")
            messages = []
            if image_bytes and cfg.get("vision"):
                messages.append({"role": "user", "content": [
                    {"type": "image_url",
                     "image_url": {"url": f"data:image/jpeg;base64,{base64.b64encode(image_bytes).decode()}"}},
                    {"type": "text", "text": prompt_text}]})
            else:
                messages.append({"role": "user", "content": prompt_text})
            body = {"model": model, "messages": messages,
                    "max_tokens": 2000, "temperature": 0.3}
            if json_mode:
                body["response_format"] = {"type": "json_object"}
            payload = json.dumps(body).encode()
            headers = {"Content-Type": "application/json",
                       "Authorization": f"Bearer {api_key}"}
            if "openrouter" in base_url:
                headers["HTTP-Referer"] = "https://apitrack.pro"
                headers["X-Title"] = "ApiTrack Pro"
            req = urllib.request.Request(f"{base_url}/chat/completions",
                                         data=payload, headers=headers)
            with urllib.request.urlopen(req, timeout=90) as r:
                data = json.loads(r.read())
            return data["choices"][0]["message"]["content"]

        elif ptype == "github_models":
            endpoint = "https://models.github.ai/inference/chat/completions"
            messages = []
            if image_bytes and cfg.get("vision"):
                messages.append({"role": "user", "content": [
                    {"type": "image_url",
                     "image_url": {"url": f"data:image/jpeg;base64,{base64.b64encode(image_bytes).decode()}"}},
                    {"type": "text", "text": prompt_text}]})
            else:
                messages.append({"role": "user", "content": prompt_text})
            body = {"model": model, "messages": messages,
                    "max_tokens": 2000, "temperature": 0.3}
            if json_mode and model.startswith("openai/"):
                body["response_format"] = {"type": "json_object"}
            payload = json.dumps(body).encode()
            headers = {"Content-Type": "application/json",
                       "Accept": "application/vnd.github+json",
                       "Authorization": f"Bearer {api_key}",
                       "X-GitHub-Api-Version": "2022-11-28"}
            req = urllib.request.Request(endpoint, data=payload, headers=headers)
            with urllib.request.urlopen(req, timeout=90) as r:
                data = json.loads(r.read())
            return data["choices"][0]["message"]["content"]

        return None
    except urllib.error.HTTPError as e:
        body = ""
        try:
            body = e.read().decode()[:400]
        except Exception:
            pass
        if e.code == 401:
            if ptype == "github_models":
                return ("❌ GitHub Models — Auth échouée (401).\n"
                        "→ Utilisez un Fine-grained PAT (github_pat_...)\n"
                        "→ Permission : Models → Read-only")
            return f"❌ Erreur {provider_name} : HTTP 401 — vérifiez la clé. {body}"
        elif e.code == 404:
            return f"❌ Erreur {provider_name} : HTTP 404 — endpoint/modèle introuvable. {body}"
        elif e.code == 429:
            return f"❌ Erreur {provider_name} : Quota dépassé (429). {body}"
        else:
            return f"❌ Erreur {provider_name} : HTTP {e.code} {e.reason}. {body}"
    except Exception as e:
        return f"❌ Erreur {provider_name} : {e}"


def ia_call_json(prompt_text, image_bytes=None):
    """Appel IA avec retour JSON parsé (tolérant au texte autour)."""
    result = ia_call(prompt_text, image_bytes, json_mode=True)
    if not result or result.startswith("❌"):
        return {"error": result or "Pas de réponse"}
    text = result.strip()
    if "```" in text:
        parts = text.split("```")
        for p in parts:
            if p.startswith("json"):
                text = p[4:].strip()
                break
            elif p.strip().startswith("{"):
                text = p.strip()
                break
        else:
            text = parts[-1].strip()
    match = re.search(r'(\{.*\})', text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except Exception:
            pass
    match = re.search(r'(\[.*\])', text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except Exception:
            pass
    return {"error": f"JSON invalide : {text[:200]}"}

# ════════════════════════════════════════════════════════════════════════════
# FONCTIONS IA MÉTIER
# ════════════════════════════════════════════════════════════════════════════
def ia_analyser_morphometrie(aile, largeur, cubital, glossa, tomentum, pigmentation,
                              race_algo, confiance, image_bytes=None):
    prompt = f"""Tu es expert apicole et morphométriste (Ruttner 1988).
Mesures : aile {aile}mm, largeur {largeur}mm, cubital {cubital}, glossa {glossa}mm,
tomentum {tomentum}, pigmentation {pigmentation}.
Classification locale : {race_algo} ({confiance}%).
Analyse en français : 1) Validation race 2) Scores production /5 (miel, pollen, propolis, gelée)
3) Comportement 4) 3 recommandations 5) Adaptation nord-africaine."""
    return ia_call(prompt, image_bytes)


def ia_analyser_environnement(description_env, latitude=None, longitude=None,
                               saison="printemps", image_bytes=None):
    coords = f"{latitude:.4f}°N, {longitude:.4f}°E" if latitude else ""
    prompt = f"""Expert apicole/botaniste. Zone : {coords} · Saison : {saison} · {description_env}.
Analyse en français : flore mellifère (tableau), scores /5 (miel, pollen, propolis, gelée),
microclimat, verdict global, plan d'action 5 points."""
    return ia_call(prompt, image_bytes)


def ia_analyser_zone_carto(nom_zone, flore, superficie, ndvi, potentiel, type_zone,
                            latitude=None, longitude=None):
    coords = f"à {latitude:.4f}, {longitude:.4f}" if latitude else ""
    prompt = f"""Zone {nom_zone} {coords} · {type_zone} · flore {flore} · {superficie}ha
· NDVI {ndvi} · potentiel {potentiel}.
Réponds UNIQUEMENT en JSON :
{{"diagnostic":{{"potentiel_global":"Élevé","indice_mellifere":8,"capacite_ruches":12,"saison_pic":"Avr-Juin"}},
"scores":{{"miel":{{"note":4,"detail":"..."}},"pollen":{{"note":3,"detail":"..."}},
"propolis":{{"note":2,"detail":"..."}},"gelee_royale":{{"note":3,"detail":"..."}}}},
"flore_identifiee":[{{"espece":"...","nectar":true,"pollen":true,"periode":"Avr-Juin","qualite":"Excellente"}}],
"risques":["..."],"recommandations":["..."],"race_adaptee":"intermissa","resume":"..."}}"""
    return ia_call_json(prompt)


def afficher_resultat_ia(texte, titre="🤖 Analyse IA"):
    provider = get_active_provider()
    model = get_active_model()
    st.markdown(f"""
    <div style='background:linear-gradient(135deg,#161B27,#1E2535);
                border:1px solid #C8820A;border-left:4px solid #C8820A;
                border-radius:10px;padding:20px;margin:16px 0;'>
        <div style='display:flex;justify-content:space-between;margin-bottom:12px'>
            <div style='font-size:1rem;font-weight:600;color:#F5A623'>🤖 {titre}</div>
            <div style='font-size:.7rem;background:#1E2010;color:#A8B4CC;border:1px solid #2E3A52;
                        border-radius:20px;padding:2px 10px'>{provider} · {model}</div>
        </div>
        <div style='font-size:.88rem;color:#F0F4FF;line-height:1.7'>
    """, unsafe_allow_html=True)
    st.markdown(texte)
    st.markdown("</div></div>", unsafe_allow_html=True)


def widget_ia_selector():
    provider_names = list(IA_PROVIDERS.keys())
    current = get_active_provider()
    idx = provider_names.index(current) if current in provider_names else 0
    with st.expander("🤖 Choisir le fournisseur IA", expanded=False):
        col1, col2 = st.columns([1.5, 1])
        with col1:
            sel = st.selectbox("Fournisseur IA gratuit", provider_names,
                                index=idx, key="ia_provider_select")
        cfg = IA_PROVIDERS[sel]
        with col2:
            models = cfg["models"]
            current_model = get_setting("ia_model", cfg["default"])
            idx_m = models.index(current_model) if current_model in models else 0
            sel_model = st.selectbox("Modèle", models, index=idx_m, key="ia_model_select")
        st.markdown(f"""
        <div style='font-size:.78rem;color:#A8B4CC;background:#0F1117;border-radius:6px;
                    padding:8px 12px;margin:6px 0'>
        📊 <b>Quota :</b> {cfg['quota']}<br>
        🖼️ <b>Vision :</b> {'✅ Oui' if cfg['vision'] else '❌ Texte seul'}<br>
        🔑 <b>Clé :</b> <a href='{cfg['url']}' target='_blank'>{cfg['url']}</a>
        {f"<br>⚠️ <b>Note :</b> {cfg['note']}" if cfg.get('note') else ""}
        </div>
        """, unsafe_allow_html=True)
        if cfg.get("type") == "github_models":
            st.info("🐙 Créez un Fine-grained PAT → Permissions Account → Models: Read-only")
        api_key = get_api_key_for_provider(sel)
        new_key = st.text_input(f"Clé API {sel.split('(')[0].strip()}",
                                 value=api_key, type="password",
                                 placeholder=cfg.get("prefix", "") + "...",
                                 key=f"key_input_{sel}")
        c1, c2 = st.columns(2)
        if c1.button("💾 Sauvegarder & Activer", key="save_ia_provider"):
            conn = get_db()
            if new_key:
                conn.execute("INSERT OR REPLACE INTO settings VALUES (?,?)", (cfg["key"], new_key))
            conn.execute("INSERT OR REPLACE INTO settings VALUES ('ia_provider',?)", (sel,))
            conn.execute("INSERT OR REPLACE INTO settings VALUES ('ia_model',?)", (sel_model,))
            conn.commit(); conn.close()
            log_action("Fournisseur IA changé", f"{sel} / {sel_model}")
            st.success(f"✅ {sel} activé")
            st.rerun()
        if c2.button("🔬 Tester la connexion", key="test_ia_provider"):
            conn = get_db()
            if new_key:
                conn.execute("INSERT OR REPLACE INTO settings VALUES (?,?)", (cfg["key"], new_key))
            conn.execute("INSERT OR REPLACE INTO settings VALUES ('ia_provider',?)", (sel,))
            conn.execute("INSERT OR REPLACE INTO settings VALUES ('ia_model',?)", (sel_model,))
            conn.commit(); conn.close()
            with st.spinner("Test..."):
                r = ia_call("Réponds uniquement : 'ApiTrack Pro IA OK'.")
            if r and "OK" in r:
                st.success(f"✅ {r.strip()}")
            elif r:
                st.warning(f"Réponse : {r[:200]}")
            else:
                st.error("❌ Pas de réponse.")
    api_key = get_api_key_for_provider(get_active_provider())
    if api_key:
        st.markdown(f"<div style='font-size:.75rem;color:#6EE7B7;margin-bottom:8px'>"
                    f"✅ IA active : <b>{get_active_provider()}</b> · <code>{get_active_model()}</code></div>",
                    unsafe_allow_html=True)
        return True
    else:
        st.warning(f"⚠️ Configurez une clé pour **{get_active_provider()}**.")
        return False


def widget_cle_api():
    return widget_ia_selector()


# ════════════════════════════════════════════════════════════════════════════
# PHOTOGRAMMÉTRIE (pièce 10 DA)
# ════════════════════════════════════════════════════════════════════════════
def detect_piece_and_measure(image_bytes):
    if not CV2_OK:
        return {"error": "OpenCV non installé."}
    np_arr = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
    if img is None:
        return {"error": "Impossible de décoder l'image."}
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    circles = cv2.HoughCircles(gray, cv2.HOUGH_GRADIENT, dp=1.2, minDist=100,
                                param1=50, param2=30, minRadius=20, maxRadius=200)
    if circles is None or len(circles[0]) == 0:
        return {"error": "Aucune pièce détectée."}
    circle = circles[0][0]
    radius = int(circle[2])
    diametre_px = 2 * radius
    echelle = 20.0 / diametre_px
    _, thresh = cv2.threshold(gray, 100, 255, cv2.THRESH_BINARY_INV)
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return {"error": "Aucun contour d'abeille."}
    bee = max(contours, key=cv2.contourArea)
    x, y, w, h = cv2.boundingRect(bee)
    longueur_px = max(w, h)
    longueur_mm = longueur_px * echelle
    aile = longueur_mm * 0.7
    return {
        "longueur_aile_mm": round(aile, 2),
        "largeur_aile_mm": round(aile * 0.35, 2),
        "indice_cubital": 2.3,
        "glossa_mm": round(longueur_mm * 0.2, 2),
        "tomentum": 2,
        "pigmentation": "Brun foncé",
        "longueur_corps_mm": round(longueur_mm, 2),
    }


def geocode_ville(nom_ville):
    try:
        url = "https://nominatim.openstreetmap.org/search"
        params = {"q": nom_ville, "format": "json", "limit": 1}
        req = urllib.request.Request(f"{url}?{urllib.parse.urlencode(params)}",
                                     headers={"User-Agent": "ApiTrackPro/3.0"})
        with urllib.request.urlopen(req, timeout=10) as r:
            data = json.loads(r.read())
            if data:
                return float(data[0]["lat"]), float(data[0]["lon"])
    except Exception as e:
        st.error(f"Erreur géocodage : {e}")
    return None, None


# ════════════════════════════════════════════════════════════════════════════
# EXTRACTIONS IA (vocal, cadre, transhumance)
# ════════════════════════════════════════════════════════════════════════════
def extraire_inspection_ia(texte_transcrit):
    prompt = f"""Extrait les données d'inspection depuis : "{texte_transcrit}".
Réponds UNIQUEMENT en JSON : {{"varroa_pct":null,"nb_cadres":null,"reine_vue":null,
"comportement":null,"poids_kg":null,"notes":null}}.
Valeurs : comportement ∈ calme/nerveuse/agressive/tres calme."""
    return ia_call_json(prompt)


def analyser_cadre_ia(image_bytes):
    prompt = """Expert pathologie apicole. Analyse cette photo de cadre.
Réponds UNIQUEMENT en JSON : {"nb_abeilles":0,"reine_detectee":false,"varroa_visible":false,
"maladies_detectees":["aucune"],"couvain_sain_pct":100,"recommandations":"...","commentaire":"..."}"""
    return ia_call_json(prompt, image_bytes)


def predire_transhumance_ia(lat, lon, description_zone="", periode_souhaitee="Printemps"):
    prompt = f"""Expert transhumance apicole. Zone {lat:.4f},{lon:.4f} — {description_zone} — Période {periode_souhaitee}.
Réponds UNIQUEMENT en JSON valide :
{{"resume_zone":"...","potentiel_miel":"excellent|bon|moyen|faible",
"periode_optimale_depart":"...","periode_optimale_retour":"...","duree_sejour_jours":30,
"flore_dominante":"...","flore_detaillee":[{{"espece":"...","type":"nectar|pollen|nectar+pollen",
"abondance":"abondante|moyenne|rare","periode_floraison":"...","potentiel_mellifere":"élevé|moyen|faible",
"fleurit_pendant_periode":true}}],
"plantes_en_fleur_periode":["..."],
"meteo_moyenne":{{"temp_printemps_c":"15-25","temp_ete_c":"22-35","temp_automne_c":"15-28",
"pluie_annuelle_mm":400,"ensoleillement_heures":2800,"vent_dominant":"NO modéré"}},
"meteo_pendant_periode":{{"temperature_moyenne_c":"15-22","precipitations_mm":60,
"risque_gel":"non","risque_secheresse":"non"}},
"risques":["..."],"recommandations":["..."],
"ressources_eau":"...","acces_ruches":"...","concurrence_apicole":"..."}}
Données réalistes Algérie/Afrique du Nord."""
    result = ia_call_json(prompt)
    if "error" in result or not isinstance(result, dict):
        # Fallback local
        return {
            "resume_zone": description_zone or "Zone méditerranéenne",
            "potentiel_miel": "bon",
            "periode_optimale_depart": "Mars-Avril",
            "periode_optimale_retour": "Juin",
            "duree_sejour_jours": 90,
            "flore_dominante": "Romarin, thym, jujubier",
            "flore_detaillee": [
                {"espece": "Romarin (Rosmarinus officinalis)", "type": "nectar+pollen",
                 "abondance": "abondante", "periode_floraison": "Fév-Mai",
                 "potentiel_mellifere": "élevé", "fleurit_pendant_periode": True},
                {"espece": "Thym (Thymus vulgaris)", "type": "nectar+pollen",
                 "abondance": "abondante", "periode_floraison": "Avr-Juin",
                 "potentiel_mellifere": "élevé", "fleurit_pendant_periode": True},
                {"espece": "Jujubier (Ziziphus lotus)", "type": "nectar",
                 "abondance": "moyenne", "periode_floraison": "Avr-Juin",
                 "potentiel_mellifere": "élevé", "fleurit_pendant_periode": True},
            ],
            "plantes_en_fleur_periode": ["Romarin", "Thym", "Jujubier"],
            "meteo_moyenne": {"temp_printemps_c": "15-25", "temp_ete_c": "22-35",
                              "temp_automne_c": "15-28", "pluie_annuelle_mm": 400,
                              "ensoleillement_heures": 2800, "vent_dominant": "NO modéré"},
            "meteo_pendant_periode": {"temperature_moyenne_c": "15-22",
                                       "precipitations_mm": 60, "risque_gel": "non",
                                       "risque_secheresse": "non"},
            "risques": ["Sécheresse estivale", "Vents chauds", "Pesticides"],
            "recommandations": ["Installer mi-mars", "Récolter fin juin",
                                 "Prévoir eau à proximité"],
            "ressources_eau": "Points d'eau à 2 km",
            "acces_ruches": "Bon accès routier",
            "concurrence_apicole": "Modérée",
        }
    return result


# ════════════════════════════════════════════════════════════════════════════
# VOCATION & ENVIRONNEMENT
# ════════════════════════════════════════════════════════════════════════════
ENVIRONNEMENTS = [
    "Forêt de chênes-lièges", "Maquis méditerranéen", "Verger d'agrumes",
    "Zone de jujubiers", "Garrigue (thym, romarin, lavande)", "Lavandais",
    "Montagne / altitude", "Plaine agricole (tournesol, colza)",
    "Bord de rivière / ripisylve", "Forêt d'eucalyptus",
    "Zone urbaine / périurbaine", "Steppe / semi-aride", "Autre",
]
CLIMATS = ["Méditerranéen", "Saharien / aride", "Semi-aride", "Montagnard", "Humide / côtier"]
SAISONS_PIC = ["Printemps", "Printemps + Été", "Été", "Été + Automne", "Automne", "Toute l'année"]
ALTITUDES = ["0-200 m", "200-500 m", "500-800 m", "800-1200 m", "> 1200 m"]


def vocation_badges(row):
    b = []
    if row["vocation_miel"]:     b.append("🍯")
    if row["vocation_pollen"]:   b.append("🌼")
    if row["vocation_gelee"]:    b.append("👑")
    if row["vocation_propolis"]: b.append("🟤")
    return b


def afficher_badges_vocation(row, compact=False):
    badges = vocation_badges(row)
    if not badges:
        if not compact:
            st.caption(T("vocation_non_definie"))
        return
    if compact:
        st.markdown(" ".join(
            f"<span style='background:#1E2535;border:1px solid #C8820A;color:#FFD07A;"
            f"padding:2px 8px;border-radius:12px;font-size:.7rem'>{b}</span>"
            for b in badges), unsafe_allow_html=True)
    else:
        cols = st.columns(len(badges))
        labels = {"🍯": T("vocation_miel"), "🌼": T("vocation_pollen"),
                  "👑": T("vocation_gelee"), "🟤": T("vocation_propolis")}
        for i, b in enumerate(badges):
            cols[i].success(labels[b])


# ════════════════════════════════════════════════════════════════════════════
# QR CODES
# ════════════════════════════════════════════════════════════════════════════
QR_PREFIX = "APITRACK:RUCHE:"


def qr_data_for_ruche(ruche_id):
    return f"{QR_PREFIX}{ruche_id}"


def generer_qr_png(ruche_id):
    if not QR_OK:
        st.error(T("qr_install_hint"))
        return None
    qr = qrcode.QRCode(version=2, error_correction=qrcode.constants.ERROR_CORRECT_M,
                        box_size=10, border=2)
    qr.add_data(qr_data_for_ruche(ruche_id))
    qr.make(fit=True)
    img = qr.make_image(fill_color="#0F1117", back_color="white")
    buf = _BytesIO_QR()
    img.save(buf, format="PNG")
    return buf.getvalue()


def parser_qr(text):
    text = (text or "").strip()
    if text.startswith(QR_PREFIX):
        try:
            return int(text[len(QR_PREFIX):])
        except ValueError:
            return None
    if text.isdigit():
        return int(text)
    return None


def scanner_qr_depuis_image(image_bytes):
    if QR_SCAN_OK:
        try:
            img = PILImage.open(_BytesIO_QRSCAN(image_bytes))
            return [d.data.decode("utf-8", errors="ignore") for d in qr_decode(img)]
        except Exception:
            pass
    if CV2_OK:
        try:
            np_arr = np.frombuffer(image_bytes, np.uint8)
            img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
            if img is not None:
                detector = cv2.QRCodeDetector()
                data, _, _ = detector.detectAndDecode(img)
                return [data] if data else []
        except Exception:
            pass
    return []


def afficher_fiche_ruche(ruche_id):
    conn = get_db()
    ruche = conn.execute("SELECT * FROM ruches WHERE id=?", (ruche_id,)).fetchone()
    if not ruche:
        st.error(T("qr_introuvable").format(id=ruche_id))
        conn.close()
        return
    st.markdown(f"### 🐝 {ruche['nom']}")
    c1, c2, c3 = st.columns(3)
    c1.metric(T("race"), ruche["race"] or "—")
    c2.metric(T("date_install"), ruche["date_installation"] or "—")
    c3.metric("Statut", ruche["statut"] or "—")
    st.markdown(f"**📍 {T('localisation_label')} :** {ruche['localisation'] or '—'}")
    st.markdown("#### " + T("vocation_titre"))
    afficher_badges_vocation(ruche)
    has_env = any([ruche["environnement_optimal"], ruche["climat_optimal"],
                   ruche["altitude_optimale_m"], ruche["saison_pic"], ruche["flore_associee"]])
    if has_env:
        st.markdown("#### " + T("env_titre"))
        st.markdown(f"""
        <div style='background:#161B27;border:1px solid #2E3A52;border-radius:10px;
                    padding:14px 18px;line-height:1.9;font-size:.9rem'>
            <b>{T('env_paysage')} :</b> {ruche['environnement_optimal'] or '—'}<br>
            <b>{T('env_climat')} :</b> {ruche['climat_optimal'] or '—'}<br>
            <b>{T('env_altitude')} :</b> {ruche['altitude_optimale_m'] or '—'}<br>
            <b>{T('env_saison_pic')} :</b> {ruche['saison_pic'] or '—'}<br>
            <b>{T('env_flore')} :</b> {ruche['flore_associee'] or '—'}
        </div>""", unsafe_allow_html=True)
    if ruche["notes"]:
        st.info(ruche["notes"])
    insp = conn.execute(
        "SELECT date_inspection, poids_kg, nb_cadres, varroa_pct, comportement "
        "FROM inspections WHERE ruche_id=? ORDER BY date_inspection DESC LIMIT 5",
        (ruche_id,)).fetchall()
    recoltes = conn.execute(
        "SELECT date_recolte, type_produit, quantite_kg, qualite "
        "FROM recoltes WHERE ruche_id=? ORDER BY date_recolte DESC LIMIT 5",
        (ruche_id,)).fetchall()
    questionnaires = conn.execute(
        "SELECT type_q, fiche_n, num_ruche, q1_cire, q2_resistance, q4_varroa_niveau, "
        "q8_hygienique, q10_agressivite, date_creation "
        "FROM questionnaires WHERE ruche_id=? ORDER BY date_creation DESC",
        (ruche_id,)).fetchall()
    conn.close()
    st.markdown("#### 🔍 Inspections")
    st.dataframe(pd.DataFrame([dict(x) for x in insp]) if insp
                 else pd.DataFrame({"Info": ["—"]}), use_container_width=True)
    st.markdown("#### 🍯 Récoltes")
    st.dataframe(pd.DataFrame([dict(x) for x in recoltes]) if recoltes
                 else pd.DataFrame({"Info": ["—"]}), use_container_width=True)
    st.markdown("#### 📋 " + T("nav_questionnaire"))
    if questionnaires:
        st.dataframe(pd.DataFrame([dict(x) for x in questionnaires]), use_container_width=True)
    else:
        st.caption(T("q_no_data"))


# ════════════════════════════════════════════════════════════════════════════
# QUESTIONNAIRE APICULTEUR
# ════════════════════════════════════════════════════════════════════════════
def page_questionnaire():
    st.markdown(T("q_title"))
    st.caption(T("q_subtitle"))
    tab_new, tab_list, tab_stats = st.tabs([T("q_tab_new"), T("q_tab_list"), T("q_tab_stats")])
    with tab_new:
        _questionnaire_form()
    with tab_list:
        _questionnaire_list()
    with tab_stats:
        _questionnaire_stats()


def _questionnaire_form():
    type_labels = {"miel": T("q_type_miel"), "pollen": T("q_type_pollen"), "gelee": T("q_type_gelee")}
    type_q = st.radio(T("q_type_label"), list(type_labels.keys()),
                      format_func=lambda k: type_labels[k], horizontal=True, key="q_type_radio")
    p3_map = {
        "miel":   (T("q_q1_miel"),   T("q_q1_faible_miel"),   T("q_q1_moyen_miel"),   T("q_q1_fort_miel")),
        "pollen": (T("q_q1_pollen"), T("q_q1_faible_pollen"), T("q_q1_moyen_pollen"), T("q_q1_fort_pollen")),
        "gelee":  (T("q_q1_gelee"),  T("q_q1_faible_gelee"),  T("q_q1_moyen_gelee"),  T("q_q1_fort_gelee")),
    }
    p3_label, p3_f, p3_m, p3_g = p3_map[type_q]
    cire_fmt = lambda k: {"faible": T("q_q1_faible_cire"), "moyen": T("q_q1_moyen_cire"),
                           "fort": T("q_q1_fort_cire")}[k]
    prop_fmt = lambda k: {"faible": T("q_q1_faible_propolis"), "moyen": T("q_q1_moyen_propolis"),
                           "fort": T("q_q1_fort_propolis")}[k]
    p3_fmt = lambda k: {"faible": p3_f, "moyen": p3_m, "fort": p3_g}[k]
    q2_fmt = lambda k: T(f"q_q2_{k}")
    q2p_fmt = lambda k: T(f"q_q2_pertes_{k}")
    q3_fmt = lambda k: T(f"q_q3_{k}")
    niv_fmt = lambda k: T(f"q_q4_{k}")
    q8_fmt = lambda k: T(f"q_q8_{k}")
    q9nb_fmt = lambda k: T(f"q_q9_nb_{k}")
    q10_fmt = lambda k: T(f"q_q10_{k}")

    with st.form("form_questionnaire"):
        c1, c2 = st.columns(2)
        fiche_n = c1.text_input(T("q_fiche_n") + " *", key="qf_fiche")
        num_ruche = c2.text_input(T("q_num_ruche") + " *", key="qf_ruche")
        conn = get_db()
        ruches = conn.execute("SELECT id, nom FROM ruches ORDER BY nom").fetchall()
        conn.close()
        ruche_ids = [None] + [r["id"] for r in ruches]
        ruche_names = [T("q_none")] + [f"{r['nom']} (#{r['id']})" for r in ruches]
        idx = st.selectbox(T("q_lier_ruche"), range(len(ruche_ids)),
                           format_func=lambda i: ruche_names[i], key="qf_ruche_id")
        ruche_id = ruche_ids[idx]
        st.divider()
        st.markdown(T("q_q1_title"))
        c1, c2, c3 = st.columns(3)
        q1_cire = c1.radio(T("q_q1_cire"), ["faible","moyen","fort"], format_func=cire_fmt, key="q1_cire")
        q1_cire_kg = c1.number_input(T("q_q1_qte_cire"), min_value=0.0, step=0.1, key="q1_cire_kg")
        q1_prop = c2.radio(T("q_q1_propolis"), ["faible","moyen","fort"], format_func=prop_fmt, key="q1_prop")
        q1_prop_g = c2.number_input(T("q_q1_qte_propolis"), min_value=0.0, step=10.0, key="q1_prop_g")
        q1_p3 = c3.radio(p3_label, ["faible","moyen","fort"], format_func=p3_fmt, key="q1_p3")
        q1_p3_kg = c3.number_input(T("q_q1_qte_produit3").format(produit=p3_label),
                                    min_value=0.0, step=0.5, key="q1_p3_kg")
        st.divider()
        st.markdown(T("q_q2_title"))
        c1, c2 = st.columns(2)
        q2_res = c1.radio("Q2", ["faible","moyenne","forte"], format_func=q2_fmt, horizontal=True, key="q2_res")
        q2_pertes = c2.radio(T("q_q2_pertes_title"), ["lt10","10_30","gt30"],
                              format_func=q2p_fmt, horizontal=True, key="q2_pertes")
        st.divider()
        st.markdown(T("q_q3_title"))
        q3_corr = st.radio("Q3", ["oui","non","aucune","ne_sait_pas"],
                            format_func=q3_fmt, horizontal=True, key="q3_corr")
        q3_cire = q3_prop = q3_p3 = 0
        if q3_corr == "oui":
            st.caption(T("q_q3_si_oui"))
            c1, c2, c3 = st.columns(3)
            q3_cire = 1 if c1.checkbox(T("q_q1_cire"), key="q3_cire") else 0
            q3_prop = 1 if c2.checkbox(T("q_q1_propolis"), key="q3_prop") else 0
            q3_p3 = 1 if c3.checkbox(p3_label, key="q3_p3") else 0
        st.divider()
        st.markdown(T("q_q4_title"))
        q4_signes = st.multiselect("Q4", ["varroas_visibles","chute_lange","ailes_deformees",
                                           "couvain_mosaique","affaiblissement"],
                                    format_func=lambda k: T(f"q_q4_{k}"), key="q4_signes")
        q4_niv = st.radio(T("q_q4_niveau_title"), ["absent","faible","moyen","fort"],
                            format_func=niv_fmt, horizontal=True, key="q4_niv")
        st.divider()
        st.markdown(T("q_q5_title"))
        q5_signes = st.multiselect("Q5", ["mosaique","opercules","larve_filante",
                                           "larves_jaunes","odeur","ecailles"],
                                    format_func=lambda k: T(f"q_q5_{k}"), key="q5_signes")
        q5_niv = st.radio("Q5", ["absent","faible","moyen","fort"],
                            format_func=niv_fmt, horizontal=True, key="q5_niv")
        st.divider()
        st.markdown(T("q_q6_title"))
        q6_signes = st.multiselect("Q6", ["momies_blanches","momies_grises",
                                           "momies_plateau","printemps"],
                                    format_func=lambda k: T(f"q_q6_{k}"), key="q6_signes")
        q6_niv = st.radio("Q6", ["absent","faible","moyen","fort"],
                            format_func=niv_fmt, horizontal=True, key="q6_niv")
        st.divider()
        st.markdown(T("q_q7_title"))
        q7_signes = st.multiselect("Q7", ["larves_deformees","larves_sac","nymphes_mortes",
                                           "cellules_vides","abeilles_malformees"],
                                    format_func=lambda k: T(f"q_q7_{k}"), key="q7_signes")
        q7_niv = st.radio("Q7", ["absent","faible","moyen","fort"],
                            format_func=niv_fmt, horizontal=True, key="q7_niv")
        st.divider()
        st.markdown(T("q_q8_title"))
        q8 = st.radio("Q8", ["faible","moyen","fort"], format_func=q8_fmt,
                       horizontal=True, key="q8")
        st.divider()
        st.markdown(T("q_q9_title"))
        q9_trait = st.multiselect("Q9", ["aucun","chimiques","acides","thymol","autre"],
                                    format_func=lambda k: T(f"q_q9_{k}"), key="q9_trait")
        q9_autre = ""
        if "autre" in q9_trait:
            q9_autre = st.text_input(T("q_q9_autre_label"), key="q9_autre")
        q9_nb = st.radio(T("q_q9_nb_title"), ["0","1","2","3p"],
                          format_func=q9nb_fmt, horizontal=True, key="q9_nb")
        st.divider()
        st.markdown(T("q_q10_title"))
        q10 = st.radio("Q10", ["douce","moyenne","agressive"],
                        format_func=q10_fmt, horizontal=True, key="q10")
        observations = st.text_area(T("q_observations"), key="q_obs")
        submitted = st.form_submit_button(T("q_btn_save"), use_container_width=True)

    if submitted:
        if not fiche_n or not num_ruche:
            st.error(T("q_required_fiche"))
            return
        conn = get_db()
        conn.execute("""INSERT INTO questionnaires (
            type_q, ruche_id, fiche_n, num_ruche,
            q1_cire, q1_cire_kg, q1_propolis, q1_propolis_g, q1_produit3, q1_produit3_kg,
            q2_resistance, q2_pertes, q3_correlation, q3_cire, q3_propolis, q3_produit3,
            q4_varroa_signes, q4_varroa_niveau, q5_loque_signes, q5_loque_niveau,
            q6_momies_signes, q6_momies_niveau, q7_couvain_signes, q7_couvain_niveau,
            q8_hygienique, q9_traitements, q9_autre, q9_nb_traitements,
            q10_agressivite, observations
        ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""", (
            type_q, ruche_id, fiche_n, num_ruche,
            q1_cire, q1_cire_kg, q1_prop, q1_prop_g, q1_p3, q1_p3_kg,
            q2_res, q2_pertes, q3_corr, q3_cire, q3_prop, q3_p3,
            json.dumps(q4_signes), q4_niv, json.dumps(q5_signes), q5_niv,
            json.dumps(q6_signes), q6_niv, json.dumps(q7_signes), q7_niv,
            q8, json.dumps(q9_trait), q9_autre, q9_nb, q10, observations,
        ))
        conn.commit()
        conn.close()
        log_action("Questionnaire enregistré", f"{type_q} — fiche {fiche_n} / ruche {num_ruche}")
        st.success(T("q_saved_ok").format(fiche=fiche_n, ruche=num_ruche))
        st.rerun()


def _questionnaire_list():
    conn = get_db()
    rows = conn.execute("SELECT * FROM questionnaires ORDER BY date_creation DESC").fetchall()
    conn.close()
    if not rows:
        st.info(T("q_no_data"))
        return
    df = pd.DataFrame([dict(r) for r in rows])
    df_disp = pd.DataFrame({
        "ID": df["id"],
        T("q_list_fiche"): df["fiche_n"],
        T("q_list_ruche"): df["num_ruche"],
        T("q_list_type"): df["type_q"],
        T("q_list_date"): df["date_creation"],
        T("q_list_q1_cire"): df["q1_cire"],
        T("q_list_q2"): df["q2_resistance"],
        T("q_list_q4"): df["q4_varroa_niveau"],
        T("q_list_q10"): df["q10_agressivite"],
    })
    st.dataframe(df_disp, use_container_width=True, hide_index=True)
    st.download_button(T("q_export_csv"), df.to_csv(index=False).encode("utf-8-sig"),
                        file_name="questionnaires_apitrack.csv", mime="text/csv")
    st.divider()
    id_sel = st.selectbox("ID", df["id"].tolist(),
        format_func=lambda i: f"#{i} — fiche {df[df['id']==i]['fiche_n'].iloc[0]} / ruche {df[df['id']==i]['num_ruche'].iloc[0]}",
        key="q_del_sel")
    if st.button(T("q_delete"), key="q_del_btn"):
        conn = get_db()
        conn.execute("DELETE FROM questionnaires WHERE id=?", (id_sel,))
        conn.commit()
        conn.close()
        log_action("Questionnaire supprimé", f"ID {id_sel}")
        st.rerun()


def _questionnaire_stats():
    conn = get_db()
    df = pd.read_sql_query("SELECT * FROM questionnaires", conn)
    conn.close()
    if df.empty:
        st.info(T("q_no_data"))
        return
    st.markdown(T("q_stats_title"))
    c1, c2, c3 = st.columns(3)
    c1.metric(T("q_stats_total"), len(df))
    c2.metric("Miel", int((df["type_q"] == "miel").sum()))
    c3.metric("Pollen + Gelée", int(((df["type_q"] == "pollen") | (df["type_q"] == "gelee")).sum()))
    st.plotly_chart(px.pie(df, names="type_q", title=T("q_stats_by_type"),
                            color_discrete_sequence=["#F5A623","#FBD147","#34D399"]),
                     use_container_width=True)
    for col, key, color in [
        ("q1_cire", "q_stats_production", "#F5A623"),
        ("q2_resistance", "q_stats_resistance", "#60A5FA"),
        ("q4_varroa_niveau", "q_stats_varroa", "#F87171"),
    ]:
        vc = df[col].value_counts().reset_index()
        vc.columns = ["Niveau", "Nb"]
        if not vc.empty:
            st.plotly_chart(px.bar(vc, x="Niveau", y="Nb", title=T(key),
                                    color_discrete_sequence=[color]),
                             use_container_width=True)


def page_scanner_qr():
    st.markdown(T("qr_titre"))
    st.caption(T("qr_sous_titre"))
    mode = st.radio("Mode", [T("qr_camera"), T("qr_importer")],
                     horizontal=True, label_visibility="collapsed")
    image_bytes = None
    if mode == T("qr_camera"):
        shot = st.camera_input(T("qr_take_photo"))
        if shot:
            image_bytes = shot.getvalue()
    else:
        up = st.file_uploader(T("qr_upload"), type=["png", "jpg", "jpeg"])
        if up:
            image_bytes = up.getvalue()
    if not image_bytes:
        return
    codes = scanner_qr_depuis_image(image_bytes)
    if not codes:
        st.warning(T("qr_no_detect"))
        return
    for code in codes:
        rid = parser_qr(code)
        st.success(T("qr_detected").format(code=code))
        if rid:
            st.divider()
            afficher_fiche_ruche(rid)
        else:
            st.error(T("qr_not_recognized"))

# ════════════════════════════════════════════════════════════════════════════
# PAGES
# ════════════════════════════════════════════════════════════════════════════
def page_dashboard():
    st.markdown(T("dashboard_title"))
    conn = get_db()
    n_ruches = conn.execute("SELECT COUNT(*) FROM ruches WHERE statut='actif'").fetchone()[0]
    total_miel = conn.execute("SELECT COALESCE(SUM(quantite_kg),0) FROM recoltes WHERE type_produit='miel'").fetchone()[0]
    n_insp = conn.execute("SELECT COUNT(*) FROM inspections WHERE date_inspection >= date('now','-30 days')").fetchone()[0]
    n_varroa = conn.execute("SELECT COUNT(DISTINCT ruche_id) FROM inspections WHERE varroa_pct>=3.0").fetchone()[0]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric(T("metric_ruches"), n_ruches)
    c2.metric(T("metric_miel"), f"{total_miel:.1f}")
    c3.metric(T("metric_insp"), n_insp)
    c4.metric(T("metric_varroa"), n_varroa)
    df_prod = pd.read_sql_query(
        "SELECT strftime('%Y-%m', date_recolte) AS mois, SUM(quantite_kg) AS kg "
        "FROM recoltes WHERE type_produit='miel' GROUP BY mois ORDER BY mois", conn)
    if not df_prod.empty:
        st.plotly_chart(px.bar(df_prod, x="mois", y="kg", title=T("chart_prod"),
                                color_discrete_sequence=["#F5A623"]), use_container_width=True)
    df_etat = pd.read_sql_query(
        "SELECT r.nom, i.varroa_pct FROM ruches r "
        "LEFT JOIN inspections i ON i.ruche_id=r.id "
        "WHERE i.id = (SELECT MAX(id) FROM inspections WHERE ruche_id=r.id)", conn)
    if not df_etat.empty:
        df_etat["statut"] = df_etat["varroa_pct"].apply(status_badge)
        st.plotly_chart(px.bar(df_etat, x="nom", y="varroa_pct", color="statut",
                                title=T("chart_etat")), use_container_width=True)
    conn.close()
    st.markdown(T("alertes_actives"))
    conn = get_db()
    al = conn.execute(
        "SELECT r.nom, i.varroa_pct FROM ruches r JOIN inspections i ON i.ruche_id=r.id "
        "WHERE i.varroa_pct >= 3.0 AND i.id = (SELECT MAX(id) FROM inspections WHERE ruche_id=r.id)"
    ).fetchall()
    conn.close()
    if al:
        for a in al:
            st.error(f"🔴 {a['nom']} — Varroa {a['varroa_pct']:.1f}%")
    else:
        st.success(T("no_alert"))


def page_ruches():
    st.markdown(T("ruches_title"))
    tab_list, tab_add = st.tabs([T("tab_liste"), T("tab_ajouter")])
    with tab_list:
        conn = get_db()
        rows = conn.execute("SELECT * FROM ruches ORDER BY nom").fetchall()
        conn.close()
        df = pd.DataFrame([dict(r) for r in rows])
        if not df.empty:
            st.dataframe(df[["id","nom","race","date_installation","localisation","statut"]],
                          use_container_width=True, hide_index=True)
            st.download_button(T("export_csv"), df.to_csv(index=False).encode("utf-8-sig"),
                                file_name="ruches_apitrack.csv", mime="text/csv")
            st.divider()
            st.markdown("#### 📱 " + T("qr_generer"))
            for r in rows:
                badges_str = " ".join(vocation_badges(r)) or "—"
                with st.expander(f"{badges_str} QR — {r['nom']} (#{r['id']})"):
                    qr_bytes = generer_qr_png(r["id"])
                    if qr_bytes:
                        c1, c2 = st.columns([1, 2])
                        with c1:
                            st.image(qr_bytes, width=180)
                        with c2:
                            st.caption(f"ID : `{r['id']}`")
                            st.download_button(
                                T("qr_download"), data=qr_bytes,
                                file_name=f"QR_ruche_{r['id']}_{r['nom'].replace(' ','_')}.png",
                                mime="image/png", key=f"dl_qr_{r['id']}")
            st.divider()
            st.markdown(T("env_editer_titre"))
            for r in rows:
                badges_str = " ".join(vocation_badges(r)) or "—"
                with st.expander(f"✏️ {r['nom']} — {badges_str}"):
                    c1, c2, c3, c4 = st.columns(4)
                    m = c1.checkbox(T("vocation_miel"), value=bool(r["vocation_miel"]), key=f"m_{r['id']}")
                    p = c2.checkbox(T("vocation_pollen"), value=bool(r["vocation_pollen"]), key=f"p_{r['id']}")
                    g = c3.checkbox(T("vocation_gelee"), value=bool(r["vocation_gelee"]), key=f"g_{r['id']}")
                    pr = c4.checkbox(T("vocation_propolis"), value=bool(r["vocation_propolis"]), key=f"pr_{r['id']}")
                    c1, c2 = st.columns(2)
                    env_idx = ENVIRONNEMENTS.index(r["environnement_optimal"]) if r["environnement_optimal"] in ENVIRONNEMENTS else 0
                    env = c1.selectbox(T("env_choice_paysage"), ENVIRONNEMENTS, index=env_idx, key=f"env_{r['id']}")
                    cl_idx = CLIMATS.index(r["climat_optimal"]) if r["climat_optimal"] in CLIMATS else 0
                    cl = c2.selectbox(T("env_choice_climat"), CLIMATS, index=cl_idx, key=f"cl_{r['id']}")
                    c1, c2 = st.columns(2)
                    alt_idx = ALTITUDES.index(r["altitude_optimale_m"]) if r["altitude_optimale_m"] in ALTITUDES else 0
                    alt = c1.selectbox(T("env_choice_altitude"), ALTITUDES, index=alt_idx, key=f"alt_{r['id']}")
                    sai_idx = SAISONS_PIC.index(r["saison_pic"]) if r["saison_pic"] in SAISONS_PIC else 0
                    sai = c2.selectbox(T("env_choice_saison"), SAISONS_PIC, index=sai_idx, key=f"sai_{r['id']}")
                    flore = st.text_input(T("env_choice_flore"), value=r["flore_associee"] or "", key=f"fl_{r['id']}")
                    if st.button(T("env_save"), key=f"save_{r['id']}"):
                        conn = get_db()
                        conn.execute("""UPDATE ruches SET vocation_miel=?, vocation_pollen=?,
                            vocation_gelee=?, vocation_propolis=?, environnement_optimal=?,
                            flore_associee=?, saison_pic=?, climat_optimal=?, altitude_optimale_m=?
                            WHERE id=?""", (int(m), int(p), int(g), int(pr), env, flore, sai, cl, alt, r["id"]))
                        conn.commit()
                        conn.close()
                        log_action("Vocation mise à jour", r['nom'])
                        st.success(T("env_saved"))
                        st.rerun()
            st.divider()
            st.markdown(T("supprimer_ruche"))
            del_opts = {f"{r['nom']} (#{r['id']})": r["id"] for r in rows}
            sel = st.selectbox(T("choisir_ruche"), list(del_opts.keys()), key="del_ruche_sel")
            if st.button(T("btn_supprimer"), key="del_ruche_btn"):
                conn = get_db()
                conn.execute("DELETE FROM ruches WHERE id=?", (del_opts[sel],))
                conn.commit()
                conn.close()
                log_action("Ruche supprimée", sel)
                st.rerun()
    with tab_add:
        st.markdown(T("nouvelle_ruche"))
        with st.form("form_add_ruche", clear_on_submit=True):
            c1, c2 = st.columns(2)
            nom = c1.text_input(T("nom_ruche"))
            race = c2.selectbox(T("race"), ["intermissa","sahariensis","ligustica",
                                              "carnica","caucasica","hybride"])
            c1, c2 = st.columns(2)
            date_inst = c1.date_input(T("date_install"), value=datetime.date.today())
            localisation = c2.text_input(T("localisation_label"))
            notes = st.text_area(T("notes"))
            st.markdown("#### " + T("vocation_section"))
            v1, v2, v3, v4 = st.columns(4)
            vm = v1.checkbox(T("vocation_miel"))
            vp = v2.checkbox(T("vocation_pollen"))
            vg = v3.checkbox(T("vocation_gelee"))
            vr = v4.checkbox(T("vocation_propolis"))
            st.markdown("#### " + T("env_section"))
            c1, c2 = st.columns(2)
            env = c1.selectbox(T("env_choice_paysage"), ENVIRONNEMENTS)
            cl = c2.selectbox(T("env_choice_climat"), CLIMATS)
            c1, c2 = st.columns(2)
            alt = c1.selectbox(T("env_choice_altitude"), ALTITUDES)
            sai = c2.selectbox(T("env_choice_saison"), SAISONS_PIC)
            flore = st.text_input(T("env_choice_flore"))
            if st.form_submit_button(T("btn_ajouter"), use_container_width=True):
                if not nom:
                    st.error("Nom obligatoire")
                else:
                    conn = get_db()
                    conn.execute("""INSERT INTO ruches (
                        nom, race, date_installation, localisation, statut, notes,
                        vocation_miel, vocation_pollen, vocation_gelee, vocation_propolis,
                        environnement_optimal, flore_associee, saison_pic,
                        climat_optimal, altitude_optimale_m
                    ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""", (
                        nom, race, str(date_inst), localisation, "actif", notes,
                        int(vm), int(vp), int(vg), int(vr), env, flore, sai, cl, alt,
                    ))
                    conn.commit()
                    conn.close()
                    log_action("Ruche ajoutée", f"{nom} ({race})")
                    st.success(f"✅ Ruche '{nom}' créée.")
                    st.rerun()


def page_inspections():
    st.markdown(T("insp_title"))
    tab_h, tab_n = st.tabs([T("tab_historique"), T("tab_nouvelle")])
    with tab_h:
        conn = get_db()
        df = pd.read_sql_query(
            "SELECT i.id, r.nom AS ruche, i.date_inspection, i.poids_kg, i.nb_cadres, "
            "i.varroa_pct, i.reine_vue, i.comportement, i.notes "
            "FROM inspections i LEFT JOIN ruches r ON r.id=i.ruche_id "
            "ORDER BY i.date_inspection DESC LIMIT 100", conn)
        conn.close()
        if not df.empty:
            st.dataframe(df, use_container_width=True, hide_index=True)
            df_varroa = df.groupby("ruche")["varroa_pct"].mean().reset_index()
            st.plotly_chart(px.bar(df_varroa, x="ruche", y="varroa_pct",
                                    title=T("evolution_varroa"),
                                    color_discrete_sequence=["#F5A623"]),
                             use_container_width=True)
    with tab_n:
        conn = get_db()
        ruches = conn.execute("SELECT id, nom FROM ruches ORDER BY nom").fetchall()
        conn.close()
        if not ruches:
            st.warning("Créez d'abord une ruche.")
            return
        with st.form("form_inspection", clear_on_submit=True):
            ruche = st.selectbox(T("ruche_label"),
                [f"{r['nom']} (#{r['id']})" for r in ruches])
            date_i = st.date_input(T("date_label"), value=datetime.date.today())
            c1, c2, c3 = st.columns(3)
            poids = c1.number_input(T("poids_label"), min_value=0.0, step=0.5)
            cadres = c2.number_input(T("cadres_label"), min_value=0, step=1)
            varroa = c3.number_input(T("varroa_label"), min_value=0.0, max_value=100.0, step=0.1)
            reine = st.checkbox(T("reine_vue_label"), value=True)
            comportement = st.selectbox(T("comportement_label"),
                                          ["calme","très calme","nerveuse","agressive"])
            notes = st.text_area(T("notes"))
            if st.form_submit_button(T("btn_enregistrer"), use_container_width=True):
                rid = int(ruche.split("#")[1].rstrip(")"))
                conn = get_db()
                conn.execute("""INSERT INTO inspections
                    (ruche_id, date_inspection, poids_kg, nb_cadres, varroa_pct,
                    reine_vue, comportement, notes) VALUES (?,?,?,?,?,?,?,?)""",
                    (rid, str(date_i), poids, cadres, varroa, int(reine), comportement, notes))
                conn.commit()
                conn.close()
                log_action("Inspection ajoutée", f"Ruche {rid}")
                st.success("✅ Inspection enregistrée.")
                st.rerun()


def page_traitements():
    st.markdown(T("trait_title"))
    tab_h, tab_n = st.tabs([T("tab_encours"), T("tab_nouveau_trait")])
    with tab_h:
        conn = get_db()
        df = pd.read_sql_query(
            "SELECT t.id, r.nom AS ruche, t.date_debut, t.date_fin, t.produit, "
            "t.pathologie, t.dose, t.duree_jours, t.statut, t.notes "
            "FROM traitements t LEFT JOIN ruches r ON r.id=t.ruche_id "
            "ORDER BY t.date_debut DESC", conn)
        conn.close()
        if df.empty:
            st.info(T("no_trait"))
        else:
            st.dataframe(df, use_container_width=True, hide_index=True)
    with tab_n:
        conn = get_db()
        ruches = conn.execute("SELECT id, nom FROM ruches ORDER BY nom").fetchall()
        conn.close()
        with st.form("form_traitement", clear_on_submit=True):
            if ruches:
                ruche = st.selectbox(T("ruche_label"),
                    [f"{r['nom']} (#{r['id']})" for r in ruches])
            c1, c2 = st.columns(2)
            debut = c1.date_input("Date début", value=datetime.date.today())
            fin = c2.date_input("Date fin", value=datetime.date.today() + datetime.timedelta(days=7))
            produit = st.text_input("Produit")
            pathologie = st.text_input("Pathologie")
            c1, c2 = st.columns(2)
            dose = c1.text_input("Dose")
            duree = c2.number_input("Durée (jours)", min_value=0, step=1)
            notes = st.text_area("Notes")
            if st.form_submit_button("💾 Enregistrer", use_container_width=True):
                rid = int(ruche.split("#")[1].rstrip(")")) if ruches else None
                conn = get_db()
                conn.execute("""INSERT INTO traitements
                    (ruche_id, date_debut, date_fin, produit, pathologie, dose,
                    duree_jours, statut, notes) VALUES (?,?,?,?,?,?,?,?,?)""",
                    (rid, str(debut), str(fin), produit, pathologie, dose, duree, "en_cours", notes))
                conn.commit()
                conn.close()
                st.success("✅ Traitement enregistré.")
                st.rerun()


def page_productions():
    st.markdown(T("prod_title"))
    tab_h, tab_g, tab_n = st.tabs([T("tab_recoltes"), T("tab_graphiques"), T("tab_nouvelle_rec")])
    conn = get_db()
    df = pd.read_sql_query(
        "SELECT re.id, r.nom AS ruche, re.date_recolte, re.type_produit, re.quantite_kg, "
        "re.humidite_pct, re.ph, re.hda_pct, re.qualite, re.notes "
        "FROM recoltes re LEFT JOIN ruches r ON r.id=re.ruche_id "
        "ORDER BY re.date_recolte DESC", conn)
    ruches = conn.execute("SELECT id, nom FROM ruches ORDER BY nom").fetchall()
    conn.close()
    with tab_h:
        if df.empty:
            st.info("Aucune récolte.")
        else:
            st.dataframe(df, use_container_width=True, hide_index=True)
    with tab_g:
        if not df.empty:
            df_g = df.groupby(["type_produit", "ruche"])["quantite_kg"].sum().reset_index()
            st.plotly_chart(px.bar(df_g, x="ruche", y="quantite_kg", color="type_produit",
                                    title=T("prod_title"), color_discrete_sequence=px.colors.qualitative.Set2),
                             use_container_width=True)
    with tab_n:
        with st.form("form_recolte", clear_on_submit=True):
            if ruches:
                ruche = st.selectbox(T("ruche_label"),
                    [f"{r['nom']} (#{r['id']})" for r in ruches])
            c1, c2 = st.columns(2)
            date_r = c1.date_input(T("date_label"), value=datetime.date.today())
            type_p = c2.selectbox("Type", ["miel", "pollen", "gelée royale", "propolis", "cire"])
            c1, c2, c3 = st.columns(3)
            qte = c1.number_input("Quantité (kg)", min_value=0.0, step=0.1)
            humidite = c2.number_input("Humidité (%)", min_value=0.0, step=0.1)
            ph = c3.number_input("pH", min_value=0.0, step=0.1)
            qualite = st.selectbox("Qualité", ["A+", "A", "B", "C"])
            notes = st.text_area("Notes")
            if st.form_submit_button("💾 Enregistrer", use_container_width=True):
                rid = int(ruche.split("#")[1].rstrip(")")) if ruches else None
                conn = get_db()
                conn.execute("""INSERT INTO recoltes
                    (ruche_id, date_recolte, type_produit, quantite_kg, humidite_pct,
                    ph, qualite, notes) VALUES (?,?,?,?,?,?,?,?)""",
                    (rid, str(date_r), type_p, qte, humidite, ph, qualite, notes))
                conn.commit()
                conn.close()
                st.success("✅ Récolte enregistrée.")
                st.rerun()


def page_pedigree():
    st.markdown(T("pedigree_title"))
    tab_l, tab_a, tab_t = st.tabs([T("tab_reines"), T("tab_add_reine"), T("tab_arbre")])
    with tab_l:
        conn = get_db()
        df = pd.read_sql_query("SELECT * FROM reines ORDER BY nom", conn)
        conn.close()
        if df.empty:
            st.info(T("no_reine"))
        else:
            st.dataframe(df, use_container_width=True, hide_index=True)
    with tab_a:
        st.markdown(T("nouvelle_reine"))
        conn = get_db()
        ruches = conn.execute("SELECT id, nom FROM ruches ORDER BY nom").fetchall()
        reines = conn.execute("SELECT id, nom FROM reines ORDER BY nom").fetchall()
        conn.close()
        with st.form("form_reine", clear_on_submit=True):
            nom_r = st.text_input(T("nom_reine"))
            c1, c2 = st.columns(2)
            ruche_opts = [T("q_none")] + [f"{r['nom']} (#{r['id']})" for r in ruches]
            ruche_sel = c1.selectbox(T("ruche_associee"), ruche_opts)
            race_r = c2.text_input(T("race"))
            mere_opts = [T("q_none")] + [f"{r['nom']} (#{r['id']})" for r in reines]
            pere_opts = [T("q_none")] + [f"{r['nom']} (#{r['id']})" for r in reines]
            mere_sel = st.selectbox(T("mere"), mere_opts)
            pere_sel = st.selectbox(T("pere"), pere_opts)
            date_n = st.date_input(T("date_naissance"), value=datetime.date.today())
            notes = st.text_area(T("notes_perf"))
            if st.form_submit_button(T("btn_save_reine"), use_container_width=True):
                if not nom_r:
                    st.error("Nom obligatoire")
                else:
                    ruche_id = None if ruche_sel == T("q_none") else int(ruche_sel.split("#")[1].rstrip(")"))
                    mere_id = None if mere_sel == T("q_none") else int(mere_sel.split("#")[1].rstrip(")"))
                    pere_id = None if pere_sel == T("q_none") else int(pere_sel.split("#")[1].rstrip(")"))
                    conn = get_db()
                    conn.execute("""INSERT INTO reines
                        (nom, ruche_id, race, mere_id, pere_id, date_naissance, notes)
                        VALUES (?,?,?,?,?,?,?)""",
                        (nom_r, ruche_id, race_r, mere_id, pere_id, str(date_n), notes))
                    conn.commit()
                    conn.close()
                    st.success(T("success_reine").format(nom_r))
                    st.rerun()
    with tab_t:
        conn = get_db()
        reines = conn.execute("SELECT * FROM reines").fetchall()
        conn.close()
        if not reines:
            st.info(T("no_genealogie"))
            return
        st.markdown(T("arbre_titre"))
        for r in reines:
            mere = next((x for x in reines if x["id"] == r["mere_id"]), None)
            pere = next((x for x in reines if x["id"] == r["pere_id"]), None)
            st.markdown(f"**👑 {r['nom']}** ({r['race'] or '—'})")
            st.caption(f"  ↳ {T('mere')} : {mere['nom'] if mere else '—'} · "
                       f"{T('pere')} : {pere['nom'] if pere else '—'}")


def page_meteo():
    st.markdown(T("meteo_title"))
    st.info("🌤️ Prévisions disponibles via API Météo si configurez la clé dans Admin.")
    conn = get_db()
    ruches = conn.execute("SELECT nom, localisation FROM ruches WHERE statut='actif'").fetchall()
    conn.close()
    for r in ruches:
        st.markdown(f"- **{r['nom']}** — {r['localisation'] or '—'}")


def page_alertes():
    st.markdown(T("alerte_title"))
    conn = get_db()
    al = conn.execute(
        "SELECT r.nom, i.varroa_pct, i.date_inspection FROM ruches r "
        "JOIN inspections i ON i.ruche_id=r.id "
        "WHERE i.varroa_pct >= 3.0 "
        "AND i.id = (SELECT MAX(id) FROM inspections WHERE ruche_id=r.id) "
        "ORDER BY i.varroa_pct DESC").fetchall()
    conn.close()
    if not al:
        st.success(T("no_alert"))
    else:
        for a in al:
            st.error(f"🔴 {a['nom']} — {a['varroa_pct']:.1f}% — {a['date_inspection']}")


def page_journal():
    st.markdown(T("journal_title"))
    conn = get_db()
    rows = conn.execute("SELECT * FROM journal ORDER BY timestamp DESC LIMIT 200").fetchall()
    conn.close()
    if not rows:
        st.info(T("journal_vide"))
        return
    df = pd.DataFrame([dict(r) for r in rows])
    st.dataframe(df, use_container_width=True, hide_index=True)


def page_genetique():
    st.markdown(T("genetique_title"))
    conn = get_db()
    df = pd.read_sql_query(
        "SELECT r.nom, r.race, m.race_probable, m.longueur_aile_mm, m.indice_cubital, m.date_analyse "
        "FROM ruches r LEFT JOIN morph_analyses m ON m.ruche_id=r.id "
        "ORDER BY m.date_analyse DESC", conn)
    conn.close()
    if df.empty:
        st.info(T("no_analyse"))
    else:
        st.dataframe(df, use_container_width=True, hide_index=True)


def page_flore():
    st.markdown(T("flore_title"))
    flore = [
        {"espece": "Romarin", "type": "nectar+pollen", "periode": "Fév-Mai"},
        {"espece": "Thym", "type": "nectar+pollen", "periode": "Avr-Juin"},
        {"espece": "Jujubier", "type": "nectar", "periode": "Avr-Juin"},
        {"espece": "Lavande", "type": "nectar+pollen", "periode": "Mai-Juil"},
        {"espece": "Eucalyptus", "type": "nectar", "periode": "Juin-Sept"},
        {"espece": "Olivier", "type": "pollen", "periode": "Avr-Mai"},
        {"espece": "Chêne-liège", "type": "pollen", "periode": "Avr-Mai"},
    ]
    st.dataframe(pd.DataFrame(flore), use_container_width=True, hide_index=True)


def page_scanner_cadre():
    st.markdown(T("scanner_title"))
    conn = get_db()
    ruches = conn.execute("SELECT id, nom FROM ruches ORDER BY nom").fetchall()
    conn.close()
    ruche_sel = st.selectbox(T("ruche_label"),
        [f"{r['nom']} (#{r['id']})" for r in ruches] if ruches else [T("q_none")])
    img = st.camera_input("📸 Photo du cadre") or st.file_uploader("Ou image", type=["jpg","png"])
    if img and widget_ia_selector():
        image_bytes = img.getvalue()
        with st.spinner("Analyse IA..."):
            r = analyser_cadre_ia(image_bytes)
        if "error" in r:
            st.error(r["error"])
        else:
            c1, c2, c3 = st.columns(3)
            c1.metric("🐝 Abeilles", r.get("nb_abeilles", 0))
            c2.metric("👑 Reine", "✅" if r.get("reine_detectee") else "❌")
            c3.metric("🕷️ Varroa", "✅" if r.get("varroa_visible") else "❌")
            st.write(f"**Couvain sain :** {r.get('couvain_sain_pct', 0)}%")
            st.write(f"**Maladies :** {', '.join(r.get('maladies_detectees', []))}")
            st.write(f"**Recommandations :** {r.get('recommandations', '')}")
            st.write(f"**Commentaire :** {r.get('commentaire', '')}")
            if ruches:
                rid = int(ruche_sel.split("#")[1].rstrip(")"))
                conn = get_db()
                conn.execute("""INSERT INTO analyses_cadre
                    (ruche_id, date_analyse, nb_abeilles, reine_detectee, maladies_detectees,
                    varroa_visible, couvain_sain_pct, recommandations, ia_reponse)
                    VALUES (?,?,?,?,?,?,?,?,?)""",
                    (rid, str(datetime.date.today()), r.get("nb_abeilles"), int(r.get("reine_detectee", False)),
                     json.dumps(r.get("maladies_detectees", [])), int(r.get("varroa_visible", False)),
                     r.get("couvain_sain_pct"), r.get("recommandations"), json.dumps(r)))
                conn.commit()
                conn.close()


def page_transhumance():
    st.markdown(T("transhu_title"))
    st.markdown(T("rechercher_ville"))
    c1, c2 = st.columns([3, 1])
    ville = c1.text_input(T("nom_ville_label"), "Tlemcen")
    if c2.button(T("centrer_btn")):
        lat, lon = geocode_ville(ville)
        if lat and lon:
            st.session_state["transhu_coords"] = (lat, lon)
    coords = st.session_state.get("transhu_coords", (34.88, 1.32))
    periode = st.selectbox("Période", ["Printemps", "Été", "Automne", "Hiver"])
    if FOLIUM_OK:
        m = folium.Map(location=coords, zoom_start=10)
        folium.Marker(coords, popup=ville).add_to(m)
        st_folium(m, width=700, height=400)
    if st.button("🚀 Prédire avec IA") and widget_ia_selector():
        with st.spinner("Analyse IA..."):
            pred = predire_transhumance_ia(coords[0], coords[1], ville, periode)
        st.json(pred)


def page_vocal():
    st.markdown(T("vocal_title"))
    txt = st.text_area("🎤 Transcription vocale (dictée ou copiée)", height=150)
    if txt and st.button("🤖 Extraire avec IA") and widget_ia_selector():
        with st.spinner("Extraction..."):
            data = extraire_inspection_ia(txt)
        st.json(data)


def page_morpho():
    st.markdown(T("morpho_title"))
    st.caption("Photographiez une abeille à côté d'une pièce de 10 DA.")
    img = st.camera_input("📸 Photo abeille + pièce")
    if img and st.button("🔬 Mesurer"):
        res = detect_piece_and_measure(img.getvalue())
        if "error" in res:
            st.error(res["error"])
        else:
            c1, c2, c3 = st.columns(3)
            c1.metric("Aile (mm)", res["longueur_aile_mm"])
            c2.metric("Glossa (mm)", res["glossa_mm"])
            c3.metric("Corps (mm)", res["longueur_corps_mm"])
            if st.button("🤖 Analyse IA morphométrique") and widget_ia_selector():
                with st.spinner("Analyse..."):
                    r = ia_analyser_morphometrie(res["longueur_aile_mm"], res["largeur_aile_mm"],
                        res["indice_cubital"], res["glossa_mm"], res["tomentum"],
                        res["pigmentation"], "intermissa", 70)
                if r:
                    afficher_resultat_ia(r)


def page_carto():
    st.markdown(T("carto_title"))
    conn = get_db()
    df = pd.read_sql_query("SELECT * FROM zones", conn)
    conn.close()
    if df.empty:
        st.info("Aucune zone.")
        return
    if FOLIUM_OK:
        m = folium.Map(location=[df["latitude"].mean(), df["longitude"].mean()], zoom_start=11)
        for _, z in df.iterrows():
            color = "green" if z["potentiel"] == "élevé" else ("orange" if z["potentiel"] == "modéré" else "red")
            folium.Marker([z["latitude"], z["longitude"]],
                          popup=f"{z['nom']} — {z['flore_principale']}",
                          icon=folium.Icon(color=color)).add_to(m)
        st_folium(m, width=900, height=500)
    st.dataframe(df, use_container_width=True, hide_index=True)


def page_admin():
    st.markdown(T("admin_title"))
    tab1, tab2, tab3, tab4 = st.tabs([T("tab_profil"), T("tab_ia"), T("tab_pwd"), T("tab_db")])
    with tab1:
        nom = st.text_input(T("nom_rucher"), value=get_setting("rucher_nom", ""))
        loc = st.text_input(T("localisation_label"), value=get_setting("localisation", ""))
        if st.button(T("btn_sauvegarder")):
            conn = get_db()
            conn.execute("INSERT OR REPLACE INTO settings VALUES ('rucher_nom',?)", (nom,))
            conn.execute("INSERT OR REPLACE INTO settings VALUES ('localisation',?)", (loc,))
            conn.commit()
            conn.close()
            st.success("✅ Sauvegardé.")
    with tab2:
        widget_ia_selector()
    with tab3:
        with st.form("pwd_form"):
            new_pwd = st.text_input("Nouveau mot de passe", type="password")
            if st.form_submit_button("🔐 Changer"):
                if new_pwd:
                    h = hashlib.sha256(new_pwd.encode()).hexdigest()
                    conn = get_db()
                    conn.execute("UPDATE users SET password_hash=? WHERE username=?",
                                 (h, st.session_state.get("username", "admin")))
                    conn.commit()
                    conn.close()
                    st.success("✅ Mot de passe mis à jour.")
    with tab4:
        if os.path.exists(DB_PATH):
            with open(DB_PATH, "rb") as f:
                st.download_button("💾 Télécharger la base", f.read(),
                                    file_name=f"apitrack_backup_{datetime.date.today()}.db",
                                    mime="application/octet-stream")


def page_elevage_reines():
    st.markdown(T("elevage_title"))
    tab1, tab2, tab3 = st.tabs([T("tab_elevage_reines"), T("tab_elevage_males"), T("tab_cellules")])
    with tab1:
        conn = get_db()
        df = pd.read_sql_query("SELECT * FROM elevage_reines ORDER BY date_greffe DESC", conn)
        conn.close()
        if df.empty:
            st.info("Aucun élevage enregistré.")
        else:
            st.dataframe(df, use_container_width=True, hide_index=True)
    with tab2:
        conn = get_db()
        df = pd.read_sql_query("SELECT * FROM elevage_males ORDER BY date_debut DESC", conn)
        conn.close()
        if df.empty:
            st.info("Aucun élevage mâles.")
        else:
            st.dataframe(df, use_container_width=True, hide_index=True)
    with tab3:
        st.markdown(T("cellules_title"))
        conn = get_db()
        df = pd.read_sql_query("SELECT * FROM cellules_royales ORDER BY date_greffe DESC", conn)
        conn.close()
        if df.empty:
            st.info("Aucune cellule enregistrée.")
        else:
            st.dataframe(df, use_container_width=True, hide_index=True)


# ════════════════════════════════════════════════════════════════════════════
# SIDEBAR, ROUTER, MAIN
# ════════════════════════════════════════════════════════════════════════════
PAGES_MAP = {
    "dashboard":     (T("nav_dashboard"),     page_dashboard),
    "ruches":        (T("nav_ruches"),        page_ruches),
    "inspections":   (T("nav_inspections"),   page_inspections),
    "vocal":         (T("nav_assistant_vocal"), page_vocal),
    "traitements":   (T("nav_traitements"),   page_traitements),
    "productions":   (T("nav_productions"),   page_productions),
    "morpho":        (T("nav_morpho"),        page_morpho),
    "carto":         (T("nav_carto"),         page_carto),
    "scanner_cadre": (T("nav_scanner_cadre"), page_scanner_cadre),
    "transhumance":  (T("nav_transhumance"),  page_transhumance),
    "pedigree":      (T("nav_pedigree"),      page_pedigree),
    "meteo":         (T("nav_meteo"),         page_meteo),
    "genetique":     (T("nav_genetique"),     page_genetique),
    "flore":         (T("nav_flore"),         page_flore),
    "alertes":       (T("nav_alertes"),       page_alertes),
    "journal":       (T("nav_journal"),       page_journal),
    "elevage":       (T("nav_elevage_reines"), page_elevage_reines),
    "scanner_qr":    (T("nav_scanner_qr"),    page_scanner_qr),
    "questionnaire": (T("nav_questionnaire"), page_questionnaire),
    "admin":         (T("nav_admin"),         page_admin),
}


def render_sidebar():
    with st.sidebar:
        st.markdown(f"<div style='padding:16px 8px;border-bottom:1px solid #2E3A52;margin-bottom:12px'>"
                    f"<div style='font-size:1.5rem'>🐝</div>"
                    f"<div style='font-size:1.1rem;font-weight:600;color:#F0F4FF'>{T('app_name')}</div>"
                    f"<div style='font-size:.7rem;color:#A8B4CC'>{T('app_subtitle')}</div>"
                    f"</div>", unsafe_allow_html=True)
        lang_opts = ["🇫🇷 Français", "🇬🇧 English", "🇩🇿 العربية"]
        lang_map = {"fr": 0, "en": 1, "ar": 2}
        choice = st.selectbox(T("langue"), lang_opts, index=lang_map.get(get_lang(), 0), key="lang_sidebar")
        new_lang = "ar" if "العربية" in choice else ("en" if "English" in choice else "fr")
        if new_lang != get_lang():
            st.session_state["langue"] = new_lang
            st.rerun()
        st.divider()
        current = st.session_state.get("page", "dashboard")
        for key, (label, _) in PAGES_MAP.items():
            if st.button(label, use_container_width=True,
                         type="primary" if key == current else "secondary",
                         key=f"nav_{key}"):
                st.session_state.page = key
                st.rerun()
        st.divider()
        st.caption(f"👤 {st.session_state.get('username', 'admin')}")
        if st.button(T("logout"), use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.page = "dashboard"
            st.rerun()


def main():
    init_db()
    init_db_v3()
    init_db_v4()
    init_db_v5()
    init_db_v6()
    ensure_columns()
    inject_css()
    inject_rtl_css()
    if "langue" not in st.session_state:
        st.session_state.langue = "fr"
    if "page" not in st.session_state:
        st.session_state.page = "dashboard"
    if not st.session_state.get("logged_in"):
        login_page()
        return
    render_sidebar()
    page_key = st.session_state.get("page", "dashboard")
    entry = PAGES_MAP.get(page_key, PAGES_MAP["dashboard"])
    try:
        entry[1]()
    except Exception as e:
        st.error(f"❌ Erreur page '{page_key}' : {e}")
        import traceback
        with st.expander("Détails"):
            st.code(traceback.format_exc())


if __name__ == "__main__":
    main()
