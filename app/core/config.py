import os
SECRET_KEY = os.getenv("SECRET_KEY", "chave-so-para-desenvolvimento")
ALGORITHM = "HS256"
TOKEN_EXPIRA_MINUTOS = int(os.getenv("TOKEN_EXPIRA_MINUTOS", "60"))