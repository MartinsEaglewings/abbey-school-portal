#!/usr/bin/env bash
# Install python requirements
pip install -r requirements.txt

# Compile C program into executable binary
gcc cpp/portal_core.c -o cpp/portal_core
