"""doit command plugin: ``doit dependents`` — reverse dependency lookup.

Answers the question a build system usually cannot: *given this task or this
file, which tasks depend on it?*  Forward dependencies are what you write in
``dodo.py``; this command walks the same graph backwards.

Installed as a ``doit.COMMAND`` entry point, so no part of doit itself needs to
be modified.
"""
import os

from doit.cmd_base import DoitCmdBase


opt_direct = {
    'name': 'direct',
    'long': 'direct',
    'type': bool,
    'default': False,
    'help': 'only show direct dependents, skip the transitive closure '
            '[default: %(default)s]',
}


def _norm(path):
    """Normalise a path so ``./data/x.txt`` and ``data\\x.txt`` compare equal."""
    return os.path.normcase(os.path.normpath(path))


def _build_task_index(tasks):
    """task name -> set of task names that depend on it."""
    index = {}
    for task in tasks.values():
        for dep in list(task.task_dep) + list(task.setup_tasks) + list(getattr(task, 'calc_dep', ())):
            if dep in tasks:
                index.setdefault(dep, set()).add(task.name)
    return index


def _build_file_index(tasks):
    """normalised file path -> set of task names that list it in file_dep."""
    index = {}
    for task in tasks.values():
        for path in task.file_dep:
            index.setdefault(_norm(path), set()).add(task.name)
    return index


def _closure(start_tasks, task_index, file_index, start_files=()):
    """Return {task_name: depth} reachable by repeatedly walking backwards.

    depth 1 means a direct dependent; depth 2 means it depends on something that
    depends on the source, and so on.
    """
    result = {}
    frontier = []

    for name in start_tasks:
        for dependent in task_index.get(name, ()):
            frontier.append((dependent, 1))
    for path in start_files:
        for dependent in file_index.get(path, ()):
            frontier.append((dependent, 1))

    while frontier:
        name, depth = frontier.pop(0)
        if name in result and result[name] <= depth:
            continue
        result[name] = depth
        for dependent in task_index.get(name, ()):
            frontier.append((dependent, depth + 1))

    return result


class Dependents(DoitCmdBase):
    """command doit dependents"""

    doc_purpose = "list tasks that depend on given tasks or files"
    doc_usage = "TASK_OR_FILE [TASK_OR_FILE ...]"
    doc_description = """
Show the reverse dependency graph: for each given task name or file path,
list the tasks that would be affected by it.

Accepts task names and file paths in the same invocation. File paths are
matched against every task's `file_dep` after path normalisation, so
`./data.txt`, `data.txt` and `DATA.TXT` are the same dependency on Windows.
"""
    cmd_options = (opt_direct,)

    def _execute(self, pos_args, direct=False):
        if not pos_args:
            self.outstream.write(
                'Usage: {} dependents [-n] TASK_OR_FILE [TASK_OR_FILE ...]\n'.format(
                    self.bin_name))
            return 1

        tasks = {task.name: task for task in self.task_list}
        task_index = _build_task_index(tasks)
        file_index = _build_file_index(tasks)

        exit_code = 0
        for arg in pos_args:
            if arg in tasks:
                label = '{}  [task]'.format(arg)
                found = _closure([arg], task_index, file_index) if not direct \
                    else _closure([arg], task_index, {}, ())
            else:
                norm = _norm(arg)
                if norm not in file_index:
                    self.outstream.write(
                        '{}\n  no task depends on it\n\n'.format(arg))
                    exit_code = 1
                    continue
                label = '{}  [file]'.format(arg)
                found = _closure([], task_index, file_index, start_files=[norm]) if not direct \
                    else {name: 1 for name in file_index[norm]}

            if not found:
                self.outstream.write('{}\n  no task depends on it\n\n'.format(label))
                continue

            self.outstream.write(label + '\n')
            for name in sorted(found, key=lambda n: (found[n], n)):
                depth = found[name]
                suffix = '  (direct)' if depth == 1 else '  (transitive, depth {})'.format(depth)
                self.outstream.write('  <- {}{}\n'.format(name, suffix))
            self.outstream.write('\n')

        return exit_code
