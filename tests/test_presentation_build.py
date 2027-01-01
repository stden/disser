"""Модульные тесты генератора презентации presentation/build.py."""

import json
import runpy
import struct
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import presentation.build as pb  # noqa: E402
import presentation.poya.generate_figures as poya_gen  # noqa: E402


def _dummy_png_bytes(width: int = 1404, height: int = 993) -> bytes:
    return b"\x89PNG\r\n\x1a\n" + b"\x00\x00\x00\rIHDR" + struct.pack(">II", width, height) + b"\x00" * 16


def test_formatting_and_typst_string_helpers() -> None:
    assert pb.percentage(0) == 0
    assert pb.percentage(0.125) == 13
    assert pb.percentage(0.8) == 80
    assert pb.number(2.5) == "2,5"
    assert pb.number(10.0) == "10"
    assert pb.typst_string('Заголовок\\n"A"') == '"Заголовок\\n\\"A\\""'


def test_svg_primitives_escape_and_render_subscripts() -> None:
    parts: list[str] = []
    pb.text(parts, (10, 20), "Lᴅ < Φ_hard &\nσ₀")
    pb.text(parts, (30, 40), "δ")
    pb.rect(parts, (0, 0, 100, 50), pb.PALE, pb.NAVY, radius=8)
    pb.circle(parts, (50, 50), 12, pb.MINT)
    pb.path(parts, [(0, 0), (10, 10)], dashed=True)
    pb.arrow(parts, [(0, 0), (30, 0)], color=pb.CORAL)
    pb.card(parts, (0, 0, 200, 100), "Заголовок", "Подпись")
    pb.card(parts, (0, 0, 200, 100), "Без подписи", "")
    pb.label(parts, (5, 5), "Метка")
    pb.person(parts, (100, 100))
    pb.document(parts, (10, 10, 80, 90))

    joined = "\n".join(parts)
    assert pb.MATH_FONT in joined
    assert 'baseline-shift="sub"' in joined
    assert "&amp;" in joined
    assert 'stroke-dasharray="10 9"' in joined
    assert "<polygon " in joined
    root = ET.fromstring(f'<svg xmlns="http://www.w3.org/2000/svg">{joined}</svg>')
    assert len(list(root)) == len(parts)


def test_all_twenty_slides_produce_valid_svg_fragments() -> None:
    assert len(pb.SLIDES) == 20
    for index, entry in enumerate(pb.SLIDES, 1):
        chapter, title, claim, note, origin, builder = entry
        assert chapter and title and origin
        assert isinstance(claim, str) and isinstance(note, str)
        fragments = builder()
        if index in (3, 4, 8):
            assert fragments == [], f"Слайд {index} использует native Typst и пустой SVG"
            continue
        assert isinstance(fragments, list) and len(fragments) > 0, f"Пустой слайд {index}"
        xml = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{pb.VIEWBOX}">{"".join(fragments)}</svg>'
        parsed = ET.fromstring(xml)
        assert len(list(parsed)) == len(fragments)


def test_qualification_content_variants() -> None:
    q3 = pb.qualification_content(3)
    q4 = pb.qualification_content(4)
    q8 = pb.qualification_content(8)
    assert pb.PASSPORT.goal.text[:25] in q3
    assert pb.PASSPORT.positions[0].text[:25] in q4
    assert "Утверждения 1–2" in q8
    assert "Граница Трахтенброта" in q8


def test_write_assets_write_typst_and_build_assets_only(tmp_path: Path) -> None:
    out = pb.build(tmp_path, assets_only=True)
    assert out == tmp_path.resolve()

    assets = sorted((tmp_path / "assets").glob("slide-*.svg"))
    assert len(assets) == 20
    for index, svg_path in enumerate(assets, 1):
        assert svg_path.name == f"slide-{index:02}.svg"
        tree = ET.parse(svg_path)
        assert tree.getroot().get("viewBox") == pb.VIEWBOX

    typ_source = (tmp_path / "disser-presentation.typ").read_text(encoding="utf-8")
    assert "#let slide(" in typ_source
    assert typ_source.count("\n#slide(") == 20
    assert typ_source.count("#pagebreak()") == 19
    assert typ_source.count("native: [") == 3


def test_pixel_bounds_render_verify_outputs_and_main_mocked(tmp_path: Path) -> None:
    pb.write_assets(tmp_path)
    pb.write_typst(tmp_path)
    stale_slide = tmp_path / "slides" / "slide-99.png"
    stale_slide.parent.mkdir(parents=True, exist_ok=True)
    stale_slide.write_bytes(b"stale")

    def fake_subprocess_run(cmd, check=False, cwd=None, capture_output=False, text=False):
        exe = cmd[0]
        if exe == "typst":
            (tmp_path / "disser-presentation.pdf").write_bytes(b"%PDF-1.4\n")
            return SimpleNamespace(returncode=0, stdout="", stderr="")
        if exe == "pdftoppm":
            for index in range(1, len(pb.SLIDES) + 1):
                (tmp_path / "slides" / f"slide-{index:02}.png").write_bytes(_dummy_png_bytes())
            return SimpleNamespace(returncode=0, stdout="", stderr="")
        if exe == "montage":
            Path(cmd[-1]).write_bytes(b"PNG")
            return SimpleNamespace(returncode=0, stdout="", stderr="")
        if exe == "pdftotext":
            bbox_path = Path(cmd[-1])
            page_elems = "\n".join(
                '<page width="841.89" height="595.276">'
                '<word xMin="10" yMin="10" xMax="100" yMax="30">Слайд</word>'
                "</page>"
                for _ in pb.SLIDES
            )
            bbox_path.write_text(f"<doc>{page_elems}</doc>", encoding="utf-8")
            return SimpleNamespace(returncode=0, stdout="", stderr="")
        if exe == "convert":
            src = Path(cmd[1])
            if src.suffix == ".svg":
                return SimpleNamespace(returncode=0, stdout="1200x540+28+28\n", stderr="")
            return SimpleNamespace(returncode=0, stdout="1340x930+30+30\n", stderr="")
        raise AssertionError(f"Неожиданная внешняя команда: {cmd}")

    assert subprocess.run is not None
    with (
        patch.object(pb.subprocess, "run", side_effect=fake_subprocess_run),
        patch.object(sys, "argv", ["presentation/build.py", "--output-dir", str(tmp_path)]),
    ):
        pb.main()

    report_path = tmp_path / "verification.json"
    report = json.loads(report_path.read_text(encoding="utf-8"))
    assert report["slides"] == 20
    assert report["svg_assets"] == 20
    assert report["native_typst_slides"] == [3, 4, 8]
    assert report["pdf_text_within_pages"] is True
    assert report["historical_runs"] == pb.METRICS["total_runs"]
    assert set(report["source_sha256"]) == set(pb.DATA_SOURCES)
    assert not stale_slide.exists()
    assert len(report["pixel_checks"]) == 20 + (20 - 3)

    cli_dir = tmp_path / "cli-main"
    with patch.object(sys, "argv", ["presentation/build.py", "--assets-only", "--output-dir", str(cli_dir)]):
        runpy.run_path(str(ROOT / "presentation/build.py"), run_name="__main__")
    assert (cli_dir / "disser-presentation.typ").is_file()


def test_build_ppt_script_and_preview_assets() -> None:
    ppt_source = ROOT / "ПОЯ.ppt"
    ppt_script = ROOT / "scripts/build_ppt.sh"
    assert ppt_source.is_file()
    assert ppt_source.read_bytes()[:8] == b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"
    assert (ROOT / "tools/typst2ppt/Cargo.toml").is_file()
    assert ppt_script.is_file() and (ppt_script.stat().st_mode & 0o111)
    script_text = ppt_script.read_text(encoding="utf-8")
    assert "libreoffice" in script_text
    assert "pdftoppm" in script_text
    assert "typst2ppt" in script_text
    assert "presentation/poya/poya.typ" in script_text

    preview_png = ROOT / "build/ppt_preview.png"
    if preview_png.is_file():
        assert preview_png.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
    pres_preview = ROOT / "presentation/preview.png"
    assert pres_preview.is_file() and pres_preview.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
    slides = sorted((ROOT / "presentation/slides").glob("slide-*.png"))
    assert len(slides) == 20
    assert all(slide.read_bytes().startswith(b"\x89PNG\r\n\x1a\n") for slide in slides)


def test_poya_typst_sources_and_figure_generator(tmp_path: Path) -> None:
    poya_dir = ROOT / "presentation/poya"
    assert (poya_dir / "poya.typ").is_file()
    assert (poya_dir / "theme.typ").is_file()
    parts = sorted((poya_dir / "parts").glob("*.typ"))
    assert len(parts) == 4

    out_svgs = tmp_path / "svgs"
    assert poya_gen.main(["--output-dir", str(out_svgs)]) == 0
    gen_files = sorted(out_svgs.glob("*.svg"))
    assert len(gen_files) == 21
    for svg_file in gen_files:
        assert ET.parse(svg_file).getroot().tag.endswith("svg")

    cli_svgs = tmp_path / "cli-svgs"
    with patch.object(
        sys,
        "argv",
        ["presentation/poya/generate_figures.py", "--output-dir", str(cli_svgs)],
    ):
        with pytest.raises(SystemExit) as exc_info:
            runpy.run_path(str(poya_dir / "generate_figures.py"), run_name="__main__")
        assert exc_info.value.code == 0
    assert len(list(cli_svgs.glob("*.svg"))) == 21

    legacy_assets = sorted(p.name for p in (poya_dir / "media/legacy").iterdir() if p.is_file())
    generated_svgs = sorted(p.name for p in (poya_dir / "media/generated").glob("*.svg"))
    generated_pngs = sorted(p.name for p in (poya_dir / "media/generated").glob("*.png"))
    assert len(legacy_assets) == 41
    assert len(generated_svgs) == 21
    assert len(generated_pngs) == 3

    all_typ = "\n".join(p.read_text(encoding="utf-8") for p in sorted(poya_dir.rglob("*.typ")))
    for asset_name in [*legacy_assets, *generated_svgs, *generated_pngs]:
        assert asset_name in all_typ, f"Неиспользованный ресурс в presentation/poya: {asset_name}"

    proc = subprocess.run(
        ["typst", "eval", "query(<poya-slide>).map(it => it.value)", "--root", str(ROOT), "--in", str(poya_dir / "poya.typ")],
        check=True,
        capture_output=True,
        text=True,
    )
    meta = json.loads(proc.stdout)
    assert len(meta) == 55
    assert [entry["number"] for entry in meta] == list(range(1, 56))
    assert all(entry["part"] and entry["title"] for entry in meta)
