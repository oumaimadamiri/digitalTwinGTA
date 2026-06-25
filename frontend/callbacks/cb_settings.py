"""
callbacks/cb_settings.py — Callbacks page Paramètres
"""
import dash
import requests
from dash import Input, Output, State, html, no_update, ALL, clientside_callback
from datetime import datetime
from config import BACKEND

THRESHOLD_PARAMS = [
    "pressure_hp", "temperature_hp", "steam_flow_hp",
    "turbine_speed", "active_power", "power_factor", "efficiency",
    "apparent_power", "pressure_bp_in", "temperature_bp",
    "voltage", "current_a", "pressure_bp_barillet",
]


from layouts.settings import threshold_row

# Configuration des paramètres (déplacé ici pour accès global)
PARAMS_META = {
    "pressure_hp":          ("Pression HP", "bar"),
    "temperature_hp":       ("Température HP", "°C"),
    "steam_flow_hp":        ("Débit vapeur HP", "T/h"),
    "turbine_speed":        ("Vitesse turbine", "RPM"),
    "active_power":         ("Puissance active", "MW"),
    "power_factor":         ("Facteur cosφ", "—"),
    "efficiency":           ("Rendement", "%"),
    "apparent_power":       ("Puissance apparente", "MVA"),
    "pressure_bp_in":       ("Pression BP entrée", "bar"),
    "temperature_bp":       ("Température BP", "°C"),
    "voltage":              ("Tension borne", "kV"),
    "current_a":            ("Courant stator", "A"),
    "pressure_bp_barillet": ("Pression barillet BP", "bar"),
}


def register(app):

    @app.callback(
        Output("store-operator-name", "data"),
        Output("settings-notif-store", "data", allow_duplicate=True),
        Input("btn-save-profile", "n_clicks"),
        State("profile-name", "value"),
        prevent_initial_call=True,
    )
    def save_operator_name(n_clicks, name):
        if not n_clicks:
            return no_update, no_update
        operator = (name or "").strip() or "Opérateur"
        toast = {
            "title": "Opérateur enregistré",
            "message": f"Les actions seront désormais journalisées au nom de « {operator} ».",
            "kind": "success",
            "n": n_clicks,
        }
        return operator, toast

    @app.callback(
        Output("thresholds-rows-container", "children"),
        Output("settings-thresh-lastgood", "data"),
        Output("settings-notif-store", "data", allow_duplicate=True),
        Output("profile-name", "value"),
        Input("url", "pathname"),
        State("store-operator-name", "data"),
        prevent_initial_call='initial_duplicate',
    )
    def load_thresholds_on_page_load(pathname, stored_operator):
        if pathname != "/settings":
            return no_update, no_update, no_update, no_update

        operator_value = stored_operator or "Opérateur"

        try:
            r = requests.get(f"{BACKEND}/settings/thresholds", timeout=3)
            thresholds = r.json() if r.status_code == 200 else {}

            rows = []
            for param, (label, unit) in PARAMS_META.items():
                val = thresholds.get(param, {"min": 0, "max": 100})
                rows.append(threshold_row(label, param, val["min"], val["max"], unit))
            return rows, thresholds, None, operator_value
        except Exception as e:
            print(f"Erreur chargement seuils: {e}")
            return html.Div("Erreur de connexion au serveur",
                            style={"color": "#ef4444", "padding": "20px"}), no_update, None, operator_value

    @app.callback(
        Output({"type": "thresh-live", "param": ALL}, "children"),
        Output({"type": "thresh-live", "param": ALL}, "style"),
        Input("store-current-data", "data"),
        State({"type": "thresh-live", "param": ALL}, "id"),
    )
    def update_live_threshold_values(data, ids):
        if not data or not ids:
            return [no_update] * len(ids), [no_update] * len(ids)

        children, styles = [], []
        for id_ in ids:
            param = id_["param"]
            label, unit = PARAMS_META.get(param, (param, ""))
            unit_str = f" {unit}" if unit else ""
            val = data.get(param)

            base_style = {"fontFamily": "var(--mono)", "fontSize": "11px",
                           "minWidth": "110px", "textAlign": "right", "marginLeft": "auto"}
            if val is None:
                children.append("Actuel : —")
                styles.append({**base_style, "color": "var(--text3)"})
                continue

            children.append(f"Actuel : {val:.2f}{unit_str}")
            styles.append({**base_style, "color": "var(--text2)"})
        return children, styles

    # ── Pop-up confirmation seuils — ouverture (clic "Appliquer") ─────
    clientside_callback(
        """
        function(n) {
            if (!n) return window.dash_clientside.no_update;
            var modal = document.getElementById('settings-thresh-confirm-modal');
            if (modal) modal.style.display = 'flex';
            return '';
        }
        """,
        Output("settings-thresh-confirm-dummy", "children"),
        Input("btn-save-thresholds", "n_clicks"),
        prevent_initial_call=True,
    )
    # ── Pop-up confirmation seuils — Annuler ──────────────────────────
    clientside_callback(
        """
        function(n) {
            if (!n) return window.dash_clientside.no_update;
            var modal = document.getElementById('settings-thresh-confirm-modal');
            if (modal) modal.style.display = 'none';
            return '';
        }
        """,
        Output("settings-thresh-confirm-dummy", "children", allow_duplicate=True),
        Input("settings-thresh-confirm-no", "n_clicks"),
        prevent_initial_call=True,
    )

    # ── Pop-up confirmation seuils — Confirmer (ferme le pop-up) ──────
    clientside_callback(
        """
        function(n) {
            if (!n) return window.dash_clientside.no_update;
            var modal = document.getElementById('settings-thresh-confirm-modal');
            if (modal) modal.style.display = 'none';
            return '';
        }
        """,
        Output("settings-thresh-confirm-dummy", "children", allow_duplicate=True),
        Input("settings-thresh-confirm-yes", "n_clicks"),
        prevent_initial_call=True,
    )

    # ── Toast succès/erreur (réutilise le conteneur global) ───────────
    clientside_callback(
        """
        function(data) {
            if (!data) return window.dash_clientside.no_update;
            var container = document.getElementById('global-toast-container');
            if (!container) return window.dash_clientside.no_update;

            var icons  = {success: '✓', error: '⛔'};
            var colors = {success: '#22c55e', error: '#ef4444'};

            var toast = document.createElement('div');
            toast.className = 'app-toast app-toast-' + data.kind;
            toast.innerHTML =
                '<span class="app-toast-icon">' + (icons[data.kind] || '') + '</span>' +
                '<div class="app-toast-body">' +
                  '<div class="app-toast-title" style="color:' + colors[data.kind] + '">' + (data.title || '') + '</div>' +
                  '<div class="app-toast-message">' + (data.message || '') + '</div>' +
                '</div>' +
                '<span class="app-toast-close">\\u2715</span>';

            toast.querySelector('.app-toast-close').onclick = function() {
                toast.remove();
            };

            container.appendChild(toast);
            setTimeout(function() { toast.remove(); }, 5000);
            return '';
        }
        """,
        Output("settings-notif-dummy", "children"),
        Input("settings-notif-store", "data"),
        prevent_initial_call=True,
    )
    @app.callback(
        Output("thresh-save-status", "children"),
        Output("thresh-save-status", "style"),
        Output("settings-notif-store", "data"),
        Output("settings-thresh-lastgood", "data", allow_duplicate=True),
        *[Output(f"thresh-{p}-min", "value") for p in THRESHOLD_PARAMS],
        *[Output(f"thresh-{p}-max", "value") for p in THRESHOLD_PARAMS],
        Input("settings-thresh-confirm-yes", "n_clicks"),
        *[State(f"thresh-{p}-min", "value") for p in THRESHOLD_PARAMS],
        *[State(f"thresh-{p}-max", "value") for p in THRESHOLD_PARAMS],
        State("settings-thresh-lastgood", "data"),
        State("store-operator-name", "data"),
        prevent_initial_call=True,
    )
    def save_thresholds(n_clicks, *args):
        n = len(THRESHOLD_PARAMS)
        values = args[:-2]
        lastgood = args[-2] or {}
        operator = (args[-1] or "Opérateur")
        mins = values[:n]
        maxs = values[n:]

        base_style = {"fontFamily": "var(--mono)", "fontSize": "11px", "marginLeft": "12px",
                       "color": "var(--text3)"}

        revert_mins = [no_update] * n
        revert_maxs = [no_update] * n
        errors = []
        thresholds = {}
        has_error = False
        for i, (param, mn, mx) in enumerate(zip(THRESHOLD_PARAMS, mins, maxs)):
            label, _ = PARAMS_META.get(param, (param, ""))
            prev = lastgood.get(param, {})

            if mn is None or mx is None:
                errors.append(f"✗ {label} : valeur manquante")
                if "min" in prev:
                    revert_mins[i] = prev["min"]
                if "max" in prev:
                    revert_maxs[i] = prev["max"]
                has_error = True
                continue
            mn_val, mx_val = float(mn), float(mx)
            if mn_val >= mx_val:
                errors.append(f"✗ {label} : min ({mn_val}) doit être < max ({mx_val})")
                if "min" in prev:
                    revert_mins[i] = prev["min"]
                if "max" in prev:
                    revert_maxs[i] = prev["max"]
                has_error = True
                continue

            thresholds[param] = {"min": mn_val, "max": mx_val}
        if has_error:
            toast = {
                "title": "Seuils invalides",
                "message": " | ".join(errors) + " — valeurs précédentes restaurées.",
                "kind": "error",
                "n": n_clicks,
            }
            return "", base_style, toast, no_update, *revert_mins, *revert_maxs
        no_update_mins = [no_update] * n
        no_update_maxs = [no_update] * n

        try:
            requests.put(
                f"{BACKEND}/settings/thresholds",
                json={"thresholds": thresholds},
                params={"operator": operator},
                timeout=2,
            )
            ts = datetime.now().strftime("%H:%M:%S")
            toast = {
                "title": "Seuils sauvegardés",
                "message": f"Nouveaux seuils appliqués à {ts}.",
                "kind": "success",
                "n": n_clicks,
            }
            return "", base_style, toast, thresholds, *no_update_mins, *no_update_maxs
        except Exception as e:
            toast = {
                "title": "Erreur de sauvegarde",
                "message": str(e),
                "kind": "error",
                "n": n_clicks,
            }
            return "", base_style, toast, no_update, *no_update_mins, *no_update_maxs