import re

class Node:
    def __init__(self, value, left=None, right=None):
        self.value = value
        self.left = left
        self.right = right

    def is_leaf(self):
        return self.left is None and self.right is None

def tokenize(expression):
    return re.findall(r'\d+|[+\-*/^()]', expression)

def parse_expression(tokens):
    def parse():
        def parse_atom():
            if not tokens:
                raise ValueError("Неожиданный конец выражения")
            token = tokens.pop(0)
            if token == '(':
                node = parse()
                if not tokens or tokens.pop(0) != ')':
                    raise ValueError("Скобка не закрыта")
                return node
            elif token == '-':
                if tokens and tokens[0].isdigit():
                    return Node(-int(tokens.pop(0)))
                else:
                    return Node('-', Node(0), parse_atom())
            elif token.isdigit():
                return Node(int(token))
            else:
                raise ValueError(f"Некорректный токен: {token}")

        def parse_power():
            left = parse_atom()
            while tokens and tokens[0] == '^':
                tokens.pop(0)
                right = parse_power()
                left = Node('^', left, right)
            return left

        def parse_term():
            left = parse_power()
            while tokens and tokens[0] in ('*', '/'):
                op = tokens.pop(0)
                right = parse_power()
                left = Node(op, left, right)
            return left

        left = parse_term()
        while tokens and tokens[0] in ('+', '-'):
            op = tokens.pop(0)
            right = parse_term()
            left = Node(op, left, right)
        return left

    tree = parse()
    if tokens:
        raise ValueError(f"Лишние токены в конце выражения: {tokens}")
    return tree


def evaluate(node):
    if node.is_leaf():
        return node.value
    left = evaluate(node.left)
    right = evaluate(node.right)
    if node.value == '+':
        return left + right
    elif node.value == '-':
        return left - right
    elif node.value == '*':
        return left * right
    elif node.value == '/':
        if right == 0:
            raise ZeroDivisionError("Деление на ноль")
        return left / right
    elif node.value == '^':
        return left ** right


def to_infix(node):
    if node.is_leaf():
        return str(node.value)
    return f'({to_infix(node.left)} {node.value} {to_infix(node.right)})'

def to_prefix(node):
    if node.is_leaf():
        return str(node.value)
    return f'{node.value} {to_prefix(node.left)} {to_prefix(node.right)}'

def to_postfix(node):
    if node.is_leaf():
        return str(node.value)
    return f'{to_postfix(node.left)} {to_postfix(node.right)} {node.value}'


def print_tree_classic(root):
    if root is None:
        return

    def get_height(node):
        if node is None:
            return 0
        return 1 + max(get_height(node.left), get_height(node.right))

    height = get_height(root)
    width = 2 ** height - 1

    res = [[" "]*width for _ in range(height*2)]

    def fill(node, row, left, right):
        if node is None:
            return
        mid = (left + right) // 2
        res[row][mid] = str(node.value)
        if node.left:
            res[row+1][(left+mid)//2] = "/"
            fill(node.left, row+2, left, mid-1)
        if node.right:
            res[row+1][(mid+1+right)//2] = "\\"
            fill(node.right, row+2, mid+1, right)

    fill(root, 0, 0, width-1)

    for line in res:
        print("".join(line))

#expr = "3 + 4 * (2 - 1) ^ 2 / 5 - -7"
expr = input()
tokens = tokenize(expr)
print(tokens)

try:
    tree = parse_expression(tokens)
    print("Дерево выражения:\n")
    print_tree_classic(tree)
    print("\nИнфиксная запись:", to_infix(tree))
    print("Префиксная запись:", to_prefix(tree))
    print("Постфиксная запись:", to_postfix(tree))
    print("Результат вычисления:", evaluate(tree))
except Exception as e:
    print("Ошибка:", e)
