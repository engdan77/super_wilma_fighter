# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "pygame-ce",
# ]
# ///
import io
import sys
import os
import traceback
from datetime import datetime
import pygame


def py2to3(code):
    output_lines = []
    lines = code.split('\n')
    for line in lines:
        if 'import asyncio' in line:
            continue
        if 'await asyncio.sleep(0)' in line:
            continue
        if 'async def' in line:
            line = line.replace('async def', 'def')
        if 'await ' in line:
            line = line.replace('await ', '')
        output_lines.append(line)
    return '\n'.join(output_lines)


def get_source_dir():
    return os.path.dirname(os.path.abspath(__file__))


def append_log(path, msg):
    print(msg)
    try:
        with open(path, 'a') as f:
            f.write(msg + '\n')
    except OSError:
        pass


def write_crash_report(path, stage, err):
    with open(path, 'a') as f:
        now = datetime.now()
        for line in (
            str(now),
            'stage: ' + stage,
            'error: ' + err.__class__.__name__,
            'detail: ' + str(err),
            'python: ' + sys.version.replace('\n', ' '),
            'pygame: ' + pygame.version.ver,
            'traceback:',
            traceback.format_exc().rstrip(),
        ):
            f.write(line + '\n')


def get_namespace_from_source(file='game.py', python2=False):
    source_dir = get_source_dir()
    game_file = os.path.join(source_dir, file)
    ns = dict()
    ns['GAME_PATH'] = source_dir
    if not os.path.exists(game_file) and not python2:
        # python-for-android ships compiled .pyc files in the installed app.
        # Fall back to importing the module when the source file is absent.
        module_name = os.path.splitext(file)[0]
        module = __import__(module_name)
        module.GAME_PATH = source_dir
        return module.__dict__
    source_code = io.open(game_file, encoding="utf-8").read()
    if python2:
        source_code = py2to3(source_code)
    exec(source_code, ns)
    return ns


def start():
    """Why all this? (Experimentation)
    ... attempt to make source compatible with Python2 to support OnionOS
    ... as well as Python3 using asyncio to support pygbag"""
    try:
        print('Changing into game directory')
        os.chdir('src/')
    except OSError:
        pass

    python_version = int(sys.version.split('.').pop(0))
    source_dir = get_source_dir()
    crash_fn = source_dir + '/crash_report.log'
    if os.path.exists(crash_fn):
        os.unlink(crash_fn)

    stage = 'boot'
    append_log(crash_fn, 'Boot: cwd=' + os.getcwd())
    append_log(crash_fn, 'Boot: python=' + sys.version.replace('\n', ' '))
    append_log(crash_fn, 'Boot: pygame=' + pygame.version.ver)
    append_log(crash_fn, 'Boot: source_dir=' + source_dir)

    try:
        if python_version == 3:
            stage = 'python3 setup'
            append_log(crash_fn, 'Boot: starting Python 3 version')
            import asyncio
            from pathlib import Path
            stage = 'load game namespace'
            append_log(crash_fn, 'Boot: loading game namespace from game.py')
            ns = get_namespace_from_source('game.py', python2=False)
            append_log(crash_fn, 'Boot: namespace loaded; GAME_PATH=' + ns['GAME_PATH'])
            for attempt in range(2):
                try:
                    stage = 'run game loop'
                    append_log(crash_fn, 'Boot: running asyncio game loop (attempt {})'.format(attempt + 1))
                    asyncio.run(ns['game_loop']())
                    append_log(crash_fn, 'Boot: game loop exited cleanly')
                    break
                except FileNotFoundError as e:
                    # In such case run as a package rather than a module/script
                    append_log(crash_fn, 'Boot: FileNotFoundError: ' + str(e))
                    ns['GAME_PATH'] = Path(__file__).parent.as_posix()
                    if attempt == 1:
                        raise
        else:
            stage = 'python2 setup'
            append_log(crash_fn, 'Boot: starting Python 2 version')
            stage = 'load game namespace'
            append_log(crash_fn, 'Boot: loading game namespace from game.py')
            ns = get_namespace_from_source('game.py', python2=True)
            try:
                stage = 'run game loop'
                append_log(crash_fn, 'Boot: running Python 2 game loop')
                ns['game_loop']()
                append_log(crash_fn, 'Boot: game loop exited cleanly')
            except Exception as err:
                write_crash_report(crash_fn, stage, err)
    except Exception as err:
        write_crash_report(crash_fn, stage, err)


async def web_main():
    # pygbag entry: import the game directly (no exec, chdir or file logging)
    import game
    await game.game_loop()


if sys.platform == 'emscripten':
    import asyncio
    asyncio.run(web_main())
elif __name__ == '__main__':
    start()

