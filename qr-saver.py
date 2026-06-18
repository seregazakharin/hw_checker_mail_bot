#!/usr/bin/env python3

import configparser
import email.message
import email.utils
import email_client
import re
import sys
import time


CONFIG = 'config.ini'
BAR = '-' * 78
REPLY_TEXT = """
Добрый день, {student}!

Спасибо за ответ! Присланные вложения сохранены в папку:
{saved_attachments}

Справки о вакцинации и QR-коды высылайте Сергею Михайловичу
Алексееву alexeev@bmstu.ru (завлаб).


Слава роботам!

{BAR}

From: {from_addr}
Sent: {datetime}
To: {to_addr}
Subject: {origin_subject}

{origin_body}
""".strip()


class EmailClient(email_client.EmailClient):
    def __init__(self):
        config = configparser.ConfigParser()
        config.read(CONFIG, 'utf-8')
        super().__init__(config, 'QR')
        self.from_ = config['common']['robot']
        self.dest_mail_folder = config['QR']['dest_mail_folder']
        self.attach_folder = config['QR']['save_attach_folder']
        self.log_name = self.attach_folder + '/log.log'

    def accepted_message(self, msg):
        super_ok = super().accepted_message(msg)
        print(msg['Subject'])
        subject_ok = re.match('^QR\s\w\w9[-_]\d\d\w', msg['Subject'])
        return super_ok and subject_ok

    def scan_messages(self):
        for no, (uid, msg) in enumerate(self.enumerate_messages()):
            with open(self.log_name, mode='a', encoding='utf-8') as log:
                _print_msg(msg, log)
            subject = msg['Subject']
            body = ''
            attaches = []
            for item in msg.walk():
                if item.is_attachment() or item.get_filename():
                    filename = item.get_filename()
                    filename = f"{subject} - {filename}"
                    path = f"{self.attach_folder}/{filename}"
                    content = item.get_content()
                    mode = 'w' if type(content) is str else 'wb'
                    with open(path, mode=mode) as fa:
                        print(no + 1, filename, mode)
                        fa.write(content)
                    attaches.append(filename)
                elif item.get_content_type() == 'text/plain':
                    body = item.get_content().strip()
            ans_msg = self.prepare_answer(msg, body, attaches)
            self.send(ans_msg)
            self.move_message(uid, self.dest_mail_folder)

    def prepare_answer(self, orig_msg, origin_body, saved_attachments):
        ans_msg = email.message.EmailMessage()
        ans_msg['Subject'] = 'RE: ' + orig_msg['Subject']
        ans_msg['To'] = _glue(orig_msg['From'])
        ans_msg['From'] = self.from_

        orig_msg_id = orig_msg['Message-ID']
        references = orig_msg['References']
        if references:
            references = references + ' ' + orig_msg_id
        else:
            references = orig_msg_id
        ans_msg['References'] = references
        ans_msg['In-Reply-To'] = orig_msg_id

        ans_msg.preamble = 'You will not see this in a MIME-aware mail reader.\n'

        student = _glue(orig_msg['From'].addresses[0].display_name)
        saved_attachments = '\n'.join(' * ' + name for name in saved_attachments)
        from_addr = _glue(orig_msg['From'])
        datetime = time.strftime("%d.%m.%Y %H:%M:%S",
                                 email.utils.parsedate(orig_msg['Date']))
        to_addr = _glue(orig_msg['To'])
        origin_subject = orig_msg['Subject']
        ans_msg.set_content(REPLY_TEXT.format(**{**locals(), **globals()}))
        return ans_msg


def _print_msg(msg, file):
    for header in ('From', 'Subject', 'Date'):
        print(header + ':', _glue(msg[header]), file=file)
    body = ''
    for item in msg.walk():
        if item.is_attachment():
            filename = item.get_filename()
            content_type = item.get_content_type()
            print('Attach:', filename + ', ' + content_type, file=file)
        elif item.get_filename():
            filename = item.get_filename()
            content_type = item.get_content_type()
            print('File:', filename + ', ' + content_type, file=file)
        elif item.get_content_type() == 'text/plain':
            body = item.get_content()
    print(body, file=file)

def _glue(text):
    if not text:
        return ''

    s = ' ' + text + ' '
    res = ''
    for i in range(1, len(s) - 1):
        if not s[i].isspace() or not (s[i-1].islower() and s[i+1].islower()):
            res += s[i]
    return res



if __name__ == '__main__':
    client = EmailClient()
    client.scan_messages()
    client.close()
