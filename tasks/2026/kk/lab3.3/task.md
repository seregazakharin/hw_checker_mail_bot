---
title: "Лабораторная работа № 3.3 «Семантический анализ»"
author: "Коновалов А. В."
date: 23 мая 2023
---

## 1 Цель работы

Целью данной работы является получение навыков выполнения семантического
анализа.

## 2 Исходные данные

В данной работе требуется развить анализирующую часть компилятора,
разработанную в лабораторной работе **2.2**, **2.4** или **3.2**, добавив
в неё фазу семантического анализа.


Описание входного языка и семантические ограничения, которые нужно в нём
проверить, описанны в индивидуальном варианте.

Краткое руководство по использованию библиотеке и пример решения (на основе
лабораторной 2.2) приведены ниже.

### 2.1 Индивидуальный вариант

* [Сематический анализ для варианта из лабораторной работы
  2.2](https://hw.iu9.bmstu.ru/submission?task_id=32312&spectate=№№СТУД№№).
* [Сематический анализ для варианта из лабораторной работы
  2.4](https://hw.iu9.bmstu.ru/submission?task_id=32313&spectate=№№СТУД№№).
* [Сематический анализ для варианта из лабораторной работы
  3.2](https://hw.iu9.bmstu.ru/submission?task_id=32314&spectate=№№СТУД№№).

### 2.2 Учёт координат по библиотеке `parser_edsl.py`

Расширим рассмотренный ранее пример парсера арифметических выражений выдачей
осмысленных сообщений об ошибках. В языке есть три ситуации, которые могут
завершиться ошибкой:

- деление на ноль,
- вычисление остатка при делении на нуль,
- обращение к неизвестной константе.

Во всех трёх случаях нужно выдавать сообщение об ошибке с указанием координаты.
В случае операций деления и вычисления остатка будем выдавать координату
знака операции, в случае неизвестной константы — идентификатора.

Чтобы в `parser_edsl.py` получить координаты в семантических действиях, нужно
использовать _расширенные действия_ — функции действий следует обернуть в класс
`parser_edsl.ExAction`.

Обёрнутое таким образом действие принимает три параметра:

* `attrs` — значения атрибутов символов в правиле, длина списка равна количеству
  непустых атрибутов,
* `coords` — координаты символов в правиле, длина списка равна количеству
  символов,
* `res_coord` — координата результата.

Координаты представляются в виде _фрагментов_ — объектов класса
`parser_edsl.Fragment`, содержащих координаты первой (включительно) и последней
(не включительно) кодовой точки символа. Координаты терминальных символов
предоставляются непосредственно лексическим анализатором, координаты
нетерминальных символов вычисляются как координата первой кодовой точки первого
символа и координата последней кодовой точки последнего символа продукции.
Координаты нетерминалов, полученным по продукциям $X → \epsilon$, определяются
координатой начала следующего за ним терминального символа (поэкспериментируйте,
чтобы разобраться).

```python
@dataclasses.dataclass(frozen = True)
class Position:
    offset : int = 0
    line : int = 1
    col : int = 1

    ‹пропущено›

    def __str__(self):
        return f'({self.line}, {self.col})'


@dataclasses.dataclass(frozen = True)
class Fragment:
    start : Position
    following : Position

    def __str__(self):
        return f'{self.start}-{self.following}'
```

Для представления ошибок библиотека предоставляет класс `parser_edsl.Error`.
Синтаксические ошибки, формируемые библиотекой, являются наследниками этого
класса.

Определим собственный тип, представляющий семантическую ошибку:

```python
class SemanticError(pe.Error):
    def __init__(self, pos, message):
        self.pos = pos
        self.__message = message

    @property
    def message(self):
        return self.__message
```

Класс-наследник обязан предоставлять свойство `message`, содержащее описание
ошибки.

Добавим теперь проверку деления на ноль — опишем семантическое действие
и перепишем правило грамматики:

```python
def checked_div(attrs, coords, res_coord):
    x, y = attrs
    cx, cslash, cy = coords
    if y != 0:
        return x / y
    else:
        raise SemanticError(cslash.start, f'Деление на ноль {x} / {y}')


Term |= Term, '/', Factor, pe.ExAction(checked_div)
```

Атрибутов в правиле, по-прежнему, два (от нетерминалов `Term` и `Factor`, знак
дроби атрибута не имеет), поэтому в списке `attrs` только два элемента.
Символов в правиле три, поэтому список `coords` содержит три коордитаны. Для
большей наглядности пользуемся синтаксисом распаковки в Python, хотя можно
было писать и, например, `coords[1].start`.

`pe.ExAction` принимает единственный аргумент — функцию, поэтому мы можем
воспользоваться синтаксисом декораторов Python’а. Воспользуемся им для описания
двух других специальных семантических действий:

```python
@pe.ExAction
def checked_mod(attrs, coords, res_coord):
    x, y = attrs
    cx, cmod, cy = coords
    if y != 0:
        return x % y
    else:
        raise SemanticError(cmod.start, f'Остаток при делении на нуль {x} MOD {y}')


@pe.ExAction
def checked_const(attrs, coords, res_coord):
    name, = attrs
    cname, = coords
    if name in CONSTANTS:
        return CONSTANTS[name]
    else:
        raise SemanticError(cname.start, f'Неизвестная константа {name}')


Term |= Term, KW_MOD, Factor, checked_mod
Factor |= CONST, checked_const
```

Протестируем обработку ошибок:

```python
def test(program):
    print(program)

    try:
        print(parser.parse(program))
    except pe.Error as e:
        print(f'Ошибка {e.pos}: {e.message}')

    print()
```

Запуск тестов:

```python
>>> test('47 / (30 - 2 * 15)')
47 / (30 - 2 * 15)
Ошибка (1, 4): Деление на ноль 47 / 0

>>> test('445 + 3 mod 0')
445 + 3 mod 0
Ошибка (1, 9): Остаток при делении на нуль 3 MOD 0

>>> test('22 + q')
22 + q
Ошибка (1, 6): Неизвестная константа q
```


В [архиве](/static/assets/parser_edsl_sema.tar.gz) этот пример тоже присутствует.

### 2.3 Пример решения лабораторной работы

Дополним наш пример разбора подмножества Паскаля семантическим анализом:

```pascal
var
  (* переменные *)
  x: integer;
  y: real;
  z: boolean;
begin
  { операторы }
  x := 100;
  y := 2.5;
  z := x > y;
  if z and not (x / y > 7.0) then
    while x > y do
      y := x - y
  else
    y := + x * y;
  for x := 1 to 10 do
    y := - y ** x;
end
```

Семантическая проверка должна выявлять следующие ошибки:

* в секции определения переменных имена переменных не повторяются,
* все переменные, используемые в программе, определены,
* типы операндов у операций и оператора присваивания согласованы (см. далее),
* в условиях `if` и `while` допустимы только логические выражения,
* переменная и выражения в заголовке цикла `for` могут быть только
  целочисленными.

Добавим в синтаксическое дерево координаты узлов, которые могут порождать
семантические ошибки. Для удобства в узлах дерева создадим атрибут `create`,
содержащий расширенное действие.

Вот обновлённые классы и правила (остальные не менялись):

```python
@dataclass
class VarDef:
    name : str
    name_coord : pe.Position
    type : Type

    @pe.ExAction
    def create(attrs, coords, res_coord):
        name, type_ = attrs
        cname, ccolon, ctype, csemicolon = coords
        return VarDef(name, cname.start, type_)


@dataclass
class AssignStatement(Statement):
    variable : str
    var_coord : pe.Position
    expr : Expr

    @pe.ExAction
    def create(attrs, coords, res_coord):
        var, expr = attrs
        cvar, cass, cexpr = coords
        return AssignStatement(var, cass.start, expr)


@dataclass
class IfStatement(Statement):
    condition : Expr
    cond_coord : pe.Fragment
    then_branch : Statement
    else_branch : Statement

    @pe.ExAction
    def create(attrs, coords, res_coord):
        cond, then_branch, else_branch = attrs
        cif, ccond, cthen_kw, cthen_br, celse_kw, celse_br = coords
        return IfStatement(cond, ccond, then_branch, else_branch)


@dataclass
class WhileStatement(Statement):
    condition : Expr
    cond_coord : pe.Fragment
    body : Statement

    @pe.ExAction
    def create(attrs, coords, res_coord):
        cond, body = attrs
        cwhile_kw, ccond, cdo_kw, cbody = coords
        return WhileStatement(cond, ccond, body)


@dataclass
class ForStatement(Statement):
    variable : str
    var_coord : pe.Position
    start : Expr
    start_coord : pe.Fragment
    end : Expr
    end_coord : pe.Fragment
    body : Statement

    @pe.ExAction
    def create(attrs, coords, res_coord):
        varname, start, end, body = attrs
        cfor_kw, cvar, cass, cstart, cto_kw, cend, cdo_kw, cbody = coords
        return ForStatement(varname, cvar, start, cstart, end, cend, body)


@dataclass
class VariableExpr(Expr):
    varname : str
    var_coord : pe.Position

    @pe.ExAction
    def create(attrs, coords, res_coord):
        varname, = attrs
        cvarname, = coords
        return VariableExpr(varname, cvarname)


@dataclass
class BinOpExpr(Expr):
    left : Expr
    op : str
    op_coord : pe.Position
    right : Expr

    @pe.ExAction
    def create(attrs, coords, res_coord):
        left, op, right = attrs
        cleft, cop, cright = coords
        return BinOpExpr(left, op.start, cop, right)


@dataclass
class UnOpExpr(Expr):
    op : str
    op_coord : pe.Position
    expr : Expr

    @staticmethod
    def create(op):
        @pe.ExAction
        def action(attrs, coords, res_coords):
            expr, = attrs
            cop, cexpr = coords
            return UnOpExpr(op, cop.start, expr)

        return action


NVarDef |= VARNAME, ':', NType, ';', VarDef.create

NStatement |= VARNAME, ':=', NExpr, AssignStatement.create
NStatement |= (
    KW_IF, NExpr, KW_THEN, NStatement, KW_ELSE, NStatement, IfStatement.create
)
NStatement |= KW_WHILE, NExpr, KW_DO, NStatement, WhileStatement.create
NStatement |= (
    KW_FOR, VARNAME, ':=', NExpr, KW_TO, NExpr, KW_DO, NStatement,
    ForStatement.create
)
NExpr |= NArithmExpr, NCmpOp, NArithmExpr, BinOpExpr.create

NArithmExpr |= '+', NTerm, UnOpExpr.create('+')
NArithmExpr |= '-', NTerm, UnOpExpr.create('-')
NArithmExpr |= NArithmExpr, NAddOp, NTerm, BinOpExpr.create

NTerm |= NTerm, NMulOp, NFactor, BinOpExpr.create

NFactor |= NPower, NPowerOp, NFactor, BinOpExpr.create
NPowerOp |= '**', lambda: '**'

NPower |= KW_NOT, NPower, UnOpExpr.create('not')
NPower |= VARNAME, VariableExpr.create
```

Опишем классы исключений для различных типов семантических ошибок:

```python
class SemanticError(pe.Error):
    pass


class RepeatedVariable(SemanticError):
    def __init__(self, pos, varname):
        self.pos = pos
        self.varname = varname

    @property
    def message(self):
        return f'Повторная переменная {self.varname}'


class UnknownVar(SemanticError):
    def __init__(self, pos, varname):
        self.pos = pos
        self.varname = varname

    @property
    def message(self):
        return f'Необъявленная переменная {self.varname}'


class BinBadType(SemanticError):
    def __init__(self, pos, left, op, right):
        self.pos = pos
        self.left = left
        self.op = op
        self.right = right

    @property
    def message(self):
        return f'Несовместимые типы: {self.left} {self.op} {self.right}'


class UnBadType(SemanticError):
    def __init__(self, pos, op, type_):
        self.pos = pos
        self.op = op
        self.type = type_

    @property
    def message(self):
        return f'Несовместимый тип: {self.op} {self.type}'


class NotBoolCond(SemanticError):
    def __init__(self, pos, type_):
        self.pos = pos
        self.type = type_

    @property
    def message(self):
        return f'Условие имеет тип {self.type} вместо логического'


class NotIntFor(SemanticError):
    def __init__(self, pos, type_):
        self.pos = pos
        self.type = type_

    @property
    def message(self):
        return f'Ожидался целый тип, получен {self.type}'

    @staticmethod
    def check(type_, pos):
        if type_ != Type.Integer:
            raise NotIntFor(pos, type_)
```

Теперь добавим синтаксические проверки — методы `check` в различные узлы
дерева:

```python
class Statement(abc.ABC):
    @abc.abstractmethod
    def check(self, vars):
        pass


@dataclass
class Program:
    var_defs : list[VarDef]
    statements : list[Statement]

    def check(self):
        vars = {}
        for var in self.var_defs:
            if var.name in vars:
                raise RepeatedVariable(var.name_coord, var.name)
            else:
                vars[var.name] = var.type

        for statement in self.statements:
            statement.check(vars)


@dataclass
class Expr(abc.ABC):
    @abc.abstractmethod
    def check(self, vars):
        pass


@dataclass
class AssignStatement(Statement):
    variable : str
    var_coord : pe.Position
    expr : Expr

    @pe.ExAction
    def create(attrs, coords, res_coord):
        var, expr = attrs
        cvar, cass, cexpr = coords
        return AssignStatement(var, cass.start, expr)

    def check(self, vars):
        if self.variable not in vars:
            raise UnknownVar(self.variable, self.var_coord)

        self.expr.check(vars)
        if vars[self.variable] == self.expr.type:
            return
        if vars[self.variable] == Type.Real and self.expr.type == Type.Integer:
            return

        raise BinBadType(self.var_coord, vars[self.variable], ':=', self.expr.type)


@dataclass
class IfStatement(Statement):
    condition : Expr
    cond_coord : pe.Fragment
    then_branch : Statement
    else_branch : Statement

    @pe.ExAction
    def create(attrs, coords, res_coord):
        cond, then_branch, else_branch = attrs
        cif, ccond, cthen_kw, cthen_br, celse_kw, celse_br = coords
        return IfStatement(cond, ccond, then_branch, else_branch)

    def check(self, vars):
        self.condition.check(vars)
        if self.condition.type != Type.Boolean:
            raise NotBoolCond(self.cond_coord, self.condition.type)
        self.then_branch.check(vars)
        self.else_branch.check(vars)


@dataclass
class WhileStatement(Statement):
    condition : Expr
    cond_coord : pe.Fragment
    body : Statement

    @pe.ExAction
    def create(attrs, coords, res_coord):
        cond, body = attrs
        cwhile_kw, ccond, cdo_kw, cbody = coords
        return WhileStatement(cond, ccond, body)

    def check(self, vars):
        self.condition.check(vars)
        if self.condition.type != Type.Boolean:
            raise NotBoolCond(self.cond_coord, self.condition.type)
        self.body.check(vars)


@dataclass
class ForStatement(Statement):
    variable : str
    var_coord : pe.Position
    start : Expr
    start_coord : pe.Fragment
    end : Expr
    end_coord : pe.Fragment
    body : Statement

    @pe.ExAction
    def create(attrs, coords, res_coord):
        varname, start, end, body = attrs
        cfor_kw, cvar, cass, cstart, cto_kw, cend, cdo_kw, cbody = coords
        return ForStatement(varname, cvar.start, start, cstart, end, cend, body)

    def check(self, vars):
        if self.variable not in vars:
            raise UnknownVar(self.variable, self.var_coord)
        NotIntFor.check(vars[self.variable], self.var_coord)
        self.start.check(vars)
        NotIntFor.check(self.start.type, self.start_coord)
        self.end.check(vars)
        NotIntFor.check(self.end.type, self.end_coord)
        self.body.check(vars)


@dataclass
class BlockStatement(Statement):
    body : list[Statement]

    def check(self, vars):
        for statement in self.body:
            statement.check(vars)


@dataclass
class EmptyStatement(Statement):
    def check(self, vars):
        pass


@dataclass
class VariableExpr(Expr):
    varname : str
    var_coord : pe.Position

    @pe.ExAction
    def create(attrs, coords, res_coord):
        varname, = attrs
        cvarname, = coords
        return VariableExpr(varname, cvarname)

    def check(self, vars):
        try:
            self.type = vars[self.varname]
        except KeyError:
            raise UnknownVar(self.var_coord, self.varname)


@dataclass
class ConstExpr(Expr):
    value : typing.Any
    type : Type

    def check(self, vars):
        pass


@dataclass
class BinOpExpr(Expr):
    left : Expr
    op : str
    op_coord : pe.Position
    right : Expr

    @pe.ExAction
    def create(attrs, coords, res_coord):
        left, op, right = attrs
        cleft, cop, cright = coords
        return BinOpExpr(left, op, cop.start, right)

    def check(self, vars):
        self.left.check(vars)
        self.right.check(vars)

        common_type = None
        is_numeric = lambda t: t in (Type.Integer, Type.Real)

        if self.left.type == self.right.type:
            common_type = self.left.type
        elif is_numeric(self.left.type) and is_numeric(self.right.type):
            common_type = Type.Real

        self.type = None
        if self.op in ('<', '>', '<=', '>=', '=', '<>'):
            if common_type != None:
                self.type = Type.Boolean
        elif self.op in ('and', 'or'):
            if common_type == Type.Boolean:
                self.type = Type.Boolean
        elif self.op in ('div', 'mod'):
            if common_type == Type.Integer:
                self.type = Type.Integer
        elif self.op in ('+', '-', '*', '**'):
            if is_numeric(common_type):
                self.type = common_type
        else:
            assert self.op == '/'
            if is_numeric(common_type):
                self.type = Type.Real

        if self.type == None:
            raise BinBadType(self.op_coord, self.left.type,
                    self.op, self.right.type)


@dataclass
class UnOpExpr(Expr):
    op : str
    op_coord : pe.Position
    expr : Expr

    @staticmethod
    def create(op):
        @pe.ExAction
        def action(attrs, coords, res_coords):
            expr, = attrs
            cop, cexpr = coords
            return UnOpExpr(op, cop.start, expr)

        return action

    def check(self, vars):
        self.expr.check(vars)
        if self.op in ('+', '-') and \
                self.expr.type not in (Type.Integer, Type.Real):
            raise UnBadType(self.op_coord, self.op, self.expr.type)
        if self.op == 'not' and self.expr.type != Type.Boolean:
            raise UnBadType(self.op_coord, self.op, self.expr.type)
        self.type = self.expr.type
```

Программа теперь не печатает синтаксическое дерево, а просто выполняет
проверку:

```python
for filename in sys.argv[1:]:
    try:
        with open(filename) as f:
            tree = p.parse(f.read())
            tree.check()
            print('Семантических ошибок не найдено')
    except pe.Error as e:
        print(f'Ошибка {e.pos}: {e.message}')
```

Пример, разобранный выше, тоже есть
в ([архиве](/static/assets/parser_edsl_sema-2026.tar.gz)).

## 3 Задание

Выполнение лабораторной работы состоит из следующих этапов:

* Дополнение абстрактного синтаксического дерева служебной информацией
  (типы выражений, координаты для потенциально ошибочных конструкций).
* Расширение парсера для сохранения координат в синтаксическом дереве.
* Реализация классов исключений для семантических ошибок.
* Реализация семантической проверки как методов узлов семантического
  дерева.

Для корректных входных данных должно выводиться сообщение «Программа
корректна», для некорректных — выдача координаты и описания первой
семантической ошибки.

## 4 Отчёт по лабораторной работе № 3.3

Отчёт выполняется в разметке Markdown по следующему шаблону:

````markdown
% Лабораторная работа № 3.3 «Семантический анализ»
% №№ДАТА№№
% №№ИМЯ№№ №№ФАМИЛИЯ№№, №№ГРУППА№№

# Цель работы
…переписываете цель работы из задания…

# Индивидуальный вариант
…переписываете индивидуальный вариант…

# Реализация

```python
…
```

# Тестирование

## Входные данные

```
…
```

## Вывод на `stdout`

```
…
```

# Вывод
…пишете, чему научились…
````

В отчёте приведён лишь необходимый минимум.

[Шаблон отчёта](/static/assets/lab-report-template.txt)

Ваш отчёт будет конвертирован в PDF при помощи pandoc следующей командой:

```bash
pandoc \
  --pdf-engine=xelatex \
  -V 'mainfont:Liberation Serif' \
  -V 'monofont:Liberation Mono' \
  "$SOURCE" -o "$PDF"
```

## 5 Дедлайны и ачивки

* Семантический анализ выполнен в соответствии с лекцией № 6: в узлы
  синтаксического дерева, соответствующим некоторым областям видимости,
  подвешены локальные таблицы символов (см. слайды лекции, в образце
  этого нет) — +1 балл.
* Работа сдаётся до зачётной недели — 6 баллов.
* Работа сдаётся на зачётной неделе — 5 баллов.
* Работа сдаётся позже — 4 балла.
