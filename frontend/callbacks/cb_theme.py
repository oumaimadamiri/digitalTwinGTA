"""
callbacks/cb_theme.py — Gestion du bascule de thème clair/sombre

Clientside callback : met à jour la classe CSS sur document.body
et force un repaint du synoptique SVG pour appliquer le nouveau thème
sans attendre le prochain tick WebSocket.
"""
from dash import clientside_callback, Input, Output


def register(app):

    # ── Applique la classe theme-dark sur <body> + met à jour l'icône du bouton ──
    # Stocké dans localStorage via storage_type="local" dans le store.
    # Au chargement de page, le store restitue la valeur sauvegardée.
    clientside_callback(
        """
        function(theme) {
            if (theme === 'dark') {
                document.body.classList.add('theme-dark');
            } else {
                document.body.classList.remove('theme-dark');
            }
            // Repaint du synoptique SVG immédiatement (sans attendre le prochain WS tick)
            if (window._lastSynData && window.patchGtaSynoptic) {
                window.patchGtaSynoptic(window._lastSynData);
            }
            return theme;
        }
        """,
        Output("theme-toggle-dummy", "data"),
        Input("store-theme", "data"),
        prevent_initial_call=False,
    )

    # ── Met à jour l'icône ☀/🌙 du bouton selon le thème actif ───────────────
    # En thème clair → affiche 🌙 (invite à passer en sombre)
    # En thème sombre → affiche ☀ (invite à passer en clair)
    clientside_callback(
        """
        function(theme) {
            return theme === 'dark' ? '☀' : '🌙';
        }
        """,
        Output("btn-theme-toggle", "children"),
        Input("store-theme", "data"),
        prevent_initial_call=False,
    )

    # ── Callback bascule ☀/🌙 ─────────────────────────────────────────────
    # Input : bouton dans la sidebar
    # Output : store-theme (persisté dans localStorage)
    from dash import callback, State, no_update

    @app.callback(
        Output("store-theme", "data"),
        Input("btn-theme-toggle", "n_clicks"),
        State("store-theme", "data"),
        prevent_initial_call=True,
    )
    def toggle_theme(n_clicks, current_theme):
        if not n_clicks:
            return no_update
        return "light" if current_theme == "dark" else "dark"
