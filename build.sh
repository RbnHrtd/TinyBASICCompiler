#!/usr/bin/env bash
set -Eeuo pipefail

readonly PROG=${0##*/}
readonly COMPILER=tbs_compiler.py
C_COMPILER=${C_COMPILER:-cc}
PYTHON=${PYTHON:-python3}
OUTPUT=program.out
C_OUTPUT=$(mktemp "${TMPDIR:-/tmp}/tbsXXXXXX.c")
trap 'rm -f "$C_OUTPUT"' EXIT

Help() {
    echo "Compile Tiny BASIC directly into C code using tbs_compiler.py"
    echo
    echo "Usage: $PROG [options] file"
    echo "Options:"
    echo "-o <file>     Place output into <file>."
    echo "-h            Display this information."
    echo
    echo "Additionally, environment variables PYTHON and C_COMPILER can be set."
}

for tool in "$PYTHON" "$C_COMPILER"; do
    if ! command -v "$tool" >/dev/null 2>&1; then
        echo "Error. $tool is required but not found." >&2
        exit 1
    fi
done
if [[ ! -f "$COMPILER" || ! -r "$COMPILER" ]]; then
    echo "Error. Compiler script not found or unreadable: $COMPILER" >&2
    exit 1
fi

while getopts ":ho:" option; do
    case $option in
    h)
        Help
        exit 0
        ;;
    o)
        OUTPUT=$OPTARG
        ;;
    :)
        echo "Error. Option -$OPTARG requires an argument." >&2
        echo "Use '$PROG -h' for more information."
        exit 1
        ;;
    \?)
        echo "Error. Invalid option." >&2
        exit 1
        ;;
    esac
done

if [[ "$OUTPUT" == -* ]]; then
    echo "Error. -o argument is another option: $OUTPUT." >&2
    echo "Use '$PROG -h' for more information."
    exit 1
fi

shift $((OPTIND - 1))

if [ "$#" -lt 1 ]; then
    echo "Error. Missing argument for input file." >&2
    echo "Usage: $PROG [options] file"
    exit 1
fi
if [ "$#" -gt 1 ]; then
    echo "Error. Excess arguments for input file." >&2
    echo "Usage: $PROG [options] file"
    exit 1
fi

INPUT=$1

if [[ ! -f "$INPUT" ]]; then
    echo "Error. Input file not found: $INPUT" >&2
    exit 1
fi
if [[ ! -r "$INPUT" ]]; then
    echo "Error. Input file is not readable: $INPUT" >&2
    exit 1
fi

if ! "$PYTHON" "$COMPILER" "$INPUT" "$C_OUTPUT"; then
    echo "Error. Could not compile Tiny BASIC source." >&2
    exit 1
fi

echo "Compiling C file."

if ! "$C_COMPILER" "$C_OUTPUT" -o "$OUTPUT"; then
    echo "Error. Could not compile C source." >&2
    exit 1
fi

echo "Finished compiling binary."
echo "Output file: $OUTPUT"
