import streamlit as st
import time
from storage import guardar_perfil

def render_onboarding():
    # Constante para controlar la navegación
    TOTAL_STEPS = 7
    
    # Gestión de estado interno del Wizard
    if 'step' not in st.session_state:
        st.session_state.step = 1
    if 'temp_profile' not in st.session_state:
        st.session_state.temp_profile = {}

    # Funciones de navegación (Blindadas)
    def next_step(): 
        if st.session_state.step < TOTAL_STEPS:
            st.session_state.step += 1
            
    def prev_step(): 
        if st.session_state.step > 1:
            st.session_state.step -= 1

    # Lógica del Cerebro (Sistema Experto)
    def generar_diagnostico_interno(datos):
        horas = datos.get('horas_silla', 0)
        estres = datos.get('estres', 'Moderado')
        confianza = datos.get('confianza', 5)
        tipo_trabajo = datos.get('tipo_trabajo', 'Mixto')
        
        arquetipo = "Atleta Híbrido"
        foco = "Acondicionamiento General"
        protocolo = "Protocolo Base V1"
        
        if horas >= 9:
            arquetipo = "Ejecutivo Táctico (High-Sedentary)"
            foco = "⚠️ Descompresión Axial & Rescate de Cadera"
            protocolo = "Protocolo Anti-Silla (Nivel 2)"
        elif horas >= 5:
            arquetipo = "Profesional Activo"
            foco = "Corrección Postural & Movilidad"
            protocolo = "Protocolo Balance"
            
        if "Operativo" in str(tipo_trabajo):
            foco += " + Descarga Articular"
            protocolo = "Mantenimiento Estructural"

        if estres == "Muy Alto (Burnout)":
            arquetipo += " (Sobrecarga Neural)"
            foco = "🔋 Regulación del Cortisol & Flow"
            protocolo = "Sistema Restaurativo"
            
        if confianza < 5:
            protocolo += " + Base Isométrica"

        return arquetipo, foco, protocolo

    # --- INTERFAZ WIZARD ---
    progreso = (st.session_state.step / TOTAL_STEPS) * 100
    st.progress(int(progreso))

    # PANTALLA 1: HOOK
    if st.session_state.step == 1:
        col_spacer1, col_content, col_spacer2 = st.columns([1, 6, 1])
        with col_content:
            st.markdown('<img src="https://images.unsplash.com/photo-1517836357463-d25dfeac3438?q=80&w=1470&auto=format&fit=crop" class="cover-image" width="100%">', unsafe_allow_html=True)
            st.markdown("<h1 style='text-align: center; margin-top: 10px;'>ATHLETIC CODE</h1>", unsafe_allow_html=True)
            st.info("Diseñemos una estrategia de longevidad que se adapte a tu agenda.")
            if st.button("INICIAR AUDITORÍA PERSONAL ➤", type="primary", use_container_width=True):
                next_step()
                st.rerun()

    # PANTALLA 2: CHASIS
    elif st.session_state.step == 2:
        st.header("1. Calibración del Chasis")
        col1, col2 = st.columns(2)
        with col1:
            edad = st.number_input("Edad", 18, 85, 35)
            peso = st.number_input("Peso (kg)", 40, 160, 75)
        with col2:
            altura = st.number_input("Altura (cm)", 140, 210, 175)
            genero = st.selectbox("Sexo", ["Masculino", "Femenino"])
        
        st.markdown("---")
        st.subheader("🧠 Factor Psicológico")
        experiencia = st.select_slider("Experiencia", options=["Sedentario", "Finde", "Hábito", "Ex-Atleta"])
        confianza = st.slider("🛡️ Confianza Articular (0-10)", 0, 10, 5)
        
        c1, c2 = st.columns([1, 3])
        if c1.button("⬅ Atrás"): prev_step(); st.rerun()
        if c2.button("Siguiente ➡"):
            st.session_state.temp_profile.update({"edad": edad, "peso": peso, "altura": altura, "genero": genero, "experiencia": experiencia, "confianza": confianza})
            next_step()
            st.rerun()

    # PANTALLA 3: LABORAL
    elif st.session_state.step == 3:
        st.header("2. Radiografía Laboral")
        tipo = st.radio("Jornada Típica", ["Administrativo (Silla)", "De Pie Estático", "Operativo / Carga", "Mixto"])
        horas = st.slider("Horas Silla", 0, 16, 8)
        estres = st.select_slider("Estrés Típico", options=["Bajo", "Moderado", "Alto", "Burnout"], value="Moderado")
        
        c1, c2 = st.columns([1, 3])
        if c1.button("⬅ Atrás"): prev_step(); st.rerun()
        if c2.button("Siguiente ➡"):
            st.session_state.temp_profile.update({"tipo_trabajo": tipo, "horas_silla": horas, "estres": estres})
            next_step()
            st.rerun()

    # PANTALLA 4: SEGURIDAD
    elif st.session_state.step == 4:
        st.header("3. Mapa de Seguridad")
        zonas = st.multiselect("Zonas Sensibles", ["Cuello", "Hombros", "Lumbares", "Muñecas", "Rodillas", "Tobillos"])
        detalle = st.text_area("Detalles Médicos")
        
        c1, c2 = st.columns([1, 3])
        if c1.button("⬅ Atrás"): prev_step(); st.rerun()
        if c2.button("Siguiente ➡"):
            st.session_state.temp_profile.update({"zonas_dolor": zonas, "detalle_medico": detalle})
            next_step()
            st.rerun()

    # PANTALLA 5: LOGÍSTICA (ACTUALIZADA CON MÁS EQUIPO)
    elif st.session_state.step == 5:
        st.header("4. Logística")
        obj = st.selectbox("Objetivo", ["Descompresión", "Energía", "Postura", "Fuerza Funcional", "Estética"])
        
        # LISTA DE EQUIPO AMPLIADA
        opciones_equipo = [
            "Solo Cuerpo", "Bandas Elásticas", "Mancuernas", "Kettlebell", 
            "Barra Dominadas", "TRX / Suspensión", "Balón Medicinal", 
            "Rodillo (Foam Roller)", "Cuerda de Saltar", "Banco / Silla Resistente",
            "Acceso a Gym Completo"
        ]
        equipo = st.multiselect("Inventario (Selecciona todo lo que tengas)", opciones_equipo)
        
        c1, c2 = st.columns([1, 3])
        if c1.button("⬅ Atrás"): prev_step(); st.rerun()
        if c2.button("Siguiente ➡"):
            st.session_state.temp_profile.update({"objetivo": obj, "equipo": equipo})
            next_step()
            st.rerun()

    # PANTALLA 6: PACTO
    elif st.session_state.step == 6:
        st.header("5. El Pacto")
        st.warning("Esto no es medicina. Si duele, para.")
        legal = st.checkbox("Acepto el descargo de responsabilidad.")
        
        c1, c2 = st.columns([1, 3])
        if c1.button("⬅ Atrás"): prev_step(); st.rerun()
        if legal:
            if c2.button("GENERAR EVALUACIÓN ➤", type="primary"):
                next_step()
                st.rerun()

    # PANTALLA 7: RESULTADO
    elif st.session_state.step == 7:
        with st.spinner("Analizando ergonomía..."):
            time.sleep(1.5)
            arq, foc, prot = generar_diagnostico_interno(st.session_state.temp_profile)
            st.session_state.temp_profile["estado_calculado"] = {
                "arquetipo": arq, "foco": foc, "protocolo": prot
            }

        st.success("✅ Auditoría Completada")
        
        with st.container(border=True):
            st.markdown(f"### 🧬 ARQUETIPO: :blue[{arq}]")
            st.divider()
            c1, c2 = st.columns(2)
            c1.info(f"**FOCO:** {foc}")
            c2.warning(f"**ESTRATEGIA:** {prot}")
            st.caption(f"Confianza Articular: {st.session_state.temp_profile['confianza']}/10")

        st.markdown("---")
        
        if st.button("ACCEDER AL SISTEMA CENTRAL ➤", type="primary", use_container_width=True):
            exito = guardar_perfil(st.session_state.temp_profile)
            if exito:
                st.toast("✅ Perfil Guardado.")
                time.sleep(1)
                st.rerun()
            else:
                st.error("Error al guardar.")