#!/bin/sh
cd "$(dirname "$0")" || exit 1
if [ "$#" -eq 0 ]; then
    exec python3 src/confxml.py --input examples/web_server.conf
fi
exec python3 src/confxml.py "$@"
