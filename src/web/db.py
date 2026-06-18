import abc
import array
import dataclasses
import datetime
import enum
import hashlib
import json
import random
import secrets
import sqlite3
import string
import time
import zlib


def hash_string(str_):
    return hashlib.sha224(str_.encode("utf-8")).hexdigest()


DB_FILENAME = "database.db"

CREATE_TABLES_QUERY = """
CREATE TABLE IF NOT EXISTS language (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
) STRICT;

CREATE TABLE IF NOT EXISTS task (
    name TEXT NOT NULL PRIMARY KEY,
    description TEXT NOT NULL,
    enabled INTEGER NOT NULL CHECK ( enabled IN (0, 1) ),
    variant_mode TEXT,
    type TEXT DEFAULT "homework" CHECK (
        type IN ("homework", "lab", "seminar", "rk")
    ),
    same TEXT,
    title TEXT,
    attach_pics INTEGER NOT NULL DEFAULT 0 CHECK(attach_pics IN (0, 1)),
    enable_drafts INTEGER NOT NULL DEFAULT 0 CHECK(attach_pics IN (0, 1))
) STRICT;

CREATE TABLE IF NOT EXISTS task_language (
    task_name TEXT NOT NULL,
    language_id INTEGER NOT NULL,
    FOREIGN KEY (task_name) REFERENCES task(name),
    FOREIGN KEY (language_id) REFERENCES language(id),
    PRIMARY KEY (task_name, language_id)
) STRICT;

CREATE TABLE IF NOT EXISTS task_variant (
    name TEXT NOT NULL,
    task_name TEXT NOT NULL,
    description TEXT NOT NULL,
    FOREIGN KEY (task_name) REFERENCES task(name),
    PRIMARY KEY(name, task_name)
) STRICT;

CREATE TABLE IF NOT EXISTS task_student_variant (
    task_name TEXT NOT NULL,
    variant_name TEXT NOT NULL,
    student_id TEXT NOT NULL,
    FOREIGN KEY (task_name) REFERENCES task(name),
    FOREIGN KEY (student_id) REFERENCES student(mark_book_id)
) STRICT;

CREATE TABLE IF NOT EXISTS semester (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    "order" INTEGER NOT NULL UNIQUE, /* 202402, 202409… */
    active INTEGER NOT NULL CHECK ( active IN (0, 1) )
) STRICT;

CREATE TABLE IF NOT EXISTS course (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    semester_id INTEGER NOT NULL,
    CONSTRAINT unq_course UNIQUE (name, semester_id),
    FOREIGN KEY (semester_id) REFERENCES semester(id)
) STRICT;

CREATE TABLE IF NOT EXISTS module (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    course_id INTEGER NOT NULL,
    number INTEGER NOT NULL,
    min_score INTEGER NOT NULL,
    title TEXT,
    CONSTRAINT unq_module UNIQUE (number, course_id),
    FOREIGN KEY (course_id) REFERENCES course(id)
) STRICT;

CREATE TABLE IF NOT EXISTS task_course (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    score INTEGER NOT NULL,
    min_score INTEGER DEFAULT NULL,
    required INT NOT NULL DEFAULT 0 CHECK (required IN (0,1)),
    "order" INTEGER NOT NULL,
    task_name TEXT NOT NULL,
    module_id INTEGER NOT NULL,
    CONSTRAINT unq UNIQUE (task_name, module_id),
    FOREIGN KEY (task_name) REFERENCES task(name),
    FOREIGN KEY (module_id) REFERENCES module(id)
) STRICT;

CREATE TABLE IF NOT EXISTS student (
    mark_book_id TEXT NOT NULL PRIMARY KEY,
    surname TEXT NOT NULL,
    name TEXT NOT NULL,
    patronymic TEXT NOT NULL,
    enabled INTEGER DEFAULT 1 CHECK (enabled IN (0, 1)),
    login TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL,
    eu_uuid TEXT UNIQUE
) STRICT;

CREATE TABLE IF NOT EXISTS student_task_course_blocked (
    student_id TEXT NOT NULL,
    task_course_id INTEGER NOT NULL,
    FOREIGN KEY (student_id) REFERENCES student(mark_book_id),
    FOREIGN KEY (task_course_id) REFERENCES task_course(id),
    PRIMARY KEY (student_id, task_course_id)
) STRICT;

CREATE TABLE IF NOT EXISTS "group" (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    semester_id INTEGER NOT NULL,
    eu_uuid TEXT,
    CONSTRAINT unq_group UNIQUE (name, semester_id),
    FOREIGN KEY (semester_id) REFERENCES semester(id)
) STRICT;

CREATE UNIQUE INDEX IF NOT EXISTS group_eu_uuid_semester
ON "group" (
    semester_id,
    eu_uuid
);

CREATE TABLE IF NOT EXISTS student_group (
    student_id TEXT NOT NULL,
    group_id INTEGER NOT NULL,
    FOREIGN KEY (student_id) REFERENCES student(mark_book_id),
    FOREIGN KEY (group_id) REFERENCES "group"(id),
    PRIMARY KEY (student_id, group_id)
) STRICT;

CREATE TABLE IF NOT EXISTS submission (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    send_timestamp INTEGER NOT NULL,
    check_timestamp INTEGER NOT NULL,
    status INTEGER NOT NULL CHECK ( status >= 0 AND status < 6 ),
    score INTEGER NOT NULL,
    comment TEXT,
    plagiarism INTEGER NOT NULL CHECK ( plagiarism IN (0, 1) ),
    plagdb_path TEXT,
    student_id TEXT NOT NULL,
    content TEXT NOT NULL,
    output TEXT,
    task_course_id INTEGER NOT NULL,
    language_id INTEGER NOT NULL,
    plagcheck_status INTEGER CHECK (
        plagcheck_status IS NULL OR plagcheck_status IN (0, 1, 2)
    ),
    plagcheck_report TEXT,
    attachments_path TEXT,
    plagcheck_report_zip BLOB,
    current_variant TEXT DEFAULT NULL,
    plagcheck_report_version TEXT DEFAULT NULL,
    tests_ok INTEGER CHECK (tests_ok IS NULL OR tests_ok IN (0, 1)),
    draft INTEGER NOT NULL CHECK (draft in (0, 1)) DEFAULT 0,
    FOREIGN KEY (student_id) REFERENCES student(mark_book_id),
    FOREIGN KEY (task_course_id) REFERENCES task_course(id),
    FOREIGN KEY (language_id) REFERENCES language(id)
) STRICT;

CREATE TABLE IF NOT EXISTS attached_picture (
    hash TEXT PRIMARY KEY NOT NULL,
    picture BLOB NOT NULL
) STRICT;

CREATE TABLE IF NOT EXISTS submission_picture (
    submission_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    content_type TEXT NOT NULL,
    hash TEXT NOT NULL,
    FOREIGN KEY (submission_id) REFERENCES submission(id),
    FOREIGN KEY (hash) REFERENCES attached_picture(hash),
    PRIMARY KEY (submission_id, name)
) STRICT;

CREATE TABLE IF NOT EXISTS teacher (
    login TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    surname TEXT NOT NULL,
    patronymic TEXT DEFAULT NULL,
    password TEXT NOT NULL,
    bmstu_email TEXT UNIQUE
) STRICT;

CREATE TABLE IF NOT EXISTS teacher_course_group (
    teacher_login TEXT NOT NULL,
    course_id INTEGER NOT NULL,
    group_id INTEGER NOT NULL,
    FOREIGN KEY (teacher_login) REFERENCES teacher(login),
    FOREIGN KEY (course_id) REFERENCES course(id),
    FOREIGN KEY (group_id) REFERENCES "group"(id)
) STRICT;

CREATE UNIQUE INDEX IF NOT EXISTS teacher_course_group_unique
ON teacher_course_group (
    teacher_login,
    course_id,
    group_id
);

CREATE TABLE IF NOT EXISTS message (
    message_id INTEGER PRIMARY KEY AUTOINCREMENT,
    content TEXT,
    sender_id TEXT NOT NULL,
    reciever_id TEXT NOT NULL,
    send_timestamp INTEGER NOT NULL,
    seen_timestamp INTEGER DEFAULT NULL,
    task_ref TEXT DEFAULT NULL,
    prev_message INTEGER DEFAULT NULL,
    CONSTRAINT unq_message UNIQUE (sender_id, reciever_id, send_timestamp)
) STRICT;

CREATE TABLE IF NOT EXISTS session (
    cookie_uuid TEXT NOT NULL PRIMARY KEY,
    student_id TEXT,
    teacher_login TEXT,
    open_timestamp INTEGER NOT NULL,
    expires_timestamp INTEGER NOT NULL,
    active INTEGER NOT NULL CHECK ( active IN (0, 1) ),
    oauth_access_token TEXT NOT NULL,
    oauth_token_expires INTEGER NOT NULL,
    oauth_refresh_token TEXT NOT NULL,
    exam INTEGER NOT NULL CHECK ( exam IN (0, 1) ),
    FOREIGN KEY (student_id) REFERENCES student(mark_book_id),
    FOREIGN KEY (teacher_login) REFERENCES teacher(login)
) STRICT;

CREATE TABLE IF NOT EXISTS exam (
    name TEXT NOT NULL,
    course_id INTEGER NOT NULL,
    start_timestamp INTEGER NOT NULL,
    end_timestamp INTEGER NOT NULL,
    CONSTRAINT valid_ts CHECK (start_timestamp <= end_timestamp),
    FOREIGN KEY (course_id) REFERENCES course(id),
    PRIMARY KEY (name, course_id)
) STRICT;

INSERT OR IGNORE INTO language (id, name) VALUES
    (1, 'C'),
    (2, 'Scheme'),
    (3, 'Go'),
    (4, 'Java'),
    (5, 'C++'),
    (6, 'Markdown');

"""


random.seed()


def compress_string(s):
    if s is None:
        return None

    b = zlib.compress(s.encode(encoding="utf-8"))
    sl = len(s)
    bl = len(b)
    p = 100.0 * bl / sl
    print(f"DB: string {sl} chars was compressed to {bl} bytes ({p:.5} %).")
    return b


def decompress_string(b):
    return zlib.decompress(b).decode(encoding="utf-8")


def decompress_plagcheck_report(plain, zipped, version):
    if version == "v2":
        assert zipped is not None
        binary = zlib.decompress(zipped)
        return Plagreport(dec=Decoder(binary)).json()
    elif zipped:
        return json.loads(decompress_string(zipped))
    elif plain:
        return json.loads(plain)
    else:
        return None


class PlagCheckStatus(enum.IntEnum):
    HIDDEN = -1
    NO_SIMILAR_FOUND = 0
    SIMILAR_FOUND = 1
    VERY_SIMILAR_FOUND = 2


class SubmissionStatus(enum.IntEnum):
    NEW = 0
    PASSED = 1
    FAILED = 2
    ACCEPTED = 3
    BANNED = 4
    IGNORED = 5


class Task:
    def __init__(
        self,
        name: str,
        description: str,
        enabled: bool,
        languages: list[str],
        var_mode,
        *,
        type="homework",
        same=None,
        title=None,
        attach_pics=False,
        enable_drafts=False,
    ):
        self.name = name
        self.description = description
        self.enabled = enabled
        self.languages = languages
        self.variant_mode = var_mode
        self.type = type
        self.same = same
        self.title = title
        self.attach_pics = attach_pics
        self.enable_drafts = enable_drafts


class Variant:
    def __init__(self, task_name: str, var_name: str, description: str):
        self.task_name = task_name
        self.var_name = var_name
        self.description = description


class Student:
    def __init__(
        self, mark, surname, name, patr, group, enabled, log, pwd, uuid
    ):
        self.mark_book_id = mark
        self.surname = surname
        self.name = name
        self.patronymic = patr
        self.group = group
        self.enabled = enabled
        self.login = log
        self.password = pwd
        self.uuid = uuid


class Teacher:
    def __init__(self, surname, name, patronymic, login, password, email):
        self.surname = surname
        self.name = name
        self.patronymic = patronymic
        self.login = login
        self.password = password
        self.email = email


class StudentGroupInfo:
    def __init__(self, id, sname, name, patr, group_id, group_name, sem):
        self.mark_book_id = id
        self.surname = sname
        self.name = name
        self.patronymic = patr
        self.semester_id = sem
        self.group_id = group_id
        self.group_name = group_name


def skip_version(taskname):
    return taskname.split("/")[-1].split("@")[0]


class TaskBase(abc.ABC):
    def count_for_exam(self):
        return any(
            sub.status == SubmissionStatus.ACCEPTED
            or (
                sub.status == SubmissionStatus.PASSED
                and sub.plagcheck_status is not None
                and sub.plagcheck_status < 2
            )
            for sub in self.submissions
        )


class TaskCourse(TaskBase):
    def __init__(
        self,
        id_,
        score,
        ref,
        desc,
        enabled,
        type_,
        min_score,
        required,
        title,
        course_id,  # XXX хак
    ):
        self.id = id_
        self.ref = ref
        self.name = title or skip_version(ref)
        self.score = score
        self.enabled = enabled
        self.type = type_
        self.min_score = min_score
        self.required = required
        self.submissions = []
        self.course_id = course_id  # XXX хак

    def is_rk_ok(self):
        return not self.required or (
            self.best_submission is not None
            and (
                not self.min_score
                or self.best_submission.score >= self.min_score
            )
            and self.best_submission.status == 3
        )

    def lab_type(self):
        assert self.type == "lab"
        nignored = sum(
            sub.status == SubmissionStatus.IGNORED for sub in self.submissions
        )
        nbanned = sum(
            sub.status == SubmissionStatus.BANNED for sub in self.submissions
        )
        if len(self.submissions) == nignored or nignored == nbanned == 1:
            return {
                0: "lab_locked",
                1: "lab_given",
                2: "lab_accepted",
            }.get(nignored, "lab_accepted")
        else:
            return None

    @property
    def best_submission(self):
        best_key = lambda sub: (sub.score, sub.send_timestamp)
        best_sub = max(self.submissions, key=best_key, default=None)
        systems = [
            sub
            for sub in self.submissions
            if sub.status == SubmissionStatus.IGNORED
        ]
        if (
            self.type == "lab"
            and best_sub
            and best_sub.status == SubmissionStatus.BANNED
            and len(systems) == 1
        ):
            return None
        else:
            # XXX хак
            if (
                self.course_id == 1339
                and not self.required
                and best_sub is not None
                and best_sub.status == SubmissionStatus.PASSED
            ):
                best_sub.score = self.score
            return best_sub


class Module:
    def __init__(self, min_score, title):
        self.min_score = min_score
        self.title = title
        self.tasks = []

    def append_task(self, task):
        for known in self.tasks:
            if known.id == task.id:
                task = known
                break
        else:
            self.tasks.append(task)
        return task

    def get_student_score(self):
        res = 0
        for task in self.tasks:
            if task.best_submission is not None:
                res += task.best_submission.score
        return res

    def get_max_score(self):
        return sum(task.score for task in self.tasks)

    def are_rks_ok(self):
        return all(task.is_rk_ok() for task in self.tasks)

    def ok(self):
        scores_ok = self.get_student_score() >= self.min_score
        return scores_ok and (self.are_rks_ok())

    def access_to_exam(self):
        return tasks_access_to_exam(self.tasks, self.title)


def tasks_access_to_exam(tasks, title=None):
    count_for_exam = sum(task.count_for_exam() for task in tasks)
    if title:
        print(title, count_for_exam)
    return count_for_exam >= len(tasks) / 2


class Course:
    def __init__(self, id_, teacher_surname, teacher_name, teacher_patronymic):
        self.id = id_
        self.modules = {}
        self.teacher_surname = teacher_surname
        self.teacher_name = teacher_name
        self.teacher_patronymic = teacher_patronymic

    def get_student_score(self):
        res = 0
        for module in self.modules.values():
            res += module.get_student_score()
        return res

    def __all(self, pred):
        return all(pred(module) for module in self.modules.values())

    def ok(self):
        return self.__all(lambda module: module.ok())

    def access_to_exam(self):
        print("Course.access_to_exam()")
        return self.__all(lambda module: module.access_to_exam())


class TaskInfo:
    def __init__(
        self,
        id_,
        ref,
        title,
        description,
        enabled,
        course_name,
        course_id,
        type_,
        min_score,
        required,
        teacher,
        attach_pics,
        enable_drafts,
        languages,
    ):
        self.id = id_
        self.ref = ref
        self.name = title or skip_version(ref)
        self.description = description
        self.enabled = enabled
        self.course_name = course_name
        self.course_id = course_id
        self.type = type_
        self.min_score = min_score
        self.required = required
        self.teacher = teacher
        self.attach_pics = attach_pics
        self.enable_drafts = enable_drafts
        self.languages = languages
        self.variant = None
        self.variant_num = None
        self.is_exam_task = False


class SubmissionFilter:
    def __init__(
        self,
        task=None,
        student=None,
        course=None,
        status=None,
        date_from=None,
        time_from=None,
        date_to=None,
        time_to=None,
        plag_check_any=True,
        semester=None,
        teacher=None,
        with_drafts=None,
    ):
        is_none = lambda x: (x == None or x == "" or x == "all")

        self.task = None if is_none(task) else task
        [self.student_surname, self.student_name, self.student_patronymic] = (
            [None, None, None]
            if student == None
            else [
                part.replace("ё", "е")
                for part in student.split(" ")
                if part != ""
            ]
            + [None, None, None]
        )[:3]
        self.course = None if is_none(course) else course
        statuses = {
            "all": None,
            "new": SubmissionStatus.NEW.value,
            "passed": SubmissionStatus.PASSED.value,
            "failed": SubmissionStatus.FAILED.value,
            "accepted": SubmissionStatus.ACCEPTED.value,
            "banned": SubmissionStatus.BANNED.value,
            "ignored": SubmissionStatus.IGNORED.value,
        }
        self.status = statuses.get(status, 1)

        if is_none(time_from):
            time_from = "0:0"
        if is_none(time_to):
            time_to = "23:59"

        def create_timestamp(date, time):
            fields = list(map(int, date.split("-")))[:3]
            fields += list(map(int, time.split(":")))[:2]
            return datetime.datetime(*fields).timestamp()

        self.timestamp_from = (
            None
            if is_none(date_from)
            else create_timestamp(date_from, time_from)
        )
        self.timestamp_to = (
            None if is_none(date_to) else create_timestamp(date_to, time_to)
        )
        self.plag_check_any = plag_check_any

        if semester == None or semester == "":
            self.semester = "max"
        elif semester == "all":
            self.semester = None
        else:
            self.semester = semester

        self.teacher = teacher
        self.with_drafts = with_drafts


class SubmissionBase:
    def status_and_plag(self):
        return (self.status, self.plagcheck_status, self.draft)


class SubmissionInfo(SubmissionBase):
    def __init__(
        self,
        id,
        send_timestamp,
        check_timestamp,
        status,
        score,
        comment,
        plagiarism,
        plagdb_path,
        student_id,
        student_surname,
        student_name,
        student_patronymic,
        student_group,
        student_semester,
        content,
        output,
        task_course_id,
        task_course_task_name,
        course_id,
        course_name,
        language_id,
        language,
        plagcheck_status,
        draft,
        attachments_path,
    ):
        self.id = id
        self.send_timestamp = send_timestamp
        self.check_timestamp = check_timestamp
        self.status = status
        self.score = score
        self.comment = comment
        self.student_id = student_id
        self.student_surname = student_surname
        self.student_name = student_name
        self.student_patronymic = student_patronymic
        self.student_group = student_group
        self.student_semester = student_semester
        self.plagiarism = plagiarism
        self.plagdb_path = plagdb_path
        self.content = content
        self.output = output
        self.task_course_id = task_course_id
        self.course_id = course_id
        self.course_name = course_name
        self.task_course_task_name = task_course_task_name
        self.language_id = language_id
        self.language_name = language
        self.plagcheck_status = plagcheck_status
        self.draft = draft
        self.attachments_path = attachments_path
        self.prev_timestamp = None
        self.pictures = []

    def strdelta(self):
        if self.prev_timestamp:
            delta = self.send_timestamp - self.prev_timestamp
            parts = []
            for dur in (60, 60, 24, 7):
                parts.append(delta % dur)
                delta //= dur
            seconds, minutes, hours, days, weeks = *parts, delta

            def measure(value, singular, twice, plural):
                if value != 0:
                    return [gram_number(value, singular, twice, plural)]
                else:
                    return []

            parts = []
            # подразумевается слово «через»
            parts += measure(weeks, "неделю", "недели", "недель")
            parts += measure(days, "день", "дня", "дней")
            parts += measure(hours, "час", "часа", "часов")
            parts += measure(minutes, "минуту", "минуты", "минут")
            parts += measure(seconds, "секунду", "секунды", "секунд")

            return " ".join(parts)
        else:
            return None


def gram_number(value, singular, twice, plural):
    if 11 <= value % 100 <= 19:
        flexion = plural
    elif value % 10 == 1:
        flexion = singular
    elif 2 <= value % 10 <= 4:
        flexion = twice
    else:
        flexion = plural
    return f"{value}\u00A0{flexion}"


class STISemester:  # SemesterTableInfo
    def __init__(self, s_id, s_name, s_active, s_order):
        self.id = s_id
        self.name = s_name
        self.active = s_active
        self.order = s_order
        self.min_course = -1
        self.courses = {}


class STICourse:
    def __init__(self, c_id, c_name):
        self.id = c_id
        self.name = c_name
        self.groups = {}


class STIGroup:
    def __init__(self, g_id, g_name, eu_uuid):
        self.id = g_id
        self.name = g_name
        self.eu_uuid = eu_uuid
        self.modules = {}


class STIStudent:
    def __init__(self, id, surname, name, patronymic, enabled):
        self.mark_book_id = id
        self.name = name
        self.surname = surname
        self.patronymic = patronymic
        self.enabled = enabled
        self.course_score = 0
        self.modules = {}
        self.unique_name = True

    def __all(self, pred):
        return all(map(pred, self.modules.values()))

    def ok(self):
        return self.__all(lambda module: module.ok())

    def defence_admission(self):
        return self.__all(lambda module: module.defence_admission())


class STIModule:
    def __init__(self, id, number, min_score):
        self.id = id
        self.number = number
        self.min_score = min_score
        self.full_score = 0
        self.tasks = {}

    def get_max_score(self):
        return sum(task.score for task in self.tasks.values())

    @property
    def full_score_adj(self):
        value = min(self.full_score, self.get_max_score())
        return str(value) if value else ""

    @property
    def hw_progress(self):
        if self.ok():
            return 3
        elif self.defence_admission():
            return 2
        else:
            return 1

    def get_rks(self):
        for task in self.tasks.values():
            if task.required:
                if (
                    len(task.submissions) > 0
                    and task.submissions[0].id is not None
                ):
                    if (
                        task.min_score
                        and task.submissions[0].score < task.min_score
                    ) or task.submissions[0].status != 3:
                        return False
                else:
                    return False
        return True

    def ok(self):
        return self.full_score >= self.min_score and self.get_rks()

    def defence_admission(self):
        return tasks_access_to_exam(self.tasks.values())


class STITask(TaskBase):
    def __init__(
        self, id_, score, name, title, enabled, type_, min_score, required
    ):
        self.id = id_
        self.score = score
        self.name = name
        self.title = title or skip_version(name)
        self.enabled = enabled
        self.current_highest_score = 0
        self.submissions = []
        self.type = type_
        self.var_id = None
        self.variant = None
        self.min_score = min_score
        self.required = required

    def type_stage(self):
        if self.type == "lab":
            count_ignored = sum(
                sub.status == SubmissionStatus.IGNORED.value
                for sub in self.submissions
            )
            result = {0: "lab_locked", 1: "lab_given"}
            return result.get(count_ignored, "lab")
        else:
            return self.type

    def for_teacher_click(self):
        if self.type_stage() in ("rk", "seminar"):
            return (
                not any(sub.score != 0 for sub in self.submissions)
                or self.rk_rewrite()
            )
        else:
            return self.type_stage() in ("lab_given", "lab_locked")

    def rk_rewrite(self):
        return (
            self.type_stage() == "rk"
            and self.with_scores()
            and self.submissions[0].status == SubmissionStatus.BANNED
        )

    def with_scores(self):
        return any(
            sub.status != SubmissionStatus.IGNORED.value or sub.score > 0
            for sub in self.submissions
        )

    @property
    def submissions_status(self):
        if (
            not self.for_teacher_click()
            and self.with_scores()
            or self.rk_rewrite()
        ):
            return self.submissions[0].status_and_plag()
        else:
            return (None, None, False)

    @property
    def name_wo_version(self):
        return skip_version(self.name)


class STISubmission(SubmissionBase):
    def __init__(self, id, status, score, plagiarism, pl_check, draft):
        self.id = id
        self.status = status
        self.score = score
        self.plagiarism = plagiarism
        self.plagcheck_status = pl_check
        self.draft = draft


@dataclasses.dataclass
class Session:
    cookie_uuid: str
    student_id: str | None
    teacher_login: str | None
    open_timestamp: int
    expires_timestamp: int
    active: bool
    oauth_access_token: str
    oauth_token_expires: int
    oauth_refresh_token: str
    exam: bool = False

    def __post_init__(self):
        self.birthdate = None

    def is_student(self):
        return self.student_id is not None

    def is_teacher(self):
        return self.teacher_login is not None

    def debug_str(self):
        ftime = lambda ts: datetime.datetime.fromtimestamp(ts).isoformat()
        result = self.cookie_uuid

        if self.student_id:
            result += ", student:" + self.student_id
        if self.teacher_login:
            result += ", teacher:" + self.teacher_login

        result += ", " + ftime(self.open_timestamp)
        result += "..." + ftime(self.expires_timestamp)
        result += ", " + ("open" if self.active else "close")

        return result

    def is_birtdate(self):
        if not self.birthdate:
            return False
        today = datetime.datetime.now()
        try:
            year, month, day = map(int, self.birthdate.split("-"))
            return (today.month, today.day) == (month, day)
        except:
            return False


class SubmissionCheckInfo:
    def __init__(
        self,
        id,
        send_timestamp,
        status,
        student_id,
        score,
        comment,
        student_surname,
        student_name,
        student_patronymic,
        group_id,
        group_name,
        content,
        output,
        task_course_id,
        task_name,
        task_course_score,
        course_id,
        semester_id,
        language_id,
        language_name,
        plagiarism,
        plagcheck_status,
        plagcheck_report,
        plagcheck_report_zip,
        plagcheck_report_version,
        attachments_path,
        type,
        min_score,
        variant_mode,
        required,
        cur_var,
    ):
        self.id = id
        self.send_timestamp = send_timestamp
        self.status = status
        self.student_id = student_id
        self.score = score
        self.comment = comment
        self.student_surname = student_surname
        self.student_name = student_name
        self.student_patronymic = student_patronymic
        self.group_id = group_id
        self.group_name = group_name
        self.content = content
        self.output = output
        self.task_course_id = task_course_id
        self.task_name = task_name
        self.task_course_score = task_course_score
        self.course_id = course_id
        self.semester_id = semester_id
        self.language_id = language_id
        self.language_name = language_name
        self.plagiarism = plagiarism
        self.plagcheck_status = plagcheck_status
        self.plagcheck_report = decompress_plagcheck_report(
            plagcheck_report,
            plagcheck_report_zip,
            plagcheck_report_version,
        )
        self.attachments_path = attachments_path
        self.variant = None
        self.type = type
        self.min_score = min_score
        self.variant_mode = variant_mode
        self.required = required
        self.cur_var = cur_var


class Coder:
    def __init__(self):
        self.str_map = {}
        self.bytes = bytearray()

    def int(self, value):
        valbytes = bytearray()
        valbytes.append((value & 0x7F) | 0x80)
        value >>= 7
        while value > 0:
            valbytes.append(value & 0x7F)
            value >>= 7
        self.bytes.extend(reversed(valbytes))

    def str(self, value):
        value = value.encode("utf-8")
        if value in self.str_map:
            self.int(2 * self.str_map[value] + 0)
        else:
            self.str_map[value] = len(self.str_map)
            self.int(2 * len(value) + 1)
            self.bytes.extend(value)

    def path(self, value):
        parts = value.split("/")
        self.int(len(parts))
        for part in parts:
            self.str(part)


class Decoder:
    def __init__(self, bytes_):
        self.bytes = bytes_
        self.pos = 0
        self.str_map = []

    def int(self):
        value = 0
        while True:
            byte = self.bytes[self.pos]
            self.pos += 1
            value = (value << 7) | (byte & 0x7F)
            if byte & 0x80:
                break
        return value

    def str(self):
        rep = self.int()
        if rep % 2 == 0:
            value = self.str_map[rep // 2]
        else:
            len_ = rep // 2
            value = self.bytes[self.pos : self.pos + len_]
            self.pos += len_
            self.str_map.append(value)
        return value.decode("utf-8")

    def path(self):
        parts = [None] * self.int()
        for i, _ in enumerate(parts):
            parts[i] = self.str()
        return "/".join(parts)


class Plagreport:
    __slots__ = ("items",)

    def __init__(self, *, json=None, dec=None):
        assert json is not None or dec

        if json is not None:
            self.items = [PlagreportItem(json=item) for item in json]
        else:
            self.items = [None] * dec.int()
            for i, _ in enumerate(self.items):
                self.items[i] = PlagreportItem(dec=dec)

    def stat(self):
        count_of_above = {}
        max_common_shingles, min_common_shingles = {}, {}
        for percent in (0.40, 0.35, 0.30, 0.25, 0.20, 0.15, 0.10, 0.05, 0.00):
            count_of_above.setdefault(percent, 0)
            mxcs, mncs = 0, 1.01  # max/min common shingles for percent
            for item in self.items:
                if item.percent() >= percent:
                    count_of_above[percent] += 1
                    mncs = min(mncs, item.common_shingles_right())
                if item.percent() <= percent:
                    mxcs = max(mxcs, item.common_shingles_right())
            max_common_shingles[percent] = mxcs
            min_common_shingles[percent] = mncs
        nitems = len(self.items) or 1
        count_of_above = {
            percent: count / nitems
            for (percent, count) in count_of_above.items()
        }

        count_of_above = "|".join(
            map(lambda pp: f"{pp[0]:.0%} {pp[1]:7.2%}", count_of_above.items())
        )
        max_common_shingles = "|".join(
            f"{pp[0]:.0%} {pp[1]:7.2%}" for pp in max_common_shingles.items()
        )
        min_common_shingles = "|".join(
            f"{pp[0]:.0%} {pp[1]:7.2%}" for pp in min_common_shingles.items()
        )
        return count_of_above, max_common_shingles, min_common_shingles

    def cleanup(self, threshold):
        self.items = [
            item for item in self.items if item.percent() >= threshold
        ]

    def json(self):
        return [item.json() for item in self.items]

    def code(self, cod):
        cod.int(len(self.items))
        for item in self.items:
            item.code(cod)


class PlagreportItem:
    __slots__ = (
        "my",
        "common_shingles",
        "shingle_length",
        "left_file",
        "right_file",
        "tiles",
        "percent_cached",
    )

    def __init__(self, *, json=None, dec=None):
        assert json or dec

        if json:
            self.my = json["my"]
            self.common_shingles = json.get("common_shingles", 0)
            self.shingle_length = json.get("shingle_length", 0)
            self.left_file = PlagreportSource(json=json["left_file"])
            self.right_file = PlagreportSource(json=json["right_file"])
            self.tiles = [PlagreportTile(json=tile) for tile in json["tiles"]]
        else:
            self.my = bool(dec.int())
            self.common_shingles = 0
            self.shingle_length = 0
            self.left_file = PlagreportSource(dec=dec)
            self.right_file = PlagreportSource(dec=dec)
            self.tiles = [None] * dec.int()
            for i, _ in enumerate(self.tiles):
                self.tiles[i] = PlagreportTile(dec=dec)
        self.percent_cached = None

    def percent(self):
        if self.percent_cached is None:
            total_len = sum(map(lambda tile: tile.length, self.tiles))
            self.percent_cached = (
                2 * total_len / (self.left_file.length + self.right_file.length)
            )
        return self.percent_cached

    def common_shingles_right(self):
        return self.common_shingles / (
            self.right_file.length - self.shingle_length + 1
        )

    def json(self):
        return dict(
            from_binary=True,
            my=self.my,
            left_file=self.left_file.json(),
            right_file=self.right_file.json(),
            tiles=[tile.json() for tile in self.tiles],
        )

    def code(self, cod):
        cod.int(self.my)
        self.left_file.code(cod)
        self.right_file.code(cod)
        cod.int(len(self.tiles))
        for tile in self.tiles:
            tile.code(cod)


class PlagreportSource:
    __slots__ = ("filename", "length")

    def __init__(self, *, json=None, dec=None):
        assert json or dec

        if json:
            self.filename = json["filename"]
            self.length = json["length"]
        else:
            self.filename = dec.path()
            self.length = dec.int()

    def json(self):
        return dict(filename=self.filename, length=self.length)

    def code(self, cod):
        cod.path(self.filename)
        cod.int(self.length)


class PlagreportTile:
    __slots__ = ("length", "left", "right")

    def __init__(self, *, json=None, dec=None):
        assert json or dec

        if json:
            self.length = json["length"]
            self.left = PlagreportFrag(json=json["left"])
            self.right = PlagreportFrag(json=json["right"])
        else:
            self.length = dec.int()
            self.left = PlagreportFrag(dec=dec)
            self.right = PlagreportFrag(dec=dec)

    def json(self):
        return dict(
            length=self.length,
            left=self.left.json(),
            right=self.right.json(),
        )

    def code(self, cod):
        cod.int(self.length)
        self.left.code(cod)
        self.right.code(cod)


class PlagreportFrag:
    __slots__ = ("starting", "following")

    def __init__(self, *, json=None, dec=None):
        assert json or dec

        if json:
            self.starting = PlagreportCoords(json=json["starting"])
            self.following = PlagreportCoords(json=json["following"])
        else:
            self.starting = PlagreportCoords(dec=dec)
            self.following = PlagreportCoords(dec=dec)

    def json(self):
        return dict(
            starting=self.starting.json(),
            following=self.following.json(),
        )

    def code(self, cod):
        self.starting.code(cod)
        self.following.code(cod)


class PlagreportCoords:
    __slots__ = ("line", "col")

    def __init__(self, *, json=None, dec=None):
        assert json or dec
        if json:
            self.line = json["line"]
            self.col = json["col"]
        else:
            self.line = dec.int()
            self.col = dec.int()

    def json(self):
        return dict(line=self.line, col=self.col)

    def code(self, cod):
        cod.int(self.line)
        cod.int(self.col)


@dataclasses.dataclass
class Exam:
    name: str
    course_id: int
    start_timestamp: int
    end_timestamp: int

    @property
    def start(self):
        return datetime.datetime.fromtimestamp(self.start_timestamp)

    @property
    def end(self):
        return datetime.datetime.fromtimestamp(self.end_timestamp)


class APISemester:
    def __init__(self, name, active, *, order):
        self.name = name
        self.active = active
        self.courses = []
        self.groups = []
        with ManagedStorageConnection() as conn:
            conn.create_semester(name, active, order)
            conn.commit()

    def add_groups(self, groups, student_uuids=None):
        self.groups.extend(groups.keys())
        with ManagedStorageConnection() as conn:
            conn.add_groups(self.name, groups, student_uuids)
            conn.commit()

    def add_course(self, name, modules, exams=()):
        self.courses.append(name)
        with ManagedStorageConnection() as conn:
            conn.add_course(self.name, name, modules, exams)
            conn.commit()

    def add_teachers(self, teachers):
        with ManagedStorageConnection() as conn:
            conn.add_teachers(self.name, teachers)
            conn.commit()


class APIModule:
    def __init__(self, number, min_score, tasks, *, title=None):
        self.number = number
        self.min_score = min_score
        self.tasks = tasks
        self.title = title


class APITask:
    def __init__(self, name, order, score, required=False, delete=False):
        self.name = name
        self.order = order
        if isinstance(score, int):
            self.score = score
            self.min_score = None
        else:
            self.min_score = score[0]
            self.score = score[1]
        self.required = required
        self.delete = delete


class APIStudent:
    def __init__(
        self, sur, name, patr, login, password, enabled=True, uuid=None
    ):
        if not password:
            alphabet = string.ascii_letters + string.digits
            password = "".join(secrets.choice(alphabet) for i in range(8))

        self.surname = sur
        self.name = name
        self.patronymic = patr
        self.enabled = enabled
        self.login = login
        self.password = password
        self.uuid = uuid


class APITeacher:
    def __init__(self, sur, name, patr, login, password, sets=[], email=None):
        self.sur = sur
        self.name = name
        self.patr = patr
        self.login = login
        self.password = password
        self.sets = sets
        self.email = email


@dataclasses.dataclass
class APIExam:
    name: str
    start_timestamp: str | int | datetime.datetime
    end_timestamp: str | int | datetime.datetime

    def __post_init__(self):
        self.start_timestamp = self.__parse_ts(self.start_timestamp)
        self.end_timestamp = self.__parse_ts(self.end_timestamp)
        assert self.start_timestamp < self.end_timestamp

    @staticmethod
    def __parse_ts(ts):
        if type(ts) is int:
            return ts
        elif type(ts) is datetime.datetime:
            return ts.timestamp()
        elif type(ts) is str:
            ts_fields = map(
                int,
                "".join(ch if ch.isdigit() else " " for ch in ts).split(),
            )
            return datetime.datetime(*ts_fields).timestamp()
        else:
            assert type(ts) in (str, int, datetime.datetime), type(ts)


class ManagedStorageConnection:
    def __enter__(self):
        self.connection = get_db_connection()
        return StorageConnection(self.connection)

    def __exit__(self, *args, **kwargs):
        self.connection.close()


class Message:
    def __init__(
        self, id, sender, reciever, content, sent, seen, task, prev_id
    ):
        self.id = id
        self.sender = sender
        self.reciever = reciever
        self.content = content
        self.sent = sent
        self.seen = seen
        self.task = task
        self.prev_id = prev_id
        self.prev = None


@dataclasses.dataclass
class Picture:
    name: str
    content_type: str
    data: bytes


@dataclasses.dataclass
class Group:
    id: int
    name: str
    eu_uuid: str
    semester_id: int
    semester_name: str
    semester_active: bool


def markbook_hash(markbook_id, variants):
    suffix = markbook_id
    while suffix and not suffix.isdigit():
        suffix = suffix[1:]

    if not suffix:
        return 0
    else:
        return int(suffix) % variants


def split_row(values, *lengths):
    result = []
    for len_ in lengths:
        if len_ == 1:
            result.append(values[0])
        else:
            result.append(values[:len_])
        values = values[len_:]
    return result


class StorageConnection:
    connection: sqlite3.Connection

    def __init__(self, connection: sqlite3.Connection):
        self.connection = connection

    def commit(self):
        self.connection.commit()

    def create_tables(self):
        self.connection.executescript(CREATE_TABLES_QUERY)

    def get_module_id(self, number, course_id):
        course_query = (
            "SELECT id FROM course WHERE name = ? AND semester_id = ?"
        )
        ids = self.connection.execute(course_query, (number, course_id))
        for module_id in ids:
            for id in module_id:
                return id

    def get_semester_by_submission(self, submission_id):
        submission_query = "SELECT task_course_id FROM submission WHERE id = ?"
        ids = self.connection.execute(submission_query, (submission_id,))
        task_course_id = 0
        for id in ids:
            for tc_id in id:
                task_course_id = tc_id

        task_course_query = "SELECT module_id FROM task_course WHERE id = ?"
        ids = self.connection.execute(task_course_query, (task_course_id,))
        module_id = 0
        for id in ids:
            for m_id in id:
                module_id = m_id

        module_query = "SELECT course_id FROM module WHERE id = ?"
        ids = self.connection.execute(module_query, (module_id,))
        course_id = 0
        for id in ids:
            for c_id in id:
                course_id = c_id

        course_query = "SELECT semester_id FROM course WHERE id = ?"
        ids = self.connection.execute(course_query, (course_id,))
        semester_id = 0
        for id in ids:
            for s_id in id:
                semester_id = s_id

        semester_query = "SELECT name FROM semester WHERE id = ?"
        names = self.connection.execute(semester_query, (semester_id,))
        for name in names:
            for semester_name in name:
                return semester_name

    # Поиск не тестированных посылок
    def get_not_tested_submissions(self):
        subs = self.connection.execute(
            """
            SELECT
                submission.*,
                student.surname,
                student.name,
                language.name,
                task_course.task_name
            FROM
                submission
                JOIN student ON submission.student_id = student.mark_book_id
                JOIN language ON submission.language_id = language.id
                JOIN task_course ON submission.task_course_id = task_course.id
            WHERE
                status = 0 AND draft = 0
            ORDER BY
                submission.send_timestamp
            """
        )
        return (SubmissionFull(*sub) for sub in list(subs))

    def get_submission_pictures(self, submission_id):
        pics = self.connection.execute(
            """
        SELECT
            sp.name,
            sp.content_type,
            ap.picture
        FROM
            submission_picture AS sp
            JOIN attached_picture AS ap ON sp.hash = ap.hash
        WHERE
            sp.submission_id = ?;
            """,
            (submission_id,),
        )
        return [Picture(*pic) for pic in pics]

    def get_submission_picture(self, submission_id, picture_name):
        pics = self.connection.execute(
            """
        SELECT
            sp.name,
            sp.content_type,
            ap.picture
        FROM
            submission_picture AS sp
            JOIN attached_picture AS ap ON sp.hash = ap.hash
        WHERE
            sp.submission_id = ? and sp.name = ?
            """,
            (submission_id, picture_name),
        )
        pic = pics.fetchone()
        if pic:
            return Picture(*pic)
        else:
            return None

    def get_not_plagchecked_submissions(self):
        subs = self.connection.execute(
            """
            SELECT
                submission.*,
                student.surname,
                student.name,
                language.name,
                task_course.task_name
            FROM
                submission
                JOIN student ON submission.student_id = student.mark_book_id
                JOIN language ON submission.language_id = language.id
                JOIN task_course ON submission.task_course_id = task_course.id
            WHERE
                submission.plagcheck_status IS NULL
                AND submission.status <> 5
                AND (submission.status <> 0 OR submission.draft)

            ORDER BY
                submission.send_timestamp
            LIMIT
                1
            """
        )
        return [SubmissionFull(*sub) for sub in subs]

    def set_submissions_result(self, submission):
        submission.check_timestamp = int(time.time())
        self.connection.execute(
            """
            UPDATE
                submission
            SET
                check_timestamp = ?,
                status = ?,
                score = ?,
                plagiarism = ?,
                plagdb_path = ?,
                plagcheck_status = ?,
                plagcheck_report = ?,
                plagcheck_report_zip = ?,
                plagcheck_report_version = ?,
                output = ?,
                tests_ok = ?,
                attachments_path = ?
            WHERE
                id = ?
            """,
            (
                submission.check_timestamp,
                submission.status,
                submission.score,
                submission.plagiarism,
                submission.plagdb_path,
                submission.plagcheck_status,
                None,
                compress_string(submission.plagcheck_report),
                submission.plagcheck_report_version,
                submission.output,
                submission.tests_ok,
                submission.attachments_path,
                submission.id,
            ),
        )
        return submission

    def get_student_group_info(self, id, c_id):
        cur = self.connection.cursor()
        cur.execute(
            """
        SELECT
            mark_book_id,
            surname,
            student.name,
            patronymic,
            student_group.group_id,
            "group".name,
            "group".semester_id
        FROM
            student
            JOIN student_group
                ON student_group.student_id = student.mark_book_id
            JOIN "group" ON "group".id = student_group.group_id
            JOIN course ON course.semester_id = "group".semester_id
        WHERE mark_book_id = ? AND course.id = ?;
            """,
            (
                id,
                c_id,
            ),
        )
        resp = cur.fetchone()
        if resp is not None:
            resp = StudentGroupInfo(*resp)
        cur.close()
        return resp

    def get_user_by_login(self, login):
        cur = self.connection.cursor()
        cur.execute(
            """
        SELECT
            student.mark_book_id,
            student.surname,
            student.name,
            student.patronymic,
            "group".name,
            student.enabled,
            student.login,
            student.password,
            student.eu_uuid
        FROM
            student
            JOIN student_group
                ON student.mark_book_id = student_group.student_id
            JOIN "group" ON "group".id = student_group.group_id
        WHERE login = ?;
            """,
            (login,),
        )
        resp = cur.fetchone()
        if resp is not None:
            resp = Student(*resp)
            cur.close()
            return resp, False
        cur.execute(
            """
        SELECT
            surname,
            name,
            patronymic,
            login,
            password,
            bmstu_email
        FROM teacher WHERE login = ?;
            """,
            (login,),
        )
        resp = cur.fetchone()
        if resp is not None:
            resp = Teacher(*resp)
            cur.close()
            return resp, True

        return None, None

    def get_student_by_id(self, mark_book_id):
        cur = self.connection.cursor()
        cur.execute(
            """
        SELECT
            student.mark_book_id,
            student.surname,
            student.name,
            student.patronymic,
            "group".name,
            student.enabled,
            student.login,
            student.password,
            student.eu_uuid
        FROM
            student
            JOIN student_group
                ON student.mark_book_id = student_group.student_id
            JOIN "group" ON "group".id = student_group.group_id
            JOIN semester ON "group".semester_id = semester.id
        WHERE
            mark_book_id = ?
        ORDER BY semester."order" DESC;
            """,
            (mark_book_id,),
        )
        resp = cur.fetchone()
        if resp is not None:
            resp = Student(*resp)
        cur.close()
        return resp

    def get_student_by_uuid(self, eu_uuid):
        cur = self.connection.cursor()
        cur.execute(
            """
        SELECT
            student.mark_book_id,
            student.surname,
            student.name,
            student.patronymic,
            "group".name,
            student.enabled,
            student.login,
            student.password,
            student.eu_uuid
        FROM
            student
            JOIN student_group
                ON student.mark_book_id = student_group.student_id
            JOIN "group" ON "group".id = student_group.group_id
        WHERE student.eu_uuid = ?;""",
            (eu_uuid,),
        )
        resp = cur.fetchone()
        if resp is not None:
            resp = Student(*resp)
        cur.close()
        return resp

    def get_teacher_by_email(self, email):
        cur = self.connection.cursor()
        cur.execute(
            """
        SELECT
            surname,
            name,
            patronymic,
            login,
            password,
            bmstu_email
        FROM teacher WHERE bmstu_email = ?;
            """,
            (email,),
        )
        resp = cur.fetchone()
        if resp is not None:
            resp = Teacher(*resp)
            cur.close()
        return resp

    def get_task_list(self, student_id):
        cur = self.connection.cursor()
        cur.execute(
            """
        SELECT
            "group".name,
            semester.active,
            semester.name,
            course.name,
            course.id,
            module.number,
            module.min_score,
            module.title,
            task_course.id,
            task_course.score,
            task_course.task_name,
            task.description,
            task.enabled,
            task.type,
            task_course.min_score,
            task_course.required,
            task.title,
            submission.status,
            submission.score,
            submission.send_timestamp,
            submission.comment,
            submission.plagcheck_status,
            submission.draft,
            submission.plagiarism,
            teacher.name,
            teacher.surname,
            teacher.patronymic
        FROM
            student_group
            JOIN "group" ON "group".id = student_group.group_id
            JOIN semester ON semester.id = "group".semester_id
            JOIN course ON course.semester_id = semester.id
            JOIN module ON module.course_id = course.id
            JOIN task_course ON task_course.module_id = module.id
            JOIN task ON task.name = task_course.task_name
            LEFT OUTER JOIN submission
                ON submission.task_course_id = task_course.id
                AND submission.student_id = student_group.student_id
            JOIN teacher_course_group
                ON teacher_course_group.course_id = course.id
                AND teacher_course_group.group_id = "group".id
            JOIN teacher ON teacher.login = teacher_course_group.teacher_login
        WHERE student_group.student_id = ?
        ORDER BY course.id, module.number, task_course."order";
            """,
            (student_id,),
        )
        resp = cur.fetchall()
        cur.close()
        return (split_row(row, 1, 2, 2, 3, 9, 6, 1, 3) for row in resp)

    def get_task_info(self, task_id, student_id, is_student):
        cur = self.connection.cursor()
        cur.execute(
            """
        SELECT
            task_course.id,
            task.name,
            task.title,
            task.description,
            task.enabled,
            course.name,
            course.id,
            task.type,
            task_course.min_score,
            task_course.required,
            teacher_course_group.teacher_login,
            task.attach_pics,
            task.enable_drafts,
            language.id,
            language.name,
            task.variant_mode,
            task.same
        FROM
            task_course
            JOIN task ON task.name = task_course.task_name
            JOIN task_language ON task_language.task_name = task.name
            JOIN language ON language.id = task_language.language_id
            JOIN module ON module.id = task_course.module_id
            JOIN course ON course.id = module.course_id
            JOIN semester ON semester.id = course.semester_id
            JOIN teacher_course_group
                ON teacher_course_group.course_id = course.id
            JOIN student_group
                ON student_group.group_id = teacher_course_group.group_id
        WHERE
            task_course.id = ?1 AND student_group.student_id = ?2
            AND (semester.active OR not ?3)
        ORDER BY language.id;
        """,
            (task_id, student_id, is_student),
        )
        r = cur.fetchall()
        cur.close()
        if len(r) > 0:
            languages = []
            for row in r:
                task, lang, variant_mode_same = split_row(row, 13, 2, 2)
                languages.append(lang)
            info = TaskInfo(*task, languages)
            self.assign_variant(info, is_student, variant_mode_same, student_id)
            info.is_exam_task = (
                info.type == "homework" and variant_mode_same[0] == "exam"
            )
            return info
        return None

    def assign_variant(self, info, is_student, variant_mode_same, student_id):
        variant_mode, same = variant_mode_same
        if not variant_mode:
            return
        v_resp = self.get_variant_if_given(info.ref, student_id)
        if v_resp is not None:
            info.variant_num = v_resp[0]
            info.variant = v_resp[1]
        elif is_student or variant_mode == "exam":
            if variant_mode == "markbook":
                (
                    info.variant_num,
                    info.variant,
                ) = self.get_student_variant(info.ref, student_id)
            if variant_mode == "same":
                print(same, info.ref, student_id)
                (
                    info.variant_num,
                    info.variant,
                ) = self.get_same_variant_as(same, info.ref, student_id)
            if variant_mode == "random":
                (
                    info.variant_num,
                    info.variant,
                ) = self.get_random_variant(info.ref, student_id)
            if variant_mode == "exam":
                self.assign_exam_variant(info)
        else:
            info.variant_num = "Вариант ещё не выдан"
            info.variant = """
                <p><h3>Выдача вариантов
                при просмотре студента отключена</h3></p>
            """

    def assign_exam_variant(self, info):
        exam = self.get_exam_now(info.course_id)
        if not exam:
            info.variant_num = "Зачёт не&nbsp;начался"
            info.variant = """
                <p>Условие задачи отобразится во&nbsp;время защиты.</p>
            """
        else:
            variant = self.get_concrete_variant(info.ref, exam.name)
            if variant:
                info.variant_num, info.variant = exam.name, variant
            else:
                info.variant_num = "Ошибка"
                info.variant = """
                    <p>Ошибка в&nbsp;базе данных, имя зачёта должно
                    совпадать с&nbsp;именем варианта.</p>
                """

    def get_variant_if_given(self, task_name, student_id):
        cur = self.connection.execute(
            """
        SELECT
            variant_name,
            task_variant.description
        FROM
            task_student_variant
            JOIN task_variant ON variant_name = task_variant.name
        WHERE
            task_variant.task_name = ?1
            AND student_id = ?2
            AND task_student_variant.task_name = ?1;
            """,
            (
                task_name,
                student_id,
            ),
        )
        resp = cur.fetchone()
        cur.close()
        return resp

    def insert_given_variant(self, task_name, student_id, variant_name):
        cur = self.connection.execute(
            f"""
        INSERT INTO task_student_variant
        VALUES (?1, ?2, ?3);
            """,
            (task_name, variant_name, student_id),
        )
        self.connection.commit()
        cur.close()
        return

    def randomize_variant(self, task_course_id, student_id):
        cur = self.connection.execute(
            f"""
        SELECT task_name FROM task_course WHERE id = ?1
            """,
            (task_course_id,),
        )
        task_name = cur.fetchone()[0]
        cur.execute(
            f"""
        SELECT name
        FROM task_variant
        WHERE task_name = ?1;
            """,
            (task_name,),
        )
        all_variants = cur.fetchall()
        vars = []
        for v in all_variants:
            vars.append(v[0])
        got = random.choice(vars)
        cur = self.connection.execute(
            f"""
        DELETE FROM task_student_variant
        WHERE task_name = ?1 AND student_id = ?3;
            """,
            (task_name, got, student_id),
        )
        self.connection.commit()
        cur.close()
        return

    def get_student_variant(self, task_id, student_id):
        cur = self.connection.execute(
            """
        SELECT
            name,
            description
        FROM
            task_variant
        WHERE
            task_name = ?
        """,
            (task_id,),
        )
        vars = sorted(cur.fetchall())
        hash = markbook_hash(student_id, len(vars))
        variant = vars[hash][1]
        name = vars[hash][0]
        self.insert_given_variant(task_id, student_id, name)
        cur.close()
        return name, variant

    def get_same_variant_as(self, same_task_name, task_name, student_id):
        cur = self.connection.cursor()

        cur.execute(
            f"""
        SELECT
            variant_name
        FROM
            task_student_variant
        WHERE
            task_name = ?1 AND student_id = ?2;
            """,
            (
                same_task_name,
                student_id,
            ),
        )
        name = cur.fetchone()
        if name is None:
            return (
                "Вариант не выдан",
                f"""<p><h3>Чтобы получить индивидуальный вариант,
                нужно активировать задачу {same_task_name}</h3></p>""",
            )
        cur.execute(
            f"""
        SELECT description
        FROM task_variant
        WHERE name = ?1 AND task_name = ?2;
            """,
            (
                name[0],
                task_name,
            ),
        )
        desc = cur.fetchone()[0]
        self.insert_given_variant(task_name, student_id, name[0])
        cur.close()
        return name[0], desc

    def get_random_variant(self, task_name, student_id):  # глючит?
        cur = self.connection.cursor()
        cur.execute(
            f"""
        SELECT
            id
        FROM
            "group"
            JOIN student_group ON id = student_group.group_id
        WHERE
            student_group.student_id = ?1;
            """,
            (student_id,),
        )
        group_id = cur.fetchone()[0]  # id группы студента

        cur.execute(
            f"""
        SELECT name
        FROM task_variant
        WHERE task_name = ?1;
            """,
            (task_name,),
        )
        all_variants = cur.fetchall()  # все варианты для задачи
        given_variants = {}
        for v in all_variants:
            cur.execute(
                f"""
            SELECT
                COUNT(task_student_variant.student_id)
            FROM
                task_student_variant
                JOIN student_group
                    ON student_group.student_id = task_student_variant.student_id
            WHERE student_group.group_id = ?2
            AND task_student_variant.task_name = ?1
            AND task_student_variant.variant_name = ?3;
            """,
                (task_name, group_id, v[0]),
            )
            tmp_resp = (
                cur.fetchone()
            )  # скольким студентам в этой группе была выдана задача
            given_variants[v[0]] = tmp_resp[0]
        min = [all_variants[0][0]]
        for x, y in given_variants.items():  # линейный отбор минимумов
            if y < given_variants[min[0]]:
                min = [x]
                continue
            if y == given_variants[min[0]] and x != min[0]:
                min.append(x)
        got = random.choice(min)  # вшитый рандом из листа
        cur.execute(
            f"""
        SELECT description FROM task_variant
        WHERE name = ?1 AND task_name = ?2;
            """,
            (
                got,
                task_name,
            ),
        )
        desc = cur.fetchone()[0]  # описание выбранного варианта
        self.insert_given_variant(
            task_name, student_id, got
        )  # закрепить этот вариант за этим студентом
        cur.close()
        return got, desc

    def get_concrete_variant(self, task_name, variant_id):
        cur = self.connection.execute(
            """
        SELECT
            description
        FROM
            task_variant
        WHERE
            task_name = ?1 AND name = ?2;
            """,
            (task_name, variant_id),
        )
        resp = cur.fetchone()
        return resp and resp[0]

    def get_submissions_filtered(self, filter):
        cur = self.connection.cursor()

        cur.execute(
            f"""
        SELECT
            submission.id,
            send_timestamp,
            check_timestamp,
            status,
            submission.score,
            comment,
            plagiarism,
            plagdb_path,
            student.mark_book_id,
            student.surname,
            student.name,
            student.patronymic,
            "group".name,
            semester.id,
            content,
            output,
            task_course_id,
            task_course.task_name,
            course.id,
            course.name,
            language_id,
            language.name,
            plagcheck_status,
            draft,
            attachments_path
        FROM
            submission
            JOIN task_course ON task_course.id = task_course_id
            JOIN module ON task_course.module_id = module.id
            JOIN course ON module.course_id = course.id
            JOIN semester ON course.semester_id = semester.id
            JOIN language ON language.id = submission.language_id
            JOIN student ON submission.student_id = student.mark_book_id
            JOIN student_group
                ON submission.student_id = student_group.student_id
            JOIN "group"
                ON student_group.group_id = "group".id
                AND semester.id = "group".semester_id
            JOIN teacher_course_group
                ON teacher_course_group.course_id = course.id
                AND teacher_course_group.group_id = "group".id
        WHERE
            ((?1 IS NULL) OR student.surname = ?1)
            AND ((?2 IS NULL) OR student.name = ?2)
            AND ((?3 IS NULL) OR student.patronymic = ?3)
            AND ((?4 IS NULL) OR course.id = ?4)
            AND ((?5 IS NULL) OR task_course.task_name = ?5)
            AND ((?6 IS NULL) OR submission.status = ?6)
            AND ((?7 IS NULL) OR submission.send_timestamp > ?7)
            AND ((?8 IS NULL) OR submission.send_timestamp < ?8)
            AND (
                (
                    (?9 = "max")
                    AND semester.id = (SELECT MAX(semester.id) FROM semester)
                )
                OR (?9 IS NULL)
                OR semester.id = ?9
            )
            AND ((?10 IS NULL) OR teacher_course_group.teacher_login = ?10)
            AND (?11 OR (submission.plagcheck_status IS NOT NULL))
            AND ((?12 IS NULL) OR (submission.draft = ?12))
        GROUP BY submission.id
        ORDER BY submission.id;
        """,
            (
                filter.student_surname,
                filter.student_name,
                filter.student_patronymic,
                filter.course,
                filter.task,
                filter.status,
                filter.timestamp_from,
                filter.timestamp_to,
                filter.semester,
                filter.teacher,
                filter.plag_check_any,
                filter.with_drafts,
            ),
        )
        resp = cur.fetchall()
        cur.close()
        return resp

    def get_student_submissions(self, student_id, task_id):
        cur = self.connection.cursor()
        cur.execute(
            """
        SELECT
            submission.id,
            send_timestamp,
            check_timestamp,
            status,
            submission.score,
            comment,
            plagiarism,
            plagdb_path,
            student.mark_book_id,
            student.surname,
            student.name,
            student.patronymic,
            "group".name,
            semester.id,
            content,
            output,
            task_course_id,
            task_course.task_name,
            course.id,
            course.name,
            language_id,
            language.name,
            plagcheck_status,
            draft,
            attachments_path
        FROM
            submission
            JOIN task_course ON task_course.id = task_course_id
            JOIN module ON task_course.module_id = module.id
            JOIN course ON module.course_id = course.id

            JOIN language ON language.id = submission.language_id
            JOIN student ON submission.student_id = student.mark_book_id
            JOIN student_group
                ON submission.student_id = student_group.student_id
            JOIN "group" ON student_group.group_id = "group".id
            JOIN semester ON course.semester_id = semester.id

        WHERE
            student.mark_book_id = ? AND task_course.id = ?
        GROUP BY submission.id
        ORDER BY submission.id DESC;
        """,
            (
                student_id,
                task_id,
            ),
        )
        resp = cur.fetchall()
        cur.close()
        return resp

    def insert_submission(self, s):
        cur = self.connection.cursor()
        cur.execute(
            """
        INSERT INTO submission(
            send_timestamp,
            check_timestamp,
            status,
            score,
            comment,
            student_id,
            content,
            task_course_id,
            plagiarism,
            language_id,
            current_variant,
            draft
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        RETURNING id""",
            (
                s["send_timestamp"],
                s["check_timestamp"],
                s["status"],
                s["score"],
                s["comment"],
                s["student_id"],
                s["content"],
                s["task_course_id"],
                s["plagiarism"],
                s["language_id"],
                s["cur_var"],
                s["draft"],
            ),
        )
        row = cur.fetchone()
        submission_id = row and row[0]
        for name, content_type, content in s.get("pictures", []):
            hash_ = hashlib.sha224(content).hexdigest()
            cur.execute(
                """
            INSERT INTO attached_picture (
                hash,
                picture
            ) VALUES (?, ?)
            ON CONFLICT DO NOTHING;
                """,
                (hash_, sqlite3.Binary(content)),
            )
            cur.execute(
                """
            INSERT INTO submission_picture (
                submission_id,
                name,
                content_type,
                hash
            ) VALUES (?, ?, ?, ?);
                """,
                (submission_id, name, content_type, hash_),
            )

        if s.get("banned", False):
            cur.execute(
                """
            UPDATE submission
            SET
                status = ?
            WHERE
                status = ?
                AND task_course_id = ?
                AND student_id = ?;
                """,
                (
                    SubmissionStatus.FAILED.value,
                    SubmissionStatus.IGNORED.value,
                    s["task_course_id"],
                    s["student_id"],
                ),
            )
            cur.execute(
                """
            DELETE FROM task_student_variant
            WHERE
                task_name = (
                    SELECT task_name
                    FROM task_course
                    WHERE id = ?1
                )
                AND student_id = ?2;
                """,
                (
                    s["task_course_id"],
                    s["student_id"],
                ),
            )
        cur.close()
        return submission_id

    def get_submisson_table(self, teacher_login):
        cur = self.connection.cursor()
        cur.execute(
            """
        SELECT
            semester.id,
            semester.name,
            semester.active,
            semester."order",
            course.id,
            course.name,
            "group".id,
            "group".name,
            "group".eu_uuid,
            module.id,
            module.number,
            module.min_score,
            task_course.id,
            task_course.score,
            task.name,
            task.title,
            task.enabled,
            task.type,
            task_course.min_score,
            task_course.required
        FROM
            semester
            JOIN course ON course.semester_id = semester.id
            JOIN "group" ON "group".semester_id = semester.id
            JOIN module ON module.course_id = course.id
            JOIN task_course ON task_course.module_id = module.id
            JOIN task ON task.name = task_course.task_name
            JOIN teacher_course_group ON
                "group".id = teacher_course_group.group_id
                AND course.id = teacher_course_group.course_id
        WHERE teacher_course_group.teacher_login = ?1
        ORDER BY
            semester."order" DESC,
            course.id ASC,
            "group".id ASC,
            module.number ASC,
            task_course."order" ASC;
        """,
            (teacher_login,),
        )
        resp = cur.fetchall()
        cur.close()
        return (split_row(row, 4, 2, 3, 3, 8) for row in resp)

    def get_sub_table_conts(self, sem, course, group):
        cur = self.connection.cursor()
        cur.execute(
            """
        SELECT
            student.mark_book_id,
            student.surname,
            student.name,
            student.patronymic,
            student.enabled,
            submission.id,
            submission.status,
            submission.score,
            submission.plagiarism,
            submission.plagcheck_status,
            submission.draft,
            module.number,
            module.min_score,
            task_course.id,
            task_course.score,
            task.name,
            task.title,
            task.enabled,
            task.type,
            task_course.min_score,
            task_course.required,
            task.variant_mode,
            task.same
        FROM
            student
            JOIN student_group
                ON student_group.student_id = student.mark_book_id
            JOIN "group" ON "group".id = student_group.group_id
            JOIN semester ON semester.id = "group".semester_id
            JOIN course ON course.semester_id = semester.id
            JOIN module ON module.course_id = course.id
            JOIN task_course ON task_course.module_id = module.id
            JOIN task ON task.name = task_course.task_name
            LEFT JOIN submission ON
                submission.student_id = student.mark_book_id
                AND submission.task_course_id = task_course.id
        WHERE
            semester.id = ? AND
            "group".id = ? AND
            course.id = ?
        ORDER BY
            student.surname ASC,
            student.name ASC,
            student.patronymic ASC,
            module.number ASC,
            task_course."order" ASC,
            submission.score DESC,
            submission.send_timestamp DESC;
        """,
            (
                sem,
                group,
                course,
            ),
        )
        resp = cur.fetchall()
        contents = {}
        for row in resp:
            (
                student,
                submission,
                module,
                task,
                (var_mode, task_var_same),
            ) = split_row(row, 5, 6, 2, 8, 2)
            student = contents.setdefault(student[0], STIStudent(*student))
            module = student.modules.setdefault(
                module[0], STIModule(0, *module)
            )
            task = module.tasks.setdefault(task[0], STITask(*task))
            score = submission[2]

            # XXX хак
            if (
                course == 1339
                and not task.required
                and submission[1] == SubmissionStatus.PASSED
                and score is not None
            ):
                print("Хак1", submission[0], score, task.id, task.score)
                submission = list(submission)
                submission[2] = score = task.score
            print("Хак2", submission[0], score, task.id, task.score)

            if score is not None and task.current_highest_score < score:
                module.full_score += score - task.current_highest_score
                student.course_score += score - task.current_highest_score
                task.current_highest_score = score
            if submission[0] is not None:
                task.submissions.append(STISubmission(*submission))
            if var_mode:
                given_var = self.get_variant_if_given(
                    task.name, student.mark_book_id
                )
                if given_var is not None:
                    task.var_id = given_var[0]
                    task.variant = given_var[1]
                else:
                    if var_mode == "markbook":
                        print(var_mode, task.name)
                        task.var_id, task.variant = self.get_student_variant(
                            task.name, student.mark_book_id
                        )
                    else:
                        task.var_id = "ещё не выдан"
                        task.variant = "Вариант будет " + (
                            "совпадать с вариантом задания " + task_var_same
                            if var_mode == "same"
                            else "выбран случайно"
                        )
        cur.close()
        return contents

    def get_submission_info(self, id):
        cur = self.connection.cursor()
        cur.execute(
            """
        SELECT
            submission.id,
            submission.send_timestamp,
            submission.status,
            submission.student_id,
            submission.score,
            submission.comment,
            student.surname,
            student.name,
            student.patronymic,
            "group".id,
            "group".name,
            submission.content,
            submission.output,
            submission.task_course_id,
            task_course.task_name,
            task_course.score,
            course.id,
            semester.id,
            submission.language_id,
            language.name,
            submission.plagiarism,
            submission.plagcheck_status,
            submission.plagcheck_report,
            submission.plagcheck_report_zip,
            submission.plagcheck_report_version,
            attachments_path,
            task.type,
            task_course.min_score,
            task.variant_mode,
            task_course.required,
            submission.current_variant
        FROM
            submission
            JOIN student ON student.mark_book_id = submission.student_id
            JOIN student_group
                ON student_group.student_id = student.mark_book_id
            JOIN "group" ON "group".id = student_group.group_id
            JOIN task_course ON task_course.id = submission.task_course_id
            JOIN module ON module.id = task_course.module_id
            JOIN course ON course.id = module.course_id
            JOIN semester ON semester.id = course.semester_id
            JOIN language ON language.id = submission.language_id
            JOIN task ON task_course.task_name = task.name
        WHERE
            submission.id = ? AND "group".semester_id = semester.id;
            """,
            (id,),
        )
        resp = cur.fetchone()
        cur.close()
        if resp is not None:
            resp = SubmissionCheckInfo(*resp)
            if resp.type == "rk":
                if resp.score >= resp.min_score:
                    resp.content = "Рубежный контроль сдан :)"
                else:
                    resp.content = "Рубежный контроль не сдан :("
            if resp.variant_mode:
                if resp.cur_var is None or resp.variant is None:
                    resp.cur_var = " ещё не выдан"
                    resp.variant = "Если Вы читаете это, что-то пошло не так"
                else:
                    resp.variant = self.connection.execute(
                        f"""
                    SELECT description
                    FROM task_variant
                    WHERE task_name = ?1 AND name = ?2;
                    """,
                        (
                            resp.task_name,
                            resp.cur_var,
                        ),
                    ).fetchone()[0]
        return resp

    def get_messages(self, login):
        cur = self.connection.cursor()
        cur.execute(
            """
        SELECT
            message_id,
            sender_id,
            reciever_id,
            content,
            send_timestamp,
            seen_timestamp,
            task_ref,
            prev_message
        FROM
            message
        WHERE sender_id = ?1 OR reciever_id = ?1
        ORDER BY message_id DESC;
        """,
            (login,),
        )
        resp = cur.fetchall()
        messages = []
        for row in resp:
            messages.append(Message(*row))
        return messages

    def get_task_messages(self, login, task):
        cur = self.connection.cursor()
        cur.execute(
            """
        SELECT
            message_id,
            sender_id,
            reciever_id,
            content,
            send_timestamp,
            seen_timestamp,
            task_ref,
            prev_message
        FROM
            message
        WHERE (sender_id = ?1 OR reciever_id = ?1) AND (task_ref = ?2)
        ORDER BY message_id DESC;
        """,
            (login, task),
        )
        resp = cur.fetchall()
        messages = []
        for row in resp:
            messages.append(Message(*row))
        return messages

    def insert_message(self, message):
        cur = self.connection.cursor()
        print(message["prev"])
        cur.execute(
            """
        INSERT INTO message (
            content,
            sender_id,
            reciever_id,
            send_timestamp,
            seen_timestamp,
            task_ref,
            prev_message
        )
        VALUES
            (?1, ?2, ?3, ?4, ?5, ?6, ?7)
        """,
            (
                message["content"],
                message["sender"],
                message["reciever"],
                message["send_timestamp"],
                message["seen_timestamp"],
                (
                    "General"
                    if message["task_ref"] == None
                    else message["task_ref"]
                ),
                -1 if message["prev"] == -1 else int(message["prev"]),
            ),
        )

    class Reciever:
        def __init__(
            self,
            login,
            name,
            surname,
            patronymic,
            course,
            group=None,
            enabled=True,
            semester_active=True,
        ):
            self.login = login
            self.name = name
            self.surname = surname
            self.patronymic = patronymic
            self.course = course
            self.group = group
            self.enabled = enabled
            self.semester_active = semester_active

    def get_potential_recievers(self, login, admin):
        cur = self.connection.cursor()
        if admin:
            cur.execute(
                """
            SELECT
                student.login,
                student.name,
                student.surname,
                student.patronymic,
                course.name,
                "group".name,
                student.enabled,
                semester.active
            FROM student
            LEFT JOIN student_group
                ON student_group.student_id = student.mark_book_id
            LEFT JOIN "group" ON student_group.group_id = "group".id
            LEFT JOIN teacher_course_group
                ON teacher_course_group.group_id = "group".id
            LEFT JOIN course ON teacher_course_group.course_id = course.id
            LEFT JOIN semester ON semester.id = course.semester_id
            WHERE teacher_course_group.teacher_login = ?1;
            """,
                (login,),
            )
        else:
            cur.execute(
                """
            SELECT
                teacher.login,
                teacher.name,
                teacher.surname,
                teacher.patronymic,
                course.name,
                "group".name
            FROM teacher
            LEFT JOIN teacher_course_group
                ON teacher_course_group.teacher_login = teacher.login
            LEFT JOIN "group" ON "group".id = teacher_course_group.group_id
            LEFT JOIN student_group ON student_group.group_id = "group".id
            LEFT JOIN student ON student_group.student_id = student.mark_book_id
            LEFT JOIN course ON course.id = teacher_course_group.course_id
            LEFT JOIN semester ON semester.id = course.semester_id
            WHERE student.login = ?1 AND semester.active;
            """,
                (login,),
            )
        res = cur.fetchall()
        cur.close()
        return res

    def get_available_tasks(self, login, admin):
        cur = self.connection.cursor()
        if admin:
            cur.execute(
                """
            SELECT DISTINCT
                task.name
            FROM task
            LEFT JOIN task_course ON task_course.task_name = task.name
            LEFT JOIN module ON module.id = task_course.module_id
            LEFT JOIN course ON course.id = module.course_id
            LEFT JOIN teacher_course_group
                ON teacher_course_group.course_id = course.id
            LEFT JOIN teacher ON
                teacher.login = teacher_course_group.teacher_login
            WHERE teacher.login = ?1;
            """,
                (login,),
            )
        else:
            cur.execute(
                """
            SELECT
                task.name
            FROM task
            LEFT JOIN task_course ON task_course.task_name = task.name
            LEFT JOIN module ON module.id = task_course.module_id
            LEFT JOIN course ON course.id = module.course_id
            LEFT JOIN semester ON semester.id = course.semester_id
            LEFT JOIN "group" ON "group".semester_id = semester.id
            LEFT JOIN student_group ON student_group.group_id = "group".id
            LEFT JOIN student ON student.mark_book_id = student_group.student_id
            WHERE student.login = ?1 AND semester.active;
            """,
                (login,),
            )
        res = cur.fetchall()
        cur.close()
        return res

    def is_task_course_blocked_for_student(
        self, task_course_id: int, student_id: str
    ) -> bool:
        cur = self.connection.execute(
            """
        SELECT
            COUNT(*)
        FROM
            student_task_course_blocked
        WHERE
            task_course_id = ? AND student_id = ?;
            """,
            (task_course_id, student_id),
        )
        resp = cur.fetchone()
        cur.close()
        return resp[0] == 1

    def insert_reviewed_submission(self, s, id):
        cur = self.connection.cursor()
        cur.execute(
            """
        UPDATE submission
        SET
            check_timestamp = ?,
            status = ?,
            score = ?,
            comment = ?,
            plagiarism = ?
        WHERE id = ?
            """,
            (
                s["check_timestamp"],
                s["status"],
                s["score"],
                s["comment"],
                s["plagiarism"],
                id,
            ),
        )
        cur.close()

    def update_blocked_status(
        self, task_course_id: int, student_id: str, blocked: bool, reset=None
    ):
        if reset is not None and reset:
            self.randomize_variant(task_course_id, student_id)
        if blocked:
            statement = """
            INSERT OR IGNORE INTO
                student_task_course_blocked (task_course_id, student_id)
            VALUES
                (?, ?);
            """
        else:
            statement = """
            DELETE FROM
                student_task_course_blocked
            WHERE
                task_course_id = ? AND student_id = ?;
            """
        self.connection.execute(statement, (task_course_id, student_id))

    def create_semester(self, name, active, order):
        self.connection.execute(
            """
        INSERT INTO
            semester (name, active, "order")
        VALUES
            (?1, ?2, ?3)
        ON CONFLICT
            (name)
        DO UPDATE SET
            active = ?2,
            "order" = ?3;
            """,
            (
                name,
                active,
                order,
            ),
        )

    def add_teachers(self, name, teachers):
        cur = self.connection.cursor()
        for teacher in teachers:
            cur.execute(
                """
            INSERT INTO
                teacher
            VALUES
                (?1, ?3, ?2, ?4, ?5, ?6)
            ON CONFLICT (login)
            DO UPDATE SET
                surname = ?2,
                name = ?3,
                patronymic = ?4,
                password = ?5,
                bmstu_email = ?6;
                """,
                (
                    teacher.login,
                    teacher.sur,
                    teacher.name,
                    teacher.patr,
                    hash_string(teacher.password),
                    teacher.email,
                ),
            )
            self.connection.commit()

            for course_name, group_name in teacher.sets:
                cur.execute(
                    """
                SELECT
                    course.id,
                    "group".id
                FROM
                    semester
                    JOIN course ON course.semester_id = semester.id
                    JOIN "group" ON "group".semester_id = semester.id
                WHERE
                    semester.name = ?
                    AND course.name = ?
                    AND "group".name = ?;
                    """,
                    (
                        name,
                        course_name,
                        group_name,
                    ),
                )
                crs_id, gro_id = cur.fetchone()
                cur.execute(
                    """
                INSERT OR IGNORE INTO
                    teacher_course_group
                VALUES
                    (?1, ?2, ?3);
                    """,
                    (
                        teacher.login,
                        crs_id,
                        gro_id,
                    ),
                )
        now = datetime.datetime.now().strftime("%d.%m.%Y %H-%M-%S")
        cur.close()

    def add_groups(self, sem_name, groups, student_uuids):
        student_uuid = student_uuids or {}
        cur = self.connection.cursor()
        cur.execute("SELECT id FROM semester WHERE name = ?;", (sem_name,))
        sem_id = cur.fetchone()[0]
        for name, group in groups.items():
            if type(group) is tuple:
                group, group_uuid = group
            else:
                group_uuid = None

            cur.execute(
                """
            INSERT INTO
                "group" (
                    name,
                    semester_id,
                    eu_uuid
                )
            VALUES
                (?1, ?2, ?3)
            ON CONFLICT
                (name, semester_id)
            DO UPDATE SET
                semester_id = ?2,
                eu_uuid = ?3;
                """,
                (
                    name,
                    sem_id,
                    group_uuid,
                ),
            )
            groups[name] = (group, group_uuid)
        for name, (group, group_uuid) in groups.items():
            for mark_book_id, student in group.items():
                if student is None:
                    continue
                student_uuid = student_uuids.get(mark_book_id, None)
                cur.execute(
                    """
                INSERT INTO
                    student (
                        mark_book_id,
                        surname,
                        name,
                        patronymic,
                        enabled,
                        login,
                        password,
                        eu_uuid
                    )
                VALUES
                    (?1, ?2, ?3, ?4, ?5, ?6, ?7, ?8)
                ON CONFLICT
                    (mark_book_id)
                DO UPDATE SET
                    surname = ?2,
                    name = ?3,
                    patronymic = ?4,
                    enabled = ?5,
                    login = ?6,
                    password = ?7,
                    eu_uuid = ?8;
                    """,
                    (
                        mark_book_id,
                        student.surname,
                        student.name,
                        student.patronymic,
                        student.enabled,
                        student.login,
                        hash_string(student.password),
                        student_uuid,
                    ),
                )
        now = datetime.datetime.now().strftime("%d.%m.%Y %H-%M-%S")
        self.connection.commit()
        for name, (group, group_uuid) in groups.items():
            cur.execute(
                """
            SELECT
                id
            FROM
                "group"
            WHERE
                name = ? AND semester_id = ?;""",
                (
                    name,
                    sem_id,
                ),
            )
            group_id = cur.fetchone()[0]
            for mark_book_id in group.keys():
                cur.execute(
                    """
                INSERT OR IGNORE INTO
                    student_group (student_id, group_id)
                VALUES (?, ?);""",
                    (
                        mark_book_id,
                        group_id,
                    ),
                )
        cur.close()

    def add_course(self, sem_name, name, modules, exams):
        cur = self.connection.cursor()
        cur.execute(
            """
        SELECT
            id
        FROM
            semester
        WHERE
            name = ?;""",
            (sem_name,),
        )
        sem_id = cur.fetchone()[0]
        cur.execute(
            """
        INSERT OR IGNORE INTO
            course (name, semester_id)
        VALUES (?, ?);""",
            (
                name,
                sem_id,
            ),
        )
        self.connection.commit()
        cur.execute(
            """
        SELECT
            id
        FROM
            course
        WHERE
            name = ? AND semester_id = ?;""",
            (
                name,
                sem_id,
            ),
        )
        course_id = cur.fetchone()[0]
        for module in modules:
            cur.execute(
                """
            INSERT INTO
                module (
                    course_id,
                    number,
                    min_score,
                    title
                )
            VALUES
                (?1, ?2, ?3, ?4)
            ON CONFLICT
                (course_id, number)
            DO UPDATE SET
                min_score = ?3,
                title = ?4;
                """,
                (
                    course_id,
                    module.number,
                    module.min_score,
                    module.title,
                ),
            )
        self.connection.commit()
        for module in modules:
            cur.execute(
                """
            SELECT
                id
            FROM
                module
            WHERE
                number = ? AND course_id = ?;""",
                (
                    module.number,
                    course_id,
                ),
            )
            module_id = cur.fetchone()[0]
            for task in module.tasks:
                if not task.delete:
                    cur.execute(
                        """
                    INSERT INTO
                        task_course (
                            score,
                            min_score,
                            required,
                            "order",
                            task_name,
                            module_id
                        )
                    VALUES
                        (?1, ?2, ?3, ?4, ?5, ?6)
                    ON CONFLICT
                        (task_name, module_id)
                    DO UPDATE SET
                        score = ?1,
                        min_score = ?2,
                        required = ?3,
                        "order" = ?4;
                        """,
                        (
                            task.score,
                            task.min_score,
                            task.required,
                            task.order,
                            task.name,
                            module_id,
                        ),
                    )
                else:
                    cur.execute(
                        """
                    DELETE FROM task_course
                    WHERE task_name = ? AND module_id = ?
                        """,
                        (task.name, module_id),
                    )

        for exam in exams:
            cur.execute(
                """
            INSERT INTO
                exam (
                    name,
                    course_id,
                    start_timestamp,
                    end_timestamp
                )
            VALUES (?1, ?2, ?3, ?4)
            ON CONFLICT (name, course_id)
            DO UPDATE SET
                start_timestamp = ?3,
                end_timestamp = ?4;
                """,
                (
                    exam.name,
                    course_id,
                    exam.start_timestamp,
                    exam.end_timestamp,
                ),
            )
        cur.close()

    def insert_task(self, task: Task):
        self.connection.execute(
            """
            INSERT INTO
                task (
                    name,
                    description,
                    enabled,
                    variant_mode,
                    type,
                    same,
                    title,
                    attach_pics,
                    enable_drafts
                )
            VALUES
                (?1, ?2, ?3, ?4, ?5, ?6, ?7, ?8, ?9)
            ON CONFLICT
                (name)
            DO UPDATE SET
                description = ?2,
                enabled = ?3,
                variant_mode = ?4,
                type = ?5,
                same = ?6,
                title = ?7,
                attach_pics = ?8,
                enable_drafts = ?9;
                """,
            (
                task.name,
                task.description,
                task.enabled,
                task.variant_mode,
                task.type,
                task.same,
                task.title,
                task.attach_pics,
                task.enable_drafts,
            ),
        )
        self.connection.execute(
            "DELETE FROM task_language WHERE task_name = ?",
            (task.name,),
        )
        for lang in task.languages:
            self.connection.execute(
                """
            INSERT INTO
                task_language (
                    task_name,
                    language_id
                )
            VALUES
                (?, (SELECT id FROM language WHERE name = ?));
                """,
                (task.name, lang),
            )

    def insert_variant(self, variant: Variant):
        self.connection.execute(
            """
        INSERT INTO
            task_variant (
                name,
                task_name,
                description
            )
        VALUES
            (?1, ?2, ?3)
        ON CONFLICT
            (name, task_name)
        DO UPDATE SET
            description = ?3;
            """,
            (variant.var_name, variant.task_name, variant.description),
        )

    def update_task_description(self, task_name, description):
        cur = self.connection.cursor()
        cur.execute(
            """
        UPDATE task SET description = ? WHERE name = ?;
            """,
            (
                description,
                task_name,
            ),
        )
        self.connection.commit()
        cur.close()

    def get_session(self, cookie_uuid):
        cur = self.connection.cursor()
        cur.execute(
            """
        SELECT
            cookie_uuid,
            student_id,
            teacher_login,
            open_timestamp,
            expires_timestamp,
            active,
            oauth_access_token,
            oauth_token_expires,
            oauth_refresh_token,
            exam
        FROM session
        WHERE cookie_uuid = ?1;
            """,
            (cookie_uuid,),
        )
        resp = cur.fetchone()
        if resp is not None:
            resp = Session(*resp)
            resp.active = bool(resp.active)
        cur.close()
        return resp

    def update_session(self, session):
        self.connection.execute(
            """
        INSERT INTO
            session (
                cookie_uuid,
                student_id,
                teacher_login,
                open_timestamp,
                expires_timestamp,
                active,
                oauth_access_token,
                oauth_token_expires,
                oauth_refresh_token,
                exam
            )
        VALUES
            (?1, ?2, ?3, ?4, ?5, ?6, ?7, ?8, ?9, ?10)
        ON CONFLICT
            (cookie_uuid)
        DO UPDATE SET
            student_id = ?2,
            teacher_login = ?3,
            open_timestamp = ?4,
            expires_timestamp = ?5,
            active = ?6,
            oauth_access_token = ?7,
            oauth_token_expires = ?8,
            oauth_refresh_token = ?9,
            exam = ?10;
            """,
            dataclasses.astuple(session),
        )

    def get_exam_now(self, course_id):
        cur = self.connection.execute(
            """
        SELECT
            name,
            course_id,
            start_timestamp,
            end_timestamp
        FROM
            exam
        WHERE
            (?1 IS NULL OR course_id = ?1)
            AND start_timestamp <= CAST(STRFTIME("%s") AS INT)
            AND CAST(STRFTIME("%s") AS INT) <= end_timestamp;
            """,
            (course_id,),
        )
        # В этой версии SQLite не работает UNIXEPOCH()
        exam = cur.fetchone()
        if exam:
            exam = Exam(*exam)
        cur.close()
        return exam

    def get_exam_now_for_student(self, cookie_uuid):
        cur = self.connection.cursor()
        cur.execute(
            """
        SELECT
            exam.name,
            exam.course_id,
            exam.start_timestamp,
            exam.end_timestamp
        FROM
            session
            JOIN student_group ON student_group.student_id = session.student_id
            JOIN "group" ON "group".id = student_group.group_id
            JOIN semester ON semester.id = "group".semester_id
            JOIN course ON course.semester_id = semester.id
            JOIN exam ON exam.course_id = course.id
        WHERE
            session.cookie_uuid = ?
            AND semester.active
            AND exam.start_timestamp <= CAST(STRFTIME("%s") AS INT)
            AND CAST(STRFTIME("%s") AS INT) <= exam.end_timestamp;
            """,
            (cookie_uuid,),
        )
        # В этой версии SQLite не работает UNIXEPOCH()
        exam = cur.fetchone()
        if exam:
            exam = Exam(*exam)
        cur.close()
        return exam

    def get_exam_sessions(self, mark_book_id, course_id):
        cur = self.connection.cursor()
        cur.execute(
            """
        SELECT
            session.cookie_uuid,
            session.student_id,
            session.teacher_login,
            session.open_timestamp,
            session.expires_timestamp,
            session.active,
            session.oauth_access_token,
            session.oauth_token_expires,
            session.oauth_refresh_token,
            session.exam,
            exam.name,
            exam.course_id,
            exam.start_timestamp,
            exam.end_timestamp
        FROM
            session,
            exam
        WHERE
            session.student_id = ?1
            AND session.exam
            AND exam.course_id = ?2
            AND exam.start_timestamp <= CAST(STRFTIME("%s") AS INT)
            AND CAST(STRFTIME("%s") AS INT) <= exam.end_timestamp
            AND exam.start_timestamp <= session.open_timestamp
            AND session.open_timestamp <= exam.end_timestamp;
            """,
            (mark_book_id, course_id),
        )

        sessions_exams = [
            (Session(*row[0:10]), Exam(*row[10:15])) for row in cur.fetchall()
        ]
        cur.close()
        return sessions_exams

    def update_student_able(self, mark_book_id, enabled):
        self.connection.execute(
            """
        UPDATE student
        SET
            enabled = ?
        WHERE
            mark_book_id = ?;
            """,
            (enabled, mark_book_id),
        )

    def get_group_by_uuid_in_last_semester(self, eu_uuid):
        cur_group = self.connection.execute(
            """
        SELECT
            "group".id,
            "group".name,
            "group".eu_uuid,
            semester.id,
            semester.name,
            semester.active
        FROM
            "group"
        JOIN
            semester ON "group".semester_id = semester.id
        WHERE
            "group".eu_uuid = ?
            AND semester."order" = (SELECT MAX("order") FROM semester)
            """,
            (eu_uuid,),
        )
        group = cur_group.fetchone()
        cur_group.close()
        return group and Group(*group)

    def register_student(self, markbook_id, oauth_person, eu_uuid):
        login = markbook_id.replace("И", "i").replace("У", "u")
        cur = self.connection.execute(
            """
        INSERT INTO
            student (
                mark_book_id,
                surname,
                name,
                patronymic,
                enabled,
                login,
                password,
                eu_uuid
            )
        VALUES
            (?1, ?2, ?3, ?4, 1, ?5, '', ?6)
        ON CONFLICT
            (mark_book_id)
        DO UPDATE SET
            surname = ?2,
            name = ?3,
            patronymic = ?4,
            /* enabled не меняем */
            login = ?5,
            /* password не меняем */
            eu_uuid = ?6
            """,
            (
                markbook_id,
                oauth_person.surname,
                oauth_person.firstname,
                oauth_person.patronymic,
                login,
                eu_uuid,
            ),
        )
        cur.close()

    def ensure_student_membership(self, markbook_id, group):
        cur = self.connection.execute(
            """
        INSERT OR IGNORE INTO
            student_group (student_id, group_id)
        VALUES (?, ?)
            """,
            (markbook_id, group.id),
        )
        cur.close()

    def housekeeping_fetch_submissions(self, last_sub_id, chunk):
        subs = self.connection.execute(
            """
        SELECT
            id, plagcheck_report_zip, plagcheck_report_version
        FROM
            submission
        WHERE
            id > ?
            AND plagcheck_report_zip IS NOT NULL
        ORDER BY id
        LIMIT
            ?
            """,
            (last_sub_id, chunk),
        )
        return [HKSubmission(*row) for row in subs]

    def housekeeping_update_submissions(self, subs, last_sub_id):
        for sub in subs:
            self.connection.execute(
                """
            UPDATE submission
            SET
                plagcheck_report_zip = ?,
                plagcheck_report_version = ?
            WHERE
                id = ?;
                """,
                (
                    sub.plagcheck_report_zip,
                    sub.plagcheck_report_version,
                    sub.id,
                ),
            )
            last_sub_id = max(last_sub_id, sub.id)

        return last_sub_id


def init_db():
    with ManagedStorageConnection() as conn:
        conn.create_tables()
        conn.commit()


def ret_user_by_login(login):
    with ManagedStorageConnection() as conn:
        student = conn.get_user_by_login(login)
    return student


def ret_student_by_id(mark_book_id):
    with ManagedStorageConnection() as conn:
        student = conn.get_student_by_id(mark_book_id)
    return student


def ret_student_by_uuid(uuid):
    with ManagedStorageConnection() as conn:
        student = conn.get_student_by_uuid(uuid)
    return student


def ret_teacher_by_email(email):
    with ManagedStorageConnection() as conn:
        student = conn.get_teacher_by_email(email)
    return student


def ret_exam_now(course_id):
    with ManagedStorageConnection() as conn:
        exam = conn.get_exam_now(course_id)
    return exam


def ret_exam_now_for_student(cookie_uuid):
    with ManagedStorageConnection() as conn:
        exam = conn.get_exam_now_for_student(cookie_uuid)
    return exam


class SubmissionFull:
    def __init__(
        self,
        id,
        send_timestamp,
        check_timestamp,
        status,
        score,
        comment,
        plagiarism,
        plagdb_path,
        student_id,
        content,
        output,
        task_course_id,
        language_id,
        plagcheck_status,
        plagcheck_report,
        attachments_path,
        plagcheck_report_zip,
        current_variant,
        plagcheck_report_version,
        tests_ok,
        draft,
        student_surname,
        student_name,
        language_name,
        task_name,
    ):
        print(f"{id = }, {plagcheck_report_version = }", flush=True)
        self.id = id
        self.send_timestamp = send_timestamp
        self.check_timestamp = check_timestamp
        self.status = status
        self.score = score
        self.comment = comment
        self.plagiarism = plagiarism
        self.plagdb_path = plagdb_path
        self.student_id = student_id
        self.content = content
        self.language_id = language_id
        self.output = output
        self.task_course_id = task_course_id
        self.plagcheck_status = plagcheck_status
        self.plagcheck_report = decompress_plagcheck_report(
            plagcheck_report,
            plagcheck_report_zip,
            plagcheck_report_version,
        )
        self.current_variant = current_variant
        self.plagcheck_report_version = plagcheck_report_version
        self.tests_ok = tests_ok
        self.attachments_path = attachments_path
        self.draft = draft
        self.student_surname = student_surname
        self.student_name = student_name
        self.language_name = language_name
        self.task_name = task_name

    def __str__(self):
        return (
            f"Submission id:{self.id}\n"
            f"send_timestamp:{self.send_timestamp}\n"
            f"check_timestamp:{self.check_timestamp}\n"
            f"status:{self.status}\n"
            f"score:{self.score}\n"
            f"comment:{self.comment}\n"
            f"plagiarism:{self.plagiarism}\n"
            f"plagdb_path:{self.plagdb_path}\n"
            f"student_id:{self.student_id}\n"
            f"content:…\n"
            f"language_id:{self.language_id}\n"
            f"output:…\n"
            f"tests_ok:{self.tests_ok}\n"
            f"attachments_path:{self.attachments_path}\n"
            f"task_course_id:{self.task_course_id}"
        )


class Submission(SubmissionBase):
    def __init__(
        self, status, score, send_timestamp, comment, plagcheck_status, draft
    ) -> None:
        self.status = status
        self.score = score
        self.send_timestamp = send_timestamp
        self.comment = comment
        self.plagcheck_status = plagcheck_status
        self.draft = draft


@dataclasses.dataclass
class TaskResults:
    tasks: dict
    min_course_id: int | None
    plagiarism: dict


@dataclasses.dataclass
class HKSubmission:
    id: int
    plagcheck_report_zip: bytes
    plagcheck_report_version: str


def ret_task_list(student_id, full):
    with ManagedStorageConnection() as conn:
        resp = conn.get_task_list(student_id)
    tasks = {}
    min_course_id = None
    plagiarism = {}
    for group, semester, course, module, task, subm, plag, teacher in resp:
        sem_active, sem_name = semester
        cour_name, cour_id = course
        if full or sem_active:
            gr = tasks.setdefault(group, {})
            sem = gr.setdefault(sem_name, {})
            cour = sem.setdefault(cour_name, Course(cour_id, *teacher))
            if min_course_id is None or min_course_id > cour_id:
                min_course_id = cour_id
            mod = cour.modules.setdefault(module[0], Module(*module[1:]))
            task = mod.append_task(TaskCourse(*task, cour_id))
            submission = Submission(*subm)
            if submission.score is not None:
                task.submissions.append(submission)
            plagiarism[task.id] = plag
    return TaskResults(tasks, min_course_id, plagiarism)


def ret_task_list_for_course(student_id, course_id):
    results = ret_task_list(student_id, full=True)
    for semesters in results.tasks.values():
        for courses in semesters.values():
            for course in courses.values():
                if course.id == course_id:
                    return course
    return None


def ret_task_info(task_id, student_id, is_student):
    with ManagedStorageConnection() as conn:
        return conn.get_task_info(task_id, student_id, is_student)


def ret_student_submissions(task_id, student_id):
    with ManagedStorageConnection() as conn:
        resp = conn.get_student_submissions(student_id, task_id)
    subs = []
    for row in resp:
        subs.append(SubmissionInfo(*row))
    return subs


def ret_submissions_filtered(filter):
    with ManagedStorageConnection() as conn:
        resp = conn.get_submissions_filtered(filter)
    subs = []
    for row in resp:
        subs.append(SubmissionInfo(*row))
    return subs


def send_submission(submission):
    with ManagedStorageConnection() as conn:
        submission_id = conn.insert_submission(submission)
        conn.commit()
        return submission_id


def send_message(message):
    with ManagedStorageConnection() as conn:
        conn.insert_message(message)
        conn.commit()


def ret_submission_table(teacher_login):
    with ManagedStorageConnection() as conn:
        resp = conn.get_submisson_table(teacher_login)
        teacher, _ = conn.get_user_by_login(teacher_login)
    info = {}
    max_sem_id, max_sem_order = None, 0
    for semester, course, group, module, task in resp:
        semester = info.setdefault(semester[0], STISemester(*semester))
        if semester.order > max_sem_order:
            max_sem_order = semester.order
            max_sem_id = semester.id
        course = semester.courses.setdefault(course[0], STICourse(*course))
        if semester.min_course > course.id or semester.min_course == -1:
            semester.min_course = course.id
        group = course.groups.setdefault(group[0], STIGroup(*group))
        module = group.modules.setdefault(module[0], STIModule(*module))
        task = module.tasks.setdefault(task[0], STITask(*task))
    return info, teacher, max_sem_id


def ret_submission_table_contents(sem, course, group):
    with ManagedStorageConnection() as conn:
        contents = conn.get_sub_table_conts(sem, course, group)
    return contents


def ret_submission_info(id):
    with ManagedStorageConnection() as conn:
        return conn.get_submission_info(id)


def send_reviewed_submission(s, id):
    with ManagedStorageConnection() as conn:
        conn.insert_reviewed_submission(s, id)
        conn.commit()


def is_task_course_blocked_for_student(
    task_course_id: int, student_id: str
) -> bool:
    with ManagedStorageConnection() as conn:
        return conn.is_task_course_blocked_for_student(
            task_course_id, student_id
        )


def update_blocked_status(
    task_course_id: int, student_id: str, blocked: bool, reset=None
):
    with ManagedStorageConnection() as conn:
        conn.update_blocked_status(task_course_id, student_id, blocked, reset)
        conn.commit()


def ret_student_group_info(id, c_id):
    with ManagedStorageConnection() as conn:
        return conn.get_student_group_info(id, c_id)


def uni_insert(where, what):
    for w in where:
        if (
            w.name == what.name
            and w.surname == what.surname
            and w.patronymic == what.patronymic
        ):
            if w.course != what.course:
                w.course += " & " + what.course
            if w.group != what.group:
                w.group += " & " + what.group
            w.semester_active = w.semester_active or what.semester_active
            return where
    where.append(what)
    return where


def ret_potential_recievers(login, admin):
    with ManagedStorageConnection() as conn:
        res = conn.get_potential_recievers(login, admin)
        out = []
        for r in res:
            mm = conn.Reciever(*r)
            uni_insert(out, mm)
        return out


def ret_available_tasks(login, admin):
    with ManagedStorageConnection() as conn:
        return conn.get_available_tasks(login, admin)


def ret_messages(user_login):
    with ManagedStorageConnection() as conn:
        return conn.get_messages(user_login)


def ret_task_messages(user_login, task):
    with ManagedStorageConnection() as conn:
        return conn.get_task_messages(user_login, task)


def ret_session(cookie_uuid):
    with ManagedStorageConnection() as conn:
        return conn.get_session(cookie_uuid)


def update_session(session):
    with ManagedStorageConnection() as conn:
        conn.update_session(session)
        conn.commit()


def ret_exam_sessions(mark_book_id, course_id):
    with ManagedStorageConnection() as conn:
        return conn.get_exam_sessions(mark_book_id, course_id)


def update_student_able(mark_book_id, enabled):
    print("update_student_able", mark_book_id, enabled)
    with ManagedStorageConnection() as conn:
        conn.update_student_able(mark_book_id, bool(enabled))
        conn.commit()


def ret_submission_pictures(submission_id):
    with ManagedStorageConnection() as conn:
        return conn.get_submission_pictures(submission_id)


def ret_submission_picture(submission_id, picture_name):
    with ManagedStorageConnection() as conn:
        return conn.get_submission_picture(submission_id, picture_name)


def ret_group_by_uuid_in_last_semester(eu_uuid):
    with ManagedStorageConnection() as conn:
        return conn.get_group_by_uuid_in_last_semester(eu_uuid)


def register_student(markbook_id, oauth_person, eu_uuid):
    with ManagedStorageConnection() as conn:
        conn.register_student(markbook_id, oauth_person, eu_uuid)
        conn.commit()


def ensure_student_membership(markbook_id, group):
    with ManagedStorageConnection() as conn:
        conn.ensure_student_membership(markbook_id, group)
        conn.commit()


def get_db_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_FILENAME)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def housekeeping_convert_submissions(now, subs):
    THRESHOLD = 0.15
    for sub in subs:
        report_zip_len_before = len(sub.plagcheck_report_zip)
        if sub.plagcheck_report_version == "v2":
            version_before = "v2"
            report_bin = zlib.decompress(sub.plagcheck_report_zip)
            report_len_before = len(report_bin)
            measure = "bytes"
            report = Plagreport(dec=Decoder(report_bin))
        else:
            version_before = "v0"
            report = decompress_string(sub.plagcheck_report_zip)
            report_len_before = len(report)
            measure = "chars"
            report = Plagreport(json=json.loads(report))

        count_of_above, max_common_shingles, min_common_shingles = report.stat()
        print(
            f"DB ({now()}): Submission {sub.id}{version_before} "
            f"stat/above       : {count_of_above}|{len(report.items):5}"
        )
        if version_before == "v0":
            print(
                f"DB ({now()}): Submission {sub.id}{version_before} "
                f"stat/shingles-max: {max_common_shingles}|{len(report.items):5}"
            )
            print(
                f"DB ({now()}): Submission {sub.id}{version_before} "
                f"stat/shingles-min: {min_common_shingles}|{len(report.items):5}"
            )

        report.cleanup(THRESHOLD)
        cod = Coder()
        report.code(cod)
        report_bin_after = cod.bytes
        sub.plagcheck_report_zip = zlib.compress(report_bin_after)
        sub.plagcheck_report_version = "v2"

        report_len_after = len(report_bin_after)
        report_zip_len_after = len(sub.plagcheck_report_zip)

        print(
            f"DB ({now()}): Submission {sub.id}{version_before} "
            f"is stripped and converted to v2: "
            f"{report_zip_len_before:8,} bytes → "
            f"{report_len_before:10,} {measure} → "
            f"{report_len_after:9,} bytes → "
            f"{report_zip_len_after:8,} bytes "
            f"({report_zip_len_after / report_zip_len_before:.2%})"
        )


def housekeeping(chunk):
    now_ts = lambda: datetime.datetime.now().timestamp()
    now = lambda: datetime.datetime.now().strftime("%d.%m.%Y, %H:%M:%S")
    print(f"DB ({now()}): housekeeping is started (chunk size {chunk})")

    start = now_ts()

    try:
        with open("last_sub_id.txt") as f:
            last_sub_id = int(f.read().strip())
    except FileNotFoundError:
        last_sub_id = 0

    with ManagedStorageConnection() as conn:
        subs = conn.housekeeping_fetch_submissions(last_sub_id, chunk)

    housekeeping_convert_submissions(now, subs)

    with ManagedStorageConnection() as conn:
        last_sub_id = conn.housekeeping_update_submissions(subs, last_sub_id)
        conn.commit()

    with open("last_sub_id.txt", "w") as f:
        print(last_sub_id, file=f)

    total = now_ts() - start
    print(
        f"DB ({now()}): housekeeping is finished "
        f"(chunk size {chunk}, {total:.2f} s)",
        flush=True,
    )
    return total, len(subs) == chunk
