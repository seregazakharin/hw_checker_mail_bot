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

#### Семантический анализ

Проверки:

* Используемые идентификаторы должны быть определены выше по тексту.
* Имена констант и типов находятся в общей области видимости и не должны
  повторяться. Перечислимые типы тоже определяют константы.
* В записях не могут встречаться одноимённые поля.

Результат:

* Программа должна выводить на экран значения всех констант (значения
  констант перечислений нумеруются с нуля).
* Для каждого типа должен вычисляться его объём. Считаем, что размеры
  целых чисел и перечислимых типов — 2 байта, вещественных чисел — 4 байта,
  размер указателя — 4 байта, размер множества определяется как количество
  байт, требуемых для его представления (каждый элемент множества — бит),
  размер case-части записи определяется как размер поля тега + размер
  наибольшего варианта.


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

#### Семантический анализ

Проверки:

* Используемые идентификаторы должны быть определены выше по тексту.
* Теги структур, теги перечислений и теги объединений не должны повторяться.
* `enum`’ы определяют глобальные константы, они тоже не должны повторяться.
* В структурах и объединениях не могут встречаться одноимённые поля.

Результат:

* Программа должна выводить на экран значения всех констант.
* Для каждого типа должен вычисляться его объём. Считаем, что размеры
  целых чисел и перечислимых типов — 4 байта, вещественных чисел — 8 байт,
  размер указателя 4 байта. Считаем, что выравнивание не используется.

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

#### Семантические проверки:

* В программе не должно быть одноимённых функций.
* У функции не должно быть одноимённых параметров.
* Поддерживаются только следующие встроенные типы: `int`, `bool`, списки
  и кортежи (длиной не меньше 2).
* В вызовах функций, определённых пользователем, типы формальных и фактических
  аргументов должны совпадать.
* Функция `car` принимает аргумент типа `[T]` и возвращает значение типа `T`.
* Функция `cdr` принимает аргумент типа `[T]` и возвращает значение типа `[T]`.
* Функция `null` принимает аргумент типа `[T]` и возвращает значение типа
  `bool`.
* В условной операции типом условия может быть только `bool`, типы выражений
  в обеих ветвях должны совпадать.
* Не существует неявных приведений типа.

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

#### Семантический анализ

* В программе не может быть двух функций с одинаковыми именами.
* В образцах не может быть одноимённых переменных.
* Образец и правая часть должны соответствовать заявленному типу.
* Тип формального и фактического параметров в вызовах функций совпадает.
* Если тип выражения `x` — `T`, а тип `xs` — `*T`, то тип `x : xs` — `*T`.
* Если выражения `x1`, `x2`, …, `xN` имеют тип `T`, то тип `{x1, x2, …, xN}` —
  `*T`.
* Выражение `{}` имеет тип «список элементов произвольного типа».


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

#### Семантический анализ

* В программе не может быть определено двух типов с одинаковыми именами.
* В программе не может быть определено двух конструкторов с одинаковыми именами.
* В программе не может быть определено двух функций с одинаковыми именами.
* Имя функции в заголовке и альтернативах должно быть одним и тем же.
* Число и типы аргументов в сигнатуре функции должно совпадать с числом
  и типами аргументов в каждом из образцов.
* В образцах не может быть одноимённых переменных.
* Образец и правая часть должны соответствовать заявленному типу.
* Тип формального и фактического параметров в вызовах функций совпадает.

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

#### Семантический анализ

* В программе не может быть двух функций с одинаковыми именами
* Операции `+`, `-`, `/`, `*` могут применяться к аргументам числовых типов.
  Если операнды имеют равный тип, то результатом операции будет больший из них.
  Типы по возрастанию: целое короткое целое, длинное целое, вещественное
  одинарной точности, вещественное двойной точности.
* Операция `+` применима также и к строкам, результат, очевидно, строка.
* Значение числового типа можно присваивать переменной или передавать
  в качестве параметра того же или большего типа (т.е. присваивание вида
  `x% = y!` является ошибкой).
* Значение строкового типа можно присваивать переменной или передавать
  в качестве параметра только строкового типа.
* Индексами массивов могут быть только целочисленные значения.
* Переменной цикла `For` может быть только целочисленная.
* Массивы инициализируются оператором `Dim`. Размер массива может задаваться
  только целочисленным значением.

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

#### Семантический анализ

* Поддерживаемые типы данных: `int`, `double`, указатели и массивы.
* Правила проверки типов — стандартные для языка Си.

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

#### Семантический анализ

* Синтаксис `RECORD(‹предок›)` означает объектно-ориентированное наследование.
* Можно присваивать одну структуру другой структуре, если они имеют общего
  предка (прямо или косвенно).
* Можно присваивать указатель на производную структуру указателю на базовую
  структуру.
* Правила проверки типов в арифметических и логических выражениях те же,
  что и в Паскале.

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

#### Семантический анализ

Проверки:

* В программе не может быть двух одноимённых функций.
* Вызываемая функция должна быть либо определена в программе, либо быть
  встроенной (в примере выше это `Br` и `Dg`, полный список см. в руководстве
  по Рефалу-5).
* К переменным можно обращаться, если они определены ранее в предложении
  (например, в образце условия).

Результат:

Прогонка Рефала в общем случае сложна, т.к. требует сопоставления
параметризованного выражения с образцом общего вида. А это приводит
к решению уравнений в словах и прочим сложностям.

На практике можно выбрать достаточно выразительное подмножество — подмножество
т.н. *ограниченного Рефала*, в котором образцы являются т.н. L-образцами.

**L-образцы** не могут содержать повторных t- и e-переменных и не могут
содержать более одной e-переменной на одном скобочном уровне. Следующие образцы
**не явяются** L-образцами:

* `t.X e.Y t.X` — повторная t-переменная,
* `t.X (e.Y A e.Z)` — две e-переменные на одном уровне,
* `e.1 (e.2) e.3` — две e-переменные на одном ровне.

А эти принадлежат: `(e.1) e.2 (e.3)`, `s.X e.Y s.X`, `t.X (e.Y A) e.Z`.

Задача состоит в том, чтобы распечатать список функций, принадлежащих
подмножеству ограниченного Рефала. Функция принадлежит подмножеству, если
все образцы в ней являются образцами ограниченного Рефала (включая образцы
в условиях и блоках).

Заметим, что переменная может быть повторной в двух случаях:

* Переменная непосредственно встречается в образце более одного раза.
* Одна из переменных образца ранее встречалась в этом же предложении.

В следующем примере переменная `e.X` в образце условия — повторная, а значит
функция `As` не является функцией ограниченного Рефала:

```
As {
  e.X, A e.X : e.X A = True;
  e.Y = False;
}
```

**TL;DR** Чтобы проверить, что функция является функцией ограниченного Рефала,
нужно перебрать в ней все образцы и проверить для каждого из них:

* на верхнем уровне образца и в каждом скобочном терме не более одной
  e-переменной,
* в образцах e- и t-переменные не встречаются дважды,
* e- и t-переменные, которые встречаются в этом образце, не встречались
  в предшествующих образцах предложения.
