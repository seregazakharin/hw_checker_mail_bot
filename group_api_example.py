#!/usr/bin/env python3
from src.web import db


semester = db.APISemester("Осень-2022", 1)
groups = {
    #   Имя группы
    "ИУ9-11Б": {
        #        Зачетка|                Фамилия|    Имя|   Отчество|Логин|Пароль(сам захешируется)
        "22У001": db.APIStudent("Иванов", "Иван", "Иванович", "I1", "I1"),
        "22У002": db.APIStudent("Петров", "Пётр", "Петрович", "I2", "I2"),
        "22У003": db.APIStudent("Сидоров", "Сидор", "", "I3", "I3"),
    },
    "ИУ9-12Б": {
        "22У004": db.APIStudent("Иванов", "Иван", "Иванович", "I4", "I4"),
        "22У005": db.APIStudent("Петров", "Пётр", "Петрович", "I5", "I5"),
        "22У006": db.APIStudent("Сидоров", "Сидор", "", "I6", "I6"),
    },
    "ИУ9-13Б": {
        "22У007": db.APIStudent("Иванов", "Иван", "Иванович", "I7", "I7"),
        "22У008": db.APIStudent("Петров", "Пётр", "Петрович", "I8", "I8"),
        "22У009": db.APIStudent("Сидоров", "Сидор", "", "I9", "I9"),
    },
}
semester.add_groups(groups)

#  vvv Задания vvv  уже должны быть в базе перед использованием add_course(), она на них лишь ссылается! Скрипт для заданий в Issue #64!

c = [
    # Номер модуля|Мин. балл       Имя задания|Порядок задания|[Макс. балл за задание ИЛИ (Мин. балл за задание|Макс. балл за задание)]|[Зачетное]?(DEFAULT -> False)
    db.APIModule(
        1,
        21,
        [
            db.APITask("polynom", 1, (9, 15), False),
            db.APITask("mulmod", 2, (6, 10), True),
            db.APITask("fibsys", 3, (6, 10), True),
        ],
    ),
    db.APIModule(
        2,
        18,
        [
            db.APITask("superstr", 1, (6, 10), True),
            db.APITask("power2", 3, 10, False),
            db.APITask("bubblesort", 2, (6, 10), True),
        ],
    ),
    db.APIModule(
        3,
        21,
        [
            db.APITask("qsstack", 2, 15),
            db.APITask("stackmachine", 3, 10),
            db.APITask("circbuf", 1, 10),
        ],
    ),
]
scheme = [
    db.APIModule(
        2,
        18,
        [
            db.APITask("homework3", 1, 10),
            db.APITask("homework4", 2, 10),
            db.APITask("homework5", 3, 10),
        ],
    ),
    db.APIModule(3, 21, [db.APITask("homework6", 2, 15)]),
]

#  ^^^ Задания ^^^  уже должны быть в базе перед использованием add_course(), она на них лишь ссылается! Скрипт для заданий в Issue #64!

#                    Имя курса
semester.add_course("Алгоритмы и структуры данных", c)
semester.add_course("Основы информатики", scheme)

#   vvv Должно быть последим действием из-за зависимости от существования курсов и групп vvv

teachers = [
    #             Фамилия | Имя | Отчество? | Логин | Пароль | Список элементов вида vvv ?
    db.APITeacher("Преп", "Одав", "Атель1", "Teacher1", "Teacher1", [
        #         Имя курса         |   Имя группы
        ["Алгоритмы и структуры данных", "ИУ9-11Б"], ["Основы информатики", "ИУ9-11Б"]
    ]),
    db.APITeacher("Преп", "Одав", "Атель2", "Teacher2", "Teacher2", [
        #         Имя курса         |   Имя группы
        ["Алгоритмы и структуры данных", "ИУ9-12Б"], ["Основы информатики", "ИУ9-12Б"]
    ]),
    db.APITeacher("Преп", "Одав", "Атель3", "Teacher3", "Teacher3", [
        #         Имя курса         |   Имя группы
        ["Алгоритмы и структуры данных", "ИУ9-13Б"], ["Основы информатики", "ИУ9-13Б"]
    ]),
    db.APITeacher("Преп", "Одав", "", "Teacher4", "Teacher4"),
]

semester.add_teachers(teachers)
