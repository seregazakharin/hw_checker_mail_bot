#!/usr/bin/env python3

import argparse
import datetime
import sys
import uuid

from src.web import db


SESSION_AGE = 24 * 60 * 60


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "login", help="Email преподавателя или зачётка студента"
    )
    parser.add_argument(
        "--host",
        help="Хост, приписываемый в\u00A0 начало URL",
        default="http://hw.iu9.bmstu.ru",
    )
    args = parser.parse_args()

    if db.ret_student_by_id(args.login):
        student_id = args.login
        teacher_login = None
    elif teacher := db.ret_teacher_by_email(args.login):
        student_id = None
        teacher_login = teacher.login
    else:
        print(f"Логин {args.login} не найден", file=sys.stderr)
        return

    cookie = str(uuid.uuid4())
    now = int(datetime.datetime.now().timestamp())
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

    print(f"{args.host}/backdoor?cookie={cookie}")


if __name__ == "__main__":
    main()
