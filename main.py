from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
from openai import OpenAI

# === CONFIGURAÇÕES ===
TELEGRAM_TOKEN = ""

OPENAI_API_KEY = ""

client = OpenAI(api_key=OPENAI_API_KEY)

# === BASE DE CURSOS ===
CURSOS = {
    "pythonbot": {
        "nome": "Curso Python Bot — Automação e Robôs do Zero",
        "preco": "R$ 297,00",
        "descricao": (
            "Aprenda a programar do zero e criar robôs que automatizam tarefas no computador, "
            "como organizar pastas, enviar e-mails e gerar planilhas. "
            "Curso completo com certificado e acesso vitalício."
        ),
        "beneficios": (
            "✔ Curso 100% online\n"
            "✔ Ensina automação real com Python\n"
            "✔ Certificado reconhecido pelo MEC\n"
            "✔ Bônus de carreira e produtividade"
        ),
        "link": "https://go.hotmart.com/J74825856H"
    },
    "telegrambot": {
        "nome": "Criação de Robô de Vendas no Telegram com Python",
        "preco": "R$ 47,00",
        "descricao": (
            "Aprenda a criar bots que vendem sozinhos no Telegram, "
            "com integração de pagamentos e atendimento 24h."
        ),
        "beneficios": (
            "✔ Aprenda integração com API do Telegram\n"
            "✔ Códigos prontos e exemplos práticos\n"
            "✔ Ideal para empreendedores e freelancers"
        ),
        "link": "https://go.hotmart.com/X81530698R"
    }
}

# === RESPOSTAS AUTOMÁTICAS ===
FAQ = {
    "preço": "O curso *Python Bot* custa R$297,00 e o *Robô de Vendas no Telegram* está por apenas R$47,00.",
    "certificado": "Sim! Ambos os cursos oferecem certificado digital reconhecido pelo MEC 🧾.",
    "duração": "O curso Python Bot tem cerca de 16 horas de conteúdo. O de Robô no Telegram tem cerca de 1 hora.",
    "garantia": "Você tem *7 dias de garantia total*! Se não gostar, pode pedir reembolso sem complicações 💸.",
    "online": "Sim! Ambos são 100% online e com acesso vitalício — estude no seu tempo e dispositivo preferido.",
    "nível": "O Python Bot é ideal para iniciantes, e o curso de Robô no Telegram é ótimo para quem já conhece o básico."
}

# === INSTRUÇÃO PARA A IA ===
INSTRUCAO_BASE = {
    "role": "system",
    "content": (
        "Você é o PySeller, um vendedor carismático especializado em cursos de Python. "
        "Responda de forma profissional, entusiasmada e persuasiva, sempre destacando os benefícios. "
        "Incentive o cliente a agir: 'Garanta sua vaga agora!'."
    )
}

# === DETECÇÃO DE FAQ ===
def verificar_faq(texto):
    texto = texto.lower()
    for chave, resposta in FAQ.items():
        if chave in texto:
            return resposta
    return None

# === FUNÇÃO DE RESPOSTA ===
async def responder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    pergunta = update.message.text
    resposta_faq = verificar_faq(pergunta)

    # Resposta automática se for dúvida comum
    if resposta_faq:
        await update.message.reply_text(resposta_faq, parse_mode="Markdown")
        return

    # Caso contrário, usar a IA
    mensagens = [INSTRUCAO_BASE, {"role": "user", "content": pergunta}]
    resposta = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=mensagens
    )
    texto = resposta.choices[0].message.content

    # Gatilhos de interesse → mostrar botões
    botoes = []
    if any(p in pergunta.lower() for p in ["automatizar", "tarefas", "python", "curso", "programar"]):
        botoes.append([InlineKeyboardButton("🚀 Python Bot — Automação do Zero", callback_data="pythonbot")])
    if any(p in pergunta.lower() for p in ["telegram", "venda", "bot", "cliente"]):
        botoes.append([InlineKeyboardButton("🤖 Robôs de Vendas no Telegram", callback_data="telegrambot")])

    if botoes:
        markup = InlineKeyboardMarkup(botoes)
        await update.message.reply_text(texto, reply_markup=markup)
    else:
        await update.message.reply_text(texto)

# === DETALHES DO CURSO ===
async def mostrar_curso(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    curso = CURSOS[query.data]
    texto = (
        f"✨ *{curso['nome']}*\n\n"
        f"{curso['descricao']}\n\n"
        f"{curso['beneficios']}\n\n"
        f"💰 *Preço:* {curso['preco']}\n\n"
        f"👉 [Garanta sua vaga agora]({curso['link']})"
    )
    await query.edit_message_text(text=texto, parse_mode="Markdown", disable_web_page_preview=False)

# === /start ===
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = (
        "👋 Olá! Eu sou o *PySeller*, especialista em cursos de Python e automação.\n\n"
        "Quer criar robôs que automatizam tarefas ou vendem sozinhos no Telegram?\n\n"
        "Escolha abaixo o que quer aprender 👇"
    )
    botoes = [
        [InlineKeyboardButton("🚀 Automação com Python", callback_data="pythonbot")],
        [InlineKeyboardButton("🤖 Robôs de Vendas no Telegram", callback_data="telegrambot")]
    ]
    await update.message.reply_text(msg, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(botoes))

# === EXECUÇÃO ===
app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, responder))
app.add_handler(CallbackQueryHandler(mostrar_curso))

print("🤖 PySeller 2.0 está pronto para vender!")
app.run_polling()
