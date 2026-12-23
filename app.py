import streamlit as st

# --- CONFIGURAÇÃO DA PÁGINA ---
st.set_page_config(
    page_title="Porrinha Online | Mesa de até 8 Jogadores",
    page_icon="🍻",
    layout="centered"
)

# --- LISTA VARIADA DE AVATARES ---
OPCOES_AVATARES = [
    "🍺 Cerveja", "🥃 Whisky", "🍷 Vinho", "🍹 Drink", "🧉 Mate",
    "🦊 Raposa", "🐺 Lobo", "🐸 Sapo", "🐵 Macaco", "🦈 Tubarão",
    "🤠 Cowboy", "😎 Chefe", "🤖 Robô", "👽 Alien", "🥷 Ninja",
    "🍢 Espetinho", "🧀 Queijo", "🌶️ Pimenta"
]

MAX_JOGADORES = 8

# --- BANCO DE DADOS EM MEMÓRIA (COMPARTILHADO ENTRE PCs) ---
@st.cache_resource
def get_server_rooms():
    return {}

salas = get_server_rooms()

# --- ESTILIZAÇÃO CUSTOMIZADA ---
st.markdown("""
    <style>
    .player-card {
        background-color: #1E1E24;
        padding: 10px;
        border-radius: 10px;
        border: 1px solid #3A3A45;
        margin-bottom: 10px;
        text-align: center;
    }
    .turno-ativo {
        border: 2px solid #FF4B4B !important;
        background-color: #2E1A1A !important;
    }
    </style>
""", unsafe_allow_html=True)
# --- INICIALIZAÇÃO DA SESSÃO LOCAL ---
if "sala_atual" not in st.session_state:
    st.session_state.sala_atual = None
if "meu_nome" not in st.session_state:
    st.session_state.meu_nome = ""

# --- FUNÇÕES DE LÓGICA ---
def criar_ou_entrar_sala(codigo, nome, avatar_completo):
    codigo = codigo.strip().upper()
    emoji_avatar = avatar_completo.split(" ")[0]
    
    if codigo not in salas:
        salas[codigo] = {
            "status": "LOBBY",      # LOBBY -> ESCONDER -> PALPITE -> RESULTADO -> FIM
            "rodada": 1,
            "jogadores": {},        # {nome: {palitos, mao, palpite, avatar, pronto}}
            "ordem_turnos": [],
            "indice_vez": 0,
            "vencedor_rodada": "",
            "historico": []
        }
    
    sala = salas[codigo]
    
    if nome not in sala["jogadores"]:
        if sala["status"] != "LOBBY":
            return False, "A partida nesta mesa já começou! Aguarde a próxima."
        if len(sala["jogadores"]) >= MAX_JOGADORES:
            return False, f"Mesa cheia! O limite máximo é de {MAX_JOGADORES} jogadores."
            
        sala["jogadores"][nome] = {
            "palitos": 3,
            "mao": None,
            "palpite": None,
            "avatar": emoji_avatar,
            "pronto": False
        }
        sala["ordem_turnos"].append(nome)
    
    st.session_state.sala_atual = codigo
    st.session_state.meu_nome = nome
    return True, "Conectado!"

def iniciar_nova_rodada(sala):
    sala["status"] = "ESCONDER"
    sala["indice_vez"] = 0
    for p in sala["jogadores"].values():
        p["mao"] = None
        p["palpite"] = None
        p["pronto"] = False

# =====================================================================
# TELA 1: LOGIN / ESCOLHA DE AVATAR E MESA
# =====================================================================
if not st.session_state.sala_atual or st.session_state.sala_atual not in salas:
    st.title("🍻 Porrinha Online")
    st.caption(f"Multiplayer para até **{MAX_JOGADORES} amigos** em tempo real.")
    
    with st.form("form_entrada"):
        col1, col2 = st.columns([2, 1])
        with col1:
            nome_input = st.text_input("Seu Apelido:", max_chars=12, placeholder="Ex: Carlos")
        with col2:
            avatar_input = st.selectbox("Seu Avatar:", OPCOES_AVATARES)
            
        sala_input = st.text_input(
            "Código da Mesa (Crie um novo ou digite o código do seu amigo):", 
            max_chars=10, 
            placeholder="Ex: BOTECO"
        )
        
        entrar = st.form_submit_button("Sentar na Mesa 🪑", type="primary", use_container_width=True)
        
        if entrar:
            if not nome_input.strip() or not sala_input.strip():
                st.error("Preencha seu apelido e o código da mesa.")
            else:
                ok, msg = criar_ou_entrar_sala(sala_input, nome_input.strip(), avatar_input)
                if ok:
                    st.rerun()
                else:
                    st.error(msg)
    st.stop()
# =====================================================================
# TELA 2: ÁREA DO JOGO (COM AUTO-SYNC A CADA 3 SEGUNDOS)
# =====================================================================
@st.fragment(run_every=3)
def renderizar_mesa():
    sala = salas[st.session_state.sala_atual]
    eu = sala["jogadores"][st.session_state.meu_nome]

    # Cabeçalho
    c_tit, c_sair = st.columns([4, 1])
    with c_tit:
        st.title(f"🍻 Mesa: {st.session_state.sala_atual}")
        st.caption(f"Rodada **{sala['rodada']}** | Jogadores: **{len(sala['jogadores'])}/{MAX_JOGADORES}** | Você: **{eu['avatar']} {st.session_state.meu_nome}**")
    with c_sair:
        st.write("")
        if st.button("Sair 🚪", use_container_width=True):
            st.session_state.sala_atual = None
            st.rerun()

    # --- GRID DE JOGADORES (4 POR LINHA, SUPORTA ATÉ 8) ---
    lista_jogadores = list(sala["jogadores"].items())
    jogador_da_vez = sala["ordem_turnos"][sala["indice_vez"]] if sala["status"] == "PALPITE" else None

    for i in range(0, len(lista_jogadores), 4):
        cols = st.columns(4)
        for idx, (nome_p, dados_p) in enumerate(lista_jogadores[i:i+4]):
            with cols[idx]:
                if sala["status"] == "LOBBY":
                    status_icone = "✅"
                elif sala["status"] == "RESULTADO" or sala["status"] == "FIM":
                    status_icone = f"🖐️ ({dados_p['mao']})"
                else:
                    status_icone = "✊" if dados_p["pronto"] else "⏳"

                palitos_visuais = "🥢" * dados_p["palitos"] if dados_p["palitos"] > 0 else "🏆 ZERO"
                palpite_txt = f"🎯 **{dados_p['palpite']}**" if dados_p["palpite"] is not None else "🎯 -"
                classe_extra = "turno-ativo" if nome_p == jogador_da_vez else ""

                st.markdown(f"""
                <div class="player-card {classe_extra}">
                    <div style="font-size:15px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">
                        <b>{dados_p['avatar']} {nome_p}</b> {status_icone}
                    </div>
                    <div style="font-size:15px; margin: 5px 0;">{palitos_visuais}</div>
                    <div style="font-size:13px; color:#CCC;">{palpite_txt}</div>
                </div>
                """, unsafe_allow_html=True)

    st.divider()

    # -----------------------------------------------------------------
    # FASE 0: LOBBY
    # -----------------------------------------------------------------
    if sala["status"] == "LOBBY":
        st.info(f"Passe o código **{st.session_state.sala_atual}** para até {MAX_JOGADORES} amigos entrarem.")
        if len(sala["jogadores"]) < 2:
            st.warning("⏳ Aguardando pelo menos 2 jogadores sentarem na mesa...")
        else:
            if st.button("Iniciar Partida 🚀", type="primary", use_container_width=True):
                sala["status"] = "ESCONDER"
                st.rerun()
    # -----------------------------------------------------------------
    # FASE 1: ESCONDER PALITOS
    # -----------------------------------------------------------------
    elif sala["status"] == "ESCONDER":
        st.subheader("1️⃣ Esconda seus palitos na mão fechada ✊")

        # REGRA DE ABERTURA: Sem lona (0) na Rodada 1
        if sala["rodada"] == 1:
            st.warning("🚫 **Abertura sem lona:** Na 1ª rodada ninguém pode esconder **0** palitos!")
            minimo_palitos = 1
        else:
            minimo_palitos = 0

        if not eu["pronto"]:
            opcoes_mao = list(range(minimo_palitos, eu["palitos"] + 1))
            escolha = st.radio("Quantos palitos você vai colocar na mão?", opcoes_mao, horizontal=True)

            if st.button("Fechar a Mão ✊", type="primary", use_container_width=True):
                eu["mao"] = escolha
                eu["pronto"] = True

                if all(p["pronto"] for p in sala["jogadores"].values()):
                    for p in sala["jogadores"].values():
                        p["pronto"] = False
                    sala["status"] = "PALPITE"
                st.rerun()
        else:
            st.success(f"Mão fechada com **{eu['mao']}** palito(s) ✊.")
            st.info("⏳ Aguardando os outros jogadores fecharem a mão... (A tela atualiza sozinha)")

    # -----------------------------------------------------------------
    # FASE 2: PALPITES
    # -----------------------------------------------------------------
    elif sala["status"] == "PALPITE":
        st.subheader("2️⃣ Hora dos Palpites 🗣️")

        palpites_ja_feitos = [p["palpite"] for p in sala["jogadores"].values() if p["palpite"] is not None]
        min_soma = len(sala["jogadores"]) if sala["rodada"] == 1 else 0
        max_soma = sum(p["palitos"] for p in sala["jogadores"].values())

        if jogador_da_vez == st.session_state.meu_nome:
            st.success(f"🔥 **SUA VEZ DE FALAR!** (Você escondeu **{eu['mao']}** palito(s))")

            opcoes_validas = [n for n in range(min_soma, max_soma + 1) if n not in palpites_ja_feitos]
            if palpites_ja_feitos:
                st.caption(f"Números já escolhidos (bloqueados): **{', '.join(map(str, palpites_ja_feitos))}**")

            chute = st.selectbox("Qual é a soma total de palitos na mesa?", opcoes_validas)

            if st.button("Confirmar Palpite 🎯", type="primary", use_container_width=True):
                eu["palpite"] = chute
                eu["pronto"] = True

                if sala["indice_vez"] + 1 < len(sala["ordem_turnos"]):
                    sala["indice_vez"] += 1
                else:
                    soma_real = sum(p["mao"] for p in sala["jogadores"].values())
                    acertador = None
                    for nome_p, dados_p in sala["jogadores"].items():
                        if dados_p["palpite"] == soma_real:
                            acertador = nome_p
                            dados_p["palitos"] -= 1
                            break

                    if acertador:
                        sala["vencedor_rodada"] = f"🎉 **{acertador}** acertou a soma (**{soma_real}**) e descartou 1 palito!"
                    else:
                        sala["vencedor_rodada"] = f"🤷 Ninguém acertou! A soma real era **{soma_real}**."

                    sala["historico"].insert(0, f"Rodada {sala['rodada']}: {sala['vencedor_rodada']}")
                    sala["status"] = "RESULTADO"
                st.rerun()
        else:
            avatar_vez = sala["jogadores"][jogador_da_vez]["avatar"]
            st.warning(f"⏳ Aguardando **{avatar_vez} {jogador_da_vez}** dar o palpite...")
    # -----------------------------------------------------------------
    # FASE 3: RESULTADO DA RODADA
    # -----------------------------------------------------------------
    elif sala["status"] == "RESULTADO":
        st.subheader("3️⃣ Mãos Abertas! 🖐️")
        soma_real = sum(p["mao"] for p in sala["jogadores"].values())

        st.metric("SOMA TOTAL NA MESA", f"{soma_real} palito(s)")
        st.info(sala["vencedor_rodada"])

        campeoes = [nome for nome, p in sala["jogadores"].items() if p["palitos"] == 0]
        if campeoes:
            sala["status"] = "FIM"
            st.rerun()
        else:
            if st.button("Próxima Rodada ➡️", type="primary", use_container_width=True):
                sala["rodada"] += 1
                primeiro = sala["ordem_turnos"].pop(0)
                sala["ordem_turnos"].append(primeiro)
                iniciar_nova_rodada(sala)
                st.rerun()

    # -----------------------------------------------------------------
    # FASE 4: FIM DE JOGO
    # -----------------------------------------------------------------
    elif sala["status"] == "FIM":
        campeao = [nome for nome, p in sala["jogadores"].items() if p["palitos"] == 0][0]
        st.balloons()
        st.success(f"## 🏆 {sala['jogadores'][campeao]['avatar']} {campeao} VENCEU A PARTIDA!")

        if st.button("Jogar Novamente 🔄", type="primary", use_container_width=True):
            sala["rodada"] = 1
            for p in sala["jogadores"].values():
                p["palitos"] = 3
            iniciar_nova_rodada(sala)
            st.rerun()

    # Histórico recolhível
    if sala["historico"]:
        with st.expander("📜 Histórico da Mesa"):
            for item in sala["historico"]:
                st.markdown(f"- {item}")

renderizar_mesa()
