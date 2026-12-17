"""Run: python -m school_result_processor --cards path/to/original.pdf --output private_output"""
import argparse
import json
from pathlib import Path

from .pipeline import run_batch
from .rules import PolicyError


def main() -> int:
    parser = argparse.ArgumentParser(description='Class 6-8 result correction and audit preview')
    parser.add_argument('--cards', required=True, type=Path, help='Original individual result cards PDF')
    parser.add_argument('--output', required=True, type=Path, help='PRIVATE output directory')
    args = parser.parse_args()
    try:
        print(json.dumps(run_batch(args.cards, args.output), indent=2, ensure_ascii=False))
    except (PolicyError, ValueError, OSError) as exc:
        print(f'BLOCKED: {exc}')
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
