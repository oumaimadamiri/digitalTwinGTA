"""
layouts/settings.py — Paramètres & Profil
"""
from dash import html, dcc
from components.sidebar import create_sidebar
from config import BACKEND
import requests

def threshold_row(label, param, default_min, default_max, unit):
    return html.Div([
        html.Div(label, style={"fontFamily": "var(--ui)", "fontSize": "13px", "fontWeight": "600",
                                "color": "var(--text3)", "width": "180px", "flexShrink": "0"}),
        html.Div([
            html.Span("Min:", style={"color": "var(--text3)", "fontSize": "11px", "marginRight": "6px"}),
            dcc.Input(id=f"thresh-{param}-min", value=default_min, type="number", step="any",
                      className="custom-input", style={"width": "80px"}),
        ], style={"display": "flex", "alignItems": "center", "gap": "6px"}),
        html.Div([
            html.Span("Max:", style={"color": "var(--text3)", "fontSize": "11px", "marginRight": "6px"}),
            dcc.Input(id=f"thresh-{param}-max", value=default_max, type="number", step="any",
                      className="custom-input", style={"width": "80px"}),
        ], style={"display": "flex", "alignItems": "center", "gap": "6px"}),
        html.Div(unit, style={"color": "var(--text3)", "fontSize": "12px", "fontFamily": "var(--mono)"}),
        html.Div(id={"type": "thresh-live", "param": param}, children="Actuel : —",
                 style={"fontFamily": "var(--mono)", "fontSize": "11px", "color": "var(--text3)",
                        "minWidth": "110px", "textAlign": "right", "marginLeft": "auto"}),
    ], className="settings-row")

def _thresh_confirm_modal():
    _overlay = {
        "display": "none", "position": "fixed", "top": 0, "left": 0,
        "width": "100%", "height": "100%", "zIndex": "9999",
        "background": "rgba(0,0,0,0.65)", "alignItems": "center",
        "justifyContent": "center",
    }
    _card = {
        "background": "var(--bg-modal)", "border": "1px solid var(--border)",
        "borderRadius": "12px", "padding": "28px 32px",
        "maxWidth": "440px", "width": "90%",
        "boxShadow": "0 8px 32px rgba(0,0,0,0.7)",
        "textAlign": "center",
    }
    return html.Div(id="settings-thresh-confirm-modal", style=_overlay, children=[
        html.Div([
            html.Div("⚠", style={"fontSize": "36px", "marginBottom": "10px", "color": "#f59e0b"}),
            html.Div("CONFIRMER LA MODIFICATION DES SEUILS", style={
                "fontFamily": "Share Tech Mono", "fontSize": "13px",
                "fontWeight": "700", "color": "#f59e0b",
                "marginBottom": "12px", "letterSpacing": "1px",
            }),
            html.Div(
                "Ces seuils déterminent le déclenchement des alarmes sur le synoptique "
                "et les notifications opérateur.\n\nAppliquer ces nouvelles valeurs ?",
                style={"fontFamily": "Share Tech Mono", "fontSize": "12px",
                       "color": "var(--text2)", "marginBottom": "22px",
                       "lineHeight": "1.7", "whiteSpace": "pre-wrap"},
            ),
            html.Div([
                html.Button("Annuler", id="settings-thresh-confirm-no",
                            style={"background": "var(--bg-card-alt)", "color": "var(--text2)",
                                   "border": "1px solid var(--border)", "borderRadius": "6px",
                                   "padding": "8px 28px", "fontSize": "12px",
                                   "fontFamily": "Share Tech Mono", "cursor": "pointer",
                                   "letterSpacing": "1px", "marginRight": "12px"}),
                html.Button("Confirmer", id="settings-thresh-confirm-yes",
                            style={"background": "#b45309", "color": "white",
                                   "border": "1px solid #f59e0b", "borderRadius": "6px",
                                   "padding": "8px 28px", "fontSize": "12px",
                                   "fontFamily": "Share Tech Mono", "cursor": "pointer",
                                   "letterSpacing": "1px"}),
                ]),
            html.Span(id="settings-thresh-confirm-dummy", style={"display": "none"}),
        ], style=_card),
    ])

def layout():
    return html.Div([
        create_sidebar(active_path="/settings"),
        _thresh_confirm_modal(),
        dcc.Store(id="settings-notif-store"),
        dcc.Store(id="settings-thresh-lastgood"),
        html.Span(id="settings-notif-dummy", style={"display": "none"}),
        html.Div([
            html.Div([
                html.Div([
                    # ── SEUILS D'ALARME ──────────────────────
                    html.Div([
                        html.Div("Seuils d'Alarme Configurables", className="card-title"),
                        html.Div(id="thresholds-rows-container", children=[
                            html.Div("Chargement des seuils...", 
                                     style={"color": "var(--text3)", "fontFamily": "var(--mono)", "padding": "20px"})
                        ]),
                        html.Div([
                            html.Button("💾 Appliquer les seuils", id="btn-save-thresholds",
                                        className="btn btn-success"),
                            html.Div(id="thresh-save-status",
                                     style={"fontFamily": "var(--mono)", "fontSize": "11px",
                                            "color": "var(--text3)", "marginLeft": "12px"},
                                     className="thresh-save-status"),
                        ], style={"marginTop": "16px", "display": "flex", "alignItems": "center"}),
                    ], className="card", style={"marginBottom": "16px"}),

                    # ── PARAMÈTRES SYSTÈME ────────────────────
                    html.Div([
                        html.Div("Paramètres Système", className="card-title"),
                        html.Div([
                            html.Div([
                                html.Div("Intervalle de rafraîchissement", className="filter-label"),
                                dcc.Dropdown(id="refresh-rate-selector",
                                    options=[{"label": "500ms", "value": 500},
                                             {"label": "1s",    "value": 1000},
                                             {"label": "2s",    "value": 2000}],
                                    value=500, clearable=False,
                                    className="custom-dropdown",
                                    style={"width": "150px"}),
                            ], style={"flex": "1"}),
                            html.Div([
                                html.Div("Notifications", className="filter-label"),
                                dcc.Checklist(id="notif-options",
                                    options=[{"label": " Alertes critiques", "value": "critical"},
                                             {"label": " Mode dégradé",      "value": "degraded"}],
                                    value=["critical"],
                                    className="custom-checklist"),
                            ], style={"flex": "1"}),
                        ], style={"display": "flex", "gap": "24px"}),
                    ], className="card"),
                ], style={"flex": "3"}),

                # ── PROFIL ───────────────────────────────────
                html.Div([
                    html.Div([
                            html.Div("Identification Opérateur", className="card-title"),
                            html.P(
                                "Ce nom est associé à chaque action enregistrée dans le "
                                "journal d'audit (démarrages, changements de seuils, "
                                "interventions sur la machine).",
                                style={
                                    "fontSize": "11px", "color": "var(--text3)",
                                    "marginTop": "0", "marginBottom": "12px", "lineHeight": "1.4",
                                },
                            ),
                            html.Div([
                                html.Div("Nom de l'opérateur", className="filter-label"),
                                dcc.Input(value="", type="text", id="profile-name",
                                        className="custom-input",
                                        style={"width": "100%", "marginBottom": "16px"}),
                            ]),
                            html.Button("💾 Sauvegarder", id="btn-save-profile",
                                        className="btn btn-primary", style={"width": "100%"}),
                        ], className="card", style={"marginBottom": "16px"}),

                    html.Div([
                        html.Div("Sécurité", className="card-title"),
                        html.A("⬇ Exporter l'Audit Log",
                               href=f"{BACKEND}/audit/operator-actions/export/csv",
                               className="btn btn-warn",
                               style={"display": "block", "textAlign": "center", "textDecoration": "none",
                                      "marginBottom": "10px"}),
                    ], className="card"),

                ], style={"flex": "1"}),

            ], style={"display": "flex", "gap": "16px"}),

        ], className="page-content"),
    ], className="main-content-wrap")