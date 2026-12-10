"""English overlay for the Sommelier interview.

One questionnaire, two languages: `entrevista.PERGUNTAS` is authored in pt-BR
(the service's first language) and this module carries the `en-US` overlay.
`entrevista.localizada()` merges them, so a question added without a
translation still renders (pt-BR text, flagged by the parity gate) instead of
crashing mid-interview.

Rules for this file:
  * key = question id, exactly as in `entrevista.PERGUNTAS`;
  * `opcoes` keys = the `valor` slugs (never translate a slug — it is the
    value stored, the API contract and the schema enum);
  * `cat` (catalog name) is NOT translated: `client_tools` matches the
    catalog literally, and the catalog is language-independent;
  * `Region`-dependent phrasing stays in the question, not in the label.
"""

EN_US = {
    "idioma": {
        "pergunta": "Which language would you like to answer in?",
        "opcoes": {"pt-BR": "Português", "en-US": "English"},
    },
    "nome": {
        "pergunta": "What should I call you?",
        "ajuda": "Just so I know who I am talking to.",
    },
    "contexto": {
        "pergunta": "Is this diagnosis for you personally or for a company or team?",
        "opcoes": {"pessoa": "Just for me", "empresa": "A company or a team"},
    },
    "ramo": {
        "pergunta": "What do you (or the team) do day to day?",
        "ajuda": "E.g. a bakery, a marketing agency, a consultancy, an online course.",
    },
    "experiencia": {
        "pergunta": "How do you feel about digital tools?",
        "ajuda": "It helps me recommend tools at your level, without pushing something advanced.",
        "opcoes": {
            "iniciante": "Beginner (I stick to the basics)",
            "intermediario": "Intermediate (I get by well)",
            "avancado": "Advanced (I like to configure things)",
        },
    },
    "time": {
        "pergunta": "How many people work with you on this?",
        "opcoes": {"2-5": "2 to 5 people", "6-15": "6 to 15 people",
                   "16-50": "16 to 50 people", "50+": "More than 50"},
    },
    "apoio_tecnico": {
        "pergunta": "Is there someone who can help set up tools if needed?",
        "ajuda": "It can be someone technical, a freelancer, an agency, or someone on the team.",
        "opcoes": {"sim": "Yes, I have someone",
                   "talvez": "Maybe, I would have to check",
                   "nao": "No, I prefer to do it myself"},
    },
    "region": {
        "pergunta": "Which country do you serve clients from and get paid in?",
        "ajuda": "It keeps me from recommending a tool that does not work where you operate.",
        "opcoes": {"BR": "Brazil", "US": "United States", "EU": "Europe",
                   "outro": "Another country"},
    },
    "ferramentas": {
        "pergunta": "Which of these tools do you already use today?",
        "ajuda": "Pick what is really part of your day. It keeps me from recommending what you have.",
        "opcoes": {
            "whatsapp": "WhatsApp", "instagram": "Instagram",
            "google": "Google (Docs, Sheets, Calendar)", "notion": "Notion",
            "planilhas": "Loose spreadsheets", "crm": "A CRM or sales system",
            "nenhuma": "Practically none", "outras": "Others",
        },
    },
    "ferramentas_ia": {
        "pergunta": "And AI tools, do you use any?",
        "ajuda": "If none, that is fine. It is just so I start from what you have.",
        "opcoes": {"chatgpt": "ChatGPT", "gemini": "Gemini", "copilot": "Copilot",
                   "claude": "Claude", "nenhuma": "None yet"},
    },
    "ferramentas_pagas": {
        "pergunta": ("Which of these (or others) do you pay for every month? "
                     "How much, roughly?"),
        "ajuda": ("If you pay for none, write 'none'. It is so I do not sell you what you "
                  "already have, and so we can find what can be cut."),
    },
    "canal": {
        "pergunta": "How do you talk to your customers today?",
        "opcoes": {"whatsapp": "WhatsApp", "instagram": "Instagram / DM",
                   "email": "Email", "telefone": "Phone", "presencial": "In person",
                   "outro": "Other"},
    },
    "horas_manuais": {
        "pergunta": "On a normal day, how much time goes into manual, repetitive tasks?",
        "ajuda": ("Answering messages, copying data from one place to another, "
                  "building reports, chasing payment."),
        "opcoes": {"menos_30min": "Under 30 min a day", "1-2h": "1 to 2 hours a day",
                   "2-4h": "2 to 4 hours a day", "4h+": "More than 4 hours a day",
                   "nao_sei": "I cannot say"},
    },
    "orcamento": {
        "pergunta": ("If a tool solved it, how much would you be willing to spend per month?"),
        "ajuda": "You can say 'nothing'. Then I will prioritize what is free.",
        "opcoes": {"zero": "Nothing (free only)", "ate50": "Up to ~US$ 10/month",
                   "ate200": "Up to ~US$ 40/month", "200mais": "More than US$ 40/month",
                   "nao_sei": "I do not know yet"},
    },
    "area": {
        "pergunta": "Which part of the work hurts the most?",
        "opcoes": {"aquisicao": "Sales and acquisition",
                   "atendimento": "Serving people who already buy",
                   "entrega": "Delivery and operations",
                   "financeiro": "Finance and admin",
                   "conteudo": "Content and marketing",
                   "pessoas": "People management", "outra": "Other"},
    },
    "processo": {
        "pergunta": ("Walk me through a typical day in that part, start to finish. "
                     "What happens first, what comes next?"),
        "ajuda": ("Do not worry about organizing. Write it the way it comes out, "
                  "as if you were sending me a voice note."),
    },
    "tarefa_tipo": {
        "pergunta": "Thinking about the task that weighs most: what bothers you most about it?",
        "ajuda": "Pick the closest one. There is no right or wrong.",
        "opcoes": {
            "repetitivo": "I do it the same way (repetitive)",
            "entediante": "It is boring and I keep putting it off",
            "demorado": "It takes more time than it should",
            "frustrante": "It annoys me or it goes wrong",
            "dificil": "It is hard, I am not sure how to do it",
        },
    },
    "tarefa_chata": {
        "pergunta": ("Which task do you do on autopilot, from repeating it so much, "
                     "that adds nothing new?"),
    },
    "ultima_vez": {
        "pergunta": ("Tell me about the last time it happened, start to finish. "
                     "What triggered it, what did you do, where did you look for the information?"),
        "ajuda": "Just once, the most recent one. Detail beats summary.",
    },
    "processo_existe": {
        "pergunta": ("Does what you want to solve exist today the way you do it, "
                     "or does it not exist yet (you want to start doing it)?"),
        "ajuda": ("If it exists and is badly done, pick the first. "
                  "If it is something new, pick the second."),
        "opcoes": {"existe": "It already exists, just badly done",
                   "novo": "It does not exist yet, I want to build it"},
    },
    "frequencia": {
        "pergunta": "How often does this task happen?",
        "opcoes": {"varias_dia": "Several times a day", "todo_dia": "Every day",
                   "algumas_semana": "A few times a week", "semanal": "Once a week",
                   "mensal": "Once a month or less"},
    },
    "tempo_por_vez": {
        "pergunta": "How long does it take each time?",
        "opcoes": {"menos_5min": "Under 5 min", "5-15min": "5 to 15 min",
                   "15-30min": "15 to 30 min", "30-60min": "30 to 60 min",
                   "1h+": "More than 1 hour"},
    },
    "quem_faz": {
        "pergunta": "Who does it today?",
        "opcoes": {"so_eu": "Only me", "outra_pessoa": "Someone else on the team",
                   "varias": "Several people", "depende": "Depends on the day"},
    },
    "aprovacao": {
        "pergunta": ("When it is done, does anyone check or approve it before it goes out, "
                     "or before it becomes official?"),
        "opcoes": {"nao": "No, I finish it myself",
                   "confiro": "I check it, but against myself",
                   "outra_pessoa": "Another person checks or approves",
                   "varia": "Depends"},
    },
    "taxa_erro": {
        "pergunta": "Out of every 10 times you do this, how many go wrong or need redoing?",
        "opcoes": {"quase_nunca": "Almost never (0 to 1)", "as_vezes": "Sometimes (2 to 3)",
                   "frequente": "Often (4 to 6)", "muito": "Almost always (7 to 10)",
                   "nao_sei": "I cannot say"},
    },
    "errar_custa": {
        "pergunta": "When it goes wrong, what happens?",
        "opcoes": {"nada": "Almost nothing, I move on",
                   "percebem": "Customers notice or complain",
                   "dinheiro": "I lose money or a deadline",
                   "retrabalho": "It creates serious rework",
                   "evito": "I would rather not think about it"},
    },
    "apagar_uma": {
        "pergunta": "If you could erase ONE task from your week, which would it be?",
        "ajuda": "The first one that comes up is usually right.",
    },
    "ja_tentou": {
        "pergunta": "Have you tried to solve this before? What did you use or try?",
        "ajuda": "If you never tried, just write 'never tried'.",
    },
    "governanca_limite": {
        "pergunta": "What must not go wrong once a system does this without "
                    "anyone checking first?",
        "ajuda": "Think about what would cause real trouble: confidential "
                 "information, a company rule, someone being treated wrongly.",
    },
    "travas": {
        "pergunta": "What stops you from solving this today?",
        "opcoes": {"nao_sei": "I do not know where to start", "tempo": "Lack of time",
                   "dinheiro": "Lack of money", "tecnico": "No technical support",
                   "ja_tentei": "I tried and it did not work", "outra": "Other"},
    },
    "nome_capa": {
        "pergunta": "What name should appear on the report cover?",
        "ajuda": "Your name, the project name, or the company name.",
    },
    "consentimento": {
        "pergunta": "Can I use your answers to build the report now?",
        "ajuda": "They stay with me and are used to generate your map.",
        "opcoes": {"sim": "Yes, go ahead", "nao": "Not now"},
    },
}

# Free-text answers are language-independent, but the *labels* the transcript
# prints for them are not ("Participante" / "Participant"). They live in
# `entrevista.TERMOS`, next to the rest of the transcript chrome.
