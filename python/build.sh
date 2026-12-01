#!/bin/sh
cd "$(dirname "$0")"
cat $(ls parts/*.py | sort) > kg_agro_rating.py
