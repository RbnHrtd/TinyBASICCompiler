from tbs_token import TokenType, Token
import sys


class Lexer:
    @staticmethod
    def checkIfKeyword(tokenText):
        for kind in TokenType:
            if kind.name == tokenText and kind.value >= 100 and kind.value < 200:
                return kind
        return None

    def __init__(self, source) -> None:
        self.source = source + "\n"
        self.currentChar = ""
        self.currentPos = -1
        self.nextChar()

    def nextChar(self):
        self.currentPos += 1
        if self.currentPos >= len(self.source):
            self.currentChar = "\0"
        else:
            self.currentChar = self.source[self.currentPos]

    def peek(self):
        if self.currentPos + 1 >= len(self.source):
            return "\0"
        return self.source[self.currentPos + 1]

    def abort(self, message):
        sys.exit("Lexing error. " + message)

    def skipWhitespace(self):
        while (
            self.currentChar == " "
            or self.currentChar == "\t"
            or self.currentChar == "\r"
        ):
            self.nextChar()

    def skipComments(self):
        if self.currentChar == "#":
            while self.currentChar != "\n":
                self.nextChar()

    def getToken(self):
        self.skipWhitespace()
        self.skipComments()

        token = None

        if self.currentChar == "+":
            token = Token(self.currentChar, TokenType.PLUS)
        elif self.currentChar == "-":
            token = Token(self.currentChar, TokenType.MINUS)
        elif self.currentChar == "*":
            token = Token(self.currentChar, TokenType.ASTERISK)
        elif self.currentChar == "/":
            token = Token(self.currentChar, TokenType.SLASH)
        elif self.currentChar == "=":
            token = Token(self.currentChar, TokenType.EQ)
        elif self.currentChar == ",":
            token = Token(self.currentChar, TokenType.COMMA)
        elif self.currentChar == "(":
            token = Token(self.currentChar, TokenType.LPARENT)
        elif self.currentChar == ")":
            token = Token(self.currentChar, TokenType.RPARENT)
        elif self.currentChar == "\n":
            token = Token(self.currentChar, TokenType.NEWLINE)
        elif self.currentChar == "\0":
            token = Token("", TokenType.EOF)
        elif self.currentChar == "<":
            if self.peek() == "=":
                lastChar = self.currentChar
                self.nextChar()
                token = Token(lastChar + self.currentChar, TokenType.LTEQ)
            elif self.peek() == ">":
                lastChar = self.currentChar
                self.nextChar()
                token = Token(lastChar + self.currentChar, TokenType.NOTEQ)
            else:
                token = Token(self.currentChar, TokenType.LT)
        elif self.currentChar == ">":
            if self.peek() == "=":
                lastChar = self.currentChar
                self.nextChar()
                token = Token(lastChar + self.currentChar, TokenType.GTEQ)
            elif self.peek() == ">":
                lastChar = self.currentChar
                self.nextChar()
                token = Token(lastChar + self.currentChar, TokenType.NOTEQ)
            else:
                token = Token(self.currentChar, TokenType.GT)
        elif self.currentChar == '"':
            self.nextChar()
            startPos = self.currentPos

            while self.currentChar != '"':
                if (
                    self.currentChar == "\r"
                    or self.currentChar == "\n"
                    or self.currentChar == "\t"
                    or self.currentChar == "\\"
                    or self.currentChar == "%"
                ):
                    self.abort("Illegal character in string.")
                self.nextChar()

            tokenText = self.source[startPos : self.currentPos]
            token = Token(tokenText, TokenType.STRING)
        elif self.currentChar.isdigit():
            startPos = self.currentPos
            while self.peek().isdigit():
                self.nextChar()

            tokenText = self.source[startPos : self.currentPos + 1]
            token = Token(tokenText, TokenType.NUMBER)
        elif self.currentChar.isalpha():
            startPos = self.currentPos
            while self.peek().isalnum():
                self.nextChar()

            tokenText = self.source[startPos : self.currentPos + 1]
            keyword = self.checkIfKeyword(tokenText)
            if keyword is None:
                token = Token(tokenText, TokenType.IDENT)
            else:
                token = Token(tokenText, keyword)
        else:
            self.abort("Unknown token: " + self.currentChar)

        self.nextChar()
        return token
