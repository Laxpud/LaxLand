"""Self-contained reconciliation for Laxland-owned Nautilus New Document templates."""
from contextlib import suppress
import fcntl
import hashlib
import io
import json
import os
from pathlib import Path
import shlex
import subprocess
import tempfile
import zipfile

PLUGIN_ID = "nautilus"
_ZIP_DATE = (2026, 1, 1, 0, 0, 0)


def _build_zip(entries: dict[str, str]) -> bytes:
    """Create a deterministic ZIP archive with fixed timestamps for stable SHA256."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name in sorted(entries):
            info = zipfile.ZipInfo(name, date_time=_ZIP_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, entries[name].encode("utf-8"))
    return buf.getvalue()


def _build_docx() -> bytes:
    """Build a minimal valid ECMA-376 blank .docx document."""
    return _build_zip(
        {
            "[Content_Types].xml": (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                '<Default Extension="xml" ContentType="application/xml"/>'
                '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
                '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
                "</Types>"
            ),
            "_rels/.rels": (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
                "</Relationships>"
            ),
            "word/_rels/document.xml.rels": (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
                "</Relationships>"
            ),
            "word/document.xml": (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                "<w:body><w:p/><w:sectPr/></w:body>"
                "</w:document>"
            ),
            "word/styles.xml": (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                '<w:style w:type="paragraph" w:default="1" w:styleId="Normal">'
                '<w:name w:val="Normal"/>'
                "</w:style>"
                "</w:styles>"
            ),
        }
    )


def _build_xlsx() -> bytes:
    """Build a minimal valid ECMA-376 blank .xlsx workbook with Sheet1."""
    return _build_zip(
        {
            "[Content_Types].xml": (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                '<Default Extension="xml" ContentType="application/xml"/>'
                '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
                '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
                '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
                "</Types>"
            ),
            "_rels/.rels": (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
                "</Relationships>"
            ),
            "xl/workbook.xml": (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
                ' xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
                '<sheets><sheet name="Sheet1" sheetId="1" r:id="rId1"/></sheets>'
                "</workbook>"
            ),
            "xl/_rels/workbook.xml.rels": (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>'
                '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
                "</Relationships>"
            ),
            "xl/worksheets/sheet1.xml": (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
                "<sheetData/>"
                "</worksheet>"
            ),
            "xl/styles.xml": (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
                '<fonts count="1"><font><sz val="11"/><name val="Calibri"/></font></fonts>'
                '<fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills>'
                '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
                '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
                '<cellXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/></cellXfs>'
                "</styleSheet>"
            ),
        }
    )


def _build_pptx() -> bytes:
    """Build a minimal valid ECMA-376 16:9 blank .pptx presentation with master/layout/theme."""
    return _build_zip(
        {
            "[Content_Types].xml": (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                '<Default Extension="xml" ContentType="application/xml"/>'
                '<Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>'
                '<Override PartName="/ppt/slides/slide1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>'
                '<Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/>'
                '<Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"/>'
                '<Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>'
                "</Types>"
            ),
            "_rels/.rels": (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/>'
                "</Relationships>"
            ),
            "ppt/presentation.xml": (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<p:presentation xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'
                ' xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
                ' xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
                '<p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst>'
                '<p:sldIdLst><p:sldId id="256" r:id="rId2"/></p:sldIdLst>'
                '<p:sldSz cx="12192000" cy="6858000"/>'
                '<p:notesSz cx="6858000" cy="9144000"/>'
                "</p:presentation>"
            ),
            "ppt/_rels/presentation.xml.rels": (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="slideMasters/slideMaster1.xml"/>'
                '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide1.xml"/>'
                "</Relationships>"
            ),
            "ppt/slides/slide1.xml": (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'
                ' xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
                ' xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
                "<p:cSld><p:spTree>"
                '<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
                '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/>'
                '<a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
                "</p:spTree></p:cSld>"
                "<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>"
                "</p:sld>"
            ),
            "ppt/slides/_rels/slide1.xml.rels": (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>'
                "</Relationships>"
            ),
            "ppt/slideLayouts/slideLayout1.xml": (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<p:sldLayout xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'
                ' xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
                ' xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" type="blank" preserve="1">'
                '<p:cSld name="Blank"><p:spTree>'
                '<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
                '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/>'
                '<a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
                "</p:spTree></p:cSld>"
                "<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>"
                "</p:sldLayout>"
            ),
            "ppt/slideLayouts/_rels/slideLayout1.xml.rels": (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="../slideMasters/slideMaster1.xml"/>'
                "</Relationships>"
            ),
            "ppt/slideMasters/slideMaster1.xml": (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<p:sldMaster xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'
                ' xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
                ' xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
                "<p:cSld><p:spTree>"
                '<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
                '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/>'
                '<a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
                "</p:spTree></p:cSld>"
                '<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2"'
                ' accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>'
                '<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst>'
                "<p:txStyles><p:titleStyle/><p:bodyStyle/><p:otherStyle/></p:txStyles>"
                "</p:sldMaster>"
            ),
            "ppt/slideMasters/_rels/slideMaster1.xml.rels": (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>'
                '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="../theme/theme1.xml"/>'
                "</Relationships>"
            ),
            "ppt/theme/theme1.xml": (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="Office Theme">'
                "<a:themeElements>"
                '<a:clrScheme name="Office">'
                '<a:dk1><a:sysClr val="windowText" lastClr="000000"/></a:dk1>'
                '<a:lt1><a:sysClr val="window" lastClr="FFFFFF"/></a:lt1>'
                '<a:dk2><a:srgbClr val="44546A"/></a:dk2>'
                '<a:lt2><a:srgbClr val="E7E6E6"/></a:lt2>'
                '<a:accent1><a:srgbClr val="4472C4"/></a:accent1>'
                '<a:accent2><a:srgbClr val="ED7D31"/></a:accent2>'
                '<a:accent3><a:srgbClr val="A5A5A5"/></a:accent3>'
                '<a:accent4><a:srgbClr val="FFC000"/></a:accent4>'
                '<a:accent5><a:srgbClr val="5B9BD5"/></a:accent5>'
                '<a:accent6><a:srgbClr val="70AD47"/></a:accent6>'
                '<a:hlink><a:srgbClr val="0563C1"/></a:hlink>'
                '<a:folHlink><a:srgbClr val="954F72"/></a:folHlink>'
                "</a:clrScheme>"
                '<a:fontScheme name="Office">'
                '<a:majorFont><a:latin typeface="Calibri Light"/><a:ea typeface=""/><a:cs typeface=""/></a:majorFont>'
                '<a:minorFont><a:latin typeface="Calibri"/><a:ea typeface=""/><a:cs typeface=""/></a:minorFont>'
                "</a:fontScheme>"
                '<a:fmtScheme name="Office">'
                '<a:fillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill>'
                '<a:solidFill><a:schemeClr val="phClr"/></a:solidFill>'
                '<a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:fillStyleLst>'
                '<a:lnStyleLst><a:ln w="6350"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln>'
                '<a:ln w="12700"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln>'
                '<a:ln w="19050"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln></a:lnStyleLst>'
                "<a:effectStyleLst><a:effectStyle><a:effectLst/></a:effectStyle>"
                "<a:effectStyle><a:effectLst/></a:effectStyle>"
                "<a:effectStyle><a:effectLst/></a:effectStyle></a:effectStyleLst>"
                '<a:bgFillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill>'
                '<a:solidFill><a:schemeClr val="phClr"/></a:solidFill>'
                '<a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:bgFillStyleLst>'
                "</a:fmtScheme>"
                "</a:themeElements>"
                "</a:theme>"
            ),
        }
    )


def desired_templates() -> tuple[tuple[str, bytes], ...]:
    """Return uniform English default templates (plain, markdown, grouped Office OOXML, CSV)."""
    return (
        ("File", b""),
        ("Markdown.md", b""),
        ("Office Document.docx", _build_docx()),
        ("Office Presentation.pptx", _build_pptx()),
        ("Office Spreadsheet.xlsx", _build_xlsx()),
        ("Table.csv", b""),
        ("Text.txt", b""),
    )


def _state_paths() -> tuple[Path, Path]:
    """Return (receipt_path, lock_path) respecting XDG_STATE_HOME."""
    state = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state") / "laxland" / PLUGIN_ID
    return state / "templates.json", state / "lock"


def _check_safe_path(path: Path) -> None:
    if path.is_symlink() or (path.parent.exists() and path.parent.resolve() != path.parent):
        raise OSError(f"Refusing symlinked path: {path}")


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _atomic_write_bytes(path: Path, data: bytes, mode: int = 0o644) -> None:
    _check_safe_path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, mode="wb", delete=False) as tmp:
        tmp.write(data)
        os.fchmod(tmp.fileno(), mode)
        tmp_path = Path(tmp.name)
    try:
        os.replace(tmp_path, path)
    except BaseException:
        tmp_path.unlink(missing_ok=True)
        raise


def _load_receipt(receipt_path: Path) -> dict:
    if receipt_path.is_symlink() or not receipt_path.is_file():
        return {}
    try:
        data = json.loads(receipt_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def _parse_user_dirs_templates(user_dirs: Path, home: Path) -> Path | None:
    """Parse XDG_TEMPLATES_DIR from user-dirs.dirs without executing shell code."""
    if user_dirs.is_symlink() or not user_dirs.is_file():
        return None
    try:
        lines = user_dirs.read_text(encoding="utf-8").splitlines()
    except OSError:
        return None
    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or not stripped.startswith("XDG_TEMPLATES_DIR="):
            continue
        raw = stripped.split("=", 1)[1].strip()
        try:
            parts = shlex.split(raw)
        except ValueError:
            parts = [raw.strip('"').strip("'")]
        if not parts:
            continue
        value = parts[0]
        if value == "$HOME" or value == "$HOME/":
            return None
        if value.startswith("$HOME/"):
            rel = value[len("$HOME/"):]
            if ".." in Path(rel).parts:
                continue
            candidate = home / rel
        elif os.path.isabs(value):
            if ".." in Path(value).parts:
                continue
            candidate = Path(value)
        else:
            continue
        if candidate == home:
            return None
        return candidate
    return None


def resolve_templates_dir(env: dict[str, str] | None = None) -> Path:
    """Resolve XDG_TEMPLATES_DIR with safe fallback to $HOME/Templates."""
    source = os.environ if env is None else env
    home = Path(source.get("HOME") or str(Path.home()))
    config = Path(source.get("XDG_CONFIG_HOME") or (home / ".config"))

    parsed = _parse_user_dirs_templates(config / "user-dirs.dirs", home)
    if parsed is not None:
        return parsed

    try:
        res = subprocess.run(
            ["xdg-user-dir", "TEMPLATES"],
            capture_output=True,
            text=True,
            check=False,
            timeout=5,
            env={**source, "LC_ALL": "C"},
        )
        out = res.stdout.strip()
        if out and Path(out) != home:
            return Path(out)
    except OSError:
        pass

    return home / "Templates"


def activate() -> None:
    """Install default templates into XDG_TEMPLATES_DIR without clobbering user files."""
    receipt_path, lock_path = _state_paths()
    templates_dir = resolve_templates_dir()
    _check_safe_path(templates_dir)
    if templates_dir.exists() and not templates_dir.is_dir():
        raise OSError(f"Refusing non-directory templates path: {templates_dir}")

    lock_path.parent.mkdir(parents=True, exist_ok=True)
    with lock_path.open("a+") as lock_file:
        fcntl.flock(lock_file, fcntl.LOCK_EX)
        receipt = _load_receipt(receipt_path)
        prev_dir_raw = receipt.get("templates_dir")
        prev_dir = Path(prev_dir_raw) if isinstance(prev_dir_raw, str) and prev_dir_raw else templates_dir
        prev_files = receipt.get("files") if isinstance(receipt.get("files"), dict) else {}

        templates_dir.mkdir(parents=True, exist_ok=True)
        desired = dict(desired_templates())
        new_files: dict[str, str] = {}

        # Clean up stale owned templates if the managed set or XDG_TEMPLATES_DIR changed.
        for old_name, old_hash in prev_files.items():
            if old_name in desired and prev_dir == templates_dir:
                continue
            if not isinstance(old_name, str) or not isinstance(old_hash, str):
                continue
            old_path = prev_dir / old_name
            if old_path.is_file() and not old_path.is_symlink():
                try:
                    _check_safe_path(old_path)
                    if _sha256_file(old_path) == old_hash:
                        old_path.unlink(missing_ok=True)
                except OSError:
                    pass

        for filename, content in desired.items():
            target = templates_dir / filename
            want_hash = hashlib.sha256(content).hexdigest()
            if target.exists() or target.is_symlink():
                prev_hash = prev_files.get(filename) if prev_dir == templates_dir else None
                if (
                    isinstance(prev_hash, str)
                    and target.is_file()
                    and not target.is_symlink()
                    and _sha256_file(target) == prev_hash
                ):
                    if prev_hash != want_hash:
                        _atomic_write_bytes(target, content, 0o644)
                    new_files[filename] = want_hash
                # Otherwise preserve pre-existing or user-edited template without claiming ownership.
                continue

            _atomic_write_bytes(target, content, 0o644)
            new_files[filename] = want_hash

        _atomic_write_bytes(
            receipt_path,
            (
                json.dumps(
                    {
                        "plugin": PLUGIN_ID,
                        "templates_dir": str(templates_dir),
                        "files": new_files,
                    },
                    indent=2,
                    sort_keys=True,
                    ensure_ascii=False,
                )
                + "\n"
            ).encode("utf-8"),
            0o600,
        )


def deactivate() -> None:
    """Remove only unmodified Laxland-owned template files; preserve user and third-party templates."""
    receipt_path, lock_path = _state_paths()
    if not lock_path.parent.is_dir():
        return
    with lock_path.open("a+") as lock_file:
        fcntl.flock(lock_file, fcntl.LOCK_EX)
        receipt = _load_receipt(receipt_path)
        dir_raw = receipt.get("templates_dir")
        owned_files = receipt.get("files") if isinstance(receipt.get("files"), dict) else {}
        if isinstance(dir_raw, str) and dir_raw and owned_files:
            templates_dir = Path(dir_raw)
            if templates_dir.is_dir() and not templates_dir.is_symlink():
                for filename, expected_hash in owned_files.items():
                    if not isinstance(filename, str) or not isinstance(expected_hash, str):
                        continue
                    target = templates_dir / filename
                    if target.is_symlink() or not target.is_file():
                        continue
                    try:
                        _check_safe_path(target)
                        if _sha256_file(target) == expected_hash:
                            target.unlink(missing_ok=True)
                    except OSError:
                        continue

        receipt_path.unlink(missing_ok=True)
        other_files = [p for p in lock_path.parent.iterdir() if p != lock_path]
        if not other_files:
            lock_path.unlink(missing_ok=True)
    with suppress(OSError):
        lock_path.parent.rmdir()
