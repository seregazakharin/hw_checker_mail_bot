import csv
import email.headerregistry
import email.message
import email_client
import sys
import time


class Student:
    def __init__(self, email, name, group, gender):
        self.email = email
        self.name = name
        self.group = group
        self.gender = gender

    def address(self):
        return email.headerregistry.Address(
            display_name = self.name,
            addr_spec = self.email)

    def __str__(self):
        return f'{self.name} ({self.group}) <{self.email}>'



class Submission:
    class Reply:
        def __init__(self, msg):
            references = msg['References']
            message_id = msg['Message-ID']
            self.in_reply_to = message_id
            if references:
                self.references = references + ' ' + message_id
            else:
                self.references = message_id

        def fill_msg(self, msg):
            msg['References'] = self.references
            msg['In-Reply-To'] = self.in_reply_to

    class Attach:
        def __init__(self, attach):
            self.filename = attach.get_filename()
            self.maintype = attach.get_content_maintype()
            self.subtype = attach.get_content_subtype()
            self.content = attach.get_content()

            # иногда студенты по ошибке прислают такие файлы
            for ext in ('c', 'scm', 'rkt', 'go', 'java', 'cpp'):
                if self.filename.endswith(f'.{ext}.txt'):
                    self.filename = self.filename[:-4]
                if self.filename.endswith(f'.{ext}.{ext}'):
                    self.filename = self.filename[:-len(ext) - 1]

        def fill_msg(self, msg):
            if type(self.content) is bytes:
                content_type = dict(maintype = self.maintype,
                                    subtype = self.subtype)
            else:
                assert type(self.content) is str
                content_type = dict()

            msg.add_attachment(self.content,
                               filename = self.filename,
                               **content_type)

        def __str__(self):
            return '"' + self.filename + '"'

    class OKs:
        def __init__(self):
            self.count = 0


    def __init__(self, uid, msg, student, oks, attach):
        self.uid = uid
        self.student = student
        self.subject = msg['Subject']
        self.date = email.utils.parsedate(msg['Date'])
        self.to = msg['To']
        self.reply = Submission.Reply(msg)
        self.attach = Submission.Attach(attach)
        # in letter with attachments body may be empty, it is not error
        self.text_content = ''
        for item in msg.walk():
            if item.is_attachment():
                continue
            if item.get_content_type() != 'text/plain':
                continue
            self.text_content = item.get_content()
            break
        self.oks = oks
        self.plag_level = None

    def __str__(self):
        date = self.str_date()
        return f'{self.student}, {date}, {self.attach}'

    def mark_ok(self):
        self.oks.count -= 1

    def all_oks(self):
        return self.oks.count == 0

    def prepare_answer_msg(self, prefix):
        msg = email.message.EmailMessage()
        msg['Subject'] = prefix + ': ' + self.subject
        self.reply.fill_msg(msg)
        msg.preamble = 'You will not see this in a MIME-aware mail reader.\n'
        return msg

    def str_date(self):
        return time.strftime("%d.%m.%Y %H:%M:%S", self.date)

    def fname_date(self):
        return time.strftime("%Y-%m-%d-%H-%M-%S", self.date)

    def prepare_body(self, content):
        quote = self.prepare_quote()
        return f"{content}\n\n{quote}"

    def prepare_quote(self):
        bar = '-'*78
        datetime = self.str_date()
        student_addr = self.student.address()
        body = f"""
{bar}

From: {student_addr}
Sent: {datetime}
To: {self.to}
Subject: {self.subject}

{self.text_content}
"""
        return body.strip()

    def create_ok_forward(self, content):
        msg = self.prepare_answer_msg('FW')
        # 'To' будет заполнено адресом препода далее
        msg['Cc'] = self.student.address()
        msg.set_content(self.prepare_body(content))
        self.attach.fill_msg(msg)
        return msg

    def create_fail_reply(self, content):
        msg = self.prepare_answer_msg('RE')
        msg['To'] = self.student.address()
        msg.set_content(self.prepare_body(content))
        self.attach.fill_msg(msg)
        return msg

    def create_plag_report_forward(self, content, html):
        msg = self.prepare_answer_msg('PLAG')
        # 'To' будет заполнено адресом препода далее
        msg.set_content(self.prepare_body(content))
        quote = (self.prepare_quote()
                 .replace('&', '&amp;')
                 .replace('<', '&lt;')
                 .replace('>', '&gt;')
                 .replace('\n', '<br>'))
        msg.add_alternative(f'{html}<br><br>{quote}', subtype='html')
        return msg


class EmailClient(email_client.EmailClient):
    def __init__(self, config):
        super().__init__(config, 'HOMEWORK')

        common = config['common']
        self.accept_domain = common['accept_domain']

        self.students = {}
        with open(common['students_list'], mode='r', encoding='utf-8') as fin:
            for addr, name, group, gender in csv.reader(fin, delimiter=';'):
                assert gender in ('m', 'f')
                self.students[addr] = Student(addr, name, group, gender)

        self.known_attach = lambda filename: True
        self.on_unknown_attachment = lambda _: None

    def accepted_message(self, msg):
        super_ok = super().accepted_message(msg)
        from_ = msg['From'].addresses[0]
        domain_ok = from_ and from_.domain == self.accept_domain
        known_ok = from_ and from_.addr_spec in self.students
        if domain_ok and not known_ok:
            print('WARNING: unknown email', from_.addr_spec, file=sys.stderr)
        return super_ok and domain_ok and known_ok

    def enumerate_submissions(self):
        msg_date = lambda msg: email.utils.parsedate(msg['Date'])
        messages = sorted(self.enumerate_messages(),
                          key=lambda uidmsg: msg_date(uidmsg[1]))
        for uid, msg in messages:
            if self.sent_limit_exceeded():
                break
            msg_submissions = []
            showstoppers = set()
            student = self.students[msg['From'].addresses[0].addr_spec]

            oks = Submission.OKs()
            for item in self.enumerate_attachments(msg):
                submission = Submission(uid, msg, student, oks, item)
                if not self.known_attach(submission.attach.filename):
                    print('WARNING:', submission, file=sys.stderr)
                    print('WARNING: unknown attachment', file=sys.stderr)
                    showstoppers.add(submission.attach.filename)
                else:
                    msg_submissions.append(submission)

            oks.count = len(msg_submissions) + len(showstoppers)
            yield from msg_submissions

            if showstoppers and msg_submissions:
                print('WARNING: some submissions are rejected', file=sys.stderr)
                self.on_unknown_attachment(showstoppers)
