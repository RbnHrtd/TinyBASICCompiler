import sys
from tbs_encoder import Encoder
from tbs_lexer import Lexer
from tbs_token import TokenType


class Parser:
    def __init__(self, lexer: Lexer, encoder: Encoder) -> None:
        self.lexer = lexer
        self.encoder = encoder

        self.symbols = set()
        self.lineLabel = set()
        self.lineNums = []

        self.currentToken = None
        self.peekToken = None
        self.currentLine = -1
        self.nextToken()
        self.nextToken()

    def checkToken(self, kind):
        assert self.currentToken is not None  # This is here to appease the linter
        return kind == self.currentToken.kind

    def checkPeek(self, kind):
        assert self.peekToken is not None  # This is here to appease the linter
        return kind == self.peekToken.kind

    def match(self, kind):
        assert self.currentToken is not None  # This is here to appease the linter
        if not self.checkToken(kind):
            self.abort(
                "Expected "
                + kind.name
                + ", got "
                + self.currentToken.kind.name
                + ". Error line: "
                + str(self.lineNums[self.currentLine])
            )
        self.nextToken()

    def nextToken(self):
        self.currentToken = self.peekToken
        self.peekToken = self.lexer.getToken()

    def abort(self, message):
        sys.exit("Error. " + message)

    def getLineNumbers(self):
        assert self.peekToken is not None  # This is here to appease the linter
        assert self.currentToken is not None  # This is here to appease the linter
        atStart = True
        while not self.checkToken(TokenType.EOF):
            if atStart and self.checkToken(TokenType.NUMBER):
                self.lineNums.append(int(self.currentToken.text))
                atStart = False
            elif self.checkToken(TokenType.NEWLINE):
                atStart = True

            self.nextToken()

    def resetParsing(self):
        self.lexer.currentChar = ""
        self.lexer.currentPos = -1
        self.lexer.nextChar()

        self.currentToken = None
        self.peekToken = None
        self.nextToken()
        self.nextToken()

    # Production Rules

    def program(self):
        self.getLineNumbers()
        self.resetParsing()

        self.encoder.headerLine("#include <stdio.h>")
        self.encoder.headerLine("int main(void) {")
        if len(self.lineNums) > 0:
            self.encoder.emitLine(f"int program_counter = {self.lineNums[0]};")
        else:
            self.encoder.emitLine("int program_counter = 0;")
        self.encoder.emitLine("int gosub_stack[1024];")
        self.encoder.emitLine("int gosub_index = 0;")
        self.encoder.emitLine("while (1) {")
        self.encoder.emitLine("switch (program_counter) {")

        while self.checkToken(TokenType.NEWLINE):
            self.nextToken()

        while not self.checkToken(TokenType.EOF):
            self.line()

        self.encoder.emitLine("default:\n return 0;")
        self.encoder.emitLine("}")
        self.encoder.emitLine("}")
        self.encoder.emitLine("return 0;")
        self.encoder.emitLine("}")

    def line(self):
        assert self.currentToken is not None  # This is here to appease the linter
        self.currentLine += 1
        if self.checkToken(TokenType.NUMBER):
            if self.currentToken.text in self.lineLabel:
                self.abort(
                    "Line number already in use by another line. Error line: "
                    + str(self.lineNums[self.currentLine])
                )
            self.lineLabel.add(self.currentToken.text)
            stripped = (str(self.currentToken.text)).lstrip("0")
            self.encoder.emitLine(f"case {stripped}:")

            self.nextToken()
            self.statement()

            self.encoder.emitLine("break;")
        else:
            self.abort(
                "Lines must be numbered. Error line: "
                + str(self.lineNums[self.currentLine])
            )

        self.newline()

    def newline(self):
        self.match(TokenType.NEWLINE)
        while self.checkToken(TokenType.NEWLINE):
            self.nextToken()

    def statement(self):
        assert self.currentToken is not None  # This is here to appease the linter
        skipCounter = False
        if self.checkToken(TokenType.PRINT):
            self.nextToken()
            self.exprList()
        elif self.checkToken(TokenType.IF):
            self.nextToken()
            self.encoder.emit("if(")
            comparison = self.expression()
            comparison += self.relop()
            comparison += self.expression()
            self.encoder.emitLine(comparison + "){")
            self.match(TokenType.THEN)
            self.statement()
            self.encoder.emit("}")
        elif self.checkToken(TokenType.GOTO):
            self.nextToken()
            target = self.expression()
            self.encoder.emitLine(f"program_counter = {target};")
            self.encoder.emitLine("continue;")
            skipCounter = True
        elif self.checkToken(TokenType.INPUT):
            self.nextToken()
            self.varList()
        elif self.checkToken(TokenType.LET):
            self.nextToken()
            if self.currentToken.text not in self.symbols:
                self.symbols.add(self.currentToken.text)
                self.encoder.headerLine("int " + self.currentToken.text + ";")
            self.encoder.emit(self.currentToken.text + " = ")
            self.match(TokenType.IDENT)
            self.match(TokenType.EQ)
            self.encoder.emitLine(self.expression() + ";")
        elif self.checkToken(TokenType.GOSUB):
            self.nextToken()
            if self.currentLine + 1 < len(self.lineNums):
                nextLine = self.lineNums[self.currentLine + 1]
                target = self.expression()
                self.encoder.emitLine(f"gosub_stack[gosub_index++] = {nextLine};")
                self.encoder.emitLine(f"program_counter = {target};")
                self.encoder.emitLine("continue;")
            skipCounter = True
        elif self.checkToken(TokenType.RETURN):
            self.nextToken()
            self.encoder.emitLine("if(gosub_index == 0){")
            self.encoder.emitLine(
                'fprintf(stderr, "Error. Tried using RETURN without using GOSUB\\n");'
            )
            self.encoder.emitLine("return 1;")
            self.encoder.emitLine("}")
            self.encoder.emitLine("program_counter = gosub_stack[--gosub_index];")
            self.encoder.emitLine("continue;")
        elif self.checkToken(TokenType.CLEAR):
            self.encoder.emitLine('printf("CLEAR is not implemented for C\\n");')
            self.nextToken()
        elif self.checkToken(TokenType.LIST):
            self.encoder.emitLine('printf("LIST is not implemented for C\\n");')
            self.nextToken()
        elif self.checkToken(TokenType.RUN):
            self.encoder.emitLine('printf("RUN is not implemented for C\\n");')
            self.nextToken()
        elif self.checkToken(TokenType.END):
            self.encoder.emitLine("return 0;")
            skipCounter = True
            self.nextToken()
        else:
            self.abort(
                '"'
                + self.currentToken.text
                + '" is not a valid token. Error line: '
                + str(self.lineNums[self.currentLine])
            )

        if self.currentLine + 1 < len(self.lineNums) and not skipCounter:
            self.encoder.emitLine(
                f"program_counter = {self.lineNums[self.currentLine + 1]};"
            )

    def exprList(self):
        assert self.currentToken is not None  # This is here to appease the linter
        outputStr = ""
        exprs = []

        if self.checkToken(TokenType.STRING):
            outputStr += self.currentToken.text
            self.nextToken()
        elif not self.checkToken(TokenType.COMMA):
            outputStr += "%d"
            exprs.append(self.expression())
        else:
            self.abort(
                "Missing expression in expression list. Error line: "
                + str(self.lineNums[self.currentLine])
            )

        while self.checkToken(TokenType.COMMA):
            self.nextToken()
            if self.checkToken(TokenType.STRING):
                outputStr += self.currentToken.text
                self.nextToken()
            elif not self.checkToken(TokenType.COMMA):
                outputStr += "%d"
                exprs.append(self.expression())
            else:
                self.abort(
                    "Missing expression in expression list. Error line: "
                    + str(self.lineNums[self.currentLine])
                )

        outputVars = ",".join(exprs)
        if len(outputVars) > 0:
            self.encoder.emitLine('printf("' + outputStr + '\\n",' + outputVars + ");")
        else:
            self.encoder.emitLine('printf("' + outputStr + '\\n");')

    def expression(self) -> str:
        assert self.currentToken is not None  # This is here to appease the linter
        result = ""

        if self.checkToken(TokenType.PLUS) or self.checkToken(TokenType.MINUS):
            result += self.currentToken.text
            self.nextToken()

        result += self.term()

        while self.checkToken(TokenType.PLUS) or self.checkToken(TokenType.MINUS):
            op = self.currentToken.text
            self.nextToken()
            result += " " + op + " " + self.term()

        return result

    def term(self) -> str:
        assert self.currentToken is not None  # This is here to appease the linter
        result = self.factor()

        while self.checkToken(TokenType.ASTERISK) or self.checkToken(TokenType.SLASH):
            op = self.currentToken.text
            self.nextToken()
            result += " " + op + " " + self.factor()

        return result

    def factor(self) -> str:
        assert self.currentToken is not None  # This is here to appease the linter

        result = ""
        if self.checkToken(TokenType.IDENT):
            if self.currentToken.text not in self.symbols:
                self.abort(
                    'Referencing variable before assignment: "'
                    + self.currentToken.text
                    + '". Error line: '
                    + str(self.lineNums[self.currentLine])
                )
            result = self.currentToken.text
            self.nextToken()
        elif self.checkToken(TokenType.NUMBER):
            result = self.currentToken.text
            self.nextToken()
        else:
            self.match(TokenType.LPARENT)
            expr = self.expression()
            self.match(TokenType.RPARENT)
            result = f"({expr})"

        return result

    def relop(self) -> str:
        assert self.currentToken is not None  # This is here to appease the linter

        if (
            self.checkToken(TokenType.EQ)
            or self.checkToken(TokenType.NOTEQ)
            or self.checkToken(TokenType.LT)
            or self.checkToken(TokenType.LTEQ)
            or self.checkToken(TokenType.GT)
            or self.checkToken(TokenType.GTEQ)
        ):
            if self.checkToken(TokenType.EQ):
                op = "=="
            elif self.checkToken(TokenType.NOTEQ):
                op = "!="
            else:
                op = self.currentToken.text
            self.nextToken()
            return op
        else:
            self.abort(
                "Expected comparison operator at: "
                + self.currentToken.text
                + ". Error line: "
                + str(self.lineNums[self.currentLine])
            )

    def varList(self):
        assert self.currentToken is not None  # This is here to appease the linter
        outputStr = 'if(0 == scanf("'
        exprs = []

        if self.currentToken.text not in self.symbols:
            self.symbols.add(self.currentToken.text)
            self.encoder.headerLine("int " + self.currentToken.text + ";")
        outputStr += "%d"
        exprs.append(self.currentToken.text)
        self.match(TokenType.IDENT)

        while self.checkToken(TokenType.COMMA):
            self.nextToken()
            if self.currentToken.text not in self.symbols:
                self.encoder.headerLine("int " + self.currentToken.text + ";")
                self.symbols.add(self.currentToken.text)
            outputStr += ", %d"
            exprs.append(self.currentToken.text)
            self.match(TokenType.IDENT)

        outputVars = ", &".join(exprs)
        self.encoder.emitLine(f'{outputStr}", &' + outputVars + ")) {")
        for var in exprs:
            self.encoder.emitLine(f"{var} = 0;")
        self.encoder.emitLine('scanf("%*s");')
        self.encoder.emitLine("}")
