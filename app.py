import streamlit as st
from storage import cargar_perfil
from onboarding import render_onboarding
from dashboard import render_dashboard
import streamlit as st
# ... otros imports ...

# --- CONFIGURACIÓN DE PÁGINA (ESTO ES NUEVO) ---
st.set_page_config(
    page_title="Athletic Code",
    page_icon="🧬",
    layout="centered",  # "centered" se ve mejor en celular que "wide"
    initial_sidebar_state="collapsed" # Menú cerrado para que no tape la pantalla al entrar
)

# ... resto del código (main, etc) ...

# --- CONFIGURACIÓN GLOBAL ---
st.set_page_config(
    page_title="Athletic Code",
    page_icon="🧬",
    layout="centered", # Empezamos centrado para onboarding, el dashboard ajustará si quiere
    initial_sidebar_state="collapsed"
)

# --- ESTILOS CSS GLOBALES ---
st.markdown("""
    <style>
    .stApp { background-color: #0f172a; color: #f8fafc; }
    div[data-testid="stVerticalBlock"] > div[style*="border"] {
        border-color: #334155 !important; background-color: #1e293b;
    }
    .stButton button { background-color: #0ea5e9; color: white; border: none; font-weight: bold; }
    .stButton button:hover { background-color: #0284c7; }
    h1, h2, h3 { color: #f8fafc !important; }
    p, label { color: #cbd5e1 !important; }
    </style>
""", unsafe_allow_html=True)

# --- LÓGICA DE ROUTING (EL SEMÁFORO) ---
def main():
    # 1. Intentamos cargar el perfil
    perfil = cargar_perfil()
    
    # 2. Decidimos qué pantalla mostrar
    if perfil:
        # Si EXISTE perfil -> Vamos al Dashboard
        render_dashboard(perfil)
    else:
        # Si NO existe perfil -> Vamos al Onboarding
        render_onboarding()

if __name__ == "__main__":
    main()