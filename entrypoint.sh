#!/bin/sh
echo "Aguardando banco de dados..."
sleep 5

echo "Rodando migrations..."
flask db upgrade

echo "Iniciando servidor..."
exec flask --app app run --host=0.0.0.0 --port=5001