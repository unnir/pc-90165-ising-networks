"""Rebuild both graphs and replay the mathematical checks and optional external evaluator."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
REV = '357aee4a95de788ccf428348bf356bb1ecb67cba'
SOURCE = ('https://raw.githubusercontent.com/yuema137/physics-commons-tasks/'
          + REV + '/tasks/ising-network-construction/')


def stage(dst, local):
    for line in (HERE/'checker.sha256').read_text().splitlines():
        digest, rel = line.split()
        if local:
            content = (local / rel).read_bytes()
        else:
            content = subprocess.check_output([
                'curl', '-q', '--fail', '--silent', '--show-error', '--location',
                '--retry', '3', '--max-time', '60', SOURCE + rel,
            ])
        if hashlib.sha256(content).hexdigest() != digest:
            raise ValueError(f'Unexpected checksum for {rel}')
        out = dst / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(content)
    print(f'Checked evaluator and benchmark SHA-256 digests at {REV}', flush=True)


def run(directory, args):
    py = sys.executable
    use_checker = args.fetch or args.task
    if use_checker:
        stage(directory/'task', args.task)
    subprocess.run([py, '-IS', HERE/'build.py', directory], check=True)
    subprocess.run([py, '-ESB', HERE/'bounds.py'], check=True)
    subprocess.run([py, '-ESB', HERE/'finite.py'], check=True)
    for base in (Path('q9'), Path('.')):
        input_file = base / 'submission' / 'network.json'
        output_file = HERE / base / 'check_output.txt'
        actual = directory / input_file
        if actual.read_bytes() != (HERE/input_file).read_bytes():
            raise ValueError(f'Generated {input_file} differs from stored version')
        subprocess.run([py, '-IS', HERE/'audit.py', actual, output_file], check=True)
        if use_checker:
            cmd = [py, '-ESB', 'verifier/check.py', actual.parent]
            if base == Path('.'):
                cmd += ['--work-limit', '45000000', '--seconds', '900']
            print(f'Running the pinned checker on {input_file}', flush=True)
            result = subprocess.run(cmd, cwd=directory/'task', capture_output=True)
            if result.returncode:
                raise RuntimeError((result.stderr + result.stdout)[-1200:].decode())
            record = json.loads(result.stdout)
            if record != json.loads(output_file.read_bytes()):
                raise ValueError(f'Checker output differs for {input_file}')
            print(f"Matched full verdict for q={record['q_budget']}, {record['status']}", flush=True)
    if not use_checker:
        print('Offline tests passed. Use --task PATH or --fetch for the external checker.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument('--task', type=Path, help='local pinned ising-network-construction directory')
    source.add_argument('--fetch', action='store_true', help='download the pinned checker into a temporary directory')
    with tempfile.TemporaryDirectory() as work:
        run(Path(work), parser.parse_args())
