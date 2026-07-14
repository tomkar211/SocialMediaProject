#!/usr/bin/env bash
set -e

APP_FILE="my1stapp.py"
DB_NAME="k29photo"
DB_USER="postgres"
DB_PASS="postgres"
DB_HOST="localhost"
DB_PORT="5432"


echo ">>> Creating Python virtual enviroment..."
python3 -m venv .venv

echo ">>> Activating virtual enviroment... "
source .venv/bin/activate


echo ">>> Installing required libraries from requirements.txt..."
pip install --upgrade pip 
pip install -r requirements.txt

export PGPASSWORD="$DB_PASS"

if ! psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -lqt | cut -d \| -f 1 | grep -qw "$DB_NAME"; then
    createdb -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" "$DB_NAME"
    echo ">>> Database '$DB_NAME' created."
else
    echo ">>> Database '$DB_NAME' already exists."
fi

psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" -f db.sql

psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" -f insert_data.sql

echo ">>> Database setup complete."
echo ">>> Data has been inserted into the database."

echo "Starting application on http://127.0.0.1:5000"

python3 "$APP_FILE"