#!/usr/bin/env python3

import sys
import time


def main():
    if len(sys.argv) < 3:
        print('same-graph.py file1 file2', file=sys.stderr)
        return 2

    print('{}:         Сравнение графов...'.format(time.asctime()),
          file=sys.stderr)
    try:
        graph1 = Graph(sys.argv[1])
        graph2 = Graph(sys.argv[2])
        equal = graph1 == graph2
        retcode = 0 if equal else 1
    except CompilationError:
        retcode = 2
    print('{}:         Сравнение графов... готово!'.format(time.asctime()),
          file=sys.stderr)

    return retcode


class CompilationError(Exception):
    pass


class Graph:
    def __init__(self, filename):
        self.type = ''
        self.vertices = dict()
        self.edges = set()
        self.vertex_aliases = dict()

        self.filename = filename
        self.tokens = []
        self.pos = 0

        self.tokenize(filename)
        self.parse()

    def tokenize(self, filename):
        with open(filename, errors='ignore') as f:
            contents = f.read()

        pos = 0
        while pos < len(contents):
            if contents[pos].isspace():
                pos += 1
                continue

            punct_matched = False
            for punct in ('{', '}', '--', '->', ';', '[', '=', ']', ','):
                if contents[pos:pos+len(punct)] == punct:
                    self.tokens.append((punct, None))
                    pos += len(punct)
                    punct_matched = True
                    break
            if punct_matched:
                continue

            if contents[pos].isalnum():
                end = pos + 1
                while contents[pos:end].isalnum() and end <= len(contents):
                    end += 1
                end -= 1
                self.tokens.append(('WORD', contents[pos:end]))
                pos = end
                continue

            if contents[pos] == '"':
                pos += 1
                start = pos
                while pos < len(contents) and contents[pos] != '"':
                    pos += 1
                self.tokens.append(('WORD', contents[start:pos]))
                pos += 1
                continue

            print(f'Unrecognized: {contents[pos:pos+10]!r}', file=sys.stderr)
            raise CompilationError()

        self.tokens.append(('EOF', None))

    def parse(self):
        title = self.expect('WORD')
        if title not in ('graph', 'digraph'):
            self.error('Expected graph or digraph keyword, got', title)
        self.type = title

        self.skip_opt('WORD')
        self.expect('{')
        
        while self.curtok() != '}':
            word = self.expect('WORD')
            if word == 'rankdir':
                self.expect('=')
                self.expect('WORD')

            vertex = word
            self.vertices.setdefault(vertex, ())
            if self.curtok() == '[':
                attrs = self.parse_attrs()
                if 'label' in attrs:
                    self.vertex_aliases[vertex] = attrs['label']
                    del attrs['label']
                if attrs:
                    self.vertices[vertex] = tuple(sorted(attrs.items()))
            elif self.curtok() == '--':
                self.expect('--')
                vertex2 = self.expect('WORD')
                self.vertices.setdefault(vertex2, ())
                attrs = self.parse_attrs()
                v1, v2 = sorted([vertex, vertex2])
                self.edges.add((v1, '--', v2, *sorted(attrs.items())))
            elif self.curtok() == '->':
                self.expect('->')
                vertex2 = self.expect('WORD')
                self.vertices.setdefault(vertex2, ())
                attrs = self.parse_attrs()
                self.edges.add((vertex, '->', vertex2, *sorted(attrs.items())))
            self.skip_opt(';')
        self.expect('}')

        get_alias = self.vertex_aliases.get
        self.vertices = { get_alias(v, v) : a for v, a in self.vertices.items() }
        self.edges = [(get_alias(f, f), bound, get_alias(t, t), *attr)
                      for f, bound, t, *attr in self.edges]

    def parse_attrs(self):
        attrs = {}
        if self.curtok() == '[':
            self.expect('[')
            self.parse_attr_key_value(attrs)
            while self.curtok() == ',':
                self.expect(',')
                self.parse_attr_key_value(attrs)
            self.expect(']')
        return attrs

    def parse_attr_key_value(self, attrs):
        key = self.expect('WORD')
        self.expect('=')
        value = self.expect('WORD')
        attrs[key] = value

    def curtok(self):
        return self.tokens[self.pos][0]

    def expect(self, tag):
        curtag, curval = self.tokens[self.pos]
        if curtag == tag:
            self.pos += 1
            return curval
        else:
            print('Unexpected token:', *self.tokens[self.pos:self.pos + 5],
                  '...', self.filename,
                  sep='\n', file=sys.stderr)
            raise CompilationError()

    def skip_opt(self, tag):
        curtag, curval = self.tokens[self.pos]
        if curtag == tag:
            self.pos += 1
            return curval

    def error(self, *message):
        print(*message, file=sys.stderr)
        raise CompilationError()

    def __eq__(lhs, rhs):
        return (lhs.type == rhs.type
                and sorted(lhs.vertices.items()) == sorted(rhs.vertices.items())
                and sorted(lhs.edges) == sorted(rhs.edges))

    def debug(self):
        print(self.filename)
        print(*sorted(self.vertices.items()), sep='\n')
        print(*sorted(self.edges), sep='\n')



if __name__=='__main__':
    exit(main())
