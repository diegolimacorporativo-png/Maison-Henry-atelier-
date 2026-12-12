#!/usr/bin/env bash
# Mantém compatibilidade com o nome antigo do executor.
exec "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/run_all.sh" "$@"
