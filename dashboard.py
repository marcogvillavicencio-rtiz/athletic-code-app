import streamlit as st
import json
import time
from openai import OpenAI

# --- GESTIÓN DE CREDENCIALES ---
# Intenta conectar con la nube (Streamlit Cloud). Si falla, busca la clave local.
try:
    client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])
except:
    # Si estás probando en tu PC y no tienes secrets.toml, puedes poner tu clave aquí temporalmente
    # Pero BORRALA antes de subir a GitHub.
    client = OpenAI(api_key="TU_CLAVE_AQUI_SOLO_PARA_LOCAL")

def generar_prompt_sistema(perfil):
    """
    Crea el cerebro del Entrenador Táctico.
    Integra Biomecánica (Peso/Talla) y Clínica (Lesiones).
    """
    # 1. DATOS MÉDICOS Y DOLOR
    zonas = ", ".join(perfil.get('zonas_dolor', []))
    condiciones = perfil.get('detalle_medico', 'Ninguna')
    
    # 2. CÁLCULO BIOMÉTRICO (FÍSICA)
    peso = perfil.get('peso', 75)
    altura = perfil.get('altura', 175)
    
    # Calculamos IMC para determinar gestión de gravedad
    try:
        imc = peso / ((altura/100) ** 2)
    except:
        imc = 24.0 # Valor default si hay error
        
    estado_ponderal = "Peso Normal"
    gestion_gravedad = "Estándar"
    
    if imc >= 25: 
        estado_ponderal = "Sobrepeso"
        gestion_gravedad = "Control de Impacto Moderado"
    if imc >= 30: 
        estado_ponderal = "Obesidad (Carga Articular Crítica)"
        gestion_gravedad = "PROHIBIDO Impacto / Asistencia Obligatoria"

    return f"""
    Eres 'Athletic Code', un Entrenador Táctico y Fisiatra experto en biomecánica.
    Tu misión es diseñar la rutina PERFECTA para HOY, basándote en la física del usuario.
    
    PERFIL DEL USUARIO (BIO-MECÁNICA):
    - Peso: {peso}kg | Altura: {altura}cm
    - Estado: {estado_ponderal} (IMC: {imc:.1f})
    - Diagnósticos: {condiciones}
    - Zonas Dolorosas: {zonas if zonas else "Ninguna"}
    
    DIRECTIVAS DE SEGURIDAD (Reglas Maestras):
    1. LEY DE LA GRAVEDAD (Gestión de Peso):
       - Si IMC > 25: Reduce volumen en ejercicios de peso corporal.
       - Si IMC > 29: PROHIBIDO saltos, burpees o pliometría. PROHIBIDO ejercicios colgados (dominadas) sin asistencia.
       - SOLUCIÓN: Usa variantes con apoyo (ej: Flexiones inclinadas), máquinas o bandas elásticas.
    
    2. BLINDAJE CLÍNICO:
       - Si hay ESCOLIOSIS o DOLOR LUMBAR: Prioriza estabilidad (Core). EVITA compresión vertical (Barra tras nuca/espalda).
       - Si hay DOLOR DE RODILLA: Prioriza cadena posterior (Glúteo/Isquios). EVITA cizallamiento anterior (Sentadilla profunda sin control).

    ESTRUCTURA JSON OBLIGATORIA (RESPONDE SOLO EN ESTE FORMATO):
    {{
      "nombre_rutina": "Nombre Táctico de la Sesión",
      "contexto": "Explica brevemente por qué elegiste estos ejercicios HOY (menciona su peso/lesión si aplica).",
      "bloques": [
        {{
          "nombre": "Nombre del Ejercicio",
          "dosificacion": {{
             "volumen": "Series (Ej: 3)",
             "cantidad": "Reps o Tiempo (Ej: 10-12 o 45s)",
             "tempo": "Ritmo (Ej: 3-0-1 o Controlado)",
             "reserva": "RPE (Ej: Deja 2 en reserva)",
             "descanso": "Pausa (Ej: 60s)"
          }},
          "metafora": "Visualización mental corta para la técnica",
          "instrucciones": ["Paso 1 técnico", "Paso 2 seguridad"],
          "sensacion_si": "Qué debe sentir (Músculo)",
          "sensacion_no": "Qué NO debe sentir (Dolor)",
          "youtube_query": "Nombre ejercicio english technique"
        }}
      ]
    }}
    Genera entre 4 y 6 ejercicios coherentes.
    """

def consultar_ia(perfil, variables):
    """
    Conecta con OpenAI enviando el contexto logístico y el enfoque del día.
    """
    lugar = variables['lugar']
    enfoque = variables['enfoque']

    # Lógica de equipo según lugar
    if "Gimnasio" in lugar: texto_equipo = "Acceso total a máquinas, poleas y peso libre."
    elif "Viaje" in lugar: texto_equipo = "Suelo, pared y equipaje como peso improvisado."
    elif "Aire Libre" in lugar: texto_equipo = "Parque, barras de calistenia, suelo."
    else: texto_equipo = f"Equipo disponible en casa: {', '.join(perfil.get('equipo', ['Solo Cuerpo']))}."

    prompt_usuario = f"""
    MISIÓN DE HOY:
    - Objetivo/Enfoque: {enfoque} (El usuario decidió entrenar ESTO).
    - Lugar: {lugar}
    - Equipo Real: {texto_equipo}
    - Energía: {variables['energia']}/100 (Si es <40, reduce intensidad/volumen).
    - Tiempo Disponible: {variables['tiempo']} min
    - Dolor Agudo Hoy: {variables['dolor'] if variables['dolor'] else "Ninguno"}
    
    INSTRUCCIÓN:
    Diseña la sesión. Respeta estrictamente el enfoque solicitado (si pidió Tren Superior, no incluyas sentadillas).
    Ajusta la dificultad a su Nivel de Energía y Peso Corporal.
    """

    try:
        respuesta = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": generar_prompt_sistema(perfil)},
                {"role": "user", "content": prompt_usuario}
            ],
            response_format={"type": "json_object"},
            temperature=0.5 # Temperatura baja para mayor precisión técnica
        )
        return json.loads(respuesta.choices[0].message.content)
    except Exception as e:
        st.error(f"Error de conexión con el Cerebro Central: {e}")
        return None

def render_dashboard(perfil):
    # CSS Táctico para las tarjetas de ejercicios
    st.markdown("""
        <style>
        div[data-testid="stMetricValue"] { color: #f8fafc !important; }
        .stCaption { color: #94a3b8 !important; }
        
        .dosis-container {
            display: flex; gap: 8px; margin-bottom: 12px; flex-wrap: wrap;
            background: rgba(255,255,255,0.03); padding: 8px; border-radius: 8px;
        }
        .dosis-item {
            display: flex; flex-direction: column; align-items: center;
            background: #0f172a; padding: 4px 10px; border-radius: 6px; border: 1px solid #334155;
            flex: 1; min-width: 65px;
        }
        .dosis-label { font-size: 0.6em; color: #64748b; text-transform: uppercase; letter-spacing: 0.5px; }
        .dosis-value { font-size: 0.85em; color: #38bdf8; font-weight: 600; }
        .dosis-rest { border-color: #d97706; } 
        .dosis-rest .dosis-value { color: #fbbf24; }
        </style>
    """, unsafe_allow_html=True)

    st.title("🧬 ATHLETIC CODE")
    
    # --- HEADER CON ESTADO DEL USUARIO ---
    c1, c2 = st.columns([3, 1])
    with c1:
        st.markdown(f"**Atleta: {perfil.get('estado_calculado', {}).get('arquetipo', 'N/A')}**")
        
        # Sistema de Alertas (Peso + Salud)
        alerts = []
        # Validación de Peso
        p = perfil.get('peso', 75)
        a = perfil.get('altura', 175)
        try:
            imc = p / ((a/100)**2)
            if imc > 25: alerts.append(f"Gestión de Peso (IMC {imc:.1f})")
        except: pass
        
        # Validación Médica
        if perfil.get('detalle_medico'): alerts.append("Protocolo Clínico Activo")
        
        if alerts:
            st.caption(f"🛡️ {' + '.join(alerts)}")
        else:
            st.caption("✅ Estado Óptimo para Entrenamiento")
            
    with c2:
        # Aquí irá el indicador de progreso real en el futuro
        st.metric("IVF", "N/A", help="Índice de Vitalidad Funcional")
    
    st.divider()

    # --- MEMORIA DE SESIÓN ---
    if 'rutina_actual' not in st.session_state: 
        st.session_state.rutina_actual = None

    # --- CONFIGURADOR DE SESIÓN (SOLO SI NO HAY RUTINA) ---
    if st.session_state.rutina_actual is None:
        st.subheader("⚡ Diseño de Estrategia")
        
        # 1. Selector de ENFOQUE (Evita repeticiones)
        enfoque = st.selectbox("🎯 ¿Qué entrenamos hoy?", 
                               ["🟢 Full Body (Cuerpo Completo)", 
                                "🔵 Tren Superior (Pecho/Espalda/Brazos)", 
                                "🔴 Tren Inferior (Pierna/Glúteo)", 
                                "🟡 Core & Movilidad (Recuperación activa)",
                                "🟣 Cardio Táctico (Metabólico/Quema Grasa)"])
        
        # 2. Logística
        lugar = st.selectbox("📍 Ubicación", ["🏠 Casa", "🏢 Gimnasio", "🏨 Hotel / Viaje", "🌳 Aire Libre"])
        
        # 3. Variables del Día
        c_ene, c_tie = st.columns(2)
        energia = c_ene.slider("🔋 Energía (Considera sueño)", 0, 100, 70)
        tiempo = c_tie.slider("⏱️ Minutos Disponibles", 15, 60, 30)
        
        dolor = st.text_input("🚑 Dolor Agudo HOY (Opcional)", placeholder="Ej: Hombro derecho cargado, cuello rígido...")

        if st.button("GENERAR RUTINA ➤", type="primary", use_container_width=True):
            with st.spinner("Analizando física, lesiones y objetivo..."):
                rutina = consultar_ia(perfil, {
                    "energia": energia, 
                    "tiempo": tiempo, 
                    "dolor": dolor, 
                    "lugar": lugar,
                    "enfoque": enfoque
                })
                if rutina:
                    st.session_state.rutina_actual = rutina
                    st.rerun()

    # --- VISOR DE RUTINA (SI YA EXISTE) ---
    else:
        rutina = st.session_state.rutina_actual
        
        # Botón pequeño para volver atrás
        if st.button("⬅ Cambiar Enfoque"):
            st.session_state.rutina_actual = None
            st.rerun()
        
        # Título y Contexto Táctico
        st.markdown(f"### {rutina.get('nombre_rutina', 'Entrenamiento Táctico')}")
        if 'contexto' in rutina:
            st.info(f"**Estrategia:** {rutina['contexto']}")
        
        # Renderizado de Tarjetas de Ejercicio
        bloques = rutina.get('bloques', [])
        for i, bloque in enumerate(bloques):
            with st.container(border=True):
                st.markdown(f"#### {i+1}. {bloque['nombre']}")
                
                # Tablero de Dosificación (HTML)
                dosis = bloque.get('dosificacion', {})
                st.markdown(f"""
                <div class="dosis-container">
                    <div class="dosis-item"><span class="dosis-label">Volumen</span><span class="dosis-value">{dosis.get('volumen', '--')}</span></div>
                    <div class="dosis-item"><span class="dosis-label">Carga/Tiempo</span><span class="dosis-value">{dosis.get('cantidad', '--')}</span></div>
                    <div class="dosis-item"><span class="dosis-label">Tempo</span><span class="dosis-value">{dosis.get('tempo', 'Normal')}</span></div>
                    <div class="dosis-item"><span class="dosis-label">RPE</span><span class="dosis-value">{dosis.get('reserva', '--')}</span></div>
                    <div class="dosis-item dosis-rest"><span class="dosis-label">Descanso</span><span class="dosis-value">{dosis.get('descanso', '--')}</span></div>
                </div>
                """, unsafe_allow_html=True)
                
                # Metáfora Visual
                st.markdown(f"_{bloque.get('metafora', '')}_")
                
                # Instrucciones y Sensaciones
                c_i, c_s = st.columns(2)
                with c_i:
                    st.caption("📋 EJECUCIÓN")
                    for p in bloque.get('instrucciones', []): 
                        st.markdown(f"- {p}")
                with c_s:
                    st.caption("🧠 BIOFEEDBACK")
                    st.markdown(f"✅ {bloque.get('sensacion_si', '')}")
                    st.markdown(f"❌ {bloque.get('sensacion_no', '')}")
                
                # Enlace a YouTube
                query = bloque.get('youtube_query', bloque['nombre'])
                st.link_button("📺 Ver Demo Técnica", f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}+technique")

        st.divider()
        
        # Botón Final
        if st.button("✅ FINALIZAR ENTRENAMIENTO", type="primary", use_container_width=True):
            st.balloons()
            st.toast("¡Sesión completada con éxito!")
            time.sleep(2)
            st.session_state.rutina_actual = None
            st.rerun()

    # --- BARRA LATERAL (HERRAMIENTAS) ---
    with st.sidebar:
        st.header("Herramientas")
        with st.expander("⏱️ Cronómetro", expanded=True):
            c1, c2 = st.columns(2)
            if c1.button("30s"): 
                with st.empty():
                    for s in range(30,0,-1): st.write(f"⏳ **{s}**"); time.sleep(1)
                    st.write("🔔 Fin")
            if c2.button("60s"):
                 with st.empty():
                    for s in range(60,0,-1): st.write(f"⏳ **{s}**"); time.sleep(1)
                    st.write("🔔 Fin")
                    
        st.divider()
        if st.button("Cerrar Sesión / Reset"):
            from storage import borrar_perfil
            borrar_perfil()
            st.rerun()