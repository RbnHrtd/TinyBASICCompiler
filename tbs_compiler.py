from tbs_lexer import Lexer
from tbs_parser import Parser
from tbs_encoder import Encoder
import sys


def main():
    print("Tiny BASIC to C transpiler")

    if len(sys.argv) != 2:
        sys.exit("Error: Compiler requires a source to compile.")

    with open(sys.argv[1], "r") as inputFile:
        source = inputFile.read()

    lexer = Lexer(source)
    encoder = Encoder("out.c")
    parser = Parser(lexer, encoder)

    parser.program()
    encoder.writeFile()

    print("FINISHED PARSING")


main()
