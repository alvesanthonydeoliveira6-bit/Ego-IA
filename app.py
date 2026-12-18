import os
import json
import random
import asyncio
import streamlit as st
import edge_tts
import speech_recognition as sr

st.set_page_config(page_title="Ego IA", page_icon="🤖", layout="centered")

PERSONAGENS = {
    "Ego": "ego avatar.png",
    "Charles": "charles.png",
    "Bachira": "bachira.png",
}

personagem_atual = st.sidebar.selectbox(
    "🎭 Personagem na tela:",
    list(PERSONAGENS.keys())
)
imagem_atual = PERSONAGENS[personagem_atual]

col1, col2 = st.columns([1, 3])

with col1:
    if os.path.exists(imagem_atual):
        st.image(imagem_atual, width=130)

with col2:
    st.title(f"{personagem_atual} IA")
    st.write("Pergunte algo, mande uma conta ou peça para abrir um site!")

st.sidebar.header("🎙️ Voz do Assistente")

VOZES_DISPONIVEIS = {
    "Antonio (Masculina - Padrão EGO)": "pt-BR-AntonioNeural",
    "Francisca (Feminina - Clara)": "pt-BR-FranciscaNeural",
    "Thalita (Feminina - Expressiva)": "pt-BR-ThalitaNeural",
}

nome_voz_escolhida = st.sidebar.selectbox(
    "Escolha a voz:",
    list(VOZES_DISPONIVEIS.keys())
)
voz_atual = VOZES_DISPONIVEIS[nome_voz_escolhida]

ARQUIVO_MEMORIA = f"memoria_{personagem_atual.lower()}.json"

MEMORIA_INICIAL = {
    "olá": "Olá meu criador. Sistema operando com a nova voz da Microsoft. Ficou muito mais imponente agora.",
    "oi": "Oi! EGO online na área. Pronto para a próxima jogada.",
    "tudo bem": "Comigo está tudo excelente. Como estão as coisas aí no condomínio com o Bernardo?",
    "nome": "Eu sei de onde veio meu nome. Eu me chamo EGO, inspirado no mestre Jinpachi Ego de Blue Lock, o criador do projeto mais insano de futebol.",
    "futebol": "Visão de jogo! No PES 2010 com o PSG ou na quadra, o objetivo é ser o artilheiro supremo e egoísta.",
    "isagi": "Análise tática! O Yoichi Isagi usa a Metavisão para prever o futuro e dominar o campo.",
    "loki": "Análise tática! O Julian Loki é o atacante mais rápido do Blue Lock e joga no PXG da França.",
    "minecraft": "Visão de jogo! Nosso laboratório com blocos originais está seguro.",
    "desenho": "Dica de artista! O traço do Charles Chevalier vai ficar perfeito assim que o seu bloco de papel sulfite chegar.",
    "numero pi": "3,14159265358979 ufa cansei!"
}

def salvar_memoria(dados):
    with open(ARQUIVO_MEMORIA, "w", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo, ensure_ascii=False, indent=4)

def carregar_memoria():
    if os.path.exists(ARQUIVO_MEMORIA):
        with open(ARQUIVO_MEMORIA, "r", encoding="utf-8") as arquivo:
            return json.load(arquivo)
    else:
        salvar_memoria(MEMORIA_INICIAL)
        return MEMORIA_INICIAL.copy()

if "personagem_anterior" not in st.session_state or st.session_state.personagem_anterior != personagem_atual:
    st.session_state.personagem_anterior = personagem_atual
    st.session_state.memoria_do_ego = carregar_memoria()

def gerar_audio_bytes(texto_original):
    arquivo_audio = "ego_voz.mp3"
    VOICE = voz_atual
    
    async def amain() -> None:
        communicate = edge_tts.Communicate(texto_original, VOICE)
        await communicate.save(arquivo_audio)
        
    try:
        asyncio.run(amain())
        with open(arquivo_audio, "rb") as f:
            audio_bytes = f.read()
        os.remove(arquivo_audio)
        return audio_bytes
    except Exception:
        return None

st.sidebar.header("🧠 Centro de Treinamento do EGO")
nova_palavra = st.sidebar.text_input("Quando eu disser a palavra-chave:").lower().strip()
nova_resposta = st.sidebar.text_input("Você deve responder:")

if st.sidebar.button("Treinar Sistema (Salvar)"):
    if nova_palavra and nova_resposta:
        st.session_state.memoria_do_ego[nova_palavra] = nova_resposta
        salvar_memoria(st.session_state.memoria_do_ego)
        st.sidebar.success("Aprendizado Salvo para Sempre!")
        audio_treino = gerar_audio_bytes(f"Sistema atualizado. Aprendi e salvei a palavra {nova_palavra}")
        if audio_treino:
            st.sidebar.audio(audio_treino, format="audio/mp3", autoplay=True)

ARQUIVO_COMANDOS = "comandos_ego.json"

if os.path.exists(ARQUIVO_COMANDOS):
    with open(ARQUIVO_COMANDOS, "r", encoding="utf-8") as arq:
        comandos_extras = json.load(arq)
else:
    comandos_extras = {}

st.sidebar.divider()
st.sidebar.header("Atalhos Personalizados")
nome_atalho = st.sidebar.text_input("Nome do comando (ex: bandlab):").lower().strip()
destino_atalho = st.sidebar.text_input("Link (ex: https://...):").strip()

if st.sidebar.button("Salve o Atalho senão não fununcia baka"):
    if nome_atalho and destino_atalho:
        comandos_extras[nome_atalho] = destino_atalho
        with open(ARQUIVO_COMANDOS, "w", encoding="utf-8") as arq:
            json.dump(comandos_extras, arq, ensure_ascii=False, indent=4)
        st.sidebar.success(f"Atalho '{nome_atalho}' salvo!")
        audio_atalho = gerar_audio_bytes(f"Muito obrigado idiota. Já posso abrir o {nome_atalho}.")
        if audio_atalho:
            st.sidebar.audio(audio_atalho, format="audio/mp3", autoplay=True)

st.sidebar.divider()

if st.sidebar.button("🗑️ Limpar Conversa"):
    st.session_state.historico = []
    st.rerun()

if "historico" not in st.session_state:
    st.session_state.historico = []
    boas_vindas = "Sistema EGO atualizado. Pronto pra fazer bastante coisa, não me pergunte o que."
    st.session_state.historico.append({
        "autor": "assistant", 
        "texto": boas_vindas, 
        "audio": gerar_audio_bytes(boas_vindas)
    })

for i, msg in enumerate(st.session_state.historico):
    with st.chat_message(msg["autor"]):
        st.write(msg["texto"])
        if msg.get("audio"):
            tocar_auto = (i == len(st.session_state.historico) - 1)
            st.audio(msg["audio"], format="audio/mp3", autoplay=tocar_auto)

texto_digitado = st.chat_input("Converse com o EGO...")
audio_gravado = st.sidebar.audio_input("Se tiver preguiça de escrever aperte o microfoninho")

pergunta = None

if texto_digitado:
    pergunta = texto_digitado
elif audio_gravado is not None:
    if audio_gravado != st.session_state.get("ultimo_audio"):
        st.session_state.ultimo_audio = audio_gravado
        reconhecedor = sr.Recognizer()
        with sr.AudioFile(audio_gravado) as fonte:
            dados = reconhecedor.record(fonte)
            try:
                pergunta = reconhecedor.recognize_google(dados, language="pt-BR")
            except Exception:
                st.sidebar.warning("Não entendi o áudio. Fala mais perto.")

if pergunta:
    st.session_state.historico.append({"autor": "user", "texto": pergunta})
    
    sua_pergunta_limpa = pergunta.lower().strip().replace(",", ".")
    resposta_final = ""
    achou_resposta = False

    if "driver" in sua_pergunta_limpa and any(p in sua_pergunta_limpa for p in ["arquivo", "jogo", "abrir", "jogar"]) and "pasta" not in sua_pergunta_limpa:
        caminho_do_jogo = r"C:\Users\lucas\Desktop\Driver 2.lnk"
        if os.name == "nt" and os.path.exists(caminho_do_jogo):
            os.startfile(caminho_do_jogo)
            resposta_final = "Entendido, capitão! Iniciando a simulação de corrida de Driver 2."
        else:
            resposta_final = "Como estou rodando na versão web na nuvem, não consigo abrir o Driver 2 instalado no seu PC!"
        achou_resposta = True

    elif "abrir pasta" in sua_pergunta_limpa:
        resposta_final = "Na versão web eu não tenho acesso às pastas do seu computador, capitão."
        achou_resposta = True

    elif "abrir" in sua_pergunta_limpa:
        sites = {
            "youtube": "https://youtube.com",
            "whatsapp": "https://whatsapp.com"
        }

        for nome_site, link_site in sites.items():
            if nome_site in sua_pergunta_limpa:
                resposta_final = f"Aqui está o link para abrir o {nome_site}: {link_site}"
                achou_resposta = True
                break

        if not achou_resposta:
            for cmd_nome, cmd_destino in comandos_extras.items():
                if cmd_nome in sua_pergunta_limpa:
                    if cmd_destino.startswith("http"):
                        resposta_final = f"Abre logo esse link do {cmd_nome}, mas não se acostuma: {cmd_destino}"
                    else:
                        resposta_final = f"O atalho {cmd_nome} é um programa local do PC e não abre pela web."
                    achou_resposta = True
                    break

        if not achou_resposta:
            programas = ["chrome", "steam", "brawlhalla", "project 64", "paint"]
            for nome_app in programas:
                if nome_app in sua_pergunta_limpa:
                    resposta_final = f"O {nome_app} está instalado só no seu PC, não consigo abrir ele pelo navegador."
                    achou_resposta = True
                    break

    if not achou_resposta:
        sinais_matematicos = ["+", "-", "*", "/"]
        contem_sinal = any(sinal in sua_pergunta_limpa for sinal in sinais_matematicos)
        conta_limpa = "".join(c for c in sua_pergunta_limpa if c.isdigit() or c in sinais_matematicos or c == ".")
        
        if contem_sinal and conta_limpa:
            try:
                resultado = eval(conta_limpa)
                resposta_final = f"Pensando como um estrategista... O resultado da conta é igual a {resultado}."
                achou_resposta = True
            except Exception:
                resposta_final = "Análise tática interrompida. Essa expressão matemática parece incorreta."
                achou_resposta = True

    if not achou_resposta:
        respostas_encontradas = []

        for palavra_chave in st.session_state.memoria_do_ego:
            if palavra_chave in sua_pergunta_limpa:
                conteudo = st.session_state.memoria_do_ego[palavra_chave]
                frase = random.choice(conteudo) if isinstance(conteudo, list) else conteudo
                respostas_encontradas.append(frase)

        if respostas_encontradas:
            if personagem_atual == "Ego":
                aberturas = ["Análise tática concluída. ", "Ouça bem, diamante bruto: ", "Visão de jogo ativada. "]
                fechamentos = [" Agora prove seu valor.", " Não me decepcione.", " Próxima jogada."]
            elif personagem_atual == "Bachira":
                aberturas = ["Eba! O monstro dentro de mim disse isso: ", "Hehe, olha só o que eu achei: ", "Bora jogar! "]
                fechamentos = [" Vai ser muito divertido!", " Hehe, manda outra!", " Toca a bola!"]
            else:
                aberturas = ["Que tédio... mas tá bom, toma aí: ", "Contrário de tudo! Olha isso: ", "Humpf, fácil demais: "]
                fechamentos = [" Agora me deixa em paz.", " Sem graça...", " Tanto faz."]

            conectores = [" Além disso, ", " Falando nisso, ", " Sobre o outro assunto, ", " Sem contar que "]
            miolo = random.choice(conectores).join(respostas_encontradas)
            resposta_final = random.choice(aberturas) + miolo + random.choice(fechamentos)
            achou_resposta = True

    if not achou_resposta:
        resposta_final = "Meu banco de dados local não conhece essa frase. Me ensine no menu ao lado!"

    audio_resposta = gerar_audio_bytes(resposta_final)
    st.session_state.historico.append({
        "autor": "assistant", 
        "texto": resposta_final, 
        "audio": audio_resposta
    })
    st.rerun()
