"""
frontend/theme.py — Palette centralisée GTA Digital Twin

Deux thèmes :
  LIGHT — ISA-101 High-Performance HMI (défaut) :
          fond gris clair, procédé en niveaux de gris, couleur = alarmes uniquement.
  DARK  — Cockpit industriel sombre (palette originale conservée).

Tokens sémantiques : jamais de valeurs brutes directement dans les composants.
plotly_layout(theme) renvoie un dict de layout Plotly adapté au thème.
get(theme) est le raccourci pour obtenir la palette complète.
"""

# ── Palette LIGHT (ISA-101 High-Performance HMI) ──────────────────────────
LIGHT: dict = {
    # Fonds
    "bg_base":          "#d4d8dd",
    "bg_panel":         "#c8ccd2",
    "bg_card":          "#eceef1",
    "bg_card_alt":      "#e1e4e8",
    "bg_hover":         "#d8dce1",
    # Bordures
    "border":           "#b4bac1",
    "border_hi":        "#8e959e",
    # Textes
    "text":             "#1a1a1a",
    "text2":            "#4a5058",
    "text3":            "#6b7280",
    # États machine — normal = vert (cohérent avec le dark mode), anormal = couleur saturée
    "state_normal":     "#16a34a",
    "state_warning":    "#c2700a",   # orange saturé
    "state_alarm":      "#b3192a",   # rouge saturé
    "state_stopped":    "#8b9099",   # gris moyen
    "state_starting":   "#9a6200",   # ocre foncé
    # Accent (bleu industriel)
    "accent":           "#1d4ed8",
    "accent_dim":       "rgba(29,78,216,0.12)",
    "accent_bright":    "#1d4ed8",
    # Alarmes (conservées intenses — sémantique universelle ISA-101)
    "alarm_red":        "#b3192a",
    "alarm_orange":     "#c2700a",
    "alarm_yellow":     "#92630a",
    # Procédé SVG (niveaux de gris pour ISA-101)
    "process_line":     "#444b54",
    "equipment_fill":   "#f3f5f7",
    "equipment_stroke": "#5a626c",
    "pipe_fill":        "#9ca3af",
    "tag_bg":           "rgba(236,238,241,0.88)",
    "tag_bg_alarm":     "rgba(179,25,42,0.12)",
    "tag_text":         "#1a1a1a",
    # Plotly
    "plot_grid":        "#c0c4cc",
    "plot_tick":        "#6b7280",
    "plot_font":        "#4a5058",
    "plot_zero":        "#b4bac1",
    # Éléments de contrôle
    "bg_modal":         "#ffffff",
    "bg_input":         "#f5f6f8",
    "bg_panel_glass":   "rgba(236,238,241,0.95)",
    "bg_panel_glass_lite": "rgba(236,238,241,0.70)",
    "timeline_border":  "#b4bac1",
    "timeline_dot_future": "#e1e4e8",
    "timeline_track":   "#d8dce1",
    "toast_bg":         "#ffffff",
    "toast_msg":        "#4a5058",
    "step_label":       "#1a1a1a",
    "step_future":      "#6b7280",
    "step_indicator":   "#6b7280",
    "ctrl_banner_bg":   "rgba(212,216,221,0.97)",
    "tooltip_color":    "#4a5058",
    "stepper_chevron":  "#8e959e",
    "alert_section_border": "rgba(180,186,193,0.6)",
}

# ── Palette DARK (cockpit industriel — palette originale conservée) ────────
DARK: dict = {
    # Fonds
    "bg_base":          "#060a12",
    "bg_panel":         "#0a101a",
    "bg_card":          "#111825",
    "bg_card_alt":      "#162030",
    "bg_hover":         "#1e293b",
    # Bordures
    "border":           "#1e293b",
    "border_hi":        "#334155",
    # Textes
    "text":             "#f8fafc",
    "text2":            "#94a3b8",
    "text3":            "#64748b",
    # États machine
    "state_normal":     "#10b981",
    "state_warning":    "#f59e0b",
    "state_alarm":      "#ef4444",
    "state_stopped":    "#64748b",
    "state_starting":   "#f59e0b",
    # Accent
    "accent":           "#3b82f6",
    "accent_dim":       "rgba(59,130,246,0.15)",
    "accent_bright":    "#60a5fa",
    # Alarmes
    "alarm_red":        "#ef4444",
    "alarm_orange":     "#f97316",
    "alarm_yellow":     "#f59e0b",
    # Procédé SVG
    "process_line":     "#94a3b8",
    "equipment_fill":   "#0a101a",
    "equipment_stroke": "#1e3a5f",
    "pipe_fill":        "#334155",
    "tag_bg":           "rgba(15,23,42,0.75)",
    "tag_bg_alarm":     "rgba(239,68,68,0.12)",
    "tag_text":         "#e2e8f0",
    # Plotly
    "plot_grid":        "#1e3a5f",
    "plot_tick":        "#334155",
    "plot_font":        "#64748b",
    "plot_zero":        "#1e293b",
    # Éléments de contrôle
    "bg_modal":         "#0f1f3d",
    "bg_input":         "#0f2744",
    "bg_panel_glass":   "rgba(10,16,26,0.92)",
    "bg_panel_glass_lite": "rgba(10,16,26,0.60)",
    "timeline_border":  "#1e3a5f",
    "timeline_dot_future": "#0a0f1a",
    "timeline_track":   "#0f2744",
    "toast_bg":         "#0f1f3d",
    "toast_msg":        "#cbd5e1",
    "step_label":       "#e2e8f0",
    "step_future":      "#475569",
    "step_indicator":   "#64748b",
    "ctrl_banner_bg":   "rgba(10,16,26,0.97)",
    "tooltip_color":    "#cbd5e1",
    "stepper_chevron":  "#334155",
    "alert_section_border": "rgba(30,58,95,0.5)",
}


def get(theme: str = "light") -> dict:
    """Retourne la palette du thème demandé ('light' ou 'dark')."""
    return LIGHT if theme == "light" else DARK


def plotly_layout(theme: str = "light") -> dict:
    """
    Retourne un dict partiel de layout Plotly adapté au thème.
    Usage : fig.update_layout(**plotly_layout(theme), ...)
    Les fonds restent transparents (paper/plot_bgcolor = rgba(0,0,0,0))
    pour hériter de la couleur de la card en dessous.
    """
    p = get(theme)
    return {
        "paper_bgcolor": "rgba(0,0,0,0)",
        "plot_bgcolor":  "rgba(0,0,0,0)",
        "font":          {"color": p["plot_font"], "family": "Share Tech Mono"},
        "xaxis": {
            "gridcolor":     p["plot_grid"],
            "zerolinecolor": p["plot_zero"],
            "tickfont":      {"color": p["plot_tick"], "size": 9,
                               "family": "Share Tech Mono"},
            "color":         p["plot_tick"],
        },
        "yaxis": {
            "gridcolor":     p["plot_grid"],
            "zerolinecolor": p["plot_zero"],
            "tickfont":      {"color": p["plot_tick"], "size": 9,
                               "family": "Share Tech Mono"},
            "color":         p["plot_tick"],
        },
        "legend": {"font": {"color": p["plot_font"]}},
    }
