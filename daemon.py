#!/usr/bin/env python3


import datetime
import json
import os
import os.path
import plag_report
import re
import subprocess
import sys
import time
import uuid
from src.web import db


cwd = os.getcwd()


def _print_to_file(out):
    with open(cwd + "/daemon_output.txt", "a") as file_object:
        print(out, file=file_object)


# TODO: вынести в отделный файл общие функции
TMP_TESTS = "tmp"
TMP_PLAG = "tmp.plag"

TEST_SCRIPT = cwd + "/run-autotest.sh"
PLAGCHECK_PROG = cwd + "/bin/plagcheck"
REPORT_PATH = f"{TMP_PLAG}/report.json"
INTERVAL_FOR_PLAG = 60
INTERVAL_FOR_TESTS = 6


def _save_to_file(content, path):
    mode = "w+" if type(content) is str else "wb+"
    parent, name = os.path.split(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, mode=mode) as f:
        f.write(content)


def wait_subproc(subproc, progname, timeout, tmp_dir):
    try:
        outs, errs = subproc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        print(f"{progname} timeout expired", file=sys.stderr)
        subproc.terminate()
        time.sleep(60)
        subproc.kill()
        outs, errs = subproc.communicate(timeout=timeout)
        if os.access(f"{tmp_dir}/stdout.tmp", os.R_OK):
            with open(f"{tmp_dir}/stdout.tmp", "r", errors="ignore") as f:
                outs += f.read()
    return outs, errs


def add_prefix(prefix, text):
    text = text.strip("\n").split("\n")
    return "\n".join(prefix + line.rstrip() for line in text)


def run_plagcheck(common_flags, flags, source):
    assert source
    plagcheck_proc = subprocess.Popen(
        args=[PLAGCHECK_PROG, *common_flags, *flags, source],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        encoding="utf-8",
        errors="ignore",
    )
    outs, errs = wait_subproc(plagcheck_proc, PLAGCHECK_PROG, 3600, TMP_PLAG)

    if outs:
        print(add_prefix("plagcheck out: ", outs))
    if errs:
        print(add_prefix("plagcheck err: ", errs), file=sys.stderr)
    if plagcheck_proc.returncode > 0:
        print(
            "INTERNAL ERROR: plagcheck return code",
            plagcheck_proc.returncode,
            file=sys.stderr,
        )
        raise RuntimeError("WTF")
    elif plagcheck_proc.returncode < 0:
        print(
            "INTERNAL ERROR: plagcheck killed by timeout (?)",
            plagcheck_proc.returncode,
            file=sys.stderr,
        )
        raise RuntimeError("WTF")
    return outs, errs


def plagcheck_common_flags(sub, filename):
    known_suffixes = {
        "c": "C",
        "scm": "SCHEME",
        "rkt": "SCHEME",
        "go": "GO",
        "java": "JAVA",
        "cpp": "CPP",
        "md": "PLAIN",
    }
    for suffix, lang in known_suffixes.items():
        if filename.endswith("." + suffix):
            break

    source = f"{TMP_PLAG}/{filename}"
    with db.ManagedStorageConnection() as conn:
        semester = conn.get_semester_by_submission(sub.id)
    time = datetime.datetime.fromtimestamp(sub.send_timestamp)
    time = time.strftime("%Y-%m-%d-%H-%M-%S")
    student = f"{sub.student_name} {sub.student_surname} ({sub.student_id})"
    common_flags = [
        f"--lang={lang}",
        f"--semester={semester}",
        f"--student={student}",
        f"--task={filename}",
        f"--time={time}",
    ]
    return source, common_flags


def plagcheck_commit(sub, ok, level_steal, filename):
    source, common_flags = plagcheck_common_flags(sub, filename)

    mark = (
        "DRAFT"
        if sub.draft
        else ("OK" if ok else "FAIL") + str(level_steal.value)
    )
    return run_plagcheck(common_flags, ["--commit", "--mark=" + mark], source)


def plagcheck_check(sub, filename):
    source, common_flags = plagcheck_common_flags(sub, filename)
    report_json = REPORT_PATH
    run_plagcheck(common_flags, ["--check", "--report=" + report_json], source)
    level_steal, level_total, html, plain = plag_report.format_report(
        report_json,
        datetime.datetime.fromtimestamp(sub.send_timestamp),
    )
    if level_total > plag_report.Level.NONE:
        with open(report_json) as j:
            json = j.read()
            print(format_submission_for_log(sub))
            print(add_prefix("> ", plain))
    return level_steal


def init_db():
    with db.ManagedStorageConnection() as conn:
        conn.create_tables()
        conn.commit()


now = lambda: datetime.datetime.now().strftime("%d.%m.%Y, %H:%M:%S")


def check_tests():
    with db.ManagedStorageConnection() as conn:
        print(f"DAEMON ({now()}): request not tested submissions", flush=True)
        submissions = conn.get_not_tested_submissions()

    checked = False
    print(f"DAEMON ({now()}): Submission testing is started", flush=True)
    for submission in submissions:
        checked = True
        filename = submission_save_to_file(submission, TMP_TESTS)
        pictures = db.ret_submission_pictures(submission.id)
        for picture in pictures:
            _save_to_file(picture.data, f"{TMP_TESTS}/pics/{picture.name}")
        ok = submission_perform_tests(submission, filename)
        submission.plagcheck_status = None
        submission.plagcheck_report = None
        submission.plagcheck_report_version = None
        submission.tests_ok = ok
        if not ok:
            submission.score = 0
        submission_update_db(submission, ok)
        _print_to_file("Submission checked:")
        print(format_submission_for_log(submission), flush=True)
        _print_to_file(format_submission_for_log(submission))
    print(f"DAEMON ({now()}): Submission testing is finished", flush=True)

    return checked


def check_plagiarism():
    with db.ManagedStorageConnection() as conn:
        print(
            f"DAEMON ({now()}): request not plagchecked submissions",
            flush=True,
        )
        submissions = conn.get_not_plagchecked_submissions()

    print(f"DAEMON ({now()}): plagiarism checking is started", flush=True)
    checked = False
    for submission in submissions:
        checked = True
        filename = submission_save_to_file(submission, TMP_PLAG)

        if submission.tests_ok is not None:
            ok = submission.tests_ok
        elif submission.plagdb_path is None:
            ok = submission.status == db.SubmissionStatus.PASSED
        else:
            plagdb_path = submission.plagdb_path
            while plagdb_path and plagdb_path[-1] in "012+":
                plagdb_path = plagdb_path[:-1]
            assert (
                plagdb_path.endswith("OK")
                or plagdb_path.endswith("FAIL")
                or plagdb_path.endswith("DRAFT")
            )
            ok = plagdb_path.endswith("OK")

        submission_check_commit_plagiarism(submission, filename, ok)
        submission_update_db(submission, None)
        _print_to_file("Submission plagchecked:")
        print(format_submission_for_log(submission), flush=True)
        _print_to_file(format_submission_for_log(submission))
    print(f"DAEMON ({now()}): plagiarism checking is finished", flush=True)

    return checked


def submission_save_to_file(submission, tmp_dir):
    os.system(f"rm -rf {tmp_dir}")
    os.mkdir(tmp_dir)
    EXTENSIONS = {
        "go": "go",
        "java": "java",
        "scheme": "scm",
        "c++": "cpp",
        "c": "c",
        "markdown": "md",
    }
    lang = submission.language_name.lower()
    filename = submission.task_name + "." + EXTENSIONS[lang]
    _save_to_file(submission.content, f"{tmp_dir}/{filename}")
    return filename


def submission_perform_tests(submission, filename):
    args = [TEST_SCRIPT, filename]

    if submission.current_variant:
        args.append(submission.current_variant)

    testproc = subprocess.Popen(
        args=args,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        encoding="utf-8",
        errors="ignore",
    )

    outs, errs = wait_subproc(testproc, TEST_SCRIPT, 500, TMP_TESTS)
    submission.output = outs
    print(f"Submission {submission.id}: retcode {testproc.returncode}")

    if testproc.returncode == 0:
        submission.status = db.SubmissionStatus.PASSED
    elif testproc.returncode == 1:
        submission.status = db.SubmissionStatus.FAILED
    else:
        print("INTERNAL ERROR:", testproc.returncode)
        print(outs)
    if os.path.exists(f"{TMP_TESTS}/attach"):
        id = uuid.uuid4()
        os.makedirs("attaches", exist_ok=True)
        os.rename(f"{TMP_TESTS}/attach", f"attaches/{id}")
        submission.attachments_path = str(id)
    return testproc.returncode == 0


def submission_check_commit_plagiarism(submission, filename, ok):
    submission.plagcheck_status = plagcheck_check(submission, filename)
    outs, errs = plagcheck_commit(
        submission,
        ok,
        submission.plagcheck_status,
        filename,
    )
    submission.plagdb_path = outs.split("-> ")[-1].strip()
    report = json.load(open(REPORT_PATH))
    for subreport in report:
        subreport["right_file"]["filename"] = submission.plagdb_path
    submission.plagcheck_report = json.dumps(report)
    submission.plagcheck_report_version = None


def submission_update_db(submission, ok):
    with db.ManagedStorageConnection() as conn:
        if ok is not None:
            conn.update_blocked_status(
                submission.task_course_id,
                submission.student_id,
                ok,
            )
        submission = conn.set_submissions_result(submission)
        conn.commit()


def format_submission_for_log(submission):
    return add_prefix("| ", str(submission))


def main_loop_tests():
    _print_to_file("-" * 60)
    _print_to_file(
        "Session started "
        + datetime.datetime.now().strftime("%m/%d/%Y, %H:%M:%S")
    )
    init_db()
    hk_chunk = 50

    while True:
        while check_tests():
            pass
        sys.stdout.flush()
        time.sleep(INTERVAL_FOR_TESTS)


def main_loop_plag():
    _print_to_file("-" * 60)
    _print_to_file(
        "Session started "
        + datetime.datetime.now().strftime("%m/%d/%Y, %H:%M:%S")
    )
    init_db()
    hk_chunk = 50

    while True:
        while check_plagiarism():
            pass
        housekeeping_duration, full_chunk = db.housekeeping(hk_chunk)
        interval = max(0, INTERVAL_FOR_PLAG - housekeeping_duration)
        if interval == 0 or full_chunk:
            if interval == 0:
                hk_chunk = min(int(hk_chunk * 0.9), hk_chunk - 1)
            elif interval > INTERVAL_FOR_PLAG * 2 / 3:
                hk_chunk = max(int(hk_chunk * 1.1), hk_chunk + 1)
            elif interval > INTERVAL_FOR_PLAG * 1 / 3:
                hk_chunk = max(int(hk_chunk * 1.05), hk_chunk - 1)
            else:
                hk_chunk = min(int(hk_chunk * 0.95), hk_chunk + 1)
            if hk_chunk == 0:
                hk_chunk = 1
        sys.stdout.flush()
        _print_to_file(
            "All submission checked "
            + datetime.datetime.now().strftime("%m/%d/%Y, %H:%M:%S")
        )
        time.sleep(interval)


if __name__ == "__main__":
    if sys.argv[-1] == "tests":
        main_loop_tests()
    elif sys.argv[-1] == "plag":
        main_loop_plag()
    else:
        assert sys.argv[-1] in ("tests", "plag")
