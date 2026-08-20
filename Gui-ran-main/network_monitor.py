import dash
from dash import dcc, html, Input, Output
import plotly.graph_objects as go
import os
import threading
import webbrowser
import time

app = dash.Dash(__name__)

def get_map_fig(show_traffic):
    fig = go.Figure()

    fig.update_geos(
        showcountries=True, 
        countrycolor="#475569", 
        landcolor="#1e293b", 
        oceancolor="#0f172a", 
        showocean=True,
        projection_type="orthographic",
        bgcolor="#07111f"
    )

    if show_traffic:
        sources = [
            {'lat': 22.115, 'lon': 95.143, 'dest_lat': 37.7749, 'dest_lon': -122.4194, 'name': 'US C2 Server'},
            {'lat': 22.115, 'lon': 95.143, 'dest_lat': 51.5074, 'dest_lon': -0.1278, 'name': 'EU C2 Server'}
        ]
        
        for s in sources:
            fig.add_trace(go.Scattergeo(
                lat=[s['lat'], s['dest_lat']],
                lon=[s['lon'], s['dest_lon']],
                mode='lines+markers',
                line=dict(width=2, color='#ef4444'),
                marker=dict(size=6, color=['white', '#ef4444']),
                name=f"Exfiltration to {s['name']}"
            ))
        title_text = "LIVE C2 SERVER DATA EXFILTRATION & THREAT MAP (ATTACK ACTIVE)"
        title_color = "#ef4444"
    else:
        fig.add_trace(go.Scattergeo(
            lat=[22.115],
            lon=[95.143],
            mode='markers',
            marker=dict(size=8, color='#22c55e'),
            name="System Secure (Protected)"
        ))
        title_text = "C2 TRAFFIC BLOCKED - DEFENDER ACTIVE (SECURE)"
        title_color = "#22c55e"

    fig.update_layout(
        paper_bgcolor="#07111f",
        plot_bgcolor="#07111f",
        font_color="#7dd3fc",
        title_text=title_text,
        title_x=0.5,
        title_font=dict(color=title_color, size=14),
        margin=dict(l=0, r=0, t=30, b=0),
        showlegend=False
    )
    return fig

# ကောင်တာ ကတ်ပြားများ လုံးဝပါဝင်지တော့ပါ (Clean Layout)
app.layout = html.Div(style={'backgroundColor': '#07111f', 'padding': '20px', 'fontFamily': 'sans-serif', 'minHeight': '100vh'}, children=[
    
    html.H2("RANSOMWARE C2 NETWORK TRAFFIC MONITOR", style={'color': '#38bdf8', 'textAlign': 'center', 'marginBottom': '5px'}),
    html.P("Real-time telemetry tracking outbound encryption keys and data exfiltration attempts.", style={'color': '#94a3b8', 'textAlign': 'center', 'marginBottom': '20px'}),
    
    html.Div(style={'display': 'grid', 'gridTemplateColumns': '2fr 1fr', 'gap': '20px'}, children=[
        html.Div(children=[
            dcc.Graph(id='live-map-graph', style={'height': '72vh'})
        ]),
        html.Div(style={'backgroundColor': '#020617', 'border': '1px solid #334155', 'borderRadius': '8px', 'padding': '15px', 'height': '72vh', 'display': 'flex', 'flexDirection': 'column'}, children=[
            html.H4("LIVE TELEMETRY LOGS", style={'color': '#38bdf8', 'margin': '0 0 10px 0', 'fontSize': '14px', 'borderBottom': '1px solid #1e293b', 'paddingBottom': '5px'}),
            html.Div(id='terminal-logs', style={'backgroundColor': '#000000', 'color': '#22c55e', 'fontFamily': 'monospace', 'fontSize': '12px', 'padding': '10px', 'borderRadius': '5px', 'flexGrow': '1', 'overflowY': 'auto', 'whiteSpace': 'pre-line'})
        ])
    ]),

    dcc.Interval(id='interval-component', interval=1000, n_intervals=0)
])

@app.callback(
    [Output('live-map-graph', 'figure'),
     Output('terminal-logs', 'children')],
    [Input('interval-component', 'n_intervals')]
)
def update_dashboard(n):
    status = "RUNNING"
    if os.path.exists("c2_status.txt"):
        try:
            with open("c2_status.txt", "r") as f:
                content = f.read().strip()
                if "STOPPED" in content:
                    status = "STOPPED"
                else:
                    status = "RUNNING"
        except Exception:
            pass

    show = (status != "STOPPED")
    timestamp = time.strftime("[%H:%M:%S]")
    
    if show:
        log_msg = f"{timestamp} [EXFILTRATION] AES-256 Key & Data packet sent to C2 Server (US/EU)\n"
    else:
        log_msg = f"{timestamp} [BLOCKED] Outbound unauthorized connection dropped by Firewall/Defender\n"

    fig = get_map_fig(show)
    current_logs = log_msg + f"{timestamp} [MONITOR] Watchdog engine state: {status}\n" + "..."

    return fig, current_logs

def open_browser():
    webbrowser.open("http://127.0.0.1:8050")

if __name__ == "__main__":
    threading.Timer(1.0, open_browser).start()
    app.run(debug=False, port=8050, use_reloader=False)