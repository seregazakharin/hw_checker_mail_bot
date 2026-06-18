#!/usr/bin/env python3

import collections
import random
import sys


MAX_NODES = 2 * 10**4
MAX_TASKS = 5 * 10**5
MAX_INTERVAL = 100
MAX_DURATION = 10**6


def parsenum(val, maxval):
    if val == 'max':
        return maxval

    try:
        return min(int(float(val)), maxval)
    except ValueError:
        return gen_exp_in_range(maxval)


def gen_exp_in_range(maxval):
    res = 0
    while not (1 <= res <= maxval):
        res = int(random.expovariate(1/maxval**0.5))
    return res


class PriorityQueue:
    def __init__(self):
        self.heap = []

    def enqueue(self, value):
        heap = self.heap
        i = len(heap)
        heap.append(value)
        while i > 0 and heap[(i - 1) // 2] > heap[i]:
            j = (i - 1) // 2
            heap_i = heap[i]
            heap[i] = heap[j]
            heap[j] = heap_i
            i = j

    def minimum(self):
        return self.heap[0]

    def extract_min(self):
        res = self.heap[0]
        last = self.heap.pop()
        if len(self.heap) > 0:
            self.heap[0] = last
            heapify(0, self.heap)
        return res

    def __len__(self):
        return len(self.heap)


def heapify(i, heap):
    n = len(heap)
    while True:
        l = 2 * i + 1
        r = 2 * i + 2
        j = i
        if l < n and heap[i] > heap[l]:
            i = l
        if r < n and heap[i] > heap[r]:
            i = r
        if i == j:
            break
        heap_i = heap[i]
        heap[i] = heap[j]
        heap[j] = heap_i


class Task(collections.namedtuple('Task', 'start_time duration')):
    def __str__(self):
        return f'<{self.start_time}, {self.duration}>'


Process = collections.namedtuple('Process', 'end_time task')


def make_process(now, task):
    return Process(now + task.duration, task)


class Cluster:
    def __init__(self, nodes):
        self.total_nodes = nodes
        self.max_load = 0
        self.queue = PriorityQueue()

    def has_free_nodes(self):
        return len(self.queue) < self.total_nodes

    def with_tasks(self):
        return len(self.queue) > 0

    def run_task(self, task, now):
        assert self.has_free_nodes()
        self.queue.enqueue(make_process(now, task))
        self.max_load = max(len(self.queue), self.max_load)

    def time_of_next_task_finished(self):
        assert self.with_tasks()
        process = self.queue.minimum()
        return process.end_time

    def drop_finished(self):
        assert self.queue
        process = self.queue.extract_min()
        return process.task


def work(nodes, tasks):
    model_time = 0
    cluster = Cluster(nodes)
    avail = 0
    work = 0
    messages = []

    while cluster.with_tasks() or work < len(tasks):
        timestamps = []

        if cluster.with_tasks():
            timestamps.append(cluster.time_of_next_task_finished())
            assert model_time < timestamps[-1]

        if avail < len(tasks):
            timestamps.append(tasks[avail].start_time)
            assert model_time < timestamps[-1]

        model_time = min(timestamps)
        messages.append(f'Сейчас {model_time} мс.')

        while cluster.with_tasks() \
                and model_time == cluster.time_of_next_task_finished():
            task = cluster.drop_finished()
            messages.append(f'  Задача {task} завершена.')

        if avail < len(tasks) and model_time == tasks[avail].start_time:
            messages.append(f'  Задача {tasks[avail]} готова к выполнению.')
            avail += 1

        while cluster.has_free_nodes() \
                and work < len(tasks) \
                and tasks[work].start_time <= model_time:
            cluster.run_task(tasks[work], model_time)
            messages.append(f'  Задача {tasks[work]} запущена.')
            work += 1

    return model_time, cluster.max_load, messages


def gen_tasks(ntasks, interval, duration):
    print('Интервал между задачами от 1 до', interval, 'мс.')
    print('Продолжительность задачи от 1 до', duration, 'мс.')
    start = random.randint(1, interval)
    result = [None] * ntasks

    for i in range(ntasks):
        result[i] = Task(start, random.randint(1, duration))
        start += random.randint(1, interval)

    return result


param = sys.argv[-1]

if param.count('/') == 1:
    time_props, count_props = param.split('/')

    if count_props.count('.') == 1:
        nodes, ntasks = count_props.split('.')
        nodes = parsenum(nodes, MAX_NODES)
        ntasks = parsenum(ntasks, MAX_TASKS)
    else:
        nodes = gen_exp_in_range(MAX_NODES)
        ntasks = gen_exp_in_range(MAX_TASKS)

    if time_props.count('.') == 1:
        interval, duration = time_props.split('.')
        interval = parsenum(interval, MAX_INTERVAL)
        duration = parsenum(duration, MAX_DURATION)
    else:
        interval = gen_exp_in_range(MAX_INTERVAL)
        duration = gen_exp_in_range(MAX_DURATION)
else:
    nodes = gen_exp_in_range(MAX_NODES)
    ntasks = gen_exp_in_range(MAX_TASKS)
    interval = gen_exp_in_range(MAX_INTERVAL)
    duration = gen_exp_in_range(MAX_DURATION)


tasks = gen_tasks(ntasks, interval, duration)
total_time, max_load, messages = work(nodes, tasks)


with open('input.txt', 'w') as f:
    print(nodes, file=f)
    print(ntasks, file=f)
    for task in tasks:
        print(*task, file=f)

with open('expected-output.txt', 'w') as f:
    print(total_time, file=f)

with open('comment.txt', 'w') as f:
    print(*messages, sep='\n', file=f)
    print('Наибольшая загрузка кластера:', max_load, 'узлов.', file=f)
