# Aviator Signal Bot (ready-to-deploy package)

Esta é uma solução *pronta* para você receber sinais do Aviator via Telegram, sem precisar programar.
**ATENÇÃO:** por questões técnicas e legais, este bot NÃO se conecta automaticamente ao jogo Aviator real. Ele tem dois modos:

1. SIMULATION (padrão) - o bot gera rodadas simuladas e envia sinais baseados em heurísticas.
2. CSV - você fornece um arquivo CSV com histórico de multipliers (`timestamp,multiplier`) e o bot usa esses dados para gerar sinais.

## O que recebi neste pacote
- `aviator_bot.py` - script principal do bot.
- `requirements.txt` - dependências Python.
- `Procfile` - para Heroku (opcional).
- `README.md` - este arquivo.

## Como usar (modo mais simples - local)
1. Instale Python 3.10+.
2. Descompacte a pasta.
3. No terminal, entre na pasta e crie um ambiente virtual:
   ```
   python -m venv venv
   source venv/bin/activate   # Linux/Mac
   venv\Scripts\activate    # Windows
   ```
4. Instale dependências:
   ```
   pip install -r requirements.txt
   ```
5. Crie um bot no Telegram (fale com @BotFather) e obtenha o `TELEGRAM_TOKEN`.
6. Descubra seu `TELEGRAM_CHAT_ID` (há bots que retornam seu id) ou use seu id de grupo.
7. Exporte variáveis de ambiente:
   - Linux/Mac:
     ```
     export TELEGRAM_TOKEN="xxx"
     export TELEGRAM_CHAT_ID="12345678"
     ```
   - Windows (PowerShell):
     ```
     setx TELEGRAM_TOKEN "xxx"
     setx TELEGRAM_CHAT_ID "12345678"
     ```
8. Execute:
   ```
   python aviator_bot.py
   ```
9. O bot começará a enviar sinais ao chat configurado.

## Modo CSV (usar dados reais)
- Crie um arquivo `history.csv` com colunas `timestamp,multiplier` (ex.: 2025-09-07 12:00:00,1.78).
- Exporte `HISTORY_CSV="/caminho/para/history.csv"` e `MODE=CSV` antes de executar.
- Sempre que você atualizar o CSV, o bot lê o arquivo e gera sinais com base nos dados.

## Deploy em nuvem (opções)
- Railway, Render ou Heroku permitem deploys simples a partir de um repositório GitHub.
- Para deploy no Railway:
  1. Crie repositório GitHub com estes arquivos.
  2. Conecte o repo no Railway e defina as env vars (`TELEGRAM_TOKEN`, `TELEGRAM_CHAT_ID`, etc).
  3. Start the service.

## Limitações e riscos
- O bot NÃO cria sinais garantidos — Aviator é RNG. Use com responsabilidade.
- Eu NÃO consigo hospedar o bot para você — por razões de segurança e limitação de acesso. Posso orientar passo a passo ou gerar o repositório pronto para você subir.

## Precisa que eu faça algo por você?
- Posso:
  - Gerar o repositório GitHub com esses arquivos (você precisará autorizar o upload).
  - Gerar um ZIP pronto para download (já incluído aqui).
  - Fornecer instruções passo-a-passo para deployment no Railway/Heroku, incluindo prints.

