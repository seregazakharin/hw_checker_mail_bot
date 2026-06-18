Объявления типов и констант в Паскале:

В `record`’е точка с запятой *разделяет* поля и после `case` дополнительный
`end` не ставится. См. <https://bernd-oppolzer.de/PascalReport.pdf>, третья
с конца страница.

```pascal
Type
  Coords = Record x, y: INTEGER end;
Const
  MaxPoints = 100;
type
  CoordsVector = array 1..MaxPoints of Coords;

(* графический и текстовый дисплеи *)
const
  Heigh = 480;
  Width = 640;
  Lines = 24
  Columns = 80;
type
  BaseColor = (red, green, blue, highlited);
  Color = set of BaseColor;
  GraphicScreen = array 1..Heigh of array 1..Width of Color;
  TextScreen = array 1..Lines of array 1..Columns of
    record
      Symbol : CHAR;
      SymColor : Color;
      BackColor : Color
    end;

{ определения токенов }
TYPE
  Domain = (Ident, IntNumber, RealNumber);
  Token = record
    fragment : record
      start, following : record
        row, col : INTEGER
      end
    end;
    case tokType : Domain of
      Ident : (
        name : array 1..32 of CHAR
      );
      IntNumber : (
        intval : INTEGER
      );
      RealNumber : (
        realval : REAL
      )
  end;

  Year = 1900..2050;

  List = record
    value : Token;
    next : ^List
  end;
```

Ключевые слова и идентификаторы не чувствительны к регистру.

-----

Определения структур, объединений и перечислений языка Си. В инициализаторах
перечислений допустимы знаки операций `+`, `-`, `*`, `/`, `sizeof`, операндами
могут служить имена перечислимых значений и целые числа.

Числовые константы могут быть только целочисленными и десятичными.

```c++
struct Coords {
  int x, y;
};

enum Color {
  COLOR_RED = 1,
  COLOR_GREEN = 2,
  COLOR_BLUE = 4,
  COLOR_HIGHLIGHT = 8, // запятая после последнего необязательна
};

enum ScreenType {
  SCREEN_TYPE_TEXT,
  SCREEN_TYPE_GRAPHIC
} screen_type;  // ← объявили переменную

enum {
  HPIXELS = 480,
  WPIXELS = 640,
  HCHARS = 24,
  WCHARS = 80,
};

struct ScreenChar {
  char symbol;
  enum Color sym_color;
  enum Color back_color;
};

struct TextScreen {
  struct ScreenChar chars[HCHARS][WCHARS];
};

struct GrahpicScreen {
  enum Color pixels[HPIXELS][WPIXELS];
};

union Screen {
  struct TextScreen text;
  struct GraphicScreen graphic;
};

enum {
  BUFFER_SIZE = sizeof(union Screen),
  PAGE_SIZE = 4096,
  PAGES_FOR_BUFFER = (BUFFER_SIZE + PAGE_SIZE - 1) / PAGE_SIZE
};

/* допустимы и вложенные определения */
struct Token {
  struct Fragment {
    struct Pos {
      int line;
      int col;
    } starting, following;
  } fragment;

  enum { Ident, IntConst, FloatConst } type;

  union {
    char *name;
    int int_value;
    double float_value;
  } info;
};

struct List {
  struct Token value;
  struct List *next;
};
```

-----

Статически типизированный функциональный язык программирования:

```
-- Объединение двух списков
zip(xs : [int], ys : [int]) : [(int, int)] =
  if null(xs) or null(ys) then []
  else cons((car(xs), car(ys)), zip(cdr(xs), cdr(ys)));

-- Декартово произведение
cart_prod(xs : [int], ys : [int]) : [(int, int)] =
  if null(xs) then [] else append(bind(car(xs), ys), cart_prod(cdr(xs), ys));

bind(x : int, ys : [int]) : [(int, int)] =
  if null(ys) then [] else cons((x, car(ys)), bind(x, cdr(xs)));

-- Конкатенация списков пар
append(xs : [(int, int)], ys : [(int, int)]) : [(int, int)] =
  if null(xs) then ys else cons(car(xs), append(cdr(xs), ys);

-- Расплющивание вложенного списка
flat(xss : [[int]]) : [int] =
  if null(xss) then [] else append(car(xss), flat(cdr(xss)));

-- Сумма элементов списка
sum(xs : [int]) : int = if null(xs) then 0 else car(xs) + sum(cdr(xs));

-- Вычисление полинома по схеме Горнера
polynom(x : int, coefs : [int]) : int =
  if null(coefs) then 0 else polynom(x, cdr(coefs)) * x + car(coefs);

-- Вычисление полинома x³+x²+x+1
polynom1111(x : int) : int = polynom(x, [1, 1, 1, 1]);
```

Язык поддерживает целые числа, логические значения, списки и кортежи (длиной
не менее чем 2). Тип списка записывается в квадратных скобках, тип кортежа —
в круглых скобках через запятую.

Тело функции состоит из единственного выражения, которое может быть условным
выражением, двуместной арифметической операцией (знаки `*`, `+`, `/`, `-`
с обычным приоритетом и ассоциативностью), вызовы функций, литералы кортежей
(несколько выражений в круглых скобках через запятую) и литералы списков
(несколько, в том числе и ноль, выражений в квадратных скобках через запятую).

Тело функции завершается точкой с запятой.

Комментарии начинаются с двух дефисов и продолжаются до конца строки.

-----

Статически типизированный функциональный язык программирования с сопоставлением
с образцом:

```
@ Объединение двух списков
zip (*int, *int) :: *(int, int) is
  (x : xs, y : ys) = (x, y) : zip (xs, ys);
  (xs, ys) = {}
end

@ Декартово произведение
cart_prod (*int, *int) :: *(int, int) is
  (x : xs, ys) = append (bind (x, ys), cart_prod(xs, ys));
  ({}, ys) = {}
end

bind (int, *int) :: *(int, int) is
  (x, {}) = {};
  (x, y : ys) = (x, y) : bind (x, ys)
end

@ Конкатенация списков пар
append (*(int, int), *(int, int)) :: *(int, int) is
  (x : xs, ys) = x : append (xs, ys);
  ({}, ys) = ys
end

@ Расплющивание вложенного списка
flat **int :: *int is
  (x : xs) : xss = x : flat [xs : xss];
  {} : xss = flat xss;
  {} = {}
end

@ Сумма элементов списка
sum *int :: int is
  x : xs = x + sum xs;
  {} = 0
end

@ Вычисление полинома по схеме Горнера
polynom (int, *int) :: int is
  (x, {}) = 0;
  (x, coef : coefs) = polynom (x, coefs) * x + coef
end

@ Вычисление полинома x³+x²+x+1
polynom1111 int :: int is x = polynom (x, {1, 1, 1, 1}) end
```

Комментарии начинаются на знак `@`.

Все функции в рассматриваемом языке являются функциями одного аргумента. Когда
нужно вызвать функцию с несколькими аргументами, они передаются в виде кортежа.

Круглые скобки служат для создания кортежа, фигурные — для создания списка,
квадратные — для указания приоритета.

Наивысший приоритет имеет операция вызова функции. Вызов функции
правоассоциативен, т.е. выражение `x y z` трактуется как `x [y z]` (аргументом
функции `y` является `z`, аргументом функции `x` — выражение `y z`.

За вызовом функции следуют арифметические операции `*`, `/`, `+`, `-` с обычным
приоритетом (у `*` и `/` он выше, чем у `+` и `-`) и ассоциативностью (левая).

Наинизшим приоритетом обладает операция создания cons-ячейки `:`,
ассоциативность — правая (т.е. `x : y : z` трактуется как `x : [y : z]`).

Функция состоит из заголовка, в котором указывается её тип, и тела, содержащего
несколько предложений. Предложения разделяются знаком `;`.

Предложение состоит из образца и выражения, разделяемых знаком `=`. В образце,
в отличие от выражения, недопустимы арифметические операции и вызовы функций.

Тип списка описывается с помощью одноместной операции `*`, предваряющей тип,
тип кортежа — как перечисление типов элементов через запятую в круглых скобках.

-----

Функциональный язык программирования с алгебраическими типами данных

```
<< Объявления типов >>
type List: Cons Int List | Nil.
type Pair: Pair Int Int.
type PairList: PCons Pair PairList | PNil.
type ListList: XCons List ListList | XNil.

<< Объединение двух списков >>
fun (zip List List) -> PairList:

(zip [Cons x xs] [Cons x xs]) -> [PCons [Pair x y] (zip xs ys)] |
(zip xs ys) -> [PNil].

<< Декартово произведение >>
fun (cart_prod List List) -> PairList:

(cart_prod [Cons x xs] ys) -> (append (bind x ys) (cart_prod xs ys)) |
(cart_prod [Nil]) -> PNil.

fun (bind Int List) -> PairList:

(bind x [Cons y ys]) -> [PCons [Pair x y] (bind x ys)] |
(bind x [Nil]) -> [PNil].

<< Конкатенация списков пар >>

fun (append PairList PairList) -> PairList:

(append [PCons x xs] ys) -> [PCons x (append xs ys)] |
(append [PNil] ys) -> ys.

<< Расплющивание вложенного списка >>
fun (flat ListList) -> List:

(flat [XCons [Cons x xs] xss]) -> [Cons x (flat [XCons xs xss])] |
(flat [XCons [Nil] xss]) -> (flat xss) |
(flat [XNil]) -> [Nil].

<< Сумма элементов списка >>
fun (sum List) -> Int:

(sum [Cons x xs]) -> (add x (sum xs)) |
(sum [Nil]) -> 0.

<< Вычисление полинома по схеме Горнера >>
fun (polynom Int List) -> Int:

(polynom x [Nil]) -> 0 |
(polynom x [Cons coef coefs]) -> (add (mul (polynom x coefs) x) coef).

@ Вычисление полинома x³+x²+x+1
fun (polynom1111 Int) -> Int:

(polynom1111 x) -> (polynom x [Cons 1 [Cons 1 [Cons 1 [Cons 1 [Nil]]]]]).
```

Опеделения языка программирования начинаются с ключевого слова (`type` и `fun`,
соответственно), за которыми идёт заголовок (имя типа и сигнатура функции),
двоеточие и набор вариантов (альтернатив для типов и предложений для функций),
разделённых знаком вертиальной черты. Определения завершаются точкой.

Вызовы функций записываются в круглых скобках (после открывающей скобки
записывается имя функции), конструкторы данных — в квадратных скобках (после
открывающей, соответственно, имя конструктора).

Сигнатура функции записывается как вызов функции (т.е. при помощи круглых
скобок), в котором вместо аргументов записываются их типы, и тип возвращаемого
значения, между которыми записывается знак `->`.

Предложение записывается как образец и выражение, разделённые знаком `->`.
Образец записывается как вызов функции (т.е. при помощи круглых скобок),
на месте аргументов находятся их образцы.

-----

Диалект Бейсика

```basic
' Суммирование элементов массива
Function SumArray#(Values#())
  SumArray# = 0
  For i% = 1 To Len%(Values#)
    SumArray# = SumArray# + Values#(i%)
  Next i%
End Function

' Вычисление многочлена по схеме Горнера
Function Polynom!(x!, coefs!())
  Polynom! = 0
  For i% = 1 to Len%(coefs!)
    Polynom! = Polynom! * x! + coefs!(i%)
  Next i%
End Function

' Вычисление многочлена x³ + x² + x + 1
Function Polynom1111!(x!)
  Dim coefs!(4)

  For i% = 1 To 4
    coefs!(i%) = 1
  Next i%

  Polynom1111! = Polynom!(x!, coefs!)
End Function

' Инициализация массива числами Фибоначчи
Sub Fibonacci(res&())
  n% = Len%(res&)

  If n% >= 1 Then
    res&(1) = 1
  End If

  If n% >= 2 Then
    res&(2) = 1
  End If

  i% = 3
  Do While i% <= n%
    res&(i%) = res&(i% - 1) + res&(i% - 2)
    i% = i% + 1
  Loop
End Sub

' Склеивание элементов массива через разделитель: Join$(", ", words)
Function Join$(sep$, items$())
  If Len(items$) >= 1 Then
    Join$ = items$[1]
  Else
    Join$ = ""
  End If

  For i% = 2 To Len%(items$)
    Join$ = Join$ + sep$ + items$(i%)
  Next i%
End Function
```

Комментарии начинаются с апострофа `'` и продолжаются до конца строки.

Идентификаторы и ключевые слова не чувствительны к регистру.

В имени каждой переменной и каждой функции указывается её тип (`%` — целое,
`&` — длинное целое, `!` — вещественное одинарной точности, `#` — вещественное
двойной точности, `$` — строка).

Внутри функции неявно объявляется переменная с тем же именем, что и имя самой
функции — её значение является возвращаемым значением функции.

И индексация массивов, и вызов функции записываются при помощи круглых скобок —
отличить одно от другого на этапе синтаксического анализа невозможно, поэтому
в дереве они различаться не должны.

Цикл с условием может быть записан пятью способами:

```basic
Do While …      Do Until …      Do            Do                Do
  …               …               …             …                 …
Loop            Loop            Loop While …  Loop Until …      Loop
```

Первые две формы — циклы с предусловием (положительным и отрицательным), две
другие — с постусловием и, наконец, пятая — бесконечный цикл.

-----

Подмножество Си:

```c++
// Суммирование элементов массива
int sum(int *values, int n) {
  int res = 0, i;

  for (i = 0; i < n; ++i) {
    res += *(values + i);
  }

  return res;
}

/* Вычисление многочлена по схеме Горнера */
double polynom(double x, double *coefs, int n) {
  double res = 0;
  int i;

  for (i = 0; i < n; i++) {
    res *= x;
    res += coefs[i];
  }

  return res;
}

/* Вычисление многочлена x³ + x² + x + 1 */
double polynom1111(int x) {
  double coefs[4];
  int i = 0;

  while (i < 4) *(coefs + i++) /* Побочный эффект! */ = 1.0;

  return polynom(x, coefs, 4);
}

// Вычисление числа Фибоначчи
int fib(int n) {
  return n < 1 ? 0 : n == 1 ? 0 : fib(n - 1) + fib(n - 2);
}
```

Допустимые операции: `++`, `--` (и префиксные, и постфиксные), `*`
(разыменование указателя, префиксная), арифметические операции `+`, `-`, `*`,
`/`, операции присваивания `=`, `+=`, `-=`, `*=`, `/=`, тернарная операция `?:`.

Тернарная операция правоассоциативная, т.е. выражение `a ? b : c ? d : e`
означает `a ? b : (c ? d : e)` ✔, а не `(a ? b : c) ? d : e` ❌.

Можно объявлять переменные, массивы, указатели, массивы указателей
(`int *x[10];`), указатели на массивы (`int (*x)[10]);`), многомерные массивы
(`double matrix[100][100];`) и т.д.

Для простоты можно считать, что ветка `else` в `if` всегда обязательна.

-----

Подмножество Оберона

```
TYPE
  Point = RECORD
    x, y : REAL;
  END;
  Shape = RECORD
    center : Point;
    color : INTEGER;
    next : POINTER TO Shape;
  END;
  Circle = RECORD(Shape)
    radius : REAL;
  END;
  Rectangle = RECORD(Shape)
    width, height : REAL;
  END;

VAR
  p1, p2 : Point;
  s : Shape;
  c : Circle;
  r : Rectangle;
  ps : POINTER TO Shape;
  pc : POINTER TO Circle;
  pr : POINTER TO Rectangle;
BEGIN
  p1.x := 10;
  p1.y := 3.5;
  s.center := p1;
  s.color := 100500;
  c := s;
  c.radius := 7;
  r.center.x := 5.2;
  r.center.y := 2.5;
  r.color := 500100;
  r.width := 4.5;
  r.heigh := 5.4;
  c := r;
  NEW(pr);
  pr^ := r;
  ps := pr;
  NEW(pc);
  pc^ := c;
  ps.next := pc;

  (* комментарий *)
  WHILE p1.x * p1.y < 77777 DO
    p1.x := p1.x * 1.5;
    p1.y := p1.y * 2.5;
  END;

  IF p1.x > pc.radius THEN
    p2 := p1;
    p1 := pc.center;
  ELSE
    p2 := pr.center;
  END;
END.
```

Комментарии записываются как `(* … *)`. Идентификаторы учитывают регистр,
ключевые слова всегда пишутся большими буквами.

Приоритет операций:

* Наивысший приоритет имеют обращения к полям.
* `NOT`
* `*`, `/`, `AND`, `DIV`, `MOD`
* `+`, `-`, `OR`
* `<`, `>`, `<=`, `>=`, `#`, `=` — неассоциативны.

-----

Подмножество Рефала-5

```
/* Декартово произведение */
CartProd {
  (t.X e.X) (e.Y) = <CartProd-Bind t.X e.Y> <CartProd (e.X) (e.Y)>;
  (/* пусто */) (e.Y) = /* пусто */;
}

CartProd-Bind {
  t.X t.Y e.Y = (t.X t.Y) <CartProd-Bind t.X e.Y>;
  t.X /* пусто */ = /* пусто */;
}

/*
  Прибавление 1 к строковой записи числа:
  123 → 124, 99 → 100, 007 → 008
*/
Inc {
  e.Prefix s.Last, '0123456789' : e.1 s.Last s.Next e.2 = e.Prefix s.Next;
  e.Prefix '9' = <Inc e.Prefix> '0';
  /* пусто */ = '1';
}

/* Функция возвращает уникальные идентификаторы с заданным префиксом */
NextId {
  e.prefix
    , <Dg counter>
    : {
        s.n = e.prefix <Symb s.n> <Br counter '=' <Add 1 s.n>>;
        /* пусто */ = <Br counter '=' 0> <NextId e.prefix>;
      };
}
```

Выражения в языке Рефал составляются из строк в кавычках (одинарных или двойных,
в контексте лабораторной работы разница между ними не важна), целых десятичных
чисел, идентификаторов, переменных, круглых скобок `( … )` и угловых
скобок `< … >`.

В строках допустимы обычные escape-последовательности языка Си: `\n`, `\t`,
`\'`, `\"`, `\\`, `\xHH`.

Идентификаторы начинаются с латинской буквы и состоят из латинских букв, цифр,
знаков прочерка `_` и дефиса `-`.

Допустимыми именами функций могут быть любые идентификаторы.

Угловые скобки используются для записи вызова функции, поэтому всегда справа
от `<` должен располагаться идентификатор. В принципе, допустимо `<Func`
рассматривать как цельную лексему.

Имя переменной состоит из индикатора типа (буква `s`, `t` или `e`) и индекса,
разделённых знаком `.`. Индекс может быть либо идентификатором, либо целым
числом (корректные имена переменных: `s.X1`, `t.a-b`, ошибочные имена переменных:
`s.1X`, `e._2`, `t.-a-`).

Скобки в выражениях должны быть согласованны, т.е. выражение вида `<F (A> B)`
недопустимо.

Определение функции состоит из имени и тела функции. Тело функции записывается
как перечисление предложений, заключённое в фигурные скобки.

Предложение состоит из левой и правой части и заканчивается на точку с запятой.

Выражение, не содержащее вызовов функций, называется образцовым. Выражение
общего вида называется результатным.

Левая часть состоит из образца, к которому приписано ноль или более условий.
Условия отделяются от образца запятой и состоят из пары результатного
и образцового выражений. Если обозначать `P` — образцовое выражение, `R` —
результатное, то допустимые левые части будут иметь вид

* `P`,
* `P, R : P`,
* `P, R : P, R : P` и т.д.

Правая часть может иметь два вида:

* `= R` — возврат значения,
* `, R { S; … }` — так называемый «блок» — вызов безымянной функции.
