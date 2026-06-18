---
title: "Домашнее задание № 5: Реализация свёрточной нейронной сети"
author: "Каганов Ю.Т."
date: 9 октября 2024 г.
toc: false
---

### LeNet

Схема сети представлена на рисунке 1. Сеть содержит 83 126 обучаемых
параметров.

![](static/assets/tins-hw5/image1.jpeg){width="6.496527778in"
height="1.8840279in"}

Рис.1. Архитектура нейронной сети LeNet.

Таблица 1. Архитектура сети LeNet-5.

  ------------------------------------------------------------------------
  Тип слоя                 Размер ядра  Входной размер    Выходной размер
  ------------------------ ------------ ----------------- ----------------
  Convolutional            5×5          3×32×32           6×32×32

  Average pooling          2×2          6×32×32           6×16×16

  Convolutional            5×5          6×16×16           16×12×12

  Average pooling          2×2          16×12×12          16×6x6

  Dense                    1×1          1×576             1×120

  Dense                    1×1          1×120             1×84

  Output dense             1×1          1×84              1×10
  ------------------------------------------------------------------------

В качестве базы данных использовать MNIST.

![](static/assets/tins-hw5/image2.png){width="4.375in" height="1.9416667in"}

Таблица 2. Вариация гиперпараметров LeNet.

  --------------------------------------------------------------------------
          Оптимизатор     Кол-во эпох      Скорость обучения Верность
  ------- --------------- ---------------- ----------------- ---------------
  **1**   **SGD**

  **2**   **AdaDelta**

  **3**   **NAG**

  **4**   **Adam**
  --------------------------------------------------------------------------

### VGG16

![vgg16 нейронная сеть](static/assets/tins-hw5/image3.jpeg){width="6.496527778in"
height="3.661in"}

Рис. 2. Свёрточная нейронная сеть VGG-16.

Таблица 3. Архитектура сети VGG16.

  ------------------------------------------------------------------------
  Тип слоя                 Размер ядра  Входной размер    Выходной размер
  ------------------------ ------------ ----------------- ----------------
  Convolutional            3×3          3×32×32           128×32×32

  Convolutional            3×3          128×32×32         128×32×32

  Max-pooling              2×2          128×32×32         128×16×16

  Convolutional            3×3          128×16×16         256×16×16

  Convolutional            3×3          256×16×16         256×16×16

  Max-pooling              3×3          256×16×16         256×8x8

  Convolutional            3×3          256×8x8           512×8x8

  Convolutional            3×3          512×8x8           512×8x8

  Max-pooling              2×2          512×8x8           512×4x4

  Dens                     1×1          512×8x8           1×1024

  Dropout                  \-           \-                \-

  Dens                     1×1          1×1024            1×1024

  Dropout                  \-           \-                \-

  Output dens              1×1          1×1024            1×10
  ------------------------------------------------------------------------

В качестве базы данных использовать CIFAR-10.

Here are the classes in the dataset, as well as 10 random images from
each:

  --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
  **airplane**     ![](static/assets/tins-hw5/image4.png){width="0.3in"    ![](static/assets/tins-hw5/image5.png){width="0.3in"    ![](static/assets/tins-hw5/image6.png){width="0.3in"    ![](static/assets/tins-hw5/image7.png){width="0.3in"    ![](static/assets/tins-hw5/image8.png){width="0.3in"    ![](static/assets/tins-hw5/image9.png){width="0.3in"    ![](static/assets/tins-hw5/image10.png){width="0.3in"    ![](static/assets/tins-hw5/image11.png){width="0.3in"    ![](static/assets/tins-hw5/image12.png){width="0.3in"    ![](static/assets/tins-hw5/image13.png){width="0.3in"
                   height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                         height="0.3in"}                         height="0.3in"}                         height="0.3in"}
  ---------------- ------------------------------------------------------- ------------------------------------------------------- ------------------------------------------------------- ------------------------------------------------------- ------------------------------------------------------- ------------------------------------------------------- -------------------------------------------------------- -------------------------------------------------------- -------------------------------------------------------- ------------------------------------------------------
  **automobile**   ![](static/assets/tins-hw5/image14.png){width="0.3in"   ![](static/assets/tins-hw5/image15.png){width="0.3in"   ![](static/assets/tins-hw5/image16.png){width="0.3in"   ![](static/assets/tins-hw5/image17.png){width="0.3in"   ![](static/assets/tins-hw5/image18.png){width="0.3in"   ![](static/assets/tins-hw5/image19.png){width="0.3in"   ![](static/assets/tins-hw5/image20.png){width="0.3in"    ![](static/assets/tins-hw5/image21.png){width="0.3in"    ![](static/assets/tins-hw5/image22.png){width="0.3in"    ![](static/assets/tins-hw5/image23.png){width="0.3in"
                   height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                         height="0.3in"}                         height="0.3in"}                         height="0.3in"}

  **bird**         ![](static/assets/tins-hw5/image24.png){width="0.3in"   ![](static/assets/tins-hw5/image25.png){width="0.3in"   ![](static/assets/tins-hw5/image26.png){width="0.3in"   ![](static/assets/tins-hw5/image27.png){width="0.3in"   ![](static/assets/tins-hw5/image28.png){width="0.3in"   ![](static/assets/tins-hw5/image29.png){width="0.3in"   ![](static/assets/tins-hw5/image30.png){width="0.3in"    ![](static/assets/tins-hw5/image31.png){width="0.3in"    ![](static/assets/tins-hw5/image32.png){width="0.3in"    ![](static/assets/tins-hw5/image33.png){width="0.3in"
                   height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                         height="0.3in"}                         height="0.3in"}                         height="0.3in"}

  **cat**          ![](static/assets/tins-hw5/image34.png){width="0.3in"   ![](static/assets/tins-hw5/image35.png){width="0.3in"   ![](static/assets/tins-hw5/image36.png){width="0.3in"   ![](static/assets/tins-hw5/image37.png){width="0.3in"   ![](static/assets/tins-hw5/image38.png){width="0.3in"   ![](static/assets/tins-hw5/image39.png){width="0.3in"   ![](static/assets/tins-hw5/image40.png){width="0.3in"    ![](static/assets/tins-hw5/image41.png){width="0.3in"    ![](static/assets/tins-hw5/image42.png){width="0.3in"    ![](static/assets/tins-hw5/image43.png){width="0.3in"
                   height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                         height="0.3in"}                         height="0.3in"}                         height="0.3in"}

  **deer**         ![](static/assets/tins-hw5/image44.png){width="0.3in"   ![](static/assets/tins-hw5/image45.png){width="0.3in"   ![](static/assets/tins-hw5/image46.png){width="0.3in"   ![](static/assets/tins-hw5/image47.png){width="0.3in"   ![](static/assets/tins-hw5/image48.png){width="0.3in"   ![](static/assets/tins-hw5/image49.png){width="0.3in"   ![](static/assets/tins-hw5/image50.png){width="0.3in"    ![](static/assets/tins-hw5/image51.png){width="0.3in"    ![](static/assets/tins-hw5/image52.png){width="0.3in"    ![](static/assets/tins-hw5/image53.png){width="0.3in"
                   height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                         height="0.3in"}                         height="0.3in"}                         height="0.3in"}

  **dog**          ![](static/assets/tins-hw5/image54.png){width="0.3in"   ![](static/assets/tins-hw5/image55.png){width="0.3in"   ![](static/assets/tins-hw5/image56.png){width="0.3in"   ![](static/assets/tins-hw5/image57.png){width="0.3in"   ![](static/assets/tins-hw5/image58.png){width="0.3in"   ![](static/assets/tins-hw5/image59.png){width="0.3in"   ![](static/assets/tins-hw5/image60.png){width="0.3in"    ![](static/assets/tins-hw5/image61.png){width="0.3in"    ![](static/assets/tins-hw5/image62.png){width="0.3in"    ![](static/assets/tins-hw5/image63.png){width="0.3in"
                   height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                         height="0.3in"}                         height="0.3in"}                         height="0.3in"}

  **frog**         ![](static/assets/tins-hw5/image64.png){width="0.3in"   ![](static/assets/tins-hw5/image65.png){width="0.3in"   ![](static/assets/tins-hw5/image66.png){width="0.3in"   ![](static/assets/tins-hw5/image67.png){width="0.3in"   ![](static/assets/tins-hw5/image68.png){width="0.3in"   ![](static/assets/tins-hw5/image69.png){width="0.3in"   ![](static/assets/tins-hw5/image70.png){width="0.3in"    ![](static/assets/tins-hw5/image71.png){width="0.3in"    ![](static/assets/tins-hw5/image72.png){width="0.3in"    ![](static/assets/tins-hw5/image73.png){width="0.3in"
                   height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                         height="0.3in"}                         height="0.3in"}                         height="0.3in"}

  **horse**        ![](static/assets/tins-hw5/image74.png){width="0.3in"   ![](static/assets/tins-hw5/image75.png){width="0.3in"   ![](static/assets/tins-hw5/image76.png){width="0.3in"   ![](static/assets/tins-hw5/image77.png){width="0.3in"   ![](static/assets/tins-hw5/image78.png){width="0.3in"   ![](static/assets/tins-hw5/image79.png){width="0.3in"   ![](static/assets/tins-hw5/image80.png){width="0.3in"    ![](static/assets/tins-hw5/image81.png){width="0.3in"    ![](static/assets/tins-hw5/image82.png){width="0.3in"    ![](static/assets/tins-hw5/image83.png){width="0.3in"
                   height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                         height="0.3in"}                         height="0.3in"}                         height="0.3in"}

  **ship**         ![](static/assets/tins-hw5/image84.png){width="0.3in"   ![](static/assets/tins-hw5/image85.png){width="0.3in"   ![](static/assets/tins-hw5/image86.png){width="0.3in"   ![](static/assets/tins-hw5/image87.png){width="0.3in"   ![](static/assets/tins-hw5/image88.png){width="0.3in"   ![](static/assets/tins-hw5/image89.png){width="0.3in"   ![](static/assets/tins-hw5/image90.png){width="0.3in"    ![](static/assets/tins-hw5/image91.png){width="0.3in"    ![](static/assets/tins-hw5/image92.png){width="0.3in"    ![](static/assets/tins-hw5/image93.png){width="0.3in"
                   height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                         height="0.3in"}                         height="0.3in"}                         height="0.3in"}

  **truck**        ![](static/assets/tins-hw5/image94.png){width="0.3in"   ![](static/assets/tins-hw5/image95.png){width="0.3in"   ![](static/assets/tins-hw5/image96.png){width="0.3in"   ![](static/assets/tins-hw5/image97.png){width="0.3in"   ![](static/assets/tins-hw5/image98.png){width="0.3in"   ![](static/assets/tins-hw5/image99.png){width="0.3in"   ![](static/assets/tins-hw5/image100.png){width="0.3in"   ![](static/assets/tins-hw5/image101.png){width="0.3in"   ![](static/assets/tins-hw5/image102.png){width="0.3in"   ![](static/assets/tins-hw5/image103.png){width="0.3in"
                   height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                                         height="0.3in"}                         height="0.3in"}                         height="0.3in"}                         height="0.3in"}
  ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

The classes are completely mutually exclusive. There is no overlap
between automobiles and trucks. \"Automobile\" includes sedans.
\"Truck\" includes only big trucks.

Таблица 4. Вариация гиперпараметров VGG

  ---------------------------------------------------------------------------
          Оптимизатор     Кол-во эпох  Скорость       Dropout   Верность
                                       обучения
  ------- --------------- ------------ -------------- --------- -------------
  **1**   **SGD**

  **2**   **AdaDelta**

  **3**   **NAG**

  **4**   **Adam**
  ---------------------------------------------------------------------------

### ResNet (34) «Остаточные» CNN для классификации изображений

![resnet-neural-network](static/assets/tins-hw5/image104.png){width="2.8833in"
height="1.45in"}

#### Архитектура ResNet

![resnet architecture](static/assets/tins-hw5/image105.png){width="4.716667in"
height="8.716667in"}

В качестве базы данных использовать ImageNet.

Таблица 4. Вариация гиперпараметров ResNet

  ---------------------------------------------------------------------------
          Оптимизатор     Кол-во эпох  Скорость       Dropout   Верность
                                       обучения
  ------- --------------- ------------ -------------- --------- -------------
  **1**   **SGD**

  **2**   **AdaDelta**

  **3**   **NAG**

  **4**   **Adam**
  ---------------------------------------------------------------------------

Для реализации использовать фреймворк PyTorch.

Нужную информацию можно получить:

<https://www.manning.com/books/deep-learning-with-pytorch>

<https://github.com/deep-learning-with-pytorch/dlwpt-code>

---

Отчёт выполняется в разметке Markdown по следующему шаблону:

````markdown
% Домашнее задание № 5: Реализация свёрточной нейронной сети
% №№ДАТА№№
% №№ИМЯ№№ №№ФАМИЛИЯ№№, №№ГРУППА№№

# Цель работы
…переписываете цель работы из задания…

# Постановка задачи
…

# Реализация

```pascal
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

* На домашнее задание даётся 1 неделя + 1 пара после выдачи.
* Каждую следующую неделю сгорает по 1 баллу.
