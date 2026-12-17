"""Run: python -m school_result_processor --cards path/to/original.pdf --output private_output"""
import argparse
import json
from pathlib import Path

from .pipeline import run_batch
from .rules import PolicyError


def main() -> int:
    parser = argparse.ArgumentParser(description='Class 6-8 result correction and audit preview')
    parser.add_argument('--legacy-preview', action='store_true',
                        help='Explicit opt-in: produces nonfinal CSV preview only')
    parser.add_argument('--cards', required=True, type=Path, help='Original individual result cards PDF')
    parser.add_argument('--output', required=True, type=Path, help='PRIVATE output directory')
    args = parser.parse_args()
    if not args.legacy_preview:
        print('BLOCKED: This command creates CSV previews only. For official A4 PDFs use '
              'python -m school_result_processor.finalize_section --cards ... --merit ... --output ... . '
              'Use --legacy-preview only if you knowingly want an unverified preview.')
        return 2
    try:
        print(json.dumps(run_batch(args.cards, args.output), indent=2, ensure_ascii=False))
    except (PolicyError, ValueError, OSError) as exc:
        print(f'BLOCKED: {exc}')
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
