# Ego-IA

Projeto de inteligência artificial em Python com temática de *Blue Lock*, incluindo arquivos de memória separados por personagem, lista de comandos, imagens de avatar e atalhos de inicialização no Windows.

## Arquivos principais do repositório

- `app.py`: arquivo principal da aplicação em Python.
- `requirements.txt`: lista de bibliotecas necessárias para rodar o projeto.
- `comandos_ego.json`: comandos configurados para o Ego.
- `memoria_ego.json`, `memoria_bachira.json` e `memoria_charles.json`: arquivos de memória separados por personagem.
- `Ligar_ego (2).bat` e `Ego IA.vbs`: atalhos para iniciar a aplicação no Windows.
- `ego avatar.png`, `Bachira.png`, `charles.png` e `Anri_Teieri.webp`: imagens dos personagens.
- `LICENSE`: licença MIT do projeto.

## Como instalar e rodar

1. Clone ou baixe este repositório e abra a pasta do projeto no terminal.
2. Instale as dependências listadas em `requirements.txt`:

```bash
pip install -r requirements.txt
```

3. Execute o `app.py` (ou use o atalho no Windows):

- **Pelo terminal:**

```bash
python app.py
```

- **Se o `app.py` usar servidor web (Flask, FastAPI ou Streamlit):** confira os imports no topo do `app.py` e qual biblioteca aparece em `requirements.txt`:
  - Com **Streamlit**, rode: `streamlit run app.py`
  - Com **FastAPI / Uvicorn**, rode: `uvicorn app:app --reload`
  - Com **Flask**, rode `python app.py` (ou `flask --app app run`) e abra o endereço local exibido no terminal.
- **Pelo atalho no Windows:** dê dois cliques em `Ligar_ego (2).bat` ou `Ego IA.vbs`.

## Licença

Distribuído sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.
