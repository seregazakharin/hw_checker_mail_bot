---
title: "Домашнее задание № 3: Использование методов многомерной оптимизации для обучения нейронной сети"
author: "Каганов Ю.Т."
date: 9 октября 2024 г.
toc: true
---

## Цель работы

1.  Изучение алгоритмов многомерного поиска 1-го и 2-го порядка.
2.  Разработка программ реализации алгоритмов многомерного поиска 1-го
    и 2-го порядка.
3.  Вычисление экстремумов функции.

## Методические указания

### 4.2.1. Метод наискорейшего градиентного спуска

#### Стратегия поиска

Стратегия решения задачи состоит в построении последовательности точек
![](static/assets/tins-hw3/image1.svg){width="1.1583333333333334in"
height="0.23333333333333334in"} таких, что
![](static/assets/tins-hw3/image2.svg){width="1.8666666666666667in" height="0.225in"}.
Точки последовательности
![](static/assets/tins-hw3/image3.svg){width="0.3333333333333333in"
height="0.23333333333333334in"} вычисляются по правилу
![](static/assets/tins-hw3/image4.svg){width="1.5416666666666667in" height="0.225in"},
где точка ![](static/assets/tins-hw3/image5.svg){width="0.24166666666666667in"
height="0.20833333333333334in"} задается пользователем; величина шага
![](static/assets/tins-hw3/image6.svg){width="0.25833333333333336in"
height="0.20833333333333334in"} определяется для каждого значения
![](static/assets/tins-hw3/image7.svg){width="0.18333333333333332in"
height="0.18333333333333332in"} из условия:

![](static/assets/tins-hw3/image8.svg){width="2.3583333333333334in"
height="0.4166666666666667in"}.

Решение задачи ![](static/assets/tins-hw3/image9.svg){width="1.85in" height="0.225in"},
где ![](static/assets/tins-hw3/image10.svg){width="1.0666666666666667in"
height="0.225in"}, может осуществляться с использованием необходимого
условия минимума ![](static/assets/tins-hw3/image11.svg){width="0.85in"
height="0.4583333333333333in"} с последующей проверкой достаточного
условия минимума ![](static/assets/tins-hw3/image12.svg){width="0.9083333333333333in"
height="0.4583333333333333in"}. Такой путь может быть использован либо
при простой минимизирующей функции ![](static/assets/tins-hw3/image13.svg){width="0.5in"
height="0.225in"}, либо при аппроксимации достаточно сложной функции
![](static/assets/tins-hw3/image14.svg){width="1.9333333333333333in"
height="0.2833333333333333in"} полиномом
![](static/assets/tins-hw3/image15.svg){width="0.525in" height="0.225in"} (как правило,
второй или третьей степени), и тогда условие
![](static/assets/tins-hw3/image11.svg){width="0.85in" height="0.4583333333333333in"}
замещается условием ![](static/assets/tins-hw3/image16.svg){width="0.8583333333333333in"
height="0.4583333333333333in"}, а условие
![](static/assets/tins-hw3/image12.svg){width="0.9083333333333333in"
height="0.4583333333333333in"} - условием
![](static/assets/tins-hw3/image17.svg){width="0.925in" height="0.4583333333333333in"}.

Другой путь решения задачи ![](static/assets/tins-hw3/image9.svg){width="1.85in"
height="0.225in"} связан с использованием численных методов, когда
ищется ![](static/assets/tins-hw3/image18.svg){width="2.783333333333333in"
height="0.375in"}, т.е. с использованием методов одномерного поиска.
Границы интервала ![](static/assets/tins-hw3/image19.svg){width="0.43333333333333335in"
height="0.2in"} задаются пользователем. При этом степень близости
найденного значения ![](static/assets/tins-hw3/image6.svg){width="0.25833333333333336in"
height="0.20833333333333334in"} к оптимальному значению
![](static/assets/tins-hw3/image20.svg){width="0.31666666666666665in"
height="0.20833333333333334in"}, удовлетворяющему условиям
![](static/assets/tins-hw3/image11.svg){width="0.85in" height="0.4583333333333333in"} и
![](static/assets/tins-hw3/image12.svg){width="0.9083333333333333in"
height="0.4583333333333333in"}, зависит от задания интервала
![](static/assets/tins-hw3/image19.svg){width="0.43333333333333335in" height="0.2in"} и
точности методов одномерной минимизации.

Построение последовательности
![](static/assets/tins-hw3/image1.svg){width="1.1583333333333334in"
height="0.23333333333333334in"} заканчивается в точке
![](static/assets/tins-hw3/image21.svg){width="0.25in" height="0.20833333333333334in"},
для которой ![](static/assets/tins-hw3/image22.svg){width="1.05in" height="0.25in"}, где
![](static/assets/tins-hw3/image23.svg){width="0.43333333333333335in" height="0.225in"} -
заданное число, или если
![](static/assets/tins-hw3/image24.svg){width="0.49166666666666664in"
height="0.18333333333333332in"},
![](static/assets/tins-hw3/image25.svg){width="0.25833333333333336in"
height="0.18333333333333332in"} - предельное число итераций, или при
двукратном одновременном выполнении неравенств
![](static/assets/tins-hw3/image26.svg){width="2.525in" height="0.25in"}, где
![](static/assets/tins-hw3/image27.svg){width="0.23333333333333334in" height="0.225in"} -
малое положительное число. Вопрос о том, может ли точка
![](static/assets/tins-hw3/image21.svg){width="0.25in" height="0.20833333333333334in"}
рассматриваться как найденное приближение искомой точки локального
минимума ![](static/assets/tins-hw3/image28.svg){width="0.23333333333333334in"
height="0.19166666666666668in"}, решается путем дополнительного
исследования.

#### Алгоритм

* **Ш.1.** Задать ![](static/assets/tins-hw3/image29.svg){width="1.1666666666666667in"
height="0.25in"}, предельное число итераций
![](static/assets/tins-hw3/image25.svg){width="0.25833333333333336in"
height="0.18333333333333332in"}. Найти градиент функции в начальной
точке ![](static/assets/tins-hw3/image30.svg){width="2.325in"
height="0.5333333333333333in"}.

* **Ш.2.** Положить ![](static/assets/tins-hw3/image31.svg){width="0.4083333333333333in"
height="0.18333333333333332in"}.

* **Ш.3.** Вычислить ![](static/assets/tins-hw3/image32.svg){width="0.65in"
height="0.225in"}.

* **Ш.4.** Проверить выполнение критерия окончания
![](static/assets/tins-hw3/image33.svg){width="0.9916666666666667in" height="0.225in"}:

  - ![](static/assets/tins-hw3/image34.svg){width="0.25in" height="0.2in"} если неравенство
выполнено, то ![](static/assets/tins-hw3/image35.svg){width="0.525in"
height="0.20833333333333334in"} ;

  - ![](static/assets/tins-hw3/image36.svg){width="0.25in" height="0.2in"} если нет, то
перейти на Ш.6.

* **Ш.5.** Проверить выполнение неравенства
![](static/assets/tins-hw3/image24.svg){width="0.49166666666666664in"
height="0.18333333333333332in"}:

  - ![](static/assets/tins-hw3/image34.svg){width="0.25in" height="0.2in"} если неравенство
выполнено, то ![](static/assets/tins-hw3/image35.svg){width="0.525in"
height="0.20833333333333334in"};

  - ![](static/assets/tins-hw3/image36.svg){width="0.25in" height="0.2in"} если нет, то
перейти на Ш.6.

* **Ш.6.** Вычислить величину шага ![](static/assets/tins-hw3/image9.svg){width="1.85in"
height="0.225in"}, где
![](static/assets/tins-hw3/image10.svg){width="1.0666666666666667in" height="0.225in"}.

* **Ш.7.** Вычислить ![](static/assets/tins-hw3/image4.svg){width="1.5416666666666667in"
height="0.225in"}.

* **Ш.8.** Проверить выполнение условий:
![](static/assets/tins-hw3/image26.svg){width="2.525in" height="0.25in"}:

  - ![](static/assets/tins-hw3/image34.svg){width="0.25in" height="0.2in"} если оба условия
выполнены при текущем значении
![](static/assets/tins-hw3/image7.svg){width="0.18333333333333332in"
height="0.18333333333333332in"} и
![](static/assets/tins-hw3/image37.svg){width="0.6333333333333333in"
height="0.18333333333333332in"}, то
![](static/assets/tins-hw3/image38.svg){width="0.6583333333333333in"
height="0.20833333333333334in"}; расчет окончен;

  - ![](static/assets/tins-hw3/image36.svg){width="0.25in" height="0.2in"} если хотя бы одно
из условий не выполнено, то положить
![](static/assets/tins-hw3/image39.svg){width="0.6083333333333333in"
height="0.18333333333333332in"} и перейти на Ш.3.

#### Замечание 3.2

Метод наискорейшего спуска гарантирует сходимость последовательности
![](static/assets/tins-hw3/image3.svg){width="0.3333333333333333in"
height="0.23333333333333334in"} к точке минимума для сильно выпуклых
функций.

### 4.2.2. Метод Флетчера-Ривза и Полака-Рибьера

#### Постановка задачи

Требуется найти безусловный минимум функции
![](static/assets/tins-hw3/image40.svg){width="0.4166666666666667in" height="0.2in"}
многих переменных, т,е. найти такую точку
![](static/assets/tins-hw3/image41.svg){width="0.5416666666666666in"
height="0.20833333333333334in"} , что
![](static/assets/tins-hw3/image42.svg){width="1.2083333333333333in"
height="0.3416666666666667in"}на множестве допустимых решений
![](static/assets/tins-hw3/image43.svg){width="0.5333333333333333in"
height="0.20833333333333334in"}. При этом предполагается использование
методов одномерного поиска
![](static/assets/tins-hw3/image44.svg){width="1.8833333333333333in"
height="0.35833333333333334in"}для определения величины шага в
направлении поиска ![](static/assets/tins-hw3/image45.svg){width="0.25in"
height="0.20833333333333334in"}.

#### Стратегия поиска

Стратегия метода Флетчера-Ривза (FR) состоит в построении
последовательности точек ![](static/assets/tins-hw3/image46.svg){width="1.1in"
height="0.23333333333333334in"}, таких, что
![](static/assets/tins-hw3/image2.svg){width="1.8666666666666667in" height="0.225in"}.
Точки последовательности
![](static/assets/tins-hw3/image3.svg){width="0.3333333333333333in"
height="0.23333333333333334in"} вычисляются по правилу:

![](static/assets/tins-hw3/image47.svg){width="1.95in" height="0.20833333333333334in"}
(4.1.1.)

![](static/assets/tins-hw3/image48.svg){width="1.9in" height="0.225in"} (4.1.2.)

![](static/assets/tins-hw3/image49.svg){width="1.1333333333333333in" height="0.225in"}
(4.1.3.)

![](static/assets/tins-hw3/image50.svg){width="1.4916666666666667in"
height="0.4666666666666667in"}. (4.1.4.)

Точка ![](static/assets/tins-hw3/image5.svg){width="0.24166666666666667in"
height="0.20833333333333334in"} задается пользователем, величина шага
![](static/assets/tins-hw3/image20.svg){width="0.31666666666666665in"
height="0.20833333333333334in"} определяется для каждого значения
![](static/assets/tins-hw3/image7.svg){width="0.18333333333333332in"
height="0.18333333333333332in"} из условия
![](static/assets/tins-hw3/image51.svg){width="1.8833333333333333in"
height="0.35833333333333334in"}. Решение задачи одномерной минимизации
может осуществляться либо из условия
![](static/assets/tins-hw3/image52.svg){width="1.75in" height="0.5166666666666667in"},
либо численно, с использованием методов одномерной минимизации, когда
решается задача:

![](static/assets/tins-hw3/image53.svg){width="1.1083333333333334in"
height="0.36666666666666664in"}. (4.1.5.)

При численном решении задачи определения величины шага степень близости
найденного значения ![](static/assets/tins-hw3/image6.svg){width="0.25833333333333336in"
height="0.20833333333333334in"} к оптимальному значению
![](static/assets/tins-hw3/image20.svg){width="0.31666666666666665in"
height="0.20833333333333334in"}, удовлетворяющему условиям
![](static/assets/tins-hw3/image52.svg){width="1.75in" height="0.5166666666666667in"},
зависит от задания интервала
![](static/assets/tins-hw3/image54.svg){width="0.48333333333333334in"
height="0.19166666666666668in"} и точности одномерной минимизации.

Вычисление величины ![](static/assets/tins-hw3/image55.svg){width="0.425in"
height="0.20833333333333334in"} по формуле (4.1.4.) обеспечивает для
квадратичной формы ![](static/assets/tins-hw3/image56.svg){width="1.4583333333333333in"
height="0.475in"} построение последовательности
![](static/assets/tins-hw3/image57.svg){width="0.24166666666666667in"
height="0.18333333333333332in"}-сопряженных направлений
![](static/assets/tins-hw3/image58.svg){width="1.1833333333333333in"
height="0.20833333333333334in"}, для которых
![](static/assets/tins-hw3/image59.svg){width="2.525in" height="0.21666666666666667in"}.
При этом в точках последовательности
![](static/assets/tins-hw3/image3.svg){width="0.3333333333333333in"
height="0.23333333333333334in"} градиенты функции
![](static/assets/tins-hw3/image40.svg){width="0.4166666666666667in" height="0.2in"}
взаимно перпендикулярны, т.е. ![](static/assets/tins-hw3/image60.svg){width="2.5in"
height="0.23333333333333334in"}.

Для квадратичных функций
![](static/assets/tins-hw3/image40.svg){width="0.4166666666666667in" height="0.2in"} с
матрицей ![](static/assets/tins-hw3/image61.svg){width="0.44166666666666665in"
height="0.18333333333333332in"} метод Флетчера-Ривза является конечным и
сходится за число шагов, не превышающее
![](static/assets/tins-hw3/image62.svg){width="0.18333333333333332in"
height="0.18333333333333332in"}- размерность
![](static/assets/tins-hw3/image63.svg){width="0.18333333333333332in"
height="0.18333333333333332in"} вектора переменных.

При минимизации неквадратичных функций метод не является конечным, при
этом следует отметить, что погрешность в решении задачи (4.1.5.)
приводит к нарушению не только перепендикулярности градиентов, но и
![](static/assets/tins-hw3/image57.svg){width="0.24166666666666667in"
height="0.18333333333333332in"}-сопряженности направлений. Для
неквадратичных функций, как правило, используется алгоритм
Полака-Рибьеры, когда в формулах (4.1.1. -- 4.1.3.) величина
![](static/assets/tins-hw3/image55.svg){width="0.425in" height="0.20833333333333334in"}
вычисляется следующим образом:

* **Флетчер-Ривз:** ![](static/assets/tins-hw3/image64.svg){width="2.2333333333333334in"
height="0.925in"},

* **Полак-Рибьер:** ![](static/assets/tins-hw3/image65.svg){width="2.9833333333333334in"
height="0.9in"}

где ![](static/assets/tins-hw3/image66.svg){width="1.1416666666666666in"
height="0.20833333333333334in"}. В отличие от алгоритма Флетчера-Ривза
алгоритм Полака-Рибьера предусматривает использование итерации
наискорейшего спуска через каждые
![](static/assets/tins-hw3/image62.svg){width="0.18333333333333332in"
height="0.18333333333333332in"} шагов. Построение последовательности
![](static/assets/tins-hw3/image3.svg){width="0.3333333333333333in"
height="0.23333333333333334in"} заканчивается в точке, для которой
![](static/assets/tins-hw3/image67.svg){width="1.05in" height="0.25in"}, где
![](static/assets/tins-hw3/image23.svg){width="0.43333333333333335in" height="0.225in"} -
заданное число, или при
![](static/assets/tins-hw3/image68.svg){width="0.7666666666666667in"
height="0.18333333333333332in"} - предельное число итераций, или при
двукратном одновременном выполнении двух неравенств
![](static/assets/tins-hw3/image69.svg){width="2.6in" height="0.25in"} где
![](static/assets/tins-hw3/image70.svg){width="0.4583333333333333in" height="0.225in"} -
малые положительные числа. Вопрос о том, может ли точка
![](static/assets/tins-hw3/image21.svg){width="0.25in" height="0.20833333333333334in"}
рассматриваться как найденное приближение искомой точки минимума,
решается путем проведения дополнительного исследования.

#### Алгоритм

* **Ш.1.** Задать ![](static/assets/tins-hw3/image71.svg){width="1.2666666666666666in"
height="0.25in"} - предельное число итераций. Вычислить градиент
![](static/assets/tins-hw3/image72.svg){width="0.65in" height="0.225in"}.

* **Ш.2.** Положить ![](static/assets/tins-hw3/image73.svg){width="0.4666666666666667in"
height="0.18333333333333332in"}

* **Ш.3.** Вычислить ![](static/assets/tins-hw3/image74.svg){width="0.7083333333333334in"
height="0.225in"}

* **Ш.4.** Проверить выполнение критерия окончания
![](static/assets/tins-hw3/image75.svg){width="1.1166666666666667in" height="0.25in"}

  - ![](static/assets/tins-hw3/image34.svg){width="0.25in" height="0.2in"} если критерий
выполнен, ![](static/assets/tins-hw3/image76.svg){width="0.5833333333333334in"
height="0.20833333333333334in"} расчет заканчивается;

  - ![](static/assets/tins-hw3/image36.svg){width="0.25in" height="0.2in"} если нет, то
перейти на Ш.5.

* **Ш.5.** Проверить условие ![](static/assets/tins-hw3/image77.svg){width="0.55in"
height="0.18333333333333332in"}

  - ![](static/assets/tins-hw3/image34.svg){width="0.25in" height="0.2in"} если неравенство
выполняется, то расчет окончен и
![](static/assets/tins-hw3/image78.svg){width="0.5916666666666667in"
height="0.20833333333333334in"}

  - ![](static/assets/tins-hw3/image36.svg){width="0.25in" height="0.2in"} если нет, то при
![](static/assets/tins-hw3/image31.svg){width="0.4083333333333333in"
height="0.18333333333333332in"} перейти на Ш.6., а при
![](static/assets/tins-hw3/image79.svg){width="0.4083333333333333in"
height="0.18333333333333332in"} перейти на Ш.7.

* **Ш.6.** Определить ![](static/assets/tins-hw3/image80.svg){width="1.125in"
height="0.225in"}

* **Ш.7.** Определить

  - **Флетчер-Ривз:**![](static/assets/tins-hw3/image50.svg){width="1.4916666666666667in"
height="0.6416666666666667in"}, или

  - **Полак-Рибьер:**![](static/assets/tins-hw3/image81.svg){width="3.308333333333333in"
height="0.9916666666666667in"}

* **Ш.8.** Определить ![](static/assets/tins-hw3/image82.svg){width="1.8833333333333333in"
height="0.225in"}

* **Ш.9.** Найти ![](static/assets/tins-hw3/image20.svg){width="0.31666666666666665in"
height="0.20833333333333334in"} из условия
![](static/assets/tins-hw3/image44.svg){width="2.066666666666667in"
height="0.2833333333333333in"}.

* **Ш.10.** Вычислить ![](static/assets/tins-hw3/image83.svg){width="1.2083333333333333in"
height="0.20833333333333334in"}

* **(Ш.10. Для алгоритма Полака-Рибьера: Если** $\mathbf{k = n}$ **, то
переход на Ш.2)**

* **Ш.11.** Проверить выполнение условий
![](static/assets/tins-hw3/image84.svg){width="2.6in" height="0.25in"}

  - ![](static/assets/tins-hw3/image34.svg){width="0.25in" height="0.2in"} в случае
выполнения обоих условий в двух последовательных итерациях с номерами
![](static/assets/tins-hw3/image7.svg){width="0.18333333333333332in"
height="0.18333333333333332in"} и
![](static/assets/tins-hw3/image85.svg){width="0.4083333333333333in"
height="0.18333333333333332in"} расчет окончен, найдена точка
![](static/assets/tins-hw3/image35.svg){width="0.525in" height="0.20833333333333334in"}.

  - ![](static/assets/tins-hw3/image36.svg){width="0.25in" height="0.2in"} если не
выполняется хотя бы одно из условий, полагаем
![](static/assets/tins-hw3/image39.svg){width="0.6083333333333333in"
height="0.18333333333333332in"} и переход на Ш.3.

### 4.2.3. Метод Девидона-Флетчера-Пауэлла

#### Постановка задачи

Пусть дана функция ![](static/assets/tins-hw3/image40.svg){width="0.4166666666666667in"
height="0.2in"}, ограниченная снизу на множестве
![](static/assets/tins-hw3/image86.svg){width="0.26666666666666666in"
height="0.20833333333333334in"} и имеющая непрерывные частные
производные во всех его точках (т.е.
![](static/assets/tins-hw3/image87.svg){width="1.5583333333333333in" height="0.225in"}).

Требуется найти локальный минимум функции
![](static/assets/tins-hw3/image40.svg){width="0.4166666666666667in" height="0.2in"} на
множестве допустимых решений
![](static/assets/tins-hw3/image88.svg){width="0.5416666666666666in"
height="0.20833333333333334in"}, т.е. найти такую точку
![](static/assets/tins-hw3/image41.svg){width="0.5416666666666666in"
height="0.20833333333333334in"}, что
![](static/assets/tins-hw3/image42.svg){width="1.2083333333333333in"
height="0.3416666666666667in"}.

#### Стратегия поиска

Стратегия метода Девидона-Флетчера-Пауэлла (DFP) состоит в построении
последовательности точек
![](static/assets/tins-hw3/image3.svg){width="0.3333333333333333in"
height="0.23333333333333334in"}, таких, что
![](static/assets/tins-hw3/image2.svg){width="1.8666666666666667in" height="0.225in"}.
Точки последовательности
![](static/assets/tins-hw3/image3.svg){width="0.3333333333333333in"
height="0.23333333333333334in"} вычисляются по правилу:

![](static/assets/tins-hw3/image89.svg){width="2.691666666666667in" height="0.225in"} ,
(4.2.1.)

где ![](static/assets/tins-hw3/image90.svg){width="0.4083333333333333in"
height="0.20833333333333334in"} - матрица размера
![](static/assets/tins-hw3/image91.svg){width="0.4083333333333333in"
height="0.18333333333333332in"}, являющаяся аппроксимацией обратной
матрицы Гессе. Она вычисляется по правилу:

![](static/assets/tins-hw3/image92.svg){width="1.7583333333333333in"
height="0.20833333333333334in"} (4.2.2.)

![](static/assets/tins-hw3/image93.svg){width="2.5833333333333335in" height="0.5in"}
(4.2.3.)

где ![](static/assets/tins-hw3/image94.svg){width="2.7666666666666666in"
height="0.225in"}.

Точка ![](static/assets/tins-hw3/image5.svg){width="0.24166666666666667in"
height="0.20833333333333334in"} задается пользователем, величина шага
![](static/assets/tins-hw3/image20.svg){width="0.31666666666666665in"
height="0.20833333333333334in"} определяется из условия:

![](static/assets/tins-hw3/image95.svg){width="2.033333333333333in"
height="0.36666666666666664in"}**.** (4.2.4.)

Решение задачи (4.2.4.) может выполняться как из условия
![](static/assets/tins-hw3/image96.svg){width="1.5in"
height="0.36666666666666664in"}, либо численно, с использованием методов
одномерной минимизации, когда решается задача:
![](static/assets/tins-hw3/image53.svg){width="1.1083333333333334in"
height="0.36666666666666664in"} оптимизации.

Формулы (4.2.2.), (4.2.3.) при аналитическом решении задачи (4.2.4.)
обеспечивают построение последовательности
![](static/assets/tins-hw3/image97.svg){width="0.36666666666666664in"
height="0.23333333333333334in"} положительно определенных матриц, таких,
что ![](static/assets/tins-hw3/image98.svg){width="1.0in" height="0.225in"} при
![](static/assets/tins-hw3/image99.svg){width="0.4666666666666667in"
height="0.18333333333333332in"}. Следствием этого для квадратичной
функции ![](static/assets/tins-hw3/image100.svg){width="2.175in"
height="0.39166666666666666in"}, является тот факт, что направления
![](static/assets/tins-hw3/image101.svg){width="1.075in" height="0.20833333333333334in"}
будут ![](static/assets/tins-hw3/image57.svg){width="0.24166666666666667in"
height="0.18333333333333332in"}-сопряженными и, следовательно, алгоритм
DFP сойдется не более чем за
![](static/assets/tins-hw3/image62.svg){width="0.18333333333333332in"
height="0.18333333333333332in"}шагов.

Для неквадратичных функций
![](static/assets/tins-hw3/image40.svg){width="0.4166666666666667in" height="0.2in"}
алгоритм DFP перестаёт быть конечным и его сходимость зависит от
точности решения задачи (4.2.4.). Глобальную сходимость алгоритма можно
гарантировать лишь при его обновлении через каждые
![](static/assets/tins-hw3/image62.svg){width="0.18333333333333332in"
height="0.18333333333333332in"} шагов, т.е. когда в формуле (4.2.1.):

![](static/assets/tins-hw3/image102.svg){width="2.575in" height="0.575in"}

Построение последовательности
![](static/assets/tins-hw3/image3.svg){width="0.3333333333333333in"
height="0.23333333333333334in"} заканчивается в точке
![](static/assets/tins-hw3/image103.svg){width="0.3in" height="0.20833333333333334in"},
для которой ![](static/assets/tins-hw3/image104.svg){width="0.9583333333333334in"
height="0.25in"} где
![](static/assets/tins-hw3/image105.svg){width="0.23333333333333334in" height="0.225in"}
- заданное число, или при
![](static/assets/tins-hw3/image24.svg){width="0.49166666666666664in"
height="0.18333333333333332in"}(![](static/assets/tins-hw3/image25.svg){width="0.25833333333333336in"
height="0.18333333333333332in"} - предельное число итераций), или при
двукратном одновременном выполнении двух неравенств:
![](static/assets/tins-hw3/image106.svg){width="2.5416666666666665in" height="0.25in"},
где ![](static/assets/tins-hw3/image107.svg){width="0.875in" height="0.225in"} - малые
положительные числа. Вопрос о том, может ли точка
![](static/assets/tins-hw3/image21.svg){width="0.25in" height="0.20833333333333334in"}
рассматриваться как найденное приближение искомой точки
![](static/assets/tins-hw3/image28.svg){width="0.23333333333333334in"
height="0.19166666666666668in"}минимума, решается путем проведения
дополнительного исследования.

#### Алгоритм

* **Ш.1.** Задать ![](static/assets/tins-hw3/image71.svg){width="1.2666666666666666in"
height="0.25in"} - предельное число итераций. Найти градиент
![](static/assets/tins-hw3/image72.svg){width="0.65in" height="0.225in"}.

* **Ш.2.** Положить ![](static/assets/tins-hw3/image108.svg){width="1.0in"
height="0.20833333333333334in"}

* **Ш.3.** Вычислить ![](static/assets/tins-hw3/image109.svg){width="0.65in"
height="0.225in"}.

* **Ш.4.** Проверить критерий окончания
![](static/assets/tins-hw3/image75.svg){width="1.1166666666666667in" height="0.25in"}

  - ![](static/assets/tins-hw3/image34.svg){width="0.25in" height="0.2in"} если критерий
выполнен, ![](static/assets/tins-hw3/image76.svg){width="0.5833333333333334in"
height="0.20833333333333334in"} расчет заканчивается;

  - ![](static/assets/tins-hw3/image36.svg){width="0.25in" height="0.2in"} Если нет, то
перейти на Ш.5.

* **Ш.5.** Проверить условие ![](static/assets/tins-hw3/image77.svg){width="0.55in"
height="0.18333333333333332in"}

  - ![](static/assets/tins-hw3/image34.svg){width="0.25in" height="0.2in"} если неравенство
выполняется, то расчет окончен и
![](static/assets/tins-hw3/image78.svg){width="0.5916666666666667in"
height="0.20833333333333334in"}

  - ![](static/assets/tins-hw3/image36.svg){width="0.25in" height="0.2in"} если нет, то при
![](static/assets/tins-hw3/image31.svg){width="0.4083333333333333in"
height="0.18333333333333332in"} перейти на Ш.10., а при
![](static/assets/tins-hw3/image79.svg){width="0.4083333333333333in"
height="0.18333333333333332in"} перейти на Ш.6.

* **Ш.6.** Вычислить ![](static/assets/tins-hw3/image110.svg){width="1.8666666666666667in"
height="0.225in"}.

* **Ш.7.** Вычислить ![](static/assets/tins-hw3/image111.svg){width="1.0583333333333333in"
height="0.20833333333333334in"}.

* **Ш.8.** Вычислить ![](static/assets/tins-hw3/image112.svg){width="2.5833333333333335in"
height="0.525in"}.

* **Ш.9.** Вычислить ![](static/assets/tins-hw3/image113.svg){width="1.2in"
height="0.20833333333333334in"}

* **Ш.10.** Определить ![](static/assets/tins-hw3/image114.svg){width="1.4in"
height="0.225in"}.

* **Ш.11.** Вычислить ![](static/assets/tins-hw3/image115.svg){width="2.0166666666666666in"
height="0.36666666666666664in"}.

* **Ш.12.** Вычислить ![](static/assets/tins-hw3/image116.svg){width="1.1666666666666667in"
height="0.20833333333333334in"}.

* **Ш.13.** Проверить условия
![](static/assets/tins-hw3/image106.svg){width="2.5416666666666665in" height="0.25in"}:

  - ![](static/assets/tins-hw3/image34.svg){width="0.25in" height="0.2in"} в случае
выполнения обоих условий в двух последовательных итерациях с номерами
![](static/assets/tins-hw3/image7.svg){width="0.18333333333333332in"
height="0.18333333333333332in"} и
![](static/assets/tins-hw3/image85.svg){width="0.4083333333333333in"
height="0.18333333333333332in"} расчет окончен, найдена точка
![](static/assets/tins-hw3/image38.svg){width="0.6583333333333333in"
height="0.20833333333333334in"}.

  - ![](static/assets/tins-hw3/image36.svg){width="0.25in" height="0.2in"} если не
выполняется хотя бы одно из условий, полагаем
![](static/assets/tins-hw3/image39.svg){width="0.6083333333333333in"
height="0.18333333333333332in"} и переход на Ш.3.

### 4.2.4. Метод Бройдена-Флетчера-Гольдфарба-Шенно (BFGS)

Обозначим

![](static/assets/tins-hw3/image117.svg){width="5.0in" height="0.5in"}

Тогда

![](static/assets/tins-hw3/image118.svg){width="3.0in" height="0.5in"}

Отсюда

![](static/assets/tins-hw3/image119.svg){width="3.0in" height="0.7in"}

Такая замена обеспечивает более устойчивый процесс

поиска экстремума. Как видно из соотношений для
![](static/assets/tins-hw3/image120.svg){width="0.5in" height="0.25in"} и
![](static/assets/tins-hw3/image121.svg){width="0.5in" height="0.25in"} формулы

пересчета для DFP и BFGS взаимнообратны.

![](static/assets/tins-hw3/image122.svg)

![](static/assets/tins-hw3/image123.svg)

### 4.2.4. Метод Левенберга-Марквардта

#### Постановка задачи

Пусть дана функция ![](static/assets/tins-hw3/image40.svg){width="0.4166666666666667in"
height="0.2in"}, ограниченная снизу на множестве
![](static/assets/tins-hw3/image86.svg){width="0.26666666666666666in"
height="0.20833333333333334in"} и имеющая непрерывные вторые частные
производные во всех его точках (т.е.
![](static/assets/tins-hw3/image124.svg){width="1.5583333333333333in" height="0.225in"}).

Требуется найти локальный минимум функции
![](static/assets/tins-hw3/image40.svg){width="0.4166666666666667in" height="0.2in"} на
множестве допустимых решений
![](static/assets/tins-hw3/image88.svg){width="0.5416666666666666in"
height="0.20833333333333334in"}, т.е. найти такую точку
![](static/assets/tins-hw3/image41.svg){width="0.5416666666666666in"
height="0.20833333333333334in"}, что
![](static/assets/tins-hw3/image42.svg){width="1.2083333333333333in"
height="0.3416666666666667in"}.

#### Стратегия поиска

Стратегия метода Левенберга-Марквардта (LM) состоит в построении
последовательности точек
![](static/assets/tins-hw3/image3.svg){width="0.3333333333333333in"
height="0.23333333333333334in"}, таких, что
![](static/assets/tins-hw3/image2.svg){width="1.8666666666666667in" height="0.225in"}.
Точки последовательности
![](static/assets/tins-hw3/image3.svg){width="0.3333333333333333in"
height="0.23333333333333334in"} вычисляются по правилу:

![](static/assets/tins-hw3/image125.svg){width="3.2083333333333335in" height="0.275in"},
(4.3.1.)

где точка ![](static/assets/tins-hw3/image5.svg){width="0.24166666666666667in"
height="0.20833333333333334in"} задается пользователем,
![](static/assets/tins-hw3/image126.svg){width="0.21666666666666667in"
height="0.18333333333333332in"} - единичная матрица,
![](static/assets/tins-hw3/image127.svg){width="0.25in" height="0.20833333333333334in"} -
последовательность положительных чисел, таких, что матрица
![](static/assets/tins-hw3/image128.svg){width="1.1666666666666667in" height="0.275in"}
положительно определена. Как правило, число
![](static/assets/tins-hw3/image129.svg){width="0.25in" height="0.20833333333333334in"}
назначается как минимум на порядок больше, чем самый большой элемент
матрицы ![](static/assets/tins-hw3/image130.svg){width="0.5416666666666666in"
height="0.225in"}, а в ряде стандартных программ полагается
![](static/assets/tins-hw3/image131.svg){width="0.6166666666666667in"
height="0.20833333333333334in"}. Если
![](static/assets/tins-hw3/image132.svg){width="2.716666666666667in" height="0.3in"}, то
![](static/assets/tins-hw3/image133.svg){width="0.7083333333333334in"
height="0.4166666666666667in"}. В противном случае
![](static/assets/tins-hw3/image134.svg){width="0.775in" height="0.20833333333333334in"}.
Легко видеть, что алгоритм Левенберга-Марквардта в зависимости от
величины ![](static/assets/tins-hw3/image127.svg){width="0.25in"
height="0.20833333333333334in"} на каждом шаге по своим свойствам
приближается либо к алгоритму Ньютона, либо к алгоритму градиентного
спуска.

Построение последовательности
![](static/assets/tins-hw3/image3.svg){width="0.3333333333333333in"
height="0.23333333333333334in"} заканчивается, когда либо
![](static/assets/tins-hw3/image135.svg){width="1.05in" height="0.25in"} , либо число
итераций ![](static/assets/tins-hw3/image24.svg){width="0.49166666666666664in"
height="0.18333333333333332in"}, где
![](static/assets/tins-hw3/image105.svg){width="0.23333333333333334in" height="0.225in"}
- малое положительное число, а
![](static/assets/tins-hw3/image25.svg){width="0.25833333333333336in"
height="0.18333333333333332in"} - предельное число итераций.

Вопрос о том, может ли точка ![](static/assets/tins-hw3/image21.svg){width="0.25in"
height="0.20833333333333334in"} рассматриваться как найденное
приближение искомой точки минимума, решается путем проведения
дополнительного исследования.

#### Алгоритм

* **Ш.1.** Задать ![](static/assets/tins-hw3/image71.svg){width="1.2666666666666666in"
height="0.25in"} - предельное число итераций. Найти градиент
![](static/assets/tins-hw3/image72.svg){width="0.65in" height="0.225in"} и матрицу Гессе
![](static/assets/tins-hw3/image130.svg){width="0.5416666666666666in" height="0.225in"}.

* **Ш.2.** Положить ![](static/assets/tins-hw3/image136.svg){width="1.0083333333333333in"
height="0.20833333333333334in"}

* **Ш.3.** Вычислить ![](static/assets/tins-hw3/image109.svg){width="0.65in"
height="0.225in"}.

* **Ш.4.** Проверить критерий окончания
![](static/assets/tins-hw3/image75.svg){width="1.1166666666666667in" height="0.25in"}

  - ![](static/assets/tins-hw3/image34.svg){width="0.25in" height="0.2in"} если критерий
выполнен, ![](static/assets/tins-hw3/image76.svg){width="0.5833333333333334in"
height="0.20833333333333334in"} расчет заканчивается;

  - ![](static/assets/tins-hw3/image36.svg){width="0.25in" height="0.2in"} если нет, то
перейти на Ш.5.

* **Ш.5.** Проверить условие ![](static/assets/tins-hw3/image77.svg){width="0.55in"
height="0.18333333333333332in"}

  - ![](static/assets/tins-hw3/image34.svg){width="0.25in" height="0.2in"} если неравенство
выполняется, то расчет окончен и
![](static/assets/tins-hw3/image78.svg){width="0.5916666666666667in"
height="0.20833333333333334in"}

  - ![](static/assets/tins-hw3/image36.svg){width="0.25in" height="0.2in"} если нет, то
перейти на Ш.6.

* **Ш.6.** Вычислить ![](static/assets/tins-hw3/image137.svg){width="0.5416666666666666in"
height="0.225in"}.

* **Ш.7.** Вычислить ![](static/assets/tins-hw3/image138.svg){width="0.9416666666666667in"
height="0.225in"}.

* **Ш.8.** Вычислить ![](static/assets/tins-hw3/image139.svg){width="1.1666666666666667in"
height="0.275in"}.

* **Ш.9.** Вычислить ![](static/assets/tins-hw3/image140.svg){width="2.15in"
height="0.275in"}.

* **Ш.10.** Вычислить ![](static/assets/tins-hw3/image141.svg){width="2.45in"
height="0.275in"}.

* **Ш.11.** Проверить выполнение условия
![](static/assets/tins-hw3/image142.svg){width="1.1666666666666667in" height="0.225in"}

  - ![](static/assets/tins-hw3/image34.svg){width="0.25in" height="0.2in"} если неравенство
выполняется, то перейти на Ш.12;

  - ![](static/assets/tins-hw3/image36.svg){width="0.25in" height="0.2in"} если нет, перейти
на Ш.13.

* **Ш.12.** Положить ![](static/assets/tins-hw3/image143.svg){width="1.2833333333333334in"
height="0.4166666666666667in"} и перейти на Ш.3.

* **Ш.13.** Положить ![](static/assets/tins-hw3/image134.svg){width="0.775in"
height="0.20833333333333334in"} и перейти на Ш.7.

**Замечание 4.1.** В окрестности точки минимума
![](static/assets/tins-hw3/image28.svg){width="0.23333333333333334in"
height="0.19166666666666668in"} метод Левенберга-Марквардта обладает
скоростью сходимости, близкой к квадратичной.

## Задание

Требуется найти минимум тестовой функции Розенброка:

![](static/assets/tins-hw3/image144.svg){width="2.7333333333333334in" height="0.475in"}.

1.  Методами сопряженных градиентов (методом Флетчера-Ривза и методом
    Полака-Рибьера).

2.  Квазиньютоновским методом (Девидона-Флетчера-Пауэлла).

3.  Методом Левенберга-Марквардта.

> **Замечание 4.2.** В качестве методов одномерного поиска использовать
> любой из известных методов одномерного поиска.

### Варианты задания

1. ![](static/assets/tins-hw3/image145.svg){width="1.875in" height="0.225in"};
2. ![](static/assets/tins-hw3/image146.svg){width="2.0083333333333333in"
height="0.225in"};
3. ![](static/assets/tins-hw3/image147.svg){width="1.9166666666666667in"
height="0.225in"};
4. ![](static/assets/tins-hw3/image148.svg){width="1.925in" height="0.225in"};
5. ![](static/assets/tins-hw3/image149.svg){width="1.8416666666666666in"
height="0.225in"};
6. ![](static/assets/tins-hw3/image150.svg){width="1.85in" height="0.225in"};
7. ![](static/assets/tins-hw3/image151.svg){width="2.0083333333333333in"
height="0.225in"};
8. ![](static/assets/tins-hw3/image152.svg){width="1.925in" height="0.225in"};
9. ![](static/assets/tins-hw3/image153.svg){width="1.925in" height="0.225in"};
10. ![](static/assets/tins-hw3/image154.svg){width="2.0in" height="0.225in"};
11. $a = 300,\ b = 5,\ f_{0} = 15,n = 2$;
12. $a = 200,\ b = 1,\ f_{0} = 25,n = 2$;
13. $a = 100,\ b = 15,\ f_{0} = 15,n = 2$;
14. $a = 500,\ b = 5,\ f_{0} = 35,n = 2$;
15. $a = 100,\ b = 3,\ f_{0} = 15,n = 2$;
16. $a = 140,\ b = 2,\ f_{0} = 24,n = 2$;
17. $a = 1000,\ b = 10,\ f_{0} = 150,n = 2$;
18. $a = 100,\ b = 2,\ f_{0} = 45,n = 3$;
19. $a = 220,\ b = 3,\ f_{0} = 12,n = 2$;
20. $a = 500,\ b = 15,\ f_{0} = 25,n = 2$;
21. $a = 30,\ b = 3,\ f_{0} = 45,n = 3$;
22. $a = 180,\ b = 2,\ f_{0} = 15,n = 2$;
23. $a = 200,\ b = 5,\ f_{0} = 48,n = 3$;
24. $a = 300,\ b = 25,\ f_{0} = 250,n = 2$;
25. $a = 10,\ b = 250,\ f_{0} = 45,n = 3.$

\

1.  **Найти все стационарные точки и значения функций соответствующие
    этим точкам.**
2.  **Оценить скорость сходимости указанных алгоритмов и сравнить по
    времени получение результата оптимизации для разных методов.**
3.  **Реализовать алгоритмы программированием на одном из языков
    высокого уровня (C^++^, C^\#^, Python, Haskell и др.).**
4.  **Отчет представить в стандартном виде (TEX, PDF).**

## Требования к отчету

1. Отчет должен содержать:
   1. титульный лист;
   2. цель работы;
   3. постановку задачи;
   4. проверку решения на допустимость.
2. Исследование выполнить с помощью написанной Вами программы с
   результатами в графическом виде.
3. Кроме текста исследования следует привести также текст исходного
   кода программ.
4. Отчет оформляется в формате PDF желательно в редакторе TEX.


---

Отчёт выполняется в разметке Markdown по следующему шаблону:

````markdown
% Домашнее задание № 3: Использование методов многомерной оптимизации
  для обучения нейронной сети
% №№ДАТА№№
% №№ИМЯ№№ №№ФАМИЛИЯ№№, №№ГРУППА№№

# Цель работы
…переписываете цель работы из задания…

# Постановка задачи
…

# Индивидуальный вариант
…

# Реализация

```scheme
…
```

# Результаты

…многабукаф…

![Relu + MSE](pics/relu_mse.png)

![Sigmoid + MSE](pics/sigmoid_mse.png)

![tanh + MSE](pics/tanh_mse.png)


# Вывод
…многабукаф…
````

Ваш отчёт будет конвертирован в PDF при помощи pandoc следующей командой:

```bash
pandoc \
  --pdf-engine=xelatex \
  -V 'mainfont:Liberation Serif' \
  -V 'monofont:Liberation Mono' \
  "$SOURCE" -o "$PDF"
```

При компиляции отчёта приложенные изображения будут располагаться
в подпапке `pics/` (см. образец отчёта).

## Дедлайн

* На домашнее задание даётся 2 недели + 1 пара после выдачи.
* Баллы за работу определяются преподавателем с учётом качества выполнения
  работы и величины просрочки.
