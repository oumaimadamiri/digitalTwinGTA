"""
components/sidebar.py — Navigation latérale et topbar
"""
from dash import html, dcc


def _svg_icon(path_d, size=16):
    """Retourne une icône SVG via CSS mask-image (compatible toutes versions Dash)."""
    from urllib.parse import quote
    svg = (
        f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' "
        f"fill='none' stroke='white' stroke-width='1.5' "
        f"stroke-linecap='round' stroke-linejoin='round'>"
        f"<path d='{path_d}'/></svg>"
    )
    uri = "data:image/svg+xml," + quote(svg)
    mask = f"url({uri}) center/contain no-repeat"
    return html.Span(style={
        "display": "inline-block",
        "width": f"{size}px",
        "height": f"{size}px",
        "backgroundColor": "currentColor",
        "mask": mask,
        "WebkitMask": mask,
        "flexShrink": "0",
    })


# Heroicons outline paths
_IC_ANALYSE = (
    "M3 13.125C3 12.504 3.504 12 4.125 12h2.25c.621 0 1.125.504 1.125 1.125v6.75"
    "C7.5 20.496 6.996 21 6.375 21h-2.25A1.125 1.125 0 0 1 3 19.875v-6.75Z"
    "M9.75 8.625c0-.621.504-1.125 1.125-1.125h2.25c.621 0 1.125.504 1.125 1.125v11.25"
    "c0 .621-.504 1.125-1.125 1.125h-2.25a1.125 1.125 0 0 1-1.125-1.125V8.625Z"
    "M16.5 4.125c0-.621.504-1.125 1.125-1.125h2.25C20.496 3 21 3.504 21 4.125v15.75"
    "c0 .621-.504 1.125-1.125 1.125h-2.25a1.125 1.125 0 0 1-1.125-1.125V4.125Z"
)
_IC_AI = (
    "M8.25 3v1.5M4.5 8.25H3m18 0h-1.5M4.5 12H3m18 0h-1.5m-15 3.75H3m18 0h-1.5"
    "M8.25 19.5V21M12 3v1.5m0 15V21m3.75-18v1.5m0 15V21"
    "m-9-1.5h10.5a2.25 2.25 0 0 0 2.25-2.25V6.75a2.25 2.25 0 0 0-2.25-2.25H6.75"
    "A2.25 2.25 0 0 0 4.5 6.75v10.5a2.25 2.25 0 0 0 2.25 2.25Zm.75-12h9v9h-9v-9Z"
)
_IC_JOURNAL = (
    "M9 12h3.75M9 15h3.75M9 18h3.75m3 .75H18a2.25 2.25 0 0 0 2.25-2.25V6.108"
    "c0-1.135-.845-2.098-1.976-2.192a48.424 48.424 0 0 0-1.123-.08"
    "m-5.801 0c-.065.21-.1.433-.1.664 0 .414.336.75.75.75h4.5a.75.75 0 0 0 .75-.75"
    " 2.25 2.25 0 0 0-.1-.664m-5.8 0A2.251 2.251 0 0 1 13.5 2.25H15"
    "c1.012 0 1.867.668 2.15 1.586m-5.8 0c-.376.023-.75.05-1.124.08"
    "C9.095 4.01 8.25 4.973 8.25 6.108V8.25m0 0H4.875c-.621 0-1.125.504-1.125 1.125"
    "v11.25c0 .621.504 1.125 1.125 1.125h9.75c.621 0 1.125-.504 1.125-1.125V9.375"
    "c0-.621-.504-1.125-1.125-1.125H8.25Z"
    "M6.75 12h.008v.008H6.75V12Zm0 3h.008v.008H6.75V15Zm0 3h.008v.008H6.75V18Z"
)


def create_sidebar(active_path="/"):
    def get_class(path):
        return "nav-item active" if active_path == path else "nav-item"
        
    return html.Div([
        # SECTION GAUCHE : Logo
        html.Div([
            html.Div(html.Span("⚙", className="nav-icon"), className="logo-icon-wrap"),
            html.Div([
                html.Div("GTA Platform", className="logo-title"),
                html.Div("CONTRÔLE INDUSTRIEL", className="logo-sub"),
            ], className="logo-text-wrap"),
        ], className="sidebar-logo"),
        
        # SECTION CENTRE : Liens de navigation
        html.Div([
            dcc.Link([html.Span("⬡", className="nav-icon"), html.Span("Dashboard")],
                     href="/", className=get_class("/"), id="nav-dashboard"),
            dcc.Link([html.Span("⚙", className="nav-icon"), html.Span("Simulation")],
                     href="/simulation", className=get_class("/simulation"), id="nav-simulation"),
            dcc.Link([html.Span("🎛", className="nav-icon"), html.Span("Ctrl Commande")],
                     href="/control", className=get_class("/control"), id="nav-control"),
            dcc.Link([html.Span(_svg_icon(_IC_ANALYSE), className="nav-icon"), html.Span("Analyse")],
                     href="/analysis", className=get_class("/analysis"), id="nav-analysis"),
            dcc.Link([html.Span(_svg_icon(_IC_AI), className="nav-icon"), html.Span("Module IA")],
                     href="/ai", className=get_class("/ai"), id="nav-ai"),
            dcc.Link([html.Span(_svg_icon(_IC_JOURNAL), className="nav-icon"), html.Span("Journal")],
                     href="/journal", className=get_class("/journal"), id="nav-journal"),
            dcc.Link([html.Span("⚴", className="nav-icon"), html.Span("Paramètres")],
                     href="/settings", className=get_class("/settings"), id="nav-settings"),
        ], style={"display": "flex", "alignItems": "center"}),
                 
        # SECTION DROITE : Toggle thème + Utilisateur
        html.Div([
            # Bouton ☀/🌙 — bascule clair/sombre
            html.Button(
                "☀",
                id="btn-theme-toggle",
                className="btn-theme",
                n_clicks=0,
                title="Basculer thème clair / sombre",
            ),
            html.Div([
                html.Div("Ex exploitation", style={"color": "var(--text)", "fontSize": "12px", "fontWeight": "600", "textAlign": "right"}),
                html.Div("ID: 4829", style={"color": "var(--text3)", "fontSize": "10px", "textAlign": "right"}),
            ], className="footer-text"),
            html.Div("IE", className="avatar"),
        ], className="sidebar-footer"),
    ], className="sidebar")


# def create_topbar(page_title, subtitle=""):
#     return html.Div([
#         html.Div([
#             html.Span(page_title, className="topbar-title"),
#             html.Span(f" / {subtitle}", className="topbar-title-sub") if subtitle else None
#         ]),
#         html.Div([
#             html.Div([
#                 html.Span("Dernière mise à jour", style={"color": "var(--text3)", "fontSize": "10px", "marginBottom": "2px"}),
#                 html.Div(id="topbar-time", className="time-val")
#             ], className="topbar-time"),
#             html.Div("● CONNECTÉ", className="status-button online", id="topbar-status-pill"),
#         ], className="topbar-right"),
#     ], className="topbar")