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

# --- ESTILIZAÇÃO CUSTOMIZADA (MESA + PALITOS AMARELOS) ---
st.markdown("""
<style>
.sala-container {
    position: relative;
    width: 100%;
    max-width: 680px;
    height: 360px;
    margin: 25px auto 35px auto;
    background: radial-gradient(circle, #18181f 0%, #0d0d12 100%);
    border-radius: 24px;
    padding: 20px;
    box-shadow: 0 10px 30px rgba(0,0,0,0.5);
}
.mesa-feltro {
    position: absolute;
    top: 16%;
    left: 12%;
    width: 76%;
    height: 68%;
    background: radial-gradient(ellipse at center, #1e6b34 0%, #11421f 100%);
    border: 12px solid #4a2c18;
    border-radius: 140px;
    box-shadow: inset 0 0 25px rgba(0,0,0,0.8), 0 8px 20px rgba(0,0,0,0.7);
    display: flex;
    align-items: center;
    justify-content: center;
}
.mesa-linha-interna {
    width: 84%;
    height: 74%;
    border: 2px solid rgba(255, 255, 255, 0.22);
    border-radius: 110px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    color: rgba(255, 255, 255, 0.9);
    text-align: center;
    pointer-events: none;
}
.assento {
    position: absolute;
    transform: translate(-50%, -50%);
    display: flex;
    flex-direction: column;
    align-items: center;
    z-index: 10;
    width: 130px;
}
.circulo-avatar {
    width: 54px;
    height: 54px;
    border-radius: 50%;
    background: radial-gradient(circle at 30% 30%, #3a3a42, #1c1c21);
    border: 3px solid #a0a0ab;
    box-shadow: 0 4px 10px rgba(0,0,0,0.8);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 26px;
    color: #FFFFFF !important;
}
.circulo-vazio {
    opacity: 0.45;
    font-size: 16px;
    font-weight: bold;
    color: #CCCCCC !important;
}
.turno-ativo .circulo-avatar {
    border: 3px solid #ff4b4b;
    box-shadow: 0 0 18px #ff4b4b, 0 0 6px #ffffff;
    transform: scale(1.08);
}
.etiqueta-nome {
    margin-top: 4px;
    background-color: rgba(18, 18, 24, 0.95);
    color: #FFFFFF !important;
    padding: 3px 8px;
    border-radius: 10px;
    border: 1px solid #555;
    font-size: 12px;
    font-weight: bold;
    white-space: nowrap;
    display: flex;
    align-items: center;
    gap: 5px;
    box-shadow: 0 2px 6px rgba(0,0,0,0.7);
}
.palito-amarelo {
    display: inline-block;
    width: 4px;
    height: 14px;
    background: linear-gradient(to bottom, #FFF3B0 0%, #FFD166 40%, #F4A261 100%);
    border-radius: 2px;
    margin: 0 1px;
    box-shadow: 0 0 4px rgba(255, 209, 102, 0.8);
}
.tag-palpite {
    background-color: #FF4B4B;
    color: #FFFFFF !important;
    padding: 0 5px;
    border-radius: 6px;
    font-size: 11px;
    font-weight: 900;
}
.badge-acao {
    background-color: #ffd166;
    color: #111111 !important;
    font-size: 11px;
    font-weight: 800;
    padding: 1px 7px;
    border-radius: 8px;
    margin-top: 2px;
    box-shadow: 0 2px 5px rgba(0,0,0,0.6);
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

    # Cálculo do total de palitos vivos na mesa e faixa de palpites
    total_palitos_mesa = sum(p["palitos"] for p in sala["jogadores"].values())
    min_palpite_atual = len(sala["jogadores"]) if sala["rodada"] == 1 else 0

    # Cabeçalho com resumo de palitos vivos
    c_tit, c_sair = st.columns([4, 1])
    with c_tit:
        st.title(f"🍻 Mesa: {st.session_state.sala_atual}")
        st.caption(
            f"Rodada **{sala['rodada']}** | Jogadores: **{len(sala['jogadores'])}/{MAX_JOGADORES}** | "
            f"Palitos em jogo: **{total_palitos_mesa}** (Palpites de **{min_palpite_atual}** até **{total_palitos_mesa}**)"
        )
    with c_sair:
        st.write("")
        if st.button("Sair 🚪", use_container_width=True):
            st.session_state.sala_atual = None
            st.rerun()

    # --- POSIÇÕES DOS 8 ASSENTOS ---
    posicoes_assentos = [
        (68, 11),  # Assento 1 (Esquerda Inferior)
        (28, 11),  # Assento 2 (Esquerda Superior)
        (8, 33),   # Assento 3 (Topo Esquerda)
        (8, 67),   # Assento 4 (Topo Direita)
        (28, 89),  # Assento 5 (Direita Superior)
        (68, 89),  # Assento 6 (Direita Inferior)
        (89, 67),  # Assento 7 (Base Direita)
        (89, 33),  # Assento 8 (Base Esquerda)
    ]

    lista_jogadores = list(sala["jogadores"].items())
    jogador_da_vez = sala["ordem_turnos"][sala["indice_vez"]] if sala["status"] == "PALPITE" else None

    # Texto central do feltro com o total de palitos vivos
    info_vivos = f"<div style='font-size:11px; color:#FFD166; margin-top:4px;'>Em jogo: {total_palitos_mesa} palitos ({min_palpite_atual} a {total_palitos_mesa})</div>"

    if sala["status"] == "RESULTADO" or sala["status"] == "FIM":
        soma_mesa = sum(p["mao"] for p in sala["jogadores"].values())
        centro_html = f"<div style='font-size:12px; letter-spacing:1px;'>SOMA NA MESA</div><div style='font-size:26px; font-weight:bold; color:#FFD166;'>{soma_mesa} palito(s)</div>"
    elif sala["status"] == "PALPITE":
        centro_html = f"<div style='font-size:12px;'>VEZ DO PALPITE</div><div style='font-size:16px; font-weight:bold; color:#FFF;'>🗣️ {jogador_da_vez}</div>{info_vivos}"
    elif sala["status"] == "ESCONDER":
        centro_html = f"<div style='font-size:14px; font-weight:bold;'>✊ ESCONDAM OS PALITOS</div>{info_vivos}"
    else:
        centro_html = f"<div style='font-size:15px; font-weight:bold;'>MESA {st.session_state.sala_atual}</div><div style='font-size:12px;'>Aguardando jogadores...</div>"

    assentos_html = ""
    for idx in range(MAX_JOGADORES):
        top_pct, left_pct = posicoes_assentos[idx]
        
        if idx < len(lista_jogadores):
            nome_p, dados_p = lista_jogadores[idx]
            classe_turno = "turno-ativo" if nome_p == jogador_da_vez else ""
            
            # Desenha os palitos amarelos brilhantes
            if dados_p["palitos"] > 0:
                palitos_html = "".join(['<span class="palito-amarelo"></span>' for _ in range(dados_p["palitos"])])
            else:
                palitos_html = "🏆"

            # Mostra o palpite fixo ao lado do nome e dos palitos assim que o jogador falar
            palpite_lado = f'<span class="tag-palpite">🎯 {dados_p["palpite"]}</span>' if dados_p["palpite"] is not None else ""
            
            # Plaquinha amarela inferior de status
            if sala["status"] == "LOBBY":
                acao_str = "✅ Pronto"
            elif sala["status"] == "ESCONDER":
                acao_str = "✊ Fechada" if dados_p["pronto"] else "⏳ Escolhendo"
            elif sala["status"] == "PALPITE":
                acao_str = f"Pediu {dados_p['palpite']}" if dados_p["palpite"] is not None else "✊ Aguardando"
            else:
                acao_str = f"🖐️ Baixou: {dados_p['mao']}"

            assentos_html += f'<div class="assento {classe_turno}" style="top: {top_pct}%; left: {left_pct}%;"><div class="circulo-avatar">{dados_p["avatar"]}</div><div class="etiqueta-nome"><span>{nome_p}</span><span>{palitos_html}</span>{palpite_lado}</div><div class="badge-acao">{acao_str}</div></div>'
        else:
            assentos_html += f'<div class="assento" style="top: {top_pct}%; left: {left_pct}%;"><div class="circulo-avatar circulo-vazio">{idx + 1}</div></div>'

    mesa_completa_html = f'<div class="sala-container"><div class="mesa-feltro"><div class="mesa-linha-interna">{centro_html}</div></div>{assentos_html}</div>'
    st.markdown(mesa_completa_html, unsafe_allow_html=True)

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
        st.subheader(f"1️⃣ {st.session_state.meu_nome.upper()}, esconda seus palitos na mão fechada ✊")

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
        st.subheader(f"2️⃣ {st.session_state.meu_nome.upper()}, hora dos palpites! 🗣️")

        palpites_ja_feitos = [p["palpite"] for p in sala["jogadores"].values() if p["palpite"] is not None]
        min_soma = len(sala["jogadores"]) if sala["rodada"] == 1 else 0
        max_soma = sum(p["palitos"] for p in sala["jogadores"].values())

        if jogador_da_vez == st.session_state.meu_nome:
            st.success(f"🔥 **{st.session_state.meu_nome.upper()}, É A SUA VEZ DE FALAR!** (Você escondeu **{eu['mao']}** palito(s) | Total na mesa: **{max_soma}**)")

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
