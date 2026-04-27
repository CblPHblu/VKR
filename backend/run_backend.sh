#!/usr/bin/env bash

if [ -f ".env" ]; then
  set -a
  . ./.env
  set +a
fi

if [ -f ".venv/bin/activate" ]; then
  . .venv/bin/activate
elif [ -f ".venv/Scripts/activate" ]; then
  . .venv/Scripts/activate
fi

uvicorn app.main:app --reload
