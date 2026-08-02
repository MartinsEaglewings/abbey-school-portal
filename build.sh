#!/usr/bin/env bash
# Install Python dependencies
pip install -r requirements.txt

# Compile C authentication binary
gcc cpp/auth_core.c -o cpp/auth_core
