import codecs
import email.parser
import email.policy
import imaplib
import re
import smtplib
import sys
import time


class EmailClient:
    __msg_parser = email.parser.BytesParser(policy=email.policy.default)

    def __init__(self, config, subject_prefix):
        imapcfg = config['imap']
        self.sent_folder = imapcfg['sent_folder']
        self.imap = imaplib.IMAP4_SSL(imapcfg['server'], int(imapcfg['port']))
        self.imap.login(imapcfg['login'], imapcfg['password'])

        smtpcfg = config['smtp']
        self.smtp = smtplib.SMTP_SSL(smtpcfg['server'], int(smtpcfg['port']))
        self.smtp.login(smtpcfg['login'], smtpcfg['password'])
        self.smtp_max_letters = int(smtpcfg['max_letters'])
        self.smtp_sent_letters = 0

        self.subject_prefix = subject_prefix
        self.last_op = time.time()
        self.bad_msgparts = None

    def close(self):
        if self.imap:
            self.imap.close()
            self.imap.logout()
            self.imap = None

        if self.smtp:
            self.smtp.quit()
            self.smtp = None

    def raw_folder_name(self, name):
        # Прямое преобразование сложнее, чем обратное (см. decode_list_item),
        # поэтому проще использовать команду LIST, и заодно проверить
        # наличие папки с этим именем.

        folders = _ok(self.imap.list(), 'imap.list()')
        for _, _, name_enc, decoded in map(_decode_list_item, folders):
            if decoded == name or decoded == '"' + name + '"':
                return name_enc
        else:
            raise KeyError('No folder with name ' + name)

    def select_folder(self, name):
        name = self.raw_folder_name(name)
        return _ok(self.imap.select(name), f'imap.select({name})')

    def accepted_message(self, msg):
        subject = msg['Subject']
        subject_ok = (subject
                      and subject.upper().startswith(self.subject_prefix.upper()))
        return subject_ok

    def enumerate_messages(self):
        self.select_folder('INBOX')
        query = f'(HEADER Subject "{self.subject_prefix}")'
        uids = _ok(self.imap.uid('SEARCH', None, query),
                   'imap.uid(SEARCH, None, query)')
        uids = b' '.join(uids).split()
        for uid in uids:
            if self.sent_limit_exceeded():
                break

            msgparts = _ok(self.imap.uid('FETCH', uid, '(RFC822)'),
                           f'imap.uid(FETCH, {uid}, (RFC822))')
            try:
                (_, msg_raw), _ = msgparts
            except ValueError:
                print('Unexpected type of msgparts:', tracetype(msgparts),
                      file=sys.stderr)
                print('{}: see msgparts in self.bad_msgparts'.format(type(self)),
                      file=sys.stderr)
                self.bad_msgparts = msgparts
                break
            msg = EmailClient.__msg_parser.parsebytes(msg_raw)
            if not self.accepted_message(msg):
                continue
            yield uid, msg

    def sent_limit_exceeded(self):
        if self.smtp_sent_letters >= self.smtp_max_letters:
            print(f'Sent letters limit {self.smtp_sent_letters} >=',
                  f'{self.smtp_max_letters} exceeded', file=sys.stderr)
            return True
        return False

    def enumerate_attachments(self, msg):
        return (item for item in msg.walk() if item.is_attachment())

    def move_message(self, uid, folder):
        print(f'MOVE MESSAGE {uid} TO {folder}')
        folder = self.raw_folder_name(folder)
        _ok(self.imap.uid('COPY', uid, folder),
            f'imap.uid(COPY, {uid}, {folder})')
        _ok(self.imap.uid('STORE', uid, '+FLAGS', '\\Deleted'),
            'imap.uid(STORE, {uid}, +FLAGS, \\Deleted)')
        _ok(self.imap.expunge(), 'imap.expunge()')

    def noop(self):
        now = time.time()
        delta = now - self.last_op
        if delta > 0.2:
            print("Noop after", delta)
            self.last_op = now

            self.smtp.noop()
            _ok(self.imap.noop(), 'imap.noop()')

    def send(self, msg):
        time_str = imaplib.Time2Internaldate(time.time())
        msg['Date'] = time_str.strip('"')
        emails = lambda has: ([ha.addr_spec for ha in has.addresses]
                              if has else [])
        froms = emails(msg['From'])
        tos = emails(msg['To'])
        ccs = emails(msg['Cc'])
        bccs = emails(msg['Bcc'])
        assert len(froms) == 1
        assert len(tos + ccs + bccs) > 0
        self.smtp.send_message(msg, froms[0], tos + ccs + bccs)
        _ok(self.imap.append(self.raw_folder_name(self.sent_folder),
                             '\\Seen', time_str, msg.as_bytes()))
        self.smtp_sent_letters += 1


def _ok(result, help_ = ''):
    ok, *args = result
    if ok != 'OK':
        raise RuntimeError(help_, ok, *args)
    if len(args) == 1:
        return args[0]
    else:
        return args


_list_item_re = re.compile(
    r'\((?P<flags>.*?)\) "(?P<delimiter>.*)" (?P<name>.*)')

def _decode_list_item(list_item):
    # https://yamadharma.github.io/ru/post/2021/07/04/mail-imap-folder-encoding/
    list_item = codecs.decode(list_item, 'latin-1')
    match = _list_item_re.match(list_item)
    flags = match['flags']
    delimiter = match['delimiter']
    name = match['name']

    unescaped = ''
    for cur, next_ in zip(name, (name + ' ')[1:]):
        if cur == '&' and next_ != '-':
            unescaped += '+'
        elif cur == ',':
            unescaped += '/'
        else:
            unescaped += cur
    unescaped = codecs.decode(unescaped.encode(), encoding = 'utf-7')
    return flags, delimiter, name, unescaped


def tracetype(obj):
    if type(obj) is tuple:
        return '(' + ', '.join(map(tracetype, obj)) + ')'
    elif type(obj) is list:
        return '[' + ', '.join(map(tracetype, obj)) + ']'
    else:
        return str(type(obj))[8:][:-2]
