# hw-checker-mail-bot
## Запуск Web-сервера
1. Создайте файл `src/web/secret.py`:

```python
SECRET_KEY = "" # Длинная случайная строка, нужна для валидации сессии
admin_login = "" # Имя пользователя преподавателя
"""
SHA224 хэш пароля преподавателя в нижнем регистре. 
Можно использовать https://coding.tools/sha224
или функцию 

def hash_string(str):
    return hashlib.sha224(str.encode("utf-8")).hexdigest()
"""
admin_password = "" 
```
2. `make`
3. `pip install -r src/web/requirements.txt`
4. `./src/web/load_tasks.py ./tasks`
5. `cp group_api_example.py create_semesters.py`
6. Отредактируйте `create_semesters.py`, добавив туда студентов, семестры, курсы и модули
7. `./create_semesters.py`
8. Запуск веб-сервера: `FLASK_DEBUG=1 FLASK_APP=web_checker flask run`
9. Запуск демона для проверки посылок: `./daemon.py`

