#!/bin/bash

# Runs during Vercel's build step
set -o errexit

python3 -m pip install --break-system-packages -r requirements.txt

python3 manage.py collectstatic --noinput --clear
python3 manage.py migrate --noinput