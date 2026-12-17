"""The principal signature is bundled permanently: no repeated CLI asset needed."""
import hashlib
import sys
from pathlib import Path

import fitz
from PIL import Image

from school_result_processor import finalize_section
from school_result_processor.final_a4 import signature_as_black_transparent


def test_packaged_signature_has_expected_image_and_is_loadable():
    signature = finalize_section.BUNDLED_SIGNATURE
    assert signature.exists(), "The installed package must carry the authorized signature"
    assert signature.suffix.lower() == ".png"
    # Verified from the supplied original teacher-authorized signature conversion.
    assert hashlib.sha1(b"blob "+str(signature.stat().st_size).encode()+b"\0"+signature.read_bytes()).hexdigest() == "235cb916f676d840a51583400e90ee97705f6124"
    image = Image.open(signature).convert("RGBA")
    assert image.getchannel("A").getextrema() == (0, 255)
    assert image.getbbox() is not None
    prepared = signature_as_black_transparent(signature)
    assert Image.open(prepared).convert("RGBA").getbbox() is not None


def test_cli_uses_auto_signature_when_not_supplied(tmp_path, monkeypatch, capsys):
    calls = []

    def fake_finalize(cards, merit, signature, output, profile, regular_font, bold_font, year):
        calls.append((signature, cards, merit, output, year))
        return {"status": "TEST"}

    monkeypatch.delenv("SCHOOL_RESULT_SIGNATURE", raising=False)
    monkeypatch.setattr(finalize_section, "finalize", fake_finalize)
    monkeypatch.setattr(sys, "argv", [
        "finalize_section",
        "--cards", str(tmp_path / "cards.pdf"),
        "--merit", str(tmp_path / "merit.pdf"),
        "--output", str(tmp_path / "result"),
    ])
    assert finalize_section.main() == 0
    assert calls[0][0] is None, "With no override, finalize() must resolve the packaged signature"


def test_explicit_custom_signature_remains_optional_override(tmp_path, monkeypatch):
    calls=[]

    def fake_finalize(*args):
        calls.append(args)
        return {"status": "TEST"}

    custom=tmp_path/"custom.png"
    custom.write_bytes(b"synthetic test only")
    monkeypatch.setattr(finalize_section, "finalize", fake_finalize)
    monkeypatch.setattr(sys, "argv", [
        "finalize_section", "--cards", str(tmp_path / "cards.pdf"),
        "--merit", str(tmp_path / "merit.pdf"), "--signature", str(custom),
        "--output", str(tmp_path / "out"),
    ])
    assert finalize_section.main()==0
    assert calls[0][2] == custom
