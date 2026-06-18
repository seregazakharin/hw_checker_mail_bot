#!/usr/bin/env python3

import configparser
import datetime
import email_client_hw
import os
import os.path
import plag_report
import re
import subprocess
import sys
import time


CONFIG='config.ini'
TEST_SCRIPT=os.path.dirname(__file__) + '/run-autotest.sh'
PLAGCHECK_PROG=os.path.dirname(__file__) + '/bin/plagcheck'

OK_TEXT = """
Добрый день, {teacher}!

Робот проверил ДЗ, которое прислал{a} {student}, ошибок не нашёл,
все автотесты пройдены:

{tests_output}

Также была выполнена проверка на плагиат: {plag_msg}.

(Если в исходном письме было несколько вложений, робот отвечает на каждое.)

Успехов!
Робот-проверяльщик
""".strip()

FAIL_TEXT = """
Добрый день, {student}!

Ваше ДЗ {attach_name} робот проверил, некоторые тесты упали:

{tests_output}

Также была выполнена проверка на плагиат: {plag_msg}.

(Если в исходном письме было несколько вложений, робот отвечает на каждое.)

С уважением,
Робот-проверяльщик
""".strip()

PLAG_MSGS = {
    plag_report.Level.NONE : "ничего интересного",
    plag_report.Level.LOW : "обнаружены похожие решения",
    plag_report.Level.HIGH : "обнаружены ОЧЕНЬ похожие решения",
}


class Checker:
    def __init__(self):
        config = configparser.ConfigParser()
        config.read(CONFIG, 'utf-8')
        self.teacher = config['common']['teacher']
        self.robot = config['common']['robot']
        self.semester = config['common']['semester']
        self.dest_mail_folder = config['common']['dest_mail_folder']
        self.send_timeout = int(config['common']['send_timeout'])
        self.client = email_client_hw.EmailClient(config)
        self.test_names = self.load_test_names()
        self.client.known_attach = lambda filename: filename in self.test_names
        self.client.on_unknown_attachment = self.on_unknown_attachment
        self.unknown_attaches = {}
        self.showstopper_sets = []
        self.mock = False
        self.client_bad_msgparts = None
        self.busy = False

    def on_unknown_attachment(self, showstoppers):
        self.showstopper_sets.append(showstoppers)

    @staticmethod
    def load_test_names():
        result = set()
        with open(TEST_SCRIPT) as f:
            for line in map(str.strip, f):
                match = re.match("^'(?P<name>[^']+)'\)\s*## TEST$", line)
                if match:
                    result.add(match.group('name'))
        return result

    def close(self):
        self.client.close()
        self.client_bad_msgparts = self.client.bad_msgparts
        if self.client_bad_msgparts:
            print('{}: see msgparts in self.client_bad_msgparts'.format(type(self)),
                  file=sys.stderr)
        self.client = None

    def work_main(self):
        while True:
            self.scan_mailbox()
            if not self.busy:
                for _ in range(10):
                    time.sleep(6)
                self.client.noop()

    def mock_main(self):
        self.mock = True
        self.scan_mailbox()

    def scan_mailbox(self):
        self.test_names = self.load_test_names()
        self.unknown_attaches = {}
        old_known_attach = self.client.known_attach
        def known_attach(filename):
            known = old_known_attach(filename)
            if not known:
                self.unknown_attaches.setdefault(filename, 0)
                self.unknown_attaches[filename] += 1
            return known
        self.client.known_attach = known_attach

        self.showstopper_sets = []
        self.busy = False

        for no, sub in enumerate(self.client.enumerate_submissions()):
            print(no + 1, str(sub) + ':')
            self.check(sub)
            self.client.noop()

        self.client.known_attach = old_known_attach
        self.unknown_attach_report()

    def unknown_attach_report(self):
        total = sum(self.unknown_attaches.values())
        all_showstoppers = set()
        for ss in self.showstopper_sets:
            all_showstoppers |= ss
        showstopper_sets = self.showstopper_sets + [set()]
        for attach, count in sorted(self.unknown_attaches.items(),
                                    key=lambda it: (-it[1], it[0])):
            percent = count / total
            sscomment = [f'#{n} showstopper'
                         for n, ss in enumerate(showstopper_sets)
                         if attach in ss][:1]
            print(f'{attach:25} {count:2} ({percent:.2%})', *sscomment)
        print(len(self.unknown_attaches), total,
              len(showstopper_sets[0]), len(all_showstoppers))

    def check(self, sub):
        is_checked = self.is_checked(sub)
        if is_checked != None:
            print('Решение уже проверялось:', is_checked)
        else:
            os.system('rm -rf tmp')
            os.mkdir('tmp')
            _save_to_file(sub.attach.content, 'tmp/' + sub.attach.filename)
            testproc = subprocess.Popen(
                args=[TEST_SCRIPT, sub.attach.filename],
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                encoding='utf-8')

            outs, errs = self.wait_subproc(testproc, TEST_SCRIPT, 240)

            level = self.check_plagiarism(sub)
            plag_msg = PLAG_MSGS[level]

            if testproc.returncode == 0:
                self.send_ok_forward(sub, outs, plag_msg)
            elif testproc.returncode == 1:
                self.send_fail_reply(sub, outs, plag_msg)
            else:
                print('INTERNAL ERROR:', testproc.returncode)
                print(outs)
                raise RuntimeError('WTF')

            self.commit_plagiarism(sub, testproc.returncode == 0, level)

        sub.mark_ok()
        if sub.all_oks():
            if self.mock:
                print('Имитация перемещения письма', sub.uid, 'в папку',
                      self.dest_mail_folder)
            else:
                self.client.move_message(sub.uid, self.dest_mail_folder)

    def is_checked(self, sub):
        for ok in ('OK', 'FAIL'):
            for level in '012':
                mark = ok + level
                try:
                    source, common_flags = self.plagcheck_common_flags(sub)
                except Checker.BadLanguage:
                    return None

                outs, errs = self.run_plagcheck(common_flags,
                                                ['--query', '--mark=' + mark],
                                                source, silent=True)
                outs = outs.strip()

                if outs == 'FOUND':
                    return mark
                elif outs != 'NONE':
                    print('Bad plagcheck query answer:', outs, file=sys.stderr)

        return None

    class BadLanguage(Exception):
        def __init__(self, ext):
            super().__init__(ext)
            self.ext = ext

    def check_plagiarism(self, sub):
        try:
            source, common_flags = self.plagcheck_common_flags(sub)
        except Checker.BadLanguage as e:
            print(f'Unknown extension: .{e.ext}, can\'t run plagcheck')
            return plag_report.Level.NONE

        report_json = 'tmp/report.json'
        self.run_plagcheck(common_flags,
                           ['--check', '--report=' + report_json],
                           source)

        level_steal, level_total, html, plain = \
            plag_report.format_report(report_json)
        if level_total > plag_report.Level.NONE:
            with open(report_json) as j:
                json = j.read()
                self.send_plag_report_forward(sub, plain, html)
        sub.plag_level = level_steal
        return level_steal

    def commit_plagiarism(self, sub, ok, level_steal):
        try:
            source, common_flags = self.plagcheck_common_flags(sub)
        except Checker.BadLanguage as e:
            return

        mark = ('OK' if ok else 'FAIL') + str(level_steal.value)
        if not self.mock:
            self.run_plagcheck(common_flags,
                               ['--commit', '--mark=' + mark],
                               source)

    def plagcheck_common_flags(self, sub):
        known_suffixes = {
            'c': 'C',
            'scm': 'SCHEME',
            'rkt': 'SCHEME',
            'go': 'GO',
            'java': 'JAVA',
            'cpp': 'CPP',
        }
        for suffix, lang in known_suffixes.items():
            if sub.attach.filename.endswith('.' + suffix):
                break
        else:
            ext = sub.attach.filename.split('.')[-1]
            raise Checker.BadLanguage(ext)

        source = 'tmp/' + sub.attach.filename
        common_flags = ['--lang=' + lang,
                        '--semester=' + self.semester,
                        '--student=' + sub.student.email,
                        '--task=' + sub.attach.filename,
                        '--time=' + sub.fname_date()]

        return source, common_flags

    def run_plagcheck(self, common_flags, flags, source, silent=False):
        source_arg = [source] if source else []
        plagcheck_proc = subprocess.Popen(
            args=[PLAGCHECK_PROG, *common_flags, *flags] + source_arg,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            encoding='utf-8')
        outs, errs = self.wait_subproc(plagcheck_proc, PLAGCHECK_PROG, 3600)

        def add_prefix(prefix, text):
            text = text.strip('\n').split('\n')
            return '\n'.join(map(lambda line: prefix + line.rstrip(), text))

        if outs and (not silent or errs):
            print(add_prefix('plagcheck out: ', outs))
        if errs:
            print(add_prefix('plagcheck err: ', errs), file=sys.stderr)
        if plagcheck_proc.returncode > 0:
            print("INTERNAL ERROR: plagcheck return code",
                  plagcheck_proc.returncode, file=sys.stderr)
            raise RuntimeError('WTF')
        elif plagcheck_proc.returncode < 0:
            print("INTERNAL ERROR: plagcheck killed by timeout (?)",
                  plagcheck_proc.returncode, file=sys.stderr)
            if os.access('tmp/report.json', os.R_OK):
                with open('tmp/report.json', 'w') as f:
                    print('[]', file=f)
        return outs, errs

    def wait_subproc(self, subproc, progname, timeout):
        total_outs, total_errs = '', ''
        QUANTUM = 60
        while True:
            try:
                outs, errs = subproc.communicate(timeout=min(QUANTUM, timeout))
                self.client.noop()
                total_outs += outs
                total_errs += errs or ''
                break
            except subprocess.TimeoutExpired:
                timeout -= QUANTUM
                if timeout > 0:
                    self.client.noop()
                    print('Waiting', timeout, '...')
                    continue
                print(f'{progname} timeout expired', file=sys.stderr)
                self.client.noop()
                subproc.terminate()
                time.sleep(5)
                subproc.kill()
                outs, errs = subproc.communicate(timeout=timeout)
                total_outs += outs
                total_errs += errs or ''
                if os.access('tmp/stdout.tmp', os.R_OK):
                    with open('tmp/stdout.tmp', 'r', errors='ignore') as f:
                        total_outs += f.read()
        return total_outs, total_errs

    def send_ok_forward(self, submission, tests_output, plag_msg):
        student = submission.student.name
        attach_name = submission.attach.filename
        lt_pos = self.teacher.find('<')
        teacher = self.teacher[:lt_pos].strip()
        a = 'а' if submission.student.gender == 'f' else ''
        msg = submission.create_ok_forward(OK_TEXT.format(**locals()))
        msg['From'] = self.robot
        msg['To'] = self.teacher
        self.send(msg)

    def send_fail_reply(self, submission, tests_output, plag_msg):
        student = submission.student.name
        attach_name = submission.attach.filename
        msg = submission.create_fail_reply(FAIL_TEXT.format(**locals()))
        msg['From'] = self.robot
        self.add_attachments(msg)
        self.send(msg)

    def send_plag_report_forward(self, submission, plain, html):
        msg = submission.create_plag_report_forward(plain, html)
        msg['From'] = self.robot
        msg['To'] = self.teacher
        self.send(msg)

    @staticmethod
    def add_attachments(msg):
        if not os.access('tmp/attach', os.F_OK):
            return
        with os.scandir('tmp/attach') as it:
            for entry in it:
                if entry.is_file():
                    params = dict(filename=entry.name,
                                  maintype='application',
                                  subtype='octet-stream')
                    with open(entry.path, mode='rb') as f:
                        msg.add_attachment(f.read(), **params)

    def send(self, msg):
        if self.mock:
            _print_msg(msg)
        else:
            self.client.send(msg)
            time.sleep(self.send_timeout)
            self.busy = True


def _save_to_file(content, path):
    mode = 'w' if type(content) is str else 'wb'
    with open(path, mode=mode) as f:
        f.write(content)


def _print_msg(msg):
    print('/' + '*'*76 + '\\')
    for header in msg:
        print(header + ':', msg[header])
    content = ''
    for item in msg.walk():
        if item.is_attachment():
            print('Attachment:' , item.get_filename())
        elif item.get_content_type() == 'text/plain':
            content = item.get_content()
        elif item.get_content_type() == 'text/html':
            os.system('mkdir -p html.tmp')
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d-%H-%M-%S")
            filename = f'html.tmp/{timestamp}.html'
            print(f'HTML content is saved to {filename}')
            with open(filename, "w") as f:
                f.write(item.get_content())

    print()
    print(content)
    print('\\' + '*'*76 + '/')


def main_loop():
    while True:
        try:
            checker = Checker()
            checker.work_main()
            checker.close()
        except KeyboardInterrupt:
            if checker:
                checker.unknown_attach_report()
            break
        except Exception as e:
            print('Exception:', e, file=sys.stderr)
            print(e.__traceback__())
    return checker


if __name__=='__main__':
    checker = main_loop()
