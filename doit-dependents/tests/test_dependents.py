"""Unit tests for the `doit dependents` command helper functions."""
import os
from types import SimpleNamespace

from doit_dependents import _build_file_index, _build_task_index, _closure, _norm


def _task(name, task_dep=(), setup_tasks=(), file_dep=(), calc_dep=()):
    return SimpleNamespace(
        name=name,
        task_dep=list(task_dep),
        setup_tasks=list(setup_tasks),
        file_dep=set(file_dep),
        calc_dep=set(calc_dep),
    )


def _graph():
    tasks = {
        'compile': _task('compile', file_dep=['src/app.py', 'src/util.py']),
        'test': _task('test', task_dep=['compile'], file_dep=['tests/test_app.py']),
        'package': _task('package', task_dep=['compile', 'test']),
        'docs': _task('docs', file_dep=['docs/index.md']),
        'all': _task('all', task_dep=['package', 'docs']),
    }
    return tasks, _build_task_index(tasks), _build_file_index(tasks)


def test_task_index_direct_edges():
    _, index, _ = _graph()
    assert index['compile'] == {'test', 'package'}
    assert index['package'] == {'all'}
    assert 'docs' in index['docs'] or index.get('docs') == {'all'}


def test_closure_from_task_is_transitive():
    _, task_index, file_index = _graph()
    found = _closure(['compile'], task_index, file_index)
    assert found == {'test': 1, 'package': 1, 'all': 2}


def test_closure_from_file_reaches_tasks_first():
    _, task_index, file_index = _graph()
    found = _closure([], task_index, file_index, start_files=[_norm('src/app.py')])
    assert found['compile'] == 1
    assert found['test'] == 2
    assert found['package'] == 2
    assert found['all'] == 3


def test_file_index_normalises_paths():
    _, _, file_index = _graph()
    assert _norm('./src/app.py') in file_index
    assert _norm('SRC/APP.PY') in file_index
    assert file_index[_norm('src/app.py')] == {'compile'}


def test_closure_without_dependents_is_empty():
    _, task_index, file_index = _graph()
    assert _closure(['all'], task_index, file_index) == {}


def test_closure_ignores_unknown_task():
    _, task_index, file_index = _graph()
    assert _closure(['does-not-exist'], task_index, file_index) == {}


def test_setup_and_calc_deps_count_as_dependencies():
    tasks = {
        'base': _task('base'),
        'with_setup': _task('with_setup', setup_tasks=['base']),
        'with_calc': _task('with_calc', calc_dep=['base']),
    }
    index = _build_task_index(tasks)
    assert index['base'] == {'with_setup', 'with_calc'}


def test_norm_is_case_insensitive_on_windows():
    if os.name == 'nt':
        assert _norm('A/B.TXT') == _norm('a\\b.txt')
