```
# объявления
non-terminal E, E1, T, T1, F;
terminal '+', '*', '(', ')', n;

# правила грамматики
E  ::= T E1;
E1 ::= '+' T E1 | epsilon;
T  ::= F T1;
T1 ::= '*' F T1 | epsilon;
F  ::= n | '(' E ')';

axiom E;
```

-----

```
$AXIOM E
$NTERM E' T T' F
$TERM  "+"  "*"  "("  ")"  "n"

* правила грамматики
$RULE  E  = T E'
$RULE  E' = "+" T E'
            $EPS
$RULE  T  = F T'
$RULE  T' = "*" F T'
            $EPS
$RULE  F  = "n"
            "(" E ")"
```

-----

```
; только правила грамматики

(F)  = n | \( (E) \).
(T)  = (F) (T1).
(T1) = * (F) (T1) | .
(axiom E) = (T) (E1).
(E1) = + (T) (E1) | .
```

-----

```
/* аксиома помечена звёздочкой */
  F  ("n") ("(" E ")")
  T  (F T')
  T' ("*" F T') ()
* E  (T E')
  E' ("+" T E') ()
```

-----

```
tokens <plus sign>, <star>, <n>.
<E>   is <T> <E 1>.
<E 1> is <plus sign> <T> <E 1>.
<E 1> is .
<T>   is <F> <T 1>.
<T 1> is <star> <F> <T 1>.
<T 1> is .
<F>   is <n>.
tokens <left paren>, <right paren>.
<F>   is <left paren> <E> <right paren>.
<!-- аксиома -->
start <E>.
```

-----

```
-- аксиома заключена
-- в фигурные скобки
T, T', { E }, E', F
[ E  : T E' ]
[ E' : "+" T E' : @ ]
[ T  : F T' ]
[ T' : "*" F T' : @ ]
[ F  : "n" : "(" E ")" ]
```

-----

```
' аксиома
<axiom <E>>
' правила грамматики
<E    <T E'>>
<E'   <+ T E'> <>>
<T    <F T'>>
<T'   <* F T'> <>>
<F    <n> <( E )>>
```

-----

```
# ключевые слова
# начинаются с кавычки

F  -> "n" 'or "(" E ")" 'end
T  -> F T1 'end
T1 -> "*" F T1 'or 'epsilon 'end
'axiom E  -> T E1 'end
E1 -> "+" T E1 'or 'epsilon 'end
```
