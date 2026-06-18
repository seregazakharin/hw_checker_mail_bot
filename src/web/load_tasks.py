#!/usr/bin/env python3
# Скрипт, выполнящий загрузку условий задач в базу данных

import db
import json
import os
import subprocess
import sys


LOGFILE = "load_tasks.log"
PANDOC_TASK_CACHE = ".pandoc_task_cache"


def load_tasks(
    tasks_path: str,
):
    db.init_db()
    os.makedirs(PANDOC_TASK_CACHE, exist_ok=True)
    tasks, variants = [], []
    with open(LOGFILE, "w") as log:
        load_tasks_rec(tasks, variants, tasks_path, "", log)
    with open(LOGFILE, "r") as log:
        content = log.read()
    if content:
        print(f"\nОшибки конвертации см. в файле {LOGFILE}")
    else:
        os.remove(LOGFILE)
    with db.ManagedStorageConnection() as conn:
        for task in tasks:
            conn.insert_task(task)
        for variant in variants:
            conn.insert_variant(variant)
        conn.commit()


def load_tasks_rec(tasks, variants, tasks_path, prefix, log):
    for task_name in os.listdir(tasks_path):
        if task_name.startswith("."):
            continue

        task_path = os.path.join(tasks_path, task_name)
        task_name = os.path.join(prefix, task_name)

        if os.access(os.path.join(task_path, ".subdir"), os.R_OK):
            load_tasks_rec(tasks, variants, task_path, task_name, log)
            continue

        info_path = os.path.join(task_path, "info.json")
        description_path = os.path.join(task_path, "task.md")

        if not os.access(info_path, os.R_OK):
            continue

        with open(info_path) as info_file:
            info_data = json.load(info_file)
        html_data = pandoc_format(description_path, log)

        type_ = info_data.get("type", "homework")
        task = db.Task(
            task_name,
            html_data,
            True,
            info_data["languages"],
            info_data.get("variant"),
            type=type_,
            title=info_data.get("title"),
            attach_pics=info_data.get("attach_pics", False),
            enable_drafts=info_data.get("enable_drafts", type_ == "homework"),
        )
        if task.variant_mode not in [None, "markbook", "random", "exam"]:
            variant_mode, same = map(str.strip, task.variant_mode.split(":", 1))
            if variant_mode != "same":
                print(
                    "\n\033[93m!!!Warning: "
                    + task_name
                    + " has invalid variant_mode ("
                    + variant_mode
                    + ") and will be skipped!!! \033[0m\n"
                )
                continue
            task.variant_mode = variant_mode
            task.same = same
        # print(f"--{task_name}")
        tasks.append(task)
        print(len(tasks), end="\r")

        if "variant" in info_data:
            variants_dir = os.path.join(task_path, "variants")
            for variant_name in os.listdir(variants_dir):
                if variant_name.startswith("."):
                    continue

                variant_path = os.path.join(variants_dir, variant_name)
                html_data = pandoc_format(variant_path, log)
                variant = db.Variant(
                    task_name,
                    variant_name,
                    html_data,
                )
                variants.append(variant)


def pandoc_format(source, log):
    with open(source) as f:
        content = f.read()

    html_cache = PANDOC_TASK_CACHE + "/" + db.hash_string(content) + ".html"
    if os.access(html_cache, os.R_OK):
        with open(html_cache) as f:
            return f.read()

    standalone = content.startswith("% ") or content.startswith("---")
    standalone_flag = ["-s"] if standalone else []

    pandoc_proc = subprocess.Popen(
        args=[
            "pandoc",
            source,
            "-f",
            "markdown",
            "-t",
            "html",
            *standalone_flag,
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        encoding="utf-8",
    )
    html_data, errs = pandoc_proc.communicate(timeout=10)

    if errs:
        print(
            f"Pandoc messages in file {source}:\n" + "=" * 10,
            file=log,
        )
        print(errs.rstrip(), file=log)
        print("=" * 10, file=log)

    with open(html_cache, "w") as f:
        f.write(html_data)

    return html_data


if len(sys.argv) > 1:
    load_tasks(sys.argv[1])
else:
    print("Ошибка: Необходимо ввести путь к папке с задачами")
