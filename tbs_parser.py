import sys
from tbs_lexer import Lexer
from tbs_token import TokenType


class Parser:
    def __init__(self, lexer: Lexer) -> None:
        self.lexer = lexer
        self.currentToken = None
        self.peekToken = None
        self.currentLine = -1

        self.symbols = set()
        self.lineLabel = set()
        self.lineJumps = set()

        self.nextToken()
        self.nextToken()

    def checkToken(self, kind):
        assert self.currentToken is not None  # Borrar al terminar
        return kind == self.currentToken.kind

    def checkPeek(self, kind):
        assert self.peekToken is not None  # Borrar al terminar
        return kind == self.peekToken.kind

    def match(self, kind):
        if not self.checkToken(kind):
            assert self.currentToken is not None  # Borrar al terminar
            self.abort(
                "Expected "
                + kind.name
                + ", got "
                + self.currentToken.kind.name
                + ". Error line: "
                + str(self.currentLine)
            )
        self.nextToken()

    def nextToken(self):
        self.currentToken = self.peekToken
        self.peekToken = self.lexer.getToken()

    def abort(self, message):
        sys.exit("Error. " + message)

    # Production Rules

    def program(self):
        print("PROGRAM START")

        while self.checkToken(TokenType.NEWLINE):
            self.nextToken()

        while not self.checkToken(TokenType.EOF):
            self.line()

        for label in self.lineJumps:
            if label not in self.lineLabel:
                self.abort("Attempting to GOTO to an undeclared label: " + label)

    # line ::= number statement CR | statement CR
    def line(self):
        self.currentLine += 1
        if self.checkToken(TokenType.NUMBER):
            print("# LINE")

            assert self.currentToken is not None  # Borrar al terminar
            if self.currentToken.text in self.lineLabel:
                self.abort(
                    "Line number already in use by another line. Error line: "
                    + str(self.currentLine)
                )
            self.lineLabel.add(self.currentToken.text)

            self.nextToken()
            self.statement()
        else:
            print("LINE")

            self.statement()

        self.newline()

    def newline(self):
        print("NEWLINE")

        self.match(TokenType.NEWLINE)
        while self.checkToken(TokenType.NEWLINE):
            self.nextToken()

    # statement ::= PRINT expr-list
    #               IF expression relop expression THEN statement
    #               GOTO expression
    #               INPUT var-list
    #               LET var = expression
    #               GOSUB expression
    #               RETURN
    #               CLEAR
    #               LIST
    #               RUN
    #               END
    def statement(self):
        if self.checkToken(TokenType.PRINT):
            print("PRINT")

            self.nextToken()
            self.exprList()
        elif self.checkToken(TokenType.IF):
            print("IF")

            self.nextToken()
            self.expression()
            self.relop()
            self.expression()
            self.match(TokenType.THEN)
            self.statement()
        elif self.checkToken(TokenType.GOTO):
            print("GOTO")

            self.nextToken()
            assert self.currentToken is not None  # Borrar al terminar
            if self.checkToken(TokenType.NUMBER) and self.checkPeek(TokenType.NEWLINE):
                self.lineJumps.add(self.currentToken.text)
                self.nextToken()
            else:
                self.expression()
        elif self.checkToken(TokenType.INPUT):
            print("INPUT")

            self.nextToken()
            self.varList()
        elif self.checkToken(TokenType.LET):
            print("LET")

            self.nextToken()
            assert self.currentToken is not None  # Borrar al terminar
            if self.currentToken.text not in self.symbols:
                self.symbols.add(self.currentToken.text)
            self.match(TokenType.IDENT)
            self.match(TokenType.EQ)
            self.expression()
        elif self.checkToken(TokenType.GOSUB):
            print("GOSUB")

            self.nextToken()
            assert self.currentToken is not None  # Borrar al terminar
            if self.checkToken(TokenType.NUMBER):
                self.lineJumps.add(self.currentToken.text)
                self.nextToken()
            else:
                self.expression()
        elif self.checkToken(TokenType.RETURN):
            print("RETURN")

            self.nextToken()
        elif self.checkToken(TokenType.CLEAR):
            print("CLEAR")

            self.nextToken()
        elif self.checkToken(TokenType.LIST):
            print("LIST")

            self.nextToken()
        elif self.checkToken(TokenType.RUN):
            print("RUN")

            self.nextToken()
        elif self.checkToken(TokenType.END):
            print("END")

            self.nextToken()
        else:
            assert self.currentToken is not None  # Borrar al terminar
            self.abort(
                '"'
                + self.currentToken.text
                + '" is not a valid token. Error line: '
                + str(self.currentLine)
            )

    # expr-list ::= (string|expression) (, (string|expression) )*
    def exprList(self):
        print("EXPR-LIST")

        if self.checkToken(TokenType.STRING):
            self.nextToken()
        elif not self.checkToken(TokenType.COMMA):
            self.expression()
        else:
            self.abort(
                "Missing expression in expression list. Error line: "
                + str(self.currentLine)
            )

        while self.checkToken(TokenType.COMMA):
            self.nextToken()
            if self.checkToken(TokenType.STRING):
                self.nextToken()
            elif not self.checkToken(TokenType.COMMA):
                self.expression()
            else:
                self.abort(
                    "Missing expression in expression list. Error line: "
                    + str(self.currentLine)
                )

    # expression ::= (+|-|ε) term ((+|-) term)*
    def expression(self):
        print("EXPRESSION")

        if self.checkToken(TokenType.PLUS) or self.checkToken(TokenType.MINUS):
            self.nextToken()

        self.term()

        while self.checkToken(TokenType.PLUS) or self.checkToken(TokenType.MINUS):
            self.nextToken()
            self.term()

    # term ::= factor ((*|/) factor)*
    def term(self):
        self.factor()

        while self.checkToken(TokenType.ASTERISK) or self.checkToken(TokenType.SLASH):
            self.nextToken()
            self.factor()

    # factor ::= var | number | (expression)
    def factor(self):
        if self.checkToken(TokenType.IDENT):
            assert self.currentToken is not None  # Borrar al terminar
            if self.currentToken.text not in self.symbols:
                self.abort(
                    'Referencing variable before assignment: "'
                    + self.currentToken.text
                    + '". Error line: '
                    + str(self.currentLine)
                )
            self.nextToken()
        elif self.checkToken(TokenType.NUMBER):
            self.nextToken()
        else:
            self.match(TokenType.LPARENT)
            self.expression()
            self.match(TokenType.RPARENT)

    # relop ::= < (>|=|ε) | > (<|=|ε) | =
    def relop(self):
        print("RELOP")

        if (
            self.checkToken(TokenType.EQ)
            or self.checkToken(TokenType.NOTEQ)
            or self.checkToken(TokenType.LT)
            or self.checkToken(TokenType.LTEQ)
            or self.checkToken(TokenType.GT)
            or self.checkToken(TokenType.GTEQ)
        ):
            self.nextToken()
        else:
            assert self.currentToken is not None  # Borrar al terminar
            self.abort(
                "Expected comparison operator at: "
                + self.currentToken.text
                + ". Error line: "
                + str(self.currentLine)
            )

    # var-list ::= var (, var)*
    def varList(self):
        print("VAR-LIST")

        assert self.currentToken is not None  # Borrar al terminar
        if self.currentToken.text not in self.symbols:
            self.symbols.add(self.currentToken.text)
        self.match(TokenType.IDENT)

        while self.checkToken(TokenType.COMMA):
            self.nextToken()
            assert self.currentToken is not None  # Borrar al terminar
            if self.currentToken.text not in self.symbols:
                self.symbols.add(self.currentToken.text)
            self.match(TokenType.IDENT)
