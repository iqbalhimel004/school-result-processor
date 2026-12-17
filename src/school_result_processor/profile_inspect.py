"""Create a PRIVATE, intentionally unapproved mark-cap profile from a source PDF.

Observed maxima are diagnostic, not school-authorized component caps.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path

from .component_caps import suggest_profile
from .extract_cards import extract_pdf
from .rules import PolicyError

def main() -> int:
    parser = argparse.ArgumentParser(description='Inspect a Class 6-8 source and prepare an unapproved profile draft')
    parser.add_argument('--cards', type=Path, required=True)
    parser.add_argument('--draft', type=Path, required=True,
                        help='Private output path for unapproved profile JSON')
    args = parser.parse_args()
    try:
        if args.draft.exists():
            raise PolicyError(f'Will not overwrite a prior draft: {args.draft}')
        students = extract_pdf(args.cards)
        draft = suggest_profile(students)
        args.draft.parent.mkdir(parents=True, exist_ok=True)
        with args.draft.open('x', encoding='utf-8') as target:
            json.dump(draft, target, ensure_ascii=False, indent=2)
        print(f'UNAPPROVED profile written for {len(students)} cards to {args.draft}')
        print('Enter official component caps and set reviewed_by_school=true after school review.')
        return 0
    except (OSError, PolicyError, ValueError) as exc:
        print(f'BLOCKED: {exc}')
        return 2

if __name__ == '__main__':
    raise SystemExit(main())
