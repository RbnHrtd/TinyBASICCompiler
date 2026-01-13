from tbs_lexer import Lexer
from tbs_parser import Parser
from tbs_encoder import Encoder
import sys


def main():
    print("Tiny BASIC to C compiler.")

    if len(sys.argv) != 3:
        sys.exit("Error: Compiler requires a source to compile.")

    with open(sys.argv[1], "r") as inputFile:
        source = inputFile.read()

    lexer = Lexer(source)
    encoder = Encoder(sys.argv[2])
    parser = Parser(lexer, encoder)

    parser.program()
    encoder.writeFile()

    print("Finished Compiling to C.")


main()
