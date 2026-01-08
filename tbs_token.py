import enum


class TokenType(enum.Enum):
    EOF = -1
    NEWLINE = 0
    NUMBER = 1
    IDENT = 2
    STRING = 3
    # RESERVED WORDS
    PRINT = 101
    IF = 102
    THEN = 103
    GOTO = 104
    INPUT = 105
    LET = 106
    GOSUB = 107
    RETURN = 108
    CLEAR = 109
    LIST = 110
    RUN = 111
    END = 112
    # OPERATORS
    EQ = 201
    PLUS = 202
    MINUS = 203
    ASTERISK = 204
    SLASH = 205
    NOTEQ = 206
    LT = 207
    LTEQ = 208
    GT = 209
    GTEQ = 210
    COMMA = 211
    LPARENT = 212
    RPARENT = 213


class Token:
    def __init__(self, tokenText, tokenKind) -> None:
        self.text = tokenText
        self.kind = tokenKind
