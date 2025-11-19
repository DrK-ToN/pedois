#!/usr/bin/env bash

# Inicia o servidor Gunicorn, usando o arquivo 'app.py' e a instância 'app'
# O número de workers (2) pode ser ajustado dependendo do seu plano no Render
gunicorn --bind 0.0.0.0:$PORT app:app --workers 2