---
title: "Лабораторная работа № 2.2 «Абстрактные синтаксические деревья»"
author: "Коновалов А. В."
date: 3 мая 2023
toc: false
---

## 1 Цель работы

Целью данной работы является получение навыков составления грамматик
и проектирования синтаксических деревьев.

## 2 Исходные данные

В данной лабораторной работе требуется разработать синтаксический анализатор,
который, принимая на входе текст на *входном языке*, строит для него
абстрактное синтаксическое дерево.

Описание входного языка и пример программы на нём приводятся в индивидуальном
варианте, по описанию следует построить лексическую структуру и грамматику
данного языка.

Парсер следует писать на языке Python версии не ниже 3.10 с использованием
библиотеки `parser_edsl.py`
([скачать архив](/static/assets/parser_edsl.tar.gz)),
которую также можно загрузить со страницы
<https://github.com/bmstu-iu9/parser_edsl_py>.

Краткое руководство по использованию библиотеке и пример решения приведены
ниже

### 2.1 Краткое руководство по библиотеке `parser_edsl.py`

Библиотека `parser_edsl.py` позволяет создавать LALR(1)-парсеры в наглядной
форме: достаточно описать нетривиальные лексические домены с использованием
регулярных выражений и грамматику в БНФ-подобной нотации.

В процессе разбора библиотека вычисляет атрибуты терминальных и нетерминальных
символов:

- функция, вычисляющая атрибут терминального символа, передаётся в конструктор
  терминального символа — её аргументом является лексема,
- функция, вычисляющая атрибут нетерминального символа, записывается в правиле
  грамматики — её аргументами являются атрибуты символов правой части правила.

Результатом разбора является атрибут аксиомы.

Библиотека не умеет восстанавливаться при ошибках при лексическом
и синтаксическом анализе: исключение выбрасывается на первой же ошибке.

Рассмотрим **пример** — напишем синтаксический анализатор для обычной грамматики
арифметических выражений:

    E → E + T | E - T | T
    T → T * F | T / F | F
    F → INTEGER | ( E )

Для примера напишем калькулятор, который принимает запись арифметического
выражения и вычисляет его значение. Будем считать, что с терминальным символом
`INTEGER` и каждым из трёх нетерминалов связан атрибут «число», соответственно,
значение целого числа и значения выражения, слагаемого и сомножителя.

Подключаем библиотеку к программе:

```python
import parser_edsl as pe
```

Описываем классы для нетерминальных символов:

```python
Expr = pe.NonTerminal('Expr')
Term = pe.NonTerminal('Term')
Factor = pe.NonTerminal('Factor')
```

Имена, передаваемые в конструктор, используются только в отладочном выводе.

Лексическая структура языка содержит только знаки арифметических действий,
скобки и целые числа. Знаки действий и скобки явным образом описывать как
лексические домены не нужно — их можно непосредственно описать в грамматике
строками. Явно следует описать только целое число:

```python
INTEGER = pe.Terminal('INTEGER', '[0-9]+', int)
```

Здесь первый параметр конструктора — имя терминального символа, второй —
регулярное выражение, третий — функция вычисления атрибута.

* Имя терминального символа используется в отладочном выводе и при выдаче
  сообщений о синтаксических ошибках.
* Регулярное выражение описывается в синтаксисе, используемой модулем `re`
  стандартной библиотеки Python’а.
* В роли функции вычисления атрибута здесь используется конструктор целого
  числа `int` — он будет преобразовывать десятичную запись числа в целое.

Теперь мы можем описать грамматику:

```python
Expr |= Expr, '+', Term, lambda x, y: x + y
Expr |= Expr, '-', Term, lambda x, y: x - y
Expr |= Term

Term |= Term, '*', Factor, lambda x, y: x * y
Term |= Term, '-', Factor, lambda x, y: x / y
Term |= Factor

Factor |= INTEGER
Factor |= '(', Expr, ')'
```

Правило грамматики записывается как

```
‹нетерминал› |= ‹символы через запятую›, ‹функция›
```

причём функцию в конце в некоторых случаях можно не писать. Разберём детальнее:

```python
Expr |= Expr, '+', Term, lambda x, y: x + y
```

Здесь мы записали правило `E → E + T`. Терминальный символ `+` в правиле
записан как строка — это допустимо для знаков операций и ключевых слов.
Функция вычисления атрибута `lambda x, y: x + y` принимает два параметра,
т.к. только два символа в правиле имеют атрибут (у терминальных символов,
описанных строками, атрибута нет). Атрибутом символа `Expr` в левой части
правила будет сумма атрибутов символов `Expr` и `Term` в правой части.

Если в правиле отсутствует функция вычисления атрибута, то в правой части
правила должно быть не более одного символа, имеющего атрибут. Если символ
с атрибутом есть, то он наследуется нетерминалом из левой части. Если атрибута
нет ни у одного символа — нетерминал в левой части останется без атрибута.

В правилах

```python
Expr |= Term
Term |= Factor
Factor |= INTEGER
Factor |= '(', Expr, ')'
```

функции вычисления атрибутов отсутствуют. В первых трёх из них в правой части
всего один символ и он содержит атрибут. В последнем атрибуты у скобок
отсутствуют, поэтому `Factor` из левой части получит атрибут от `Expr`
из правой.

После того, как мы описали грамматику, можем построить парсер:

```python
parser = pe.Parser(Expr)
assert parser.is_lalr_one()
```

Конструктор парсера принимает аксиому грамматики. Символы (терминальные
и нетерминальные), образующие язык, определяются как прямо или косвенно
доступные из аксиомы.

Утверждение `assert parser.is_lalr_one()` необходимо, чтобы быть уверенным,
что грамматика входит в класс LALR(1). Текущая версия библиотеки допускает
выполнение синтаксического анализа и для не-LALR(1)-грамматик, но результат
разбора будет не определён.

Если это утверждение привело к отказу, значит, вы, скорее всего, составили
неоднозначную грамматику. Для того, чтобы диагностировать проблему,
нужно распечатать построенные таблицы разбора:

```python
parser.print_table()
```

В случае конфликтов для каких-то символов будет одновременно указано либо
и действие переноса (`Shift`) и действие свёртки (`Reduce`), либо два разных
действия свёртки.

Парсеру можно указать лексические домены, которые следует игнорировать —
пробельные символы и комментарии. Укажем их:

```python
parser.add_skipped_domain('\\s')        # пробельные символы
parser.add_skipped_domain('\\{.*?\\}')  # комментарии вида {...}
```

Теперь мы можем использовать пробелы в качестве разделителя и использовать
комментарии вида `{ это комментарий }`.

Синтаксический анализ запускается методом `.parse(text)`:

```python
>>> parser.parse('21 * (1 + { комментарий } 1)')
42
```

Давайте добавим в язык вещественные числа:

```python
REAL = pe.Terminal('REAL', '[0-9]+(\\.[0-9]*)?(e[-+]?[0-9]+)?', float)
```

Регулярное выражение описывает обычный синтаксис для вещественных чисел:
целая часть, за которой следуют дробная часть (начинается с точки) и порядок
числа (начинается с `e`), причём и дробная часть, и порядок могут
отсутствовать.

В лексической структуре конфликт — последовательность десятичных цифр
может распознаваться и как целое, и как вещественное число. Будем считать,
что у вещественного числа обязательно должна быть или дробная часть,
или порядок (одновременно оба тоже можно).

Конфликт разрешается указанием приоритета. Приоритет лексических доменов,
создаваемых при помощи `Terminal`, равен 5, приоритет доменов, описанных
в грамматике строками — 10. Укажем, что приоритет целых чисел равен 7:

```python
INTEGER = pe.Terminal('INTEGER', '[0-9]+', int, priority=7)
```

Добавим в грамматику вещественные числа:

```python
Factor |= REAL
```

А теперь давайте расширим язык именованными константами:

```python
import math

CONSTANTS = {
    'pi': math.pi,
    'e': math.e,
    'Na': 6.02214076e23, # Постоянная Больцмана
    'kB': 1.380649e-23,  # Число Авогадро
}

CONST = pe.Terminal('CONST', '[A-Za-z]+', str)
```

Атрибут константы — её имя, записаное в виде строки.

Добавим константы в грамматику:

```python
Factor |= CONST, lambda name: CONSTANTS[name]
```

Добавим в грамматику операцию вычисления остатка от деления:

```python
Term |= Term, 'mod', Factor, lambda x, y: x % y
```

Заметим, что строка `mod` принадлежит и домену констант (т.к. состоит из букв)
и домену операции вычисления остатка. Конфликта нет, т.к. приоритет буквально
заданного терминального символа равен 10, а приоритет символа, описанного
конструктором `Terminal` — 5.

Сделаем ключевое слово `mod` нечувствительным к регистру:

```python
import re

KW_MOD = pe.Terminal('mod', 'mod', lambda name: None,
                     re_flags=re.IGNORECASE, priority=10)

Term |= Term, KW_MOD, Factor, lambda x, y: x % y
```

Что здесь нового:

* отсутствие атрибута выражается значением `None`,
* использован необязательный параметр `re_flags`, задающий флаги компиляции
  регулярного выражения (по умолчанию — `re.MULTILINE`),
* приоритет указан обычный для ключевых слов — 10.

В [архиве](/static/assets/parser_edsl.tar.gz) этот пример тоже присутствует.

### 2.2 Пример решения лабораторной работы

Рассмотрим грамматику подмножества Паскаля, дополненную операцией возведения
в степень `**`. В программе можно определять переменные типов `integer`,
`real` и `boolean`, из операторов доступны оператор присваивания, ветвления
(считаем, что ветка `else` обязательна), циклы `while` и `for`. Операторы
можно группировать при помощи `begin` и `end`.

Традиционно в Паскале ключевые слова и идентификаторы нечувствительны
к регистру.

Примечание. Необязательность ветки `else` заметно усложнит рассматриваемый
пример.

В выражениях можно использовать арифметические операции `+`, `-`, `*`, `/`,
`div` (целочисленное деление, аналог `//` в Python), `mod` (вычисление
остатка от деления) и `**` (новая операция возведения в степень), логические
операции `and`, `or`, `not`, операции сравнения `>`, `<`, `=`, `<>`, `>=`
и `<=`.

Приоритет операций по убыванию:

1. `not`
2. `**`, правоассоциативная
3. `*`, `/`, `div`, `mod`, `and`
4. `+`, `-`, `or`
5. `>`, `<`, `=`, `<>`, `>=`, `<=` (неассоциативные)

В выражениях можно использовать круглые скобки. Перед первым слагаемым может
располагаться необязательный знак `+` или `-`.

Пример программы:

```pascal
var
  x: integer;
  y: real;
  b: boolean;
begin
  x := 100;
  y := 2.5;
  z := x > y;
  if z and (x / y > 7.0) then
    while x > y do
      x := x - y
  else
    x := x * y;
end
```

Сформулируем абстрактный синтаксис.

Программа начинается с объявления переменных, за которым располагается
последовательность операторов:

```
Program → VAR VarDefs BEGIN Statements END
```

Объявления переменных — ноль и более объявлений переменных:

```
VarDefs → VarDef*
```

Объявление переменной состоит из имени и типа, разделённых знаком двоеточия:

```
VarDef → VARNAME : Type ;
```

Тип — целый, вещественный или логический:

```
Type → INTEGER | REAL | BOOLEAN
```

Последовательность операторов — ноль или более операторов, разделённых точкой
с запятой:

```
Statements → Statement ; … ; Statement | ε
```

Оператор — присваивание, ветвление, цикл с предусловием, цикл со счётчиком,
последовательность операторов в операторных скобках `begin` … `end` и пустой
оператор, который ничего не делает:

```
Statement → VARNAME := Expr
          | IF Expr THEN Statement ELSE Statement
          | WHILE Expr DO Statement
          | FOR VARNAME := Expr TO Expr DO Statement
          | BEGIN Statements END
          | ε
```

Выражение — переменная, константа, двуместная операция, одноместная операция:

```
Expr → VARNAME
     | Const
     | Expr BinOp Expr
     | UnOp Expr
Const → INT_CONST | REAL_CONST | TRUE | FALSE
BinOp → + | - | * | / | ** | AND | OR | > | < | >= | <= | = | <> | DIV | MOD
UnOp → + | - | NOT
```

Перейдём к конкретной грамматике:

```
Program → VAR VarDefs BEGIN Statemens END
VarDefs → ε | VarDefs VarDef
VarDef → VARNAME : Type ;
Type → INTEGER | REAL | BOOLEAN

Statements → Statement | Statements ; Statement
Statement → VARNAME := Expr
          | IF Expr THEN Statement ELSE Statement
          | WHILE Expr DO Statement
          | FOR VARNAME := Expr TO Expr DO Statement
          | BEGIN Statements END
          | ε

Expr → ArithmExpr
     | ArithmExpr CmpOp ArithmExpr
CmpOp → > | < | >= | <= | = | <>

ArithmExpr → Term | + Term | - Term | ArithmExpr AddOp Term
AddOp → + | - | OR

Term → Factor | Term MulOp Factor
MulOp → * | / | DIV | MUL | AND

Factor → Power | Power ** Factor

Power → NOT Power | VARNAME | Const | ( Expr )

Const → INT_CONST | REAL_CONST | TRUE | FALSE
```

Для учёта приоритета операций пришлось ввести несколько вспомогательных токенов
для выражений.

Узлы синтаксического дерева мы будем описывать при помощи классов данных
(dataclasses) языка Python. Тип переменной опишем при помощи перечисления.

```python
import abc
import enum
import typing
from dataclasses import dataclass


class Type(enum.Enum):
    Integer = 'INTEGER'
    Real = 'REAL'
    Boolean = 'BOOLEAN'


@dataclass
class VarDef:
    name : str
    type : Type


class Statement(abc.ABC):
    pass


@dataclass
class Program:
    var_defs : list[VarDef]
    statements : list[Statement]


class Expr(abc.ABC):
    pass


@dataclass
class AssignStatement(Statement):
    variable : str
    expr : Expr


@dataclass
class IfStatement(Statement):
    condition : Expr
    then_branch : Statement
    else_branch : Statement


@dataclass
class WhileStatement(Statement):
    condition : Expr
    body : Statement


@dataclass
class ForStatement(Statement):
    variable : str
    start : Expr
    end : Expr
    body : Statement


@dataclass
class BlockStatement(Statement):
    body : list[Statement]


@dataclass
class EmptyStatement(Statement):
    pass


@dataclass
class VariableExpr(Expr):
    varname : str


@dataclass
class ConstExpr(Expr):
    value : typing.Any
    type : Type


@dataclass
class BinOpExpr(Expr):
    left : Expr
    op : str
    right : Expr


@dataclass
class UnOpExpr(Expr):
    op : str
    expr : Expr
```

Классы данных (аннотация `@dataclass`) позволяют автоматически генерировать
инициализатор (метод `__init__`), сравнение на равенство и человекочитаемое
строковое представление (метод `__repr__`). Аннотации типов Python игнорирует,
однако, их могут учитывать вспомогательные средства (линтеры, плагины IDE…).

Опишем теперь лексическую структуру и грамматику:

```python
import parser_edsl as pe
import re


INTEGER = pe.Terminal('INTEGER', '[0-9]+', int, priority=7)
REAL = pe.Terminal('REAL', '[0-9]+(\\.[0-9]*)?(e[-+]?[0-9]+)?', float)
VARNAME = pe.Terminal('VARNAME', '[A-Za-z][A-Za-z0-9]*', str.upper)

def make_keyword(image):
    return pe.Terminal(image, image, lambda name: None,
                       re_flags=re.IGNORECASE, priority=10)

KW_VAR, KW_BEGIN, KW_END, KW_INTEGER, KW_REAL, KW_BOOLEAN = \
    map(make_keyword, 'var begin end integer real boolean'.split())

KW_IF, KW_THEN, KW_ELSE, KW_WHILE, KW_DO, KW_FOR, KW_TO = \
    map(make_keyword, 'if then else while do for to'.split())

KW_OR, KW_DIV, KW_MOD, KW_AND, KW_NOT, KW_TRUE, KW_FALSE = \
    map(make_keyword, 'or div mod and not true false'.split())


NProgram, NVarDefs, NVarDef, NType, NStatements = \
    map(pe.NonTerminal, 'Program VarDefs VarDef Type Statements'.split())

NStatement, NExpr, NCmpOp, NArithmExpr, NAddOp = \
    map(pe.NonTerminal, 'Statement Expr CmpOp ArithmOp AddOp'.split())

NTerm, NMulOp, NFactor, NPower, NConst = \
    map(pe.NonTerminal, 'Term MulOp Factor Power Const'.split())


NProgram |= KW_VAR, NVarDefs, KW_BEGIN, NStatements, KW_END, Program

NVarDefs |= lambda: []
NVarDefs |= NVarDefs, NVarDef, lambda vds, vd: vds + [vd]

NVarDef |= VARNAME, ':', NType, ';', VarDef

NType |= KW_INTEGER, lambda: Type.Integer
NType |= KW_REAL, lambda: Type.Real
NType |= KW_BOOLEAN, lambda: Type.Boolean

NStatements |= NStatement, lambda st: [st]
NStatements |= NStatements, ';', NStatement, lambda sts, st: sts + [st]

NStatement |= VARNAME, ':=', NExpr, AssignStatement
NStatement |= (
    KW_IF, NExpr, KW_THEN, NStatement, KW_ELSE, NStatement, IfStatement
)
NStatement |= KW_WHILE, NExpr, KW_DO, NStatement, WhileStatement
NStatement |= (
    KW_FOR, VARNAME, ':=', NExpr, KW_TO, NExpr, KW_DO, NStatement, ForStatement
)
NStatement |= KW_BEGIN, NStatements, KW_END, BlockStatement
NStatement |= EmptyStatement

NExpr |= NArithmExpr
NExpr |= NArithmExpr, NCmpOp, NArithmExpr, BinOpExpr

def make_op_lambda(op):
    return lambda: op

for op in ('>', '<', '>=', '<=', '=', '<>'):
    NCmpOp |= op, make_op_lambda(op)

NArithmExpr |= NTerm
NArithmExpr |= '+', NTerm, lambda t: UnOpExpr('+', t)
NArithmExpr |= '-', NTerm, lambda t: UnOpExpr('-', t)
NArithmExpr |= NArithmExpr, NAddOp, NTerm, BinOpExpr

NAddOp |= '+', lambda: '+'
NAddOp |= '-', lambda: '-'
NAddOp |= KW_OR, lambda: 'or'

NTerm |= NFactor
NTerm |= NTerm, NMulOp, NFactor, BinOpExpr

NMulOp |= '*', lambda: '*'
NMulOp |= '/', lambda: '/'
NMulOp |= KW_DIV, lambda: 'div'
NMulOp |= KW_MOD, lambda: 'mod'
NMulOp |= KW_AND, lambda: 'and'

NFactor |= NPower
NFactor |= NPower, '**', NFactor, lambda p, f: BinOpExpr(p, '**', f)

NPower |= KW_NOT, NPower, lambda p: UnOpExpr('not', p)
NPower |= VARNAME, VariableExpr
NPower |= NConst
NPower |= '(', NExpr, ')'

NConst |= INTEGER, lambda v: ConstExpr(v, Type.Integer)
NConst |= REAL, lambda v: ConstExpr(v, Type.Real)
NConst |= KW_TRUE, lambda: ConstExpr(True, Type.Boolean)
NConst |= KW_FALSE, lambda: ConstExpr(False, Type.Boolean)
```

Особенности:

* Нечувствительность переменных к регистру обеспечивается приведением их имён
  к верхнему регистру (атрибут домена `VARNAME` вычисляется как `str.upper`).
* Нечувствительность к регистру ключевых слов обеспечивается компиляцией
  их имени с флагом игнорирования регистра.
* Там, где это возможно, в качестве семантического действия в правилах
  указывается просто имя конструктора класса соотвествующего узла. Например
  ```python
  NTerm |= NTerm, NMulOp, NFactor, BinOpExpr
  ```
  вместо
  ```python
  NTerm |= NTerm, NMulOp, NFactor, lambda t, op, f: BinOpExpr(t, op, f)
  ```
* Имена нетерминалов начинаются на префикс `N…`, это позволяет избежать
  конфликтов с одноимёнными узлами синтаксического дерева.

Парсер, как обычно, пропускает пробельные символы и обычные комментарии Паскаля:

```python
p = pe.Parser(NProgram)
assert p.is_lalr_one()

p.add_skipped_domain('\\s')
p.add_skipped_domain('(\\(\\*|\\{).*?(\\*\\)|\\})')
```

Для вывода синтаксического дерева воспользуемся библиотечным модулем `pprint`:

```python
from pprint import pprint
import sys

for filename in sys.argv[1:]:
    try:
        with open(filename) as f:
            tree = p.parse(f.read())
            pprint(tree)
    except pe.Error as e:
        print(f'Ошибка {e.pos}: {e.message}')
    except Exception as e:
        print(e)
```

Протестируем составленную программу. Рассмотрим корректный исходник
`example_good.pas`:

```pascal
var
  (* переменные *)
  x: integer;
  y: real;
  b: boolean;
begin
  { операторы }
  x := 100;
  y := 2.5;
  z := x > y;
  if z and (x / y > 7.0) then
    while x > y do
      x := x - y
  else
    x := x * y;
end
```

Парсер выдаст дерево:

```
Program(var_defs=[VarDef(name='X', type=<Type.Integer: 'INTEGER'>),
                  VarDef(name='Y', type=<Type.Real: 'REAL'>),
                  VarDef(name='B', type=<Type.Boolean: 'BOOLEAN'>)],
        statements=[AssignStatement(variable='X',
                                    expr=ConstExpr(value=100,
                                                   type=<Type.Integer: 'INTEGER'>)),
                    AssignStatement(variable='Y',
                                    expr=ConstExpr(value=2.5,
                                                   type=<Type.Real: 'REAL'>)),
                    AssignStatement(variable='Z',
                                    expr=BinOpExpr(left=VariableExpr(varname='X'),
                                                   op='>',
                                                   right=VariableExpr(varname='Y'))),
                    IfStatement(condition=BinOpExpr(left=VariableExpr(varname='Z'),
                                                    op='and',
                                                    right=BinOpExpr(left=BinOpExpr(left=VariableExpr(varname='X'),
                                                                                   op='/',
                                                                                   right=VariableExpr(varname='Y')),
                                                                    op='>',
                                                                    right=ConstExpr(value=7.0,
                                                                                    type=<Type.Real: 'REAL'>))),
                                then_branch=WhileStatement(condition=BinOpExpr(left=VariableExpr(varname='X'),
                                                                               op='>',
                                                                               right=VariableExpr(varname='Y')),
                                                           body=AssignStatement(variable='X',
                                                                                expr=BinOpExpr(left=VariableExpr(varname='X'),
                                                                                               op='-',
                                                                                               right=VariableExpr(varname='Y')))),
                                else_branch=AssignStatement(variable='X',
                                                            expr=BinOpExpr(left=VariableExpr(varname='X'),
                                                                           op='*',
                                                                           right=VariableExpr(varname='Y')))),
                    EmptyStatement()])
```

(Примечание. Выше приведён тестовый вывод для Python версии 3.10.
В предшествующих версиях `pprint` не умеет печатать data-классы с отступами —
дерево будет напечатано в одну длинную нечитаемую строчку.)

Внесём в исходный код синтаксическую ошибку и посмотрим, что получится:

```pascal
var
  (* переменные *)
  x: integer;
  y: real;
  b: boolean;
begin
  { операторы }
  x := 100;
  y := 2.5;
  z := x > y;
  if z and (x / y > 7.0) then
    while x > y do
      x := x - y
  else
    x := x * y +; { ЗДЕСЬ! }
end
```

Вывод парсера:

```
Ошибка (15, 17): Неожиданный символ ';', ожидалось VARNAME, not, false, true, '(', INTEGER, REAL
```

Пример, разобранный выше, тоже есть
в ([архиве](/static/assets/parser_edsl.tar.gz)).

### 2.3 Индивидуальный вариант

№№ВАРИАНТ№№

## 3 Задание

Выполнение лабораторной работы состоит из следующих этапов:

* Составление абстрактного синтаксиса языка.
* Составление лексической структуры и конкретного синтаксиса языка.
* Описание абстрактного синтаксического дерева при помощи классов данных.
* Описание входного языка при помощи библиотеки `parser_edsl`.
* Тестирование на примере, содержащем все синтаксические конструкции входного
  языка.

В отчёте по лабораторной работе обязательно должно присутствовать
описание синтаксиса входного языка --- как неформальное (своими
словами), так и формализованное (лексическая структура и грамматика).


## 4 Отчёт по лабораторной работе № 2.2

Отчёт выполняется в разметке Markdown по следующему шаблону:

````markdown
% Лабораторная работа № 2.2 «Абстрактные синтаксические деревья»
% №№ДАТА№№
% №№ИМЯ№№ №№ФАМИЛИЯ№№, №№ГРУППА№№

# Цель работы
‹переписываете цель работы из задания›

# Индивидуальный вариант
‹переписываете индивидуальный вариант›

# Реализация

## Абстрактный синтаксис
…

## Лексическая структура и конкретный синтаксис
…

## Программная реализация

```python
…
```

# Тестирование

## Входные данные

```
…
```

## Вывод на `stdout`

<!-- ENABLE LONG LINES -->

```
…
```

# Вывод
‹пишете, чему научились›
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

## 5 Дедлайны
* Работа сдаётся в течение недели после выдачи — 4 балла.
* Сдача через две недели — 3 балла.
* Сдача через три недели и позже — 2 балла.
