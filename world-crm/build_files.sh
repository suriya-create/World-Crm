#!/bin/bash
# Runs during Vercel's build step (needs DATABASE_URL etc. set as Vercel env vars).
set -o errexit

python3 -m pip install --break-system-packages -r requirements.txt

python3 manage.py collectstatic --noinput --clear
python3 manage.py migrate --noinput
