#!/usr/bin/env python3

import sys
import re
import math


def to_yaml(obj, indent=0):
    spaces = "  " * indent
    if isinstance(obj, dict):
        lines = []
        for key, value in obj.items():
            lines.append(f"{spaces}{key}:")
            lines.append(to_yaml(value, indent + 1))
        return "\n".join(lines)
    else:
        return f"{spaces}{obj!r}".replace("'", "")

# ЛЕКСЕР
TOKENS = [
    ('LBRACE', r'\{'),
    ('RBRACE', r'\}'),
    ('SEMICOLON', r';'),
    ('COLON', r':'),
    ('ARROW', r'->'),
    ('AT', r'@'),
    ('LPAREN', r'\('),
    ('RPAREN', r'\)'),
    ('PLUS', r'\+'),
    ('MINUS', r'-'),
    ('NUMBER', r'\d+\.\d*'),
    ('NAME', r'[A-Z]+'),
    ('FUNC', r'(pow|sqrt)'),
    ('WHITESPACE', r'\s+'),
]

token_pattern = '|'.join(f'(?P<{name}>{pattern})' for name, pattern in TOKENS)
get_token = re.compile(token_pattern).match

class Lexer:
    def __init__(self, text):
        self.text = text
        self.pos = 0

    def tokenize(self):
        while self.pos < len(self.text):
            m = get_token(self.text, self.pos)
            if not m:
                char = self.text[self.pos]
                raise SystemExit(f"Syntax error: invalid character '{char}' at position {self.pos}")
            self.pos = m.end()
            kind = m.lastgroup
            value = m.group()
            if kind == 'WHITESPACE':
                continue
            yield (kind, value, self.pos)

# ПАРСЕР
def parse(tokens):
    constants = {}
    output = {}
    i = 0

    def peek():
        return tokens[i] if i < len(tokens) else None

    def consume(expected_kind=None):
        nonlocal i
        if i >= len(tokens):
            raise SystemExit("Syntax error: unexpected end of input")
        kind, value, pos = tokens[i]
        if expected_kind and kind != expected_kind:
            raise SystemExit(f"Syntax error: expected {expected_kind}, got '{value}' at position {pos}")
        i += 1
        return value

    def parse_value():
        token = peek()
        if not token:
            raise SystemExit("Syntax error: expected value")
        kind, value, pos = token
        if kind == 'NUMBER':
            consume()
            return float(value)
        elif kind == 'LBRACE':
            return parse_dict()
        elif kind == 'AT':
            return parse_expression()
        else:
            raise SystemExit(f"Syntax error: unexpected token '{value}' in value at position {pos}")

    def parse_dict():
        consume('LBRACE')
        d = {}
        while True:
            next_tok = peek()
            if next_tok and next_tok[0] == 'RBRACE':
                consume('RBRACE')
                return d
            name = consume('NAME')
            consume('COLON')
            val = parse_value()
            consume('SEMICOLON')
            if name in d:
                raise SystemExit(f"Syntax error: duplicate key '{name}'")
            d[name] = val

    def parse_expression():
        consume('AT')
        consume('LPAREN')
        stack = []
        while True:
            tok = peek()
            if tok and tok[0] == 'RPAREN':
                consume('RPAREN')
                break
            kind, value, pos = tok
            if kind == 'NAME':
                consume()
                if value not in constants:
                    raise SystemExit(f"Error: undefined constant '{value}' in expression")
                stack.append(constants[value])
            elif kind == 'NUMBER':
                consume()
                stack.append(float(value))
            elif kind == 'PLUS':
                consume()
                if len(stack) < 2:
                    raise SystemExit("Error: not enough operands for '+'")
                b, a = stack.pop(), stack.pop()
                stack.append(a + b)
            elif kind == 'MINUS':
                consume()
                if len(stack) < 2:
                    raise SystemExit("Error: not enough operands for '-'")
                b, a = stack.pop(), stack.pop()
                stack.append(a - b)
            elif kind == 'FUNC':
                consume()
                if value == 'sqrt':
                    if len(stack) < 1:
                        raise SystemExit("Error: not enough operands for 'sqrt'")
                    x = stack.pop()
                    if x < 0:
                        raise SystemExit("Error: sqrt of negative number")
                    stack.append(math.sqrt(x))
                elif value == 'pow':
                    if len(stack) < 2:
                        raise SystemExit("Error: not enough operands for 'pow'")
                    exp, base = stack.pop(), stack.pop()
                    stack.append(math.pow(base, exp))
            else:
                raise SystemExit(f"Syntax error: invalid token '{value}' in expression at position {pos}")
        if len(stack) != 1:
            raise SystemExit("Error: malformed expression")
        return stack[0]

    # ОСНОВНОЙ ЦИКЛ
    while i < len(tokens):
        j = i
        has_arrow = False
        while j < len(tokens):
            if tokens[j][0] == 'SEMICOLON' or tokens[j][0] == 'LBRACE':
                break
            if tokens[j][0] == 'ARROW':
                has_arrow = True
                break
            j += 1

        if has_arrow:
            value = parse_value()
            consume('ARROW')
            name = consume('NAME')
            consume('SEMICOLON')
            if name in constants:
                raise SystemExit(f"Error: constant '{name}' redefined")
            constants[name] = value
        else:
            if peek()[0] != 'LBRACE':
                raise SystemExit("Syntax error: expected dictionary or constant declaration")
            d = parse_dict()
            output.update(d)

    return output

def main():
    source = sys.stdin.read()
    try:
        lexer = Lexer(source)
        tokens = list(lexer.tokenize())
        result = parse(tokens)
        print(to_yaml(result))
    except Exception as e:
        print(str(e), file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()