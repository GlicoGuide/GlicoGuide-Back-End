#!/bin/sh
echo "Rodando migrations..."
flask db upgrade

echo "Iniciando servidor..."
# PORT é injetada dinamicamente pelo Railway em produção; 5001 é o default local/Docker.
exec gunicorn --bind "0.0.0.0:${PORT:-5001}" app:app