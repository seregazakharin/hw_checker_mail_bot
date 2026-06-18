import collections
import datetime
import enum
import flask as fl
import functools
import hashlib
import json
import os
import random
import re
import ssl
import urllib.error
import urllib.parse
import urllib.request
import uuid

from flask import (
    redirect,
    render_template,
    request,
    url_for,
)

from src.web import db, secret


SESSION_AGE = 24 * 60 * 60
SESSION_COOKIE_NAME = "session_id"
BIRTHDAY_COOKIE_NAME = "birthdate"
SOURCE_CODE_COOKIE_NAME = "source_code"
SSL_DEFAULT_CONTEXT = ssl.create_default_context()
TIME_CODE_UPDATE_INTERVAL = 7


class Limits:
    MAX_SUBMISSION_SIZE = 160 * 1024
    MAX_PICTURES_SIZE = 1024 * 1024


def register_views(app: fl.Flask):
    app.add_url_rule("/", view_func=index)
    app.add_url_rule("/auth", view_func=login, methods=["GET", "POST"])
    app.add_url_rule("/oauth_redirect/<csrf_code>", view_func=oauth_redirect)
    app.add_url_rule("/backdoor", view_func=backdoor)
    app.add_url_rule("/student", view_func=task_list)
    app.add_url_rule(
        "/submission", view_func=task_info, methods=["GET", "POST"]
    )
    app.add_url_rule(
        "/picture/<submission_id>/<picture_name>", view_func=show_picture
    )
    app.add_url_rule(
        "/courses", view_func=course_table, methods=["GET", "POST"]
    )
    app.add_url_rule("/logout", view_func=logout)
    app.add_url_rule("/teacher", view_func=teacher)
    app.add_url_rule("/mail", view_func=mail, methods=["GET", "POST"])
    app.add_url_rule("/attach/<folder>/<file>", view_func=get_attach)
    app.add_url_rule("/oauth_info", view_func=oauth_info)
    app.add_url_rule(
        "/access_code", view_func=access_code, methods=["GET", "POST"]
    )


def register_url_templates(app: fl.Flask):
    app.add_template_filter(format_submission_status)
    app.add_template_filter(format_plagcheck_status)
    app.add_template_filter(format_plagcheck_status_short)
    app.add_template_filter(get_submission_color_class)
    app.add_template_filter(get_module_color_class)
    app.add_template_filter(get_language_class)
    app.add_template_filter(format_timestamp)
    app.add_template_filter(list_attaches)
    app.add_template_filter(task_type_icon)
    app.add_template_filter(sort_by_group_name)
    app.add_template_filter(task_type_popup_header)
    app.add_template_filter(remove_year_from_group)
    app.add_template_filter(ordered_modules)
    app.add_template_filter(ordered_module_values)
    app.add_template_filter(ballot_box)
    app.add_template_filter(unlocks)


def hash_string(str):
    return hashlib.sha224(str.encode("utf-8")).hexdigest()


def touch_session(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        print(datetime.datetime.now().ctime())
        print("url", request.url, request.method)
        print("X-Forwarded-For", request.headers.get("X-Forwarded-For"))

        session = get_session()
        if session:
            print("Session 1", session.debug_str())

        resp = func(*args, **kwargs)

        if type(resp) is str:
            resp = fl.make_response(resp)

        session = get_session()
        if session:
            expires = now_ts() + SESSION_AGE
            session.expires_timestamp = expires
            resp.set_cookie(
                SESSION_COOKIE_NAME,
                session.cookie_uuid,
                expires=expires,
                secure=True,
                httponly=True,
            )
            db.update_session(session)
            print("Session 2", session.debug_str())

        print(flush=True)
        return resp

    return wrapper


def get_session():
    cookie = request.cookies.get(SESSION_COOKIE_NAME)
    if not cookie:
        print("Нет cookie", flush=True)
        return None

    session = db.ret_session(cookie)
    if not session or not session.active:
        if not session:
            print(f"Нет сессии для {cookie}", flush=True)
        else:
            print(f"Сессия для {cookie} не активна", flush=True)
        return None

    if session.expires_timestamp < now_ts():
        session.active = False
        db.update_session(session)
        print(
            f"Сессия {cookie} протухла: {session.expires_timestamp} < {now_ts()}",
            flush=True,
        )
        return None

    if session.is_student() == session.is_teacher():
        print("Bad session", session, flush=True)
        return None

    if not oauth_refresh_if_need(session):
        session.active = False
        db.update_session(session)
        print(f"Не удалось обновить токен OAuth для {cookie}", flush=True)
        return None

    student = db.ret_student_by_id(session.student_id)
    if session.is_student() and (not student or not student.enabled):
        if not student:
            print(f"Не удалось найти студента с зачёткой {session.student_id}")
        session.active = False
        db.update_session(session)
        oauth_logout(session.oauth_access_token)
        print(f"Учётка для студента {session.student_id} не активна")
        return None

    session.birthdate = request.cookies.get(BIRTHDAY_COOKIE_NAME)
    return session


def now_ts():
    return int(datetime.datetime.now().timestamp())


def time_code(course_id):
    now = now_ts()
    code_part = now // TIME_CODE_UPDATE_INTERVAL
    expires = TIME_CODE_UPDATE_INTERVAL - now % TIME_CODE_UPDATE_INTERVAL
    base = str(code_part) + "*" + str(course_id)
    base_digest = hashlib.sha224(base.encode("utf-8")).digest()
    code = int.from_bytes(base_digest, byteorder="big") % 9973
    return f"{code:04}", expires


@touch_session
def index():
    session = get_session()
    if not session:
        return redirect(url_for("login"))
    elif session.is_teacher():
        return redirect(url_for("teacher"))
    else:
        return redirect(url_for("task_list"))


@touch_session
def login():
    session = get_session()
    if session:
        redirect(url_for("index"))

    if request.method == "POST":
        user_login = request.form["login"]
        user, is_admin = db.ret_user_by_login(user_login)
        if user is None:
            return render_template("bad_auth.html", login=user_login)
        havePwd = user.password
        gotPwd = hash_string(request.form["password"])
        if havePwd == gotPwd:
            if is_admin:
                student_id = None
                teacher_login = user.login
            elif user.enabled:
                student_id = user.mark_book_id
                teacher_login = None
            else:
                return render_template("bad_auth.html", login=user_login)

            cookie = str(uuid.uuid4())
            now = now_ts()
            expires = now + SESSION_AGE

            session = db.Session(
                cookie_uuid=cookie,
                student_id=student_id,
                teacher_login=teacher_login,
                open_timestamp=now,
                expires_timestamp=expires,
                active=True,
                oauth_access_token="x",
                oauth_token_expires=2**31 - 1,
                oauth_refresh_token="x",
                exam=False,
            )
            db.update_session(session)

            target = "access_code" if session.is_student() else "index"
            resp = redirect(url_for(target))
            resp.set_cookie(
                SESSION_COOKIE_NAME,
                cookie,
                expires=expires,
                secure=True,
                httponly=True,
            )
            return resp

    if "legacy" not in request.args:
        # TODO: нормальная поддержка защиты от CSRF-атак
        csrf_code = now_ts() % 997
        args = urllib.parse.urlencode(
            dict(
                response_type="code",
                client_id=secret.oauth_client_id,
                redirect_uri=f"https://hw.iu9.bmstu.ru/oauth_redirect/{csrf_code}",
            )
        )
        return redirect("https://sso.bmstu.ru/portal4/oauth2/authorize?" + args)

    return render_template("login.html")


@touch_session
def oauth_redirect(csrf_code):
    if "code" not in request.args:
        print("Нет кода авторизации", flush=True)
        return redirect(url_for("login"))

    code = request.args["code"]

    args = dict(
        grant_type="authorization_code",
        client_id=secret.oauth_client_id,
        client_secret=secret.oauth_client_secret,
        code=str(code),
        redirect_uri=f"https://hw.iu9.bmstu.ru/oauth_redirect/{csrf_code}",
    )

    req = urllib.request.Request(
        "https://sso.bmstu.ru/portal4/oauth2/token",
        urllib.parse.urlencode(args).encode(),
    )

    try:
        import pprint

        resp = urllib.request.urlopen(req, context=SSL_DEFAULT_CONTEXT)
        resp_json = json.loads(resp.read())
        print("OAuth2 JSON:")
        pprint.pprint(resp_json)
        print(end="", flush=True)
        oauth_access_token = resp_json["access_token"]
        oauth_token_expires = now_ts() + int(resp_json["expires_in"])
        oauth_refresh_token = resp_json["refresh_token"]
        person = OAuthPerson(resp_json["person"])
        with open("mb_for_guids.json") as fmb_for_guids:
            mb_for_guids = json.load(fmb_for_guids)

        student_id, teacher_login = None, None
        group_to_fill, membership = [], None
        if person.student_scopes:
            for scope, group_uuid, _ in person.student_scopes:
                student = db.ret_student_by_uuid(scope)
                group = db.ret_group_by_uuid_in_last_semester(group_uuid)
                if group is not None:
                    group_to_fill.append((scope, group))
                print(group_uuid, group)
                if student is not None:
                    student_id = student.mark_book_id
                    membership = group
                    break
        elif person.is_teacher:
            teacher = db.ret_teacher_by_email(person.email)
            if teacher is not None:
                teacher_login = teacher.login

        if group_to_fill:
            if student_id is None:
                for scope, group in group_to_fill:
                    print(
                        f"Студента {person.name}, {scope} "
                        f"можно загеристрировать и добавить в {group}"
                    )
                    if scope not in mb_for_guids:
                        print("Студента нет в mb_for_guids.json")
                        continue
                    student_id = mb_for_guids[scope]
                    db.register_student(student_id, person, scope)
                    db.ensure_student_membership(student_id, group)
            elif membership:
                if db.ensure_student_membership(student_id, membership):
                    print(f"Студент {person.name}, {scope} добавлен в {group}")

        if not (student_id or teacher_login):
            oauth_logout(oauth_access_token)
            print("Ошибка авторизации", person.email)
            return render_template("bad_auth.html", login=person.email)

        cookie = str(uuid.uuid4())
        now = now_ts()
        expires = now + SESSION_AGE

        session = db.Session(
            cookie_uuid=cookie,
            student_id=student_id,
            teacher_login=teacher_login,
            open_timestamp=now,
            expires_timestamp=expires,
            active=True,
            oauth_access_token=oauth_access_token,
            oauth_token_expires=oauth_token_expires,
            oauth_refresh_token=oauth_refresh_token,
            exam=False,
        )
        session.birthdate = person.birthdate
        db.update_session(session)
        print(f"Новая сессия {cookie} для {student_id}")

        target = "access_code" if session.is_student() else "index"
        resp = redirect(url_for(target))
        resp.set_cookie(
            SESSION_COOKIE_NAME,
            cookie,
            expires=expires,
            secure=True,
            httponly=True,
        )
        resp.set_cookie(
            BIRTHDAY_COOKIE_NAME,
            person.birthdate,
            expires=expires,
            secure=True,
            httponly=True,
        )
        return resp
    except urllib.error.HTTPError as e:
        print("Ошибка в oauth_redirect")
        print(f"Код {e.code}, причина {e.reason}, заголовки:")
        print(*e.headers.items(), sep="\n", flush=True)
        return redirect(url_for("login"))


class OAuthPerson:
    def __init__(self, json_data):
        self.name = json_data["name"]
        self.firstname = json_data["firstname"]
        self.patronymic = json_data["middlename"]
        self.surname = json_data["lastname"]
        self.birthdate = json_data.get("birthdate")
        self.email = json_data["email"]

        scopes = {}
        for prop in json_data["props"]:
            scope = scopes.setdefault(prop["scope"], {})
            scope.setdefault(prop["key"], set()).add(prop["value"])

        self.student_scopes = []
        self.is_teacher = False

        for scope_id, scope in scopes.items():
            if scope["account_type"] == {"student"}:
                # Встречаются студенты с двумя ключами account_type,
                # один пустой (т.е. есть только account_type),
                # другой со сведениями.
                if "group_uuid" not in scope or "group_name" not in scope:
                    continue
                group_uuid = scope["group_uuid"].pop()
                group_name = scope["group_name"].pop()
                self.student_scopes.append((scope_id, group_uuid, group_name))
            elif scope["account_type"] == {"staff"}:
                self.is_teacher = True


@touch_session
def backdoor():
    session = get_session()
    if session:
        kill_session(session)

    session = db.ret_session(request.args["cookie"])
    if not session:
        redirect(url_for("index"))

    target = "access_code" if session.is_student() else "index"
    resp = redirect(url_for(target))
    resp.set_cookie(
        SESSION_COOKIE_NAME,
        session.cookie_uuid,
        expires=session.expires_timestamp,
        secure=True,
        httponly=True,
    )
    return resp


def oauth_logout(access_token):
    req = urllib.request.Request(
        "https://sso.bmstu.ru/portal4/oauth2/logout?type=server",
        headers={"Authorization": "Bearer " + access_token},
    )
    try:
        resp = urllib.request.urlopen(req, context=SSL_DEFAULT_CONTEXT)
        return True
    except urllib.error.HTTPError as e:
        print("Ошибка в oauth_logout")
        print(f"Код {e.code}, причина {e.reason}, заголовки:")
        print(*e.headers.items(), sep="\n", flush=True)
        return False


def oauth_refresh_if_need(session):
    if now_ts() < session.oauth_token_expires:
        return True

    args = dict(
        grant_type="refresh_token",
        client_id=secret.oauth_client_id,
        client_secret=secret.oauth_client_secret,
        refresh_token=session.oauth_refresh_token,
    )
    req = urllib.request.Request(
        "https://sso.bmstu.ru/portal4/oauth2/token",
        urllib.parse.urlencode(args).encode(),
        method="POST",
    )

    try:
        resp = urllib.request.urlopen(req, context=SSL_DEFAULT_CONTEXT)
        resp_json = json.loads(resp.read())
        session.oauth_access_token = resp_json["access_token"]
        session.oauth_token_expires = now_ts() + int(resp_json["expires_in"])
        session.oauth_refresh_token = resp_json["refresh_token"]
        db.update_session(session)
        return True
    except urllib.error.HTTPError as e:
        print("Ошибка в oauth_refresh")
        print(f"Код {e.code}, причина {e.reason}, заголовки:")
        print(*e.headers.items(), sep="\n", flush=True)
        return False


@touch_session
def task_list():
    session = get_session()
    if not session:
        return redirect(url_for("login"))

    student = None
    if session.is_teacher():
        student_id = request.args.get("student_id")
        if student_id is None:
            return redirect(url_for("course_table"))
    else:
        student_id = session.student_id
    results = db.ret_task_list(student_id, session.is_teacher())
    course_id = request.args.get(
        "course_id", default=results.min_course_id, type=int
    )

    if results.min_course_id is None:
        print("Попытка логина студента без активных курсов")
        return redirect(url_for("logout"))

    if session.is_teacher():
        student = db.ret_student_group_info(student_id, course_id)
        if student is None:
            return redirect(url_for("course_table"))
    else:
        student = db.ret_student_by_id(student_id)

    current_course_name = None
    for group_sems in results.tasks.values():
        for sem_courses in group_sems.values():
            for course_name, course in sem_courses.items():
                if course.id == course_id:
                    current_course_name = course_name

    if current_course_name == None:
        return redirect(url_for("task_list"))

    exam = db.ret_exam_now(None)

    return render_template(
        "student.html",
        spec=session.is_teacher(),
        tasks=results.tasks,
        current_course_id=course_id,
        current_course_name=current_course_name,
        student=student,
        plagiarism=results.plagiarism,
        SubmissionStatus=db.SubmissionStatus,
        exam=session.exam and exam,
        is_birtdate=session.is_birtdate,
        cpu_info=None,
    )


class TaskGuard(enum.Enum):
    Opened = enum.auto()
    ReqAccess = enum.auto()
    Error = enum.auto()
    NoDefenceAdmission = enum.auto()


cpu_times = {}


def cpu_info():
    procs = []
    with open("/proc/stat") as fps:
        for line in fps:
            stat_type, *data = line.split()
            if not stat_type.startswith("cpu"):
                continue
            user, nice, system, idle, *_ = map(int, data)
            used = user + nice + system
            total = used + idle
            procs.append((stat_type, used, total))

    percents = []
    print(procs, cpu_times)
    for cpu, used, total in procs:
        prev_used, prev_total = cpu_times.get(cpu, (0, 0))
        du = used - prev_used
        dt = total - prev_total
        print(cpu, used, prev_used, du, total, prev_total, dt)
        percents.append((cpu, du / dt if dt != 0 else -1))
        cpu_times[cpu] = (used, total)

    return percents


@touch_session
def task_info():
    cl = request.content_length
    if cl is not None and cl > Limits.MAX_PICTURES_SIZE:
        args = dict(request.args)
        args["error_message"] = "Ошибка: запрос превышает допустимый объём."
        return redirect(url_for("task_info", **args))

    session = get_session()
    if not session:
        return redirect(url_for("login"))

    spec = request.args.get("spectate", default=0)
    if session.is_teacher() and spec == 0:
        return task_info_submission_check(session)
    else:
        return task_info_submission(session, spec)


def task_info_submission_check(session):
    id = request.args.get("submission_id")
    if id is None:
        return redirect(url_for("course_table"))
    info = db.ret_submission_info(id)
    if info is None:
        return redirect(url_for("course_table"))
    if request.method == "POST":
        STATUS_MAP = {
            "accept": db.SubmissionStatus.ACCEPTED.value,
            "ban": db.SubmissionStatus.BANNED.value,
            "retest": db.SubmissionStatus.NEW.value,
            "system": db.SubmissionStatus.IGNORED.value,
        }
        submission = {
            "check_timestamp": int(datetime.datetime.now().timestamp()),
            "status": STATUS_MAP[request.form["status"]],
            "score": request.form.get("score", 0),
            "comment": request.form["comment"],
            "plagiarism": abs(request.form.get("plag") is not None),
        }
        db.send_reviewed_submission(submission, id)
        db.update_blocked_status(
            info.task_course_id,
            info.student_id,
            request.form.get("block") is not None,
            ((request.form.get("reset") is not None) if info.variant else None),
        )
        info = db.ret_submission_info(id)
        return redirect(url_for("task_info", submission_id=id))

    blocked = db.is_task_course_blocked_for_student(
        info.task_course_id, info.student_id
    )
    subs = db.ret_student_submissions(info.task_course_id, info.student_id)

    system_msgs = [
        sub
        for sub in subs
        if (
            sub.status == db.SubmissionStatus.IGNORED.value
            or (sub.status == db.SubmissionStatus.NEW.value and sub.draft)
        )
    ]

    for msg, prev_msg in zip(system_msgs, system_msgs[1:]):
        msg.prev_timestamp = prev_msg.send_timestamp

    return render_template(
        "submission_check.html",
        info=info,
        blocked=blocked,
        system_msgs=system_msgs,
        subs=subs,
        pictures=db.ret_submission_pictures(id),
        is_birtdate=session.is_birtdate,
        cpu_info=cpu_info,
    )


def task_info_submission(session, spec):
    student_id = spec
    is_student = False
    if session.is_student():
        student_id = session.student_id
        is_student = True
    task_id = request.args.get("task_id")
    if task_id is None:
        return redirect(url_for("task_list"))
    info = db.ret_task_info(task_id, student_id, is_student)
    if info is None:
        return redirect(url_for("task_list"))
    blocked = db.is_task_course_blocked_for_student(info.id, student_id)
    exam_access = None

    task_guard = TaskGuard.Opened
    error_code = None
    if info.is_exam_task:
        exam_sessions = db.ret_exam_sessions(student_id, info.course_id)
        is_exam_session = any(
            session.cookie_uuid == s.cookie_uuid for s, e in exam_sessions
        )
        if len(exam_sessions) == 0 or not is_exam_session:
            task_guard = TaskGuard.ReqAccess
        elif len(exam_sessions) > 1:
            task_guard = TaskGuard.Error
            si_as_bytes = uuid.UUID(session.cookie_uuid).bytes
            si_as_int = int.from_bytes(si_as_bytes, byteorder="big")
            _, exam_now = exam_sessions[0]
            exam_as_bytes = exam_now.name.encode("utf-8")
            exam_as_int = int.from_bytes(exam_as_bytes, byteorder="big")
            error_code = (si_as_int * 17 + exam_as_int * 19) % 9973
            print("Студент перелогинился", error_code)
        course_info = db.ret_task_list_for_course(student_id, info.course_id)
        exam_access = course_info.access_to_exam()
        if not exam_access:
            task_guard = TaskGuard.NoDefenceAdmission
        blocked = blocked or task_guard != TaskGuard.Opened

    exam_hidden = info.is_exam_task and task_guard != TaskGuard.Opened
    exam_now = db.ret_exam_now(info.course_id)

    if not blocked and request.method == "POST":
        submission_content = request.form["submission"]
        if session.exam and exam_now:
            code, expires = time_code(exam_now.course_id)
            if request.form["code"].strip() != code:
                args = dict(request.args)
                args["error_message"] = "Ошибка в\u00A0коде доступа"
                resp = redirect(url_for("task_info", **args))
                resp.set_cookie(
                    SOURCE_CODE_COOKIE_NAME,
                    submission_content,
                    secure=True,
                    httponly=True,
                )
                return resp
        if len(request.form["submission"]) > Limits.MAX_SUBMISSION_SIZE:
            args = dict(request.args)
            args["error_message"] = (
                "Ошибка: длина посылки превышает "
                "допустимый объём 160\u00A0Кбайт."
            )
            return redirect(url_for("task_info", **args))
        now = datetime.datetime.now()
        draft = bool(request.form.get("draft", False))
        submission = {
            "send_timestamp": int(now.timestamp()),
            "check_timestamp": -1,
            "status": db.SubmissionStatus.NEW.value,
            "score": 0,
            "comment": None,
            "student_id": student_id,
            "content": submission_content,
            "task_course_id": task_id,
            "plagiarism": 0,
            "language_id": int(request.form["lang"]),
            "cur_var": info.variant_num,
            "pictures": [
                (file.filename, file.content_type, file.read())
                for file in request.files.getlist("picture")
            ],
            "draft": draft,
        }
        submission_id = db.send_submission(submission)
        db.update_blocked_status(task_id, student_id, not draft)

        headers = dict(request.headers)
        del headers["Content-Length"]
        del headers["Referer"]
        del headers["Cookie"]
        del headers["Content-Type"]
        if "X-Forwarded-For" in headers:
            del headers["X-Forwarded-For"]
        cookies = dict(request.cookies)
        if "session" in cookies:
            del cookies["session"]
        if "session_id" in cookies:
            del cookies["session_id"]
        if "birthdate" in cookies:
            del cookies["birthdate"]
        fingerprint_items = sorted(
            [("Header", k, v) for k, v in headers.items()]
            + [("Cookie", k, v) for k, v in cookies.items()]
        )
        fingerprint = hash_string(repr(fingerprint_items))
        print(
            "SEND SUBMISSION: "
            + f"login={student_id.strip()}, "
            + f"timestamp={now}, "
            + f"ip={request.headers.get('X-Forwarded-For')} "
            + f"submission.id={submission_id} "
            + f"machineid={request.form['machineid']}",
            f"fingerprint5={fingerprint[:10]}",
            flush=True,
        )
        for type_, name, value in fingerprint_items:
            print(type_, name, repr(value), flush=True)

        return redirect(url_for("task_info", task_id=task_id))

    subs = db.ret_student_submissions(task_id, student_id)
    c_id = info.course_id
    student = db.ret_student_by_id(student_id)

    language_names = [name for id_, name in info.languages]
    for sub in subs:
        if sub.language_name in language_names:
            current_lang = sub.language_name
            break
    else:
        current_lang = random.choice(language_names)

    system_msgs = [
        sub for sub in subs if sub.status == db.SubmissionStatus.IGNORED.value
    ]

    if info.variant and info.type == "lab" and len(system_msgs) == 0:
        info.variant_num = "Вариант ещё не выдан"
        info.variant = "<p><h3>Лабораторная работа ещё не выдана</h3></p>"

    if "№№ВАРИАНТ№№" in info.description:
        variant = "<a name='variant'>" + info.variant
        info.description = info.description.replace("№№ВАРИАНТ№№", variant)
        info.description = (
            "<a href='#variant'>"
            + "промотать до&nbsp;индивидуального варианта</a><br>"
            + info.description
        )
        info.variant = None
    if "№№СТУД№№" in info.description:
        info.description = info.description.replace("№№СТУД№№", student_id)

    if len(system_msgs) < 2:
        accept_date = "<лабораторная ещё не сдана>"
    else:
        accept_date = system_msgs[-2].send_timestamp
        accept_date = datetime.datetime.fromtimestamp(accept_date)
        accept_date = format_accept_date(accept_date)

    info.description = info.description.replace("№№ДАТА№№", accept_date)

    student.group = remove_year_from_group(student.group)
    info.description = info.description.replace("№№ФАМИЛИЯ№№", student.surname)
    info.description = info.description.replace("№№ИМЯ№№", student.name)
    # TODO: группа может быть неверной
    info.description = info.description.replace("№№ГРУППА№№", student.group)

    for sub, prev in zip(subs, subs[1:]):
        sub.prev_timestamp = prev.send_timestamp

    for sub in subs:
        sub.pictures.extend(db.ret_submission_pictures(sub.id))

    if is_student:
        for sub in subs:
            if sub.status in (
                db.SubmissionStatus.NEW,
                db.SubmissionStatus.FAILED,
            ):
                if sub.plagcheck_status is not None:
                    sub.plagcheck_status = db.PlagCheckStatus.HIDDEN
            else:
                break

    messages = db.ret_task_messages(student.login, info.ref)
    for m in messages:
        m.sent = datetime.datetime.fromtimestamp(m.sent)

    init_content = request.cookies.get(SOURCE_CODE_COOKIE_NAME, "")
    if not init_content and len(subs) > 0:
        init_content = subs[0].content

    resp = render_template(
        "submission.html",
        Limits=Limits,
        blocked=blocked,
        info=info,
        current_lang=current_lang,
        init_content=init_content,
        show_first_submission=(
            lambda no, sub: no == 0 and sub.status == db.SubmissionStatus.FAILED
        ),
        subs=subs,
        is_student=is_student,
        spec=spec,
        c_id=c_id,
        student=student,
        machineid=str(uuid.uuid4()),
        TaskGuard=TaskGuard,
        task_guard=task_guard,
        error_code=error_code,
        exam_hidden=exam_hidden,
        exam=session.exam and exam_now,
        exam_access=exam_access,
        enumerate=enumerate,
        messages=messages,
        is_sent=lambda m: (
            (is_student and m.reciever == info.teacher)
            or (not is_student and m.reciever == student.login)
        ),
        gram_number=db.gram_number,
        error_message=request.args.get("error_message"),
        is_birtdate=session.is_birtdate,
        cpu_info=None,
    )
    resp = fl.make_response(resp)
    resp.delete_cookie(SOURCE_CODE_COOKIE_NAME)
    return resp


def format_accept_date(accept_date):
    # Возникли проблемы с установкой локали и использованием strftime,
    # поэтому дату формируем вручную
    RU_MONTH = [
        "января",
        "февраля",
        "марта",
        "апреля",
        "мая",
        "июня",
        "июля",
        "августа",
        "сентября",
        "октября",
        "ноября",
        "декабря",
    ]
    accept_date = (
        f"{accept_date.day} "
        f"{RU_MONTH[accept_date.month - 1]} "
        f"{accept_date.year} г."
    )
    return accept_date


@touch_session
def show_picture(submission_id, picture_name):
    session = get_session()
    if not session:
        return redirect(url_for("login"))

    # TODO: проверка права доступа к картинке
    picture = db.ret_submission_picture(submission_id, picture_name)
    if not picture:
        return redirect(url_for("index"))

    response = fl.make_response(picture.data)
    response.headers.set("Content-Type", picture.content_type)
    return response


@touch_session
def course_table():
    session = get_session()
    if not session:
        return redirect(url_for("login"))

    if session.is_student():
        return redirect(url_for("task_list"))
    if request.method == "POST" and request.form["action"] == "cell":
        unlock_timestamp = now_ts()
        type = request.form["type"]
        required = request.form["required"]
        banned = bool(request.form.get("banned", False))
        subm_stat = (
            db.SubmissionStatus.ACCEPTED.value
            if type == "seminar"
            else db.SubmissionStatus.IGNORED.value
        )
        subm_score = request.form.get("score", 0)
        subm_content = "Попытка засчитана"
        if type in ("lab", "lab_locked"):
            subm_content = "Лабораторная работа выдана, можете выполнять"
        elif type == "lab_given":
            subm_content = "Возможность отправки отчёта разблокирована"
        elif required == "1":
            need_score = request.form["need"]
            subm_stat = (
                db.SubmissionStatus.ACCEPTED.value
                if int(subm_score) >= int(need_score)
                else db.SubmissionStatus.BANNED.value
            )
            print(int(subm_score), int(need_score))
        if banned:
            subm_stat = db.SubmissionStatus.BANNED.value
        id_ = request.form["id"]
        task = request.form["task"]
        submission = {
            "send_timestamp": unlock_timestamp,
            "check_timestamp": unlock_timestamp,
            "status": subm_stat,
            "score": subm_score,
            "comment": request.form["comment"],
            "student_id": id_,
            "content": subm_content,
            "task_course_id": task,
            "plagiarism": 0,
            "language_id": 6,
            "cur_var": request.form.get("var_id", None),
            "draft": False,
            "banned": banned,
        }
        db.send_submission(submission)
        if type == "lab_given":
            db.update_blocked_status(task, id_, False)
        return redirect(
            url_for(
                "course_table",
                semester_id=request.args.get("semester_id"),
                course_id=request.args.get("course_id"),
                group_id=request.args.get("group_id"),
            )
        )
    elif request.method == "POST" and request.form["action"] == "student":
        db.update_student_able(request.form["id"], int(request.form["value"]))
        return redirect(
            url_for(
                "course_table",
                semester_id=request.args.get("semester_id"),
                course_id=request.args.get("course_id"),
                group_id=request.args.get("group_id"),
                control="1",
            )
        )
    info, teacher, max_sem_id = db.ret_submission_table(session.teacher_login)
    semester_id = request.args.get("semester_id", default=max_sem_id, type=int)
    if info.get(semester_id) is None:
        return redirect(url_for("course_table"))
    semester = info[semester_id]
    course_id = semester.min_course
    course_id = request.args.get("course_id", default=course_id, type=int)
    if semester.courses.get(course_id) is None:
        return redirect(url_for("course_table"))
    cur_course = semester.courses[course_id]
    gro, _ = sort_by_group_name(cur_course.groups.items())[0]
    gro_arg = request.args.get("group_id", gro, type=int)
    if gro_arg in cur_course.groups:
        gro = gro_arg
    contents = db.ret_submission_table_contents(semester_id, course_id, gro)
    crs_name = cur_course.name
    gro_info = cur_course.groups[gro]
    control = request.args.get("control", default=0) == "1"
    show_markbook = request.args.get("show_markbook", default="0") == "1"
    show_patronymic = request.args.get("show_patronymic", default="0") == "1"

    if not control:
        contents = {
            stud_id: student
            for stud_id, student in contents.items()
            if student.enabled
        }

    names = collections.Counter()
    norm = lambda name: name.replace("ё", "е")
    for student in contents.values():
        names[norm(student.name)] += 1
    for student in contents.values():
        student.unique_name = names[norm(student.name)] == 1

    exam = db.ret_exam_now(course_id)

    return render_template(
        "courses.html",
        info=info,
        id=semester_id,
        crs=course_id,
        gro=gro,
        cont=contents,
        crs_name=crs_name,
        gro_info=gro_info,
        teacher=teacher,
        enumerate=enumerate,
        MAGIC="7gVDb7ofVW",
        SubmissionStatus=db.SubmissionStatus,
        control=control,
        show_markbook=show_markbook,
        exam=exam,
        is_birtdate=session.is_birtdate,
        cpu_info=cpu_info,
        show_patronymic=show_patronymic,
        scores_form=lambda s: db.gram_number(s, "балл", "балла", "баллов"),
    )


@touch_session
def logout():
    session = get_session()
    if session:
        kill_session(session)

    fl.session.clear()
    resp = redirect(url_for("login"))
    resp.delete_cookie(SESSION_COOKIE_NAME)
    return resp


def kill_session(session):
    if session.oauth_access_token != "x":
        oauth_logout(session.oauth_access_token)
    session.active = False
    db.update_session(session)


def format_timestamp(timestamp):
    return datetime.datetime.fromtimestamp(timestamp).strftime(
        "%d.%m.%Y %H:%M:%S"
    )


def format_submission_status(status_draft):
    status, draft = status_draft
    if status == db.SubmissionStatus.NEW.value:
        if not draft:
            return "Ожидает проверки"
        else:
            return "Черновик: тесты не выполняются"
    if status == db.SubmissionStatus.PASSED.value:
        return "Тесты пройдены"
    if status == db.SubmissionStatus.FAILED.value:
        return "Тесты не пройдены"
    if status == db.SubmissionStatus.ACCEPTED.value:
        return "Зачтено"
    if status == db.SubmissionStatus.IGNORED.value:
        return "Системное сообщение"
    return "Отклонено преподавателем"


def format_plagcheck_status(status):
    if status == db.PlagCheckStatus.VERY_SIMILAR_FOUND:
        return "Найдены очень похожие посылки"
    elif status == db.PlagCheckStatus.SIMILAR_FOUND:
        return "Найдены похожие посылки"
    elif status == db.PlagCheckStatus.NO_SIMILAR_FOUND:
        return "Похожих посылок не\u00A0найдено"
    elif status == db.PlagCheckStatus.HIDDEN:
        return "(скрыто)"
    else:
        return "Не\u00A0проверено"


def format_plagcheck_status_short(status):
    assert status != db.PlagCheckStatus.HIDDEN

    if status == db.PlagCheckStatus.VERY_SIMILAR_FOUND:
        return "©©©"
    elif status == db.PlagCheckStatus.SIMILAR_FOUND:
        return "≈©"
    elif status == db.PlagCheckStatus.NO_SIMILAR_FOUND:
        return "0"
    else:
        return "—"


def get_submission_color_class(status_and_plag):
    status, plag, draft = status_and_plag
    if status == db.SubmissionStatus.NEW.value:
        if not draft:
            return "score_waiting"
        else:
            return "score_draft"
    if status == db.SubmissionStatus.PASSED.value:
        if plag is not None:
            return "score_passed"
        else:
            return "score_passed_partial"
    if status == db.SubmissionStatus.FAILED.value:
        if plag is not None:
            return "score_failed"
        else:
            return "score_failed_partial"
    if status == db.SubmissionStatus.ACCEPTED.value:
        return "score_accepted"
    if status == db.SubmissionStatus.BANNED.value:
        return "score_banned"
    if status == db.SubmissionStatus.IGNORED.value:
        return "score_ignored"
    return ""


def get_module_color_class(ok):
    if ok:
        return "score_accepted"
    return ""


def get_language_class(lang):
    return f"language-{lang.lower()}"


def task_type_icon(task_type):
    if task_type in ("lab", "lab_locked"):
        return "\N{LOCK}"
    elif task_type == "lab_given":
        return "\N{MICROSCOPE}"
    elif task_type == "lab_accepted":
        return ""
    elif task_type == "seminar":
        return "\N{MEMO}"
    elif task_type == "rk":
        return "\u5B78"
    else:
        return "0"


def task_type_popup_header(task_type):
    if task_type == "lab":
        return "Лабораторная работа"
    elif task_type == "rk":
        return "Рубежный контроль"
    else:
        return "Семинар"


def remove_year_from_group(group):
    return re.sub(r"\s+\(\d+\)", "", group)


def sort_by_group_name(group_items):
    return sorted(group_items, key=lambda kv: kv[1].name)


def ordered_modules(object_with_modules):
    return sorted(object_with_modules.modules.items())


def ordered_module_values(object_with_modules):
    return [value for no, value in ordered_modules(object_with_modules)]


def ballot_box(value):
    return "\N{BALLOT BOX WITH CHECK}" if value else "\N{BALLOT BOX}"


def unlocks(submissions):
    return sum(
        sub.status == db.SubmissionStatus.IGNORED.value for sub in submissions
    )


@touch_session
def teacher():
    session = get_session()
    if not session:
        return redirect(url_for("login"))

    if not session.is_teacher():
        return redirect(url_for("login"))
    info, teacher, max_sem_id = db.ret_submission_table(session.teacher_login)
    sem_id = int(request.args.get("semester", max_sem_id))
    status = request.args.get("status")
    course = request.args.get("course")
    plag_check_any = "plag_check_any" in request.args
    with_drafts = request.args.get("draft", "none")
    with_drafts = dict(true=True, false=False).get(with_drafts)
    filter = db.SubmissionFilter(
        request.args.get("task"),
        request.args.get("student"),
        course,
        status,
        request.args.get("date_from"),
        request.args.get("time_from"),
        request.args.get("date_to"),
        request.args.get("time_to"),
        plag_check_any,
        sem_id,
        teacher.login,
        with_drafts,
    )
    subs = db.ret_submissions_filtered(filter)
    if status is None:
        selected_status = {"passed": "selected"}
    else:
        selected_status = {status: "selected"}
    if course is None or course == "all":
        selected_course = {"all": "selected"}
    else:
        selected_course = {int(course): "selected"}

    subs_count = db.gram_number(len(subs), "посылка", "посылки", "посылок")

    return render_template(
        "teacher.html",
        subs=subs,
        subs_count=subs_count,
        info=info,
        sem_id=sem_id,
        args=request.args,
        selected_status=selected_status,
        selected_course=selected_course,
        plag_check_any=plag_check_any,
        teacher=teacher,
        SubmissionStatus=db.SubmissionStatus,
        is_birtdate=session.is_birtdate,
        cpu_info=None,
        today=datetime.datetime.now().strftime("%Y-%m-%d"),
    )


@touch_session
def mail():
    session = get_session()
    if not session:
        return redirect(url_for("login"))

    ids = {}
    rev_ids = {}
    person = {}
    relation = {}
    login = (
        session.teacher_login
        if session.is_teacher()
        else db.ret_student_by_id(session.student_id).login
    )
    recievers = db.ret_potential_recievers(login, session.is_teacher())
    idd = 0
    for r in recievers:
        person.update(
            {r.login: (r.surname + " " + r.name + " " + r.patronymic)}
        )
        relation.update({r.login: (r.course + " - " + r.group)})
        ids.update({idd: r.login})
        rev_ids.update({r.login: idd})
        idd += 1
    if request.method == "POST":
        send_timestamp = now_ts()
        reciever = ""
        if "reciever_login" in request.form.keys():
            reciever = request.form["reciever_login"]
        else:
            reciever = ids[int(request.form["reciever"])]

        message = {
            "send_timestamp": send_timestamp,
            "sender": login,
            "reciever": reciever,
            "content": request.form["content"][:1000],
            "task_ref": request.form.get("task_ref", None),
            "prev": request.form.get("prev", -1),
            "seen_timestamp": None,
        }
        db.send_message(message)
        return redirect(url_for("mail"))
    messages = db.ret_messages(login)
    for m in messages:
        m.sent = datetime.datetime.fromtimestamp(m.sent)
    tasks = db.ret_available_tasks(login, session.is_teacher())
    return render_template(
        "mail.html",
        tasks=tasks,
        recievers=recievers,
        messages=messages,
        person=person,
        relation=relation,
        ids=rev_ids,
        is_teacher=session.is_teacher(),
        is_birtdate=session.is_birtdate,
        cpu_info=None,
    )


def list_attaches(submission):
    if submission.attachments_path is None:
        return []
    try:
        return sorted(os.listdir(f"attaches/{submission.attachments_path}"))
    except FileNotFoundError:
        return []


def get_attach(folder, file):
    file_path = f"attaches/{folder}/{file}"
    if os.path.exists(file_path):
        return fl.send_file(file_path)
    else:
        return fl.make_response("File not found", 404)


def oauth_info():
    session = get_session()
    if not session:
        return redirect(url_for("login"))

    person = get_oauth_info(session)
    if person is None:
        return redirect(url_for("index"))

    prop_info = ""
    for scope_id, group_uuid, group_name in person.student_scopes:
        prop_info += f"""
        <p>
            Группа: {group_name}<br>
            <a href="https://eu.bmstu.ru/modules/progress3/group/{group_uuid}/student/{scope_id}">Текущая успеваемость</a>
        </p>"""

    if person.is_teacher:
        prop_info += f"<p>Препод</p>"

    expires = datetime.datetime.fromtimestamp(
        session.expires_timestamp
    ).isoformat()

    text = f"""
<html>
  <head>
    <title>Сведения из ЭУ — {person.name}</title>
    <meta charset="utf-8">
  </head>
  <body>
    ФИО: {person.name}<br>
    Дата рождения: {person.birthdate}<br>
    Email: {person.email}<br>
    Токен доступа: <tt>{session.oauth_access_token[:10]}…{session.oauth_access_token[-10:]}</tt><br>
    Токен протухнет в {expires}<br>
    Токен обновления: <tt>{session.oauth_refresh_token[:10]}</tt><br>
    {prop_info}
    <a href="https://hw.iu9.bmstu.ru/">На главную страницу</a>.
  </body>
</html>"""
    print("oauth_info():")
    print(text, flush=True)
    return text


def get_oauth_info(session):
    req = urllib.request.Request(
        "https://sso.bmstu.ru/portal4/oauth2/userinfo",
        headers={"Authorization": "Bearer " + session.oauth_access_token},
    )
    try:
        resp = urllib.request.urlopen(req, context=SSL_DEFAULT_CONTEXT)
        resp_json = json.loads(resp.read())
        return OAuthPerson(resp_json)

    except urllib.error.HTTPError as e:
        print("Ошибка в oauth_info")
        print(f"Код {e.code}, причина {e.reason}, заголовки:")
        print(*e.headers.items(), sep="\n", flush=True)
        return None


def access_code():
    session = get_session()

    if session and session.is_student():
        exam = db.ret_exam_now_for_student(session.cookie_uuid)
        if not exam:
            return redirect(url_for("index"))

        if request.method == "POST":
            code, expires = time_code(exam.course_id)

            input_code = request.form["code"].strip()
            if input_code == "":
                return redirect(url_for("index"))

            if input_code == code:
                print(
                    "Speed of type access code:",
                    TIME_CODE_UPDATE_INTERVAL - expires,
                )
                session.exam = True
                db.update_session(session)
                return redirect(url_for("task_list", course_id=exam.course_id))
            else:
                error_message = "Неверный код доступа" + repr(input_code)
                print(error_message, flush=True)
                resp = redirect(url_for("access_code"))
                resp.set_cookie(
                    "error_message",
                    error_message,
                    max_age=3,
                    secure=True,
                    httponly=True,
                )
                return resp

        error_message = request.cookies.get("error_message")
        return render_template(
            "access_code.html",
            is_student=True,
            error_message=error_message,
        )
    elif session:
        if "course_id" in request.args:
            fl.session["course_id"] = request.args["course_id"]
            kill_session(session)
            resp = redirect(url_for("access_code"))
            resp.delete_cookie(SESSION_COOKIE_NAME)
            return resp
        else:
            return redirect(url_for("course_table"))
    else:
        if "course_id" in fl.session:
            exam = db.ret_exam_now(fl.session["course_id"])
            if not exam or now_ts() > exam.end_timestamp:
                fl.session.clear()
                return redirect(url_for("index"))

            time_alert = now_ts() > exam.end_timestamp - 10 * 60

            timestamp_from = request.args.get("timestamp_from")
            sub_filter = db.SubmissionFilter(
                status="new",
                plag_check_any=True,
                semester="all",
                with_drafts=False,
            )

            subs = db.ret_submissions_filtered(sub_filter)
            if subs:
                new_timestamp_from = min(map(lambda s: s.send_timestamp, subs))
            else:
                new_timestamp_from = None

            if timestamp_from:
                sub_filter.timestamp_from = int(timestamp_from) - 7
                sub_filter.status = db.SubmissionStatus.PASSED.value
                subs += db.ret_submissions_filtered(sub_filter)
                sub_filter.status = db.SubmissionStatus.FAILED.value
                subs += db.ret_submissions_filtered(sub_filter)

            subs.sort(key=lambda s: (s.send_timestamp, s.id))

            code, expires = time_code(fl.session["course_id"])
            return render_template(
                "access_code.html",
                is_student=False,
                code=code,
                expires="*" * expires,
                subs=subs,
                timestamp_from=new_timestamp_from,
                time_alert=time_alert,
                subs_count=db.gram_number(
                    len(subs), "посылка", "посылки", "посылок"
                ),
                now=datetime.datetime.now().strftime("%H:%M:%S"),
            )
        else:
            return redirect(url_for("index"))
