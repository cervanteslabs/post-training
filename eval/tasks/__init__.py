"""Tasks that run.py can evaluate. See the README to add one."""

from tasks import arithmetic, paths

TASKS = {task.NAME: task for task in (paths, arithmetic)}
