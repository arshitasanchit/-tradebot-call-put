#!/usr/bin/env python3
import argparse
import subprocess
import sys
from pathlib import Path


def main():
    script_path = Path(__file__).resolve()
    default_repo = script_path.parents[4] if len(script_path.parents) > 4 else Path.cwd()
    parser = argparse.ArgumentParser()
    parser.add_argument('--repo-root', type=Path, default=default_repo)
    parser.add_argument('--output-root', type=Path)
    parser.add_argument('--overwrite', action='store_true')
    parser.add_argument('--verify-only', action='store_true')
    args = parser.parse_args()
    repo_root = args.repo_root.resolve()
    scripts = [
        repo_root / 'bot2/harness/data/hf_all_1min_package/restore_hf_all.py',
        repo_root / 'bot2/harness/data/back test bank/restore_backtest_bank.py',
        repo_root / 'bot2/harness/data/kaggle_futures_1min_package/restore_kaggle_futures.py',
    ]
    for script in scripts:
        if not script.is_file():
            raise SystemExit(f'Missing restore script: {script}')
        command = [sys.executable, str(script), '--repo-root', str(repo_root)]
        if args.output_root is not None:
            command += ['--output-root', str(args.output_root.resolve())]
        if args.overwrite:
            command.append('--overwrite')
        if args.verify_only:
            command.append('--verify-only')
        print(f'RUN {script}', flush=True)
        result = subprocess.run(command)
        if result.returncode:
            raise SystemExit(result.returncode)


if __name__ == '__main__':
    main()
