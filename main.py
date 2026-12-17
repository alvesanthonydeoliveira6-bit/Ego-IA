import os
import json
import random
import asyncio
import time
import pygame
import streamlit as st
import edge_tts
import webbrowser 
import speech_recognition as sr

respostas_encontradas = []
 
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


st.set_page_config(page_title="Ego IA", page_icon="🤖", layout="centered")

col1, col2 = st.columns([1, 3])

with col1:
    if os.path.exists(imagem_atual):
        st.image(imagem_atual, width=130)

with col2:
    st.title(f"{personagem_atual} IA")
    st.write("Pergunte algo, mande uma conta ou peça para abrir um aplicativo!")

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
    "oi": "Oi! EGO online na área. Pronto para a próxima jogada no computador.",
    "tudo bem": "Comigo está tudo excelente. Como estão as coisas aí no condomínio com o Bernardo?",
    "nome": "Eu sei de onde veio meu nome. Eu me chamo EGO, inspirado no mestre Jinpachi Ego de Blue Lock, o criador do projeto mais insano de futebol.",
    "futebol": "Visão de jogo! No PES 2010 com o PSG ou na quadra, o objetivo é ser o artilheiro supremo e egoísta.",
    "isagi": "Análise tática! O Yoichi Isagi usa a Metavisão para prever o futuro e dominar o campo.",
    "loki": "Análise tática! O Julian Loki é o atacante mais rápido do Blue Lock e joga no PXG da França.",
    "minecraft": "Visão de jogo! Nosso laboratório com blocos originais está seguro.",
    "desenho": "Dica de artista! O traço do Charles Chevalier vai ficar perfeito assim que o seu bloco de papel sulfite chegar.",
    "numero pi": "3,14159265358979 ufa cansei!"
}

def carregar_memoria():
    if os.path.exists(ARQUIVO_MEMORIA):
        with open(ARQUIVO_MEMORIA, "r", encoding="utf-8") as arquivo:
            return json.load(arquivo)
    else:
        salvar_memoria(MEMORIA_INICIAL)
        return MEMORIA_INICIAL.copy()

def salvar_memoria(dados):
    with open(ARQUIVO_MEMORIA, "w", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo, ensure_ascii=False, indent=4)

if "mixer_iniciado" not in st.session_state:
    try:
        pygame.mixer.init()
        st.session_state.mixer_iniciado = True
    except:
        pass

if "personagem_anterior" not in st.session_state or st.session_state.personagem_anterior != personagem_atual:
    st.session_state.personagem_anterior = personagem_atual
    st.session_state.memoria_do_ego = carregar_memoria()



def falar_e_mostrar(texto_original):
    arquivo_audio = "ego_voz.mp3"
    VOICE = voz_atual
    
    async def amain() -> None:
        communicate = edge_tts.Communicate(texto_original, VOICE)
        await communicate.save(arquivo_audio)
        
    try:
        asyncio.run(amain())
        som_voz = pygame.mixer.Sound(arquivo_audio)
        canal_voz = som_voz.play()
        while canal_voz.get_busy():
            time.sleep(0.1)
    
        som_voz = None
        os.remove(arquivo_audio)
    except Exception as e:
        pass

st.sidebar.header("🧠 Centro de Treinamento do EGO")
nova_palavra = st.sidebar.text_input("Quando eu disser a palavra-chave:").lower().strip()
nova_resposta = st.sidebar.text_input("Você deve responder:")

if st.sidebar.button("Treinar Sistema (Salvar)"):
    if nova_palavra and nova_resposta:
        st.session_state.memoria_do_ego[nova_palavra] = nova_resposta
        salvar_memoria(st.session_state.memoria_do_ego)
        st.sidebar.success("Aprendizado Salvo para Sempre!")
        falar_e_mostrar(f"Sistema atualizado. Aprendi e salvei a palavra {nova_palavra}")
ARQUIVO_COMANDOS = "comandos_ego.json"

if os.path.exists(ARQUIVO_COMANDOS):
    with open(ARQUIVO_COMANDOS, "r", encoding="utf-8") as arq:
        comandos_extras = json.load(arq)
else:
    comandos_extras = {}

st.sidebar.divider()
st.sidebar.header("Atalhos Personalizados")
nome_atalho = st.sidebar.text_input("Nome do comando (ex: bandlab):").lower().strip()
destino_atalho = st.sidebar.text_input("Link ou caminho do .exe:").strip()

if st.sidebar.button("Salve o Atalho senão não fununcia baka"):
    if nome_atalho and destino_atalho:
        comandos_extras[nome_atalho] = destino_atalho
        with open(ARQUIVO_COMANDOS, "w", encoding="utf-8") as arq:
            json.dump(comandos_extras, arq, ensure_ascii=False, indent=4)
        st.sidebar.success(f"Atalho '{nome_atalho}' salvo!")
        falar_e_mostrar(f"Muito obrigado idiota. Já posso abrir o {nome_atalho}.")
st.sidebar.divider()

if st.sidebar.button("🗑️ Limpar Conversa"):
    st.session_state.historico = []
    st.rerun()

if "historico" not in st.session_state:
    st.session_state.historico = []
    falar_e_mostrar("Sistema EGO atualizado. Pronto pra fazer bastante coisa, não me pergunte o que.")

for msg in st.session_state.historico:
    with st.chat_message(msg["autor"]):
        st.write(msg["texto"])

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
            except:
                st.sidebar.warning("Não entendi o áudio. fala mais perto")

if pergunta:
    with st.chat_message("user"):
        st.write(pergunta)
    st.session_state.historico.append({"autor": "user", "texto": pergunta})
    
    sua_pergunta_limpa = pergunta.lower().strip()
    sua_pergunta_limpa = sua_pergunta_limpa.replace(",", ".")
    
    resposta_final = ""
    achou_resposta = False

    # 1.nao sei porque vc ta lendo isso
    if "driver" in sua_pergunta_limpa and ("arquivo" in sua_pergunta_limpa or "jogo" in sua_pergunta_limpa or "abrir" in sua_pergunta_limpa or "jogar" in sua_pergunta_limpa) and "pasta" not in sua_pergunta_limpa:
        try:
            caminho_do_jogo = r"C:\Users\lucas\Desktop\Driver 2.lnk"
            if os.path.exists(caminho_do_jogo):
                os.startfile(caminho_do_jogo)
                resposta_final = "Entendido, capitão! Iniciando a simulação de corrida de Driver 2 direto pelo atalho da Área de Trabalho."
            else:
                resposta_final = "Não encontrei o atalho 'Driver 2.lnk' com espaço na sua Área de Trabalho. Verifique se o nome do ícone na sua tela está diferente."
            achou_resposta = True
        except Exception as e:
            resposta_final = "Erro ao tentar iniciar o atalho do jogo."
            achou_resposta = True

    # 2.é sério, isso não tem utilidade nenhuma
    elif "abrir pasta" in sua_pergunta_limpa:
        try:
            caminho_usuario = os.path.expanduser("~")
            
            pastas = {
                "downloads": os.path.join(caminho_usuario, "Downloads"),
                "documentos": os.path.join(caminho_usuario, "Documents"),
                "imagens": os.path.join(caminho_usuario, "Pictures"),
                "videos": os.path.join(caminho_usuario, "Videos"),
                "área de trabalho": os.path.join(caminho_usuario, "Desktop"),
                "desktop": os.path.join(caminho_usuario, "Desktop"),
                "ego": r"C:\Users\lucas\Desktop\ego",
                "driver 2": os.path.join(caminho_usuario, "Desktop", "Driver 2")
            }
            
            pasta_destino = None
            nome_pasta_falado = ""
            
            for nome_pasta, caminho_real in pastas.items():
                if nome_pasta in sua_pergunta_limpa:
                    pasta_destino = caminho_real
                    nome_pasta_falado = nome_pasta
                    break
            
            if pasta_destino and os.path.exists(pasta_destino):
                os.startfile(pasta_destino)
                resposta_final = f"Entendido, capitão! Abrindo a pasta {nome_pasta_falado} na tela."
            else:
                os.startfile(pastas["ego"])
                resposta_final = "Entendido. Abrindo o diretório de arquivos padrão do EGO."
                
            achou_resposta = True
        except Exception as e:
            resposta_final = "Não consegui abrir a pasta solicitada burro."
            achou_resposta = True
    
    # 2.5vc ainda ta lendo...
    elif "abrir" in sua_pergunta_limpa:
        programas = {
            "chrome": r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            "steam": r"C:\Program Files (x86)\Steam\steam.exe",
            "brawlhalla": "steam://rungameid/291550",
            "project 64": r"C:\Program Files (x86)\Project64 3.0\Project64.exe",
            "paint": "mspaint"
        }

        for nome_app, caminho_app in programas.items():
            if nome_app in sua_pergunta_limpa:
                if caminho_app.startswith("steam://") or caminho_app == "mspaint" or os.path.exists(caminho_app):
                    os.startfile(caminho_app)
                    resposta_final = f"iniciando o {nome_app}, agora"
                else:
                    resposta_final = f"não achei o {nome_app} fala o nome certo burro"
                achou_resposta = True
                break

        # mano é sério 
        if not achou_resposta:
            sites = {
                "youtube": "https://youtube.com",
                "whatsapp": "https://whatsapp.com"
            }

            for nome_site, link_site in sites.items():
                if nome_site in sua_pergunta_limpa:
                    webbrowser.open(link_site)
                    resposta_final = f"Abrindo o {nome_site} "
                    achou_resposta = True
                    break

    # Achou que ia ser noramal né
    if not achou_resposta and "abrir" in sua_pergunta_limpa:
        for cmd_nome, cmd_destino in comandos_extras.items():
            if cmd_nome in sua_pergunta_limpa:
                if cmd_destino.startswith("http") or cmd_destino.startswith("steam://"):
                    webbrowser.open(cmd_destino)
                    resposta_final = f"Abrindo {cmd_nome} mas não se acostuma."
                elif os.path.exists(cmd_destino):
                    os.startfile(cmd_destino)
                    resposta_final = f"Iniciando {cmd_nome} mas não se acustuma com isso"
                else:
                    resposta_final = f"Não encontrei o destino de {cmd_nome} escreve direito."
                achou_resposta = True
                break

    #  3. eu vou parar de por isso
    if not achou_resposta:
        sinais_matematicos = ["+", "-", "*", "/"]
        contem_sinal = any(sinal in sua_pergunta_limpa for sinal in sinais_matematicos)
        conta_limpa = "".join(caractere for caractere in sua_pergunta_limpa if caractere.isdigit() or caractere in sinais_matematicos or caractere == ".")
        
        if contem_sinal and conta_limpa:
            try:
                resultado = eval(conta_limpa)
                resposta_final = f"Pensando como um estrategista... O resultado da conta é igual a {resultado}."
                achou_resposta = True
            except:
                resposta_final = "Análise tática interrompida. Essa expressão matemática parece incorreta."
                achou_resposta = True

           # 4. vou nada kkkkk
    if not achou_resposta:
        respostas_encontradas = []

        for palavra_chave in st.session_state.memoria_do_ego:
            if palavra_chave in sua_pergunta_limpa:
                conteudo = st.session_state.memoria_do_ego[palavra_chave]
                frase = random.choice(conteudo) if isinstance(conteudo, list) else conteudo
                respostas_encontradas.append(frase)

if personagem_atual == "Ego":
    aberturas = [
        "Análise tática concluída. ",
        "Ouça bem, diamante bruto: ",
        "Visão de jogo ativada. "
    ]
    fechamentos = [
        " Agora prove seu valor.",
        " Não me decepcione.",
        " Próxima jogada."
    ]

elif personagem_atual == "Bachira": # Use o nome exato que você colocou no seu dicionário
    aberturas = [
        "Eba! O monstro dentro de mim disse isso: ",
        "Hehe, olha só o que eu achei: ",
        "Bora jogar! "
    ]
    fechamentos = [
        " Vai ser muito divertido!",
        " Hehe, manda outra!",
        " Toca a bola!"
    ]

elif personagem_atual == "Charles": # Use o nome exato do Charles no seu dicionário
    aberturas = [
        "Que tédio... mas tá bom, toma aí: ",
        "Contrário de tudo! Olha isso: ",
        "Humpf, fácil demais: "
    ]
    fechamentos = [
        " Agora me deixa em paz.",
        " Sem graça...",
        " Tanto faz."
    ]

        # Coloque a lista de conectores de volta aqui embaixo dos seus if/elif/else:
conectores = [
            " Além disso, ",
            " Falando nisso, ",
            " sobre o outro ",
            " Sem contar que "
        ]

conector_sorteado = random.choice(conectores)
miolo = conector_sorteado.join(respostas_encontradas)
        
        # Agora sim: Abertura + Resposta (miolo) + Fechamento!
resposta_final = random.choice(aberturas) + miolo + random.choice(fechamentos)
achou_resposta = True


if not achou_resposta:
        resposta_final = "Meu banco de dados local não conhece essa frase. Me ensine no menu ao lado!"
st.write(resposta_final)
st.session_state.historico.append({"autor": "assistant", "texto": resposta_final})
falar_e_mostrar(resposta_final)