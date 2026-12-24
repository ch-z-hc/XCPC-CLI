"""VS Code Print style -> Chromium PDF -> grayscale Ghostscript -> Windows print queue."""
import argparse
from datetime import datetime, timedelta, timezone
from html import escape
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / 'assets'
WSL_DISTRO = os.environ.get('XCPC_WSL_DISTRO', 'Ubuntu-24.04')
WSL = [str(Path(os.environ.get('WINDIR', r'C:\Windows')) / 'System32' / 'wsl.exe'), '-d', WSL_DISTRO]
PREVIEW_MAX_AGE_SECONDS = 24 * 60 * 60


def find_sumatra() -> Path:
    env_path = os.environ.get('XCPC_SUMATRA_PDF')
    candidates = []
    if env_path:
        candidates.append(Path(env_path))
    vendor = ROOT / 'vendor'
    candidates.append(vendor / 'SumatraPDF-3.6.1-64.exe')
    if vendor.is_dir():
        candidates.extend(sorted(vendor.glob('SumatraPDF*.exe')))
    candidates.append(ROOT / 'SumatraPDF-3.6.1-64.exe')
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    for name in ('SumatraPDF.exe', 'SumatraPDF'):
        found = shutil.which(name)
        if found:
            return Path(found)
    raise FileNotFoundError(
        'SumatraPDF executable not found. Place portable SumatraPDF under '
        f'{vendor} or set XCPC_SUMATRA_PDF.'
    )


def linux_path(path):
    text = str(path)
    if (
        len(text) >= 3
        and text[0].isascii()
        and text[0].isalpha()
        and text[1] == ':'
        and text[2] in ('\\', '/')
    ):
        mount_root = os.environ.get('XCPC_WSL_MOUNT_ROOT', '/mnt').rstrip('/')
        rest = text[3:].replace('\\', '/').lstrip('/')
        return f'{mount_root}/{text[0].lower()}/{rest}' if rest else f'{mount_root}/{text[0].lower()}'
    return subprocess.check_output(WSL + ['--exec', 'wslpath', '-a', '-u', text]).decode('utf-8').strip()


def cleanup_stale_previews(temp_root=None, max_age_seconds=PREVIEW_MAX_AGE_SECONDS):
    base = Path(temp_root) if temp_root else Path(tempfile.gettempdir())
    cutoff = time.time() - max_age_seconds
    for entry in base.glob('code-print-*'):
        if not entry.is_dir():
            continue
        try:
            if entry.stat().st_mtime < cutoff:
                shutil.rmtree(entry, ignore_errors=True)
        except OSError:
            pass


def read_source(source):
    data = source.read_bytes()
    if not data:
        raise ValueError('The file is empty; nothing was printed.')
    if data.startswith((b'\xff\xfe', b'\xfe\xff')):
        text = data.decode('utf-16')
    else:
        try:
            text = data.decode('utf-8-sig')
        except UnicodeDecodeError:
            text = data.decode('gb18030')
    if any(ord(char) < 32 and char not in '\t\r\n' for char in text):
        raise ValueError('Only plain text files can be printed.')
    return text.replace('\r\n', '\n').replace('\r', '\n')


def render(source, destination):
    try:
        from playwright.sync_api import Error as PlaywrightError, sync_playwright
    except ImportError as exc:
        raise RuntimeError(
            'Playwright is not installed. Run scripts\\install.ps1 or install print/requirements.txt.'
        ) from exc

    text = read_source(source)
    printed_at = datetime.now(timezone(timedelta(hours=8))).strftime('%Y-%m-%d %H:%M:%S')
    header = (
        '<div style="font-family:&quot;PingFang Maple&quot;,sans-serif;font-size:8px;color:#555;'
        'width:100%;margin:0 10mm;padding:0 0 3.5px 0;border-bottom:0.8pt solid #999;'
        'display:flex;justify-content:space-between;align-items:baseline">'
        '<span style="font-family:&quot;Maple Mono NF CN&quot;,monospace;font-weight:600;color:#000;'
        'font-size:8.5px;max-width:58%;overflow-wrap:anywhere">' + escape(source.name) + '</span>'
        '<span style="white-space:nowrap;color:#555">' + printed_at
        + '&nbsp;&nbsp;&middot;&nbsp;&nbsp;'
        '<span style="font-family:&quot;Maple Mono NF CN&quot;,monospace;font-weight:600;color:#111">'
        '<span class="pageNumber"></span> / <span class="totalPages"></span></span></span></div>'
    )
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='code-print-layout-') as folder:
        raw_pdf = Path(folder) / 'document.pdf'
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                page.route('**/*', lambda route: route.abort())
                page.set_content('<!doctype html><meta charset="utf-8"><title>' + escape(source.name) + '</title>')
                page.add_style_tag(path=str(ASSETS / 'style.css'))
                page.add_script_tag(path=str(ASSETS / 'highlight.min.js'))
                page.add_script_tag(path=str(ASSETS / 'render.js'))
                page.evaluate('({text, extension}) => renderCode(text, extension)',
                              {'text': text, 'extension': source.suffix[1:].lower()})
                page.evaluate('document.fonts.ready')
                page.pdf(path=str(raw_pdf), format='A4', scale=1.0, print_background=True,
                         display_header_footer=True, header_template=header, footer_template='<span></span>',
                         margin={'top': '13.5mm', 'bottom': '9mm', 'left': '10mm', 'right': '10mm'})
                browser.close()
        except PlaywrightError as exc:
            raise RuntimeError(str(exc)) from exc
        subprocess.run(WSL + ['--exec',
            'gs', '-q', '-dSAFER', '-dBATCH', '-dNOPAUSE', '-sDEVICE=pdfwrite',
            '-sColorConversionStrategy=Gray', '-dProcessColorModel=/DeviceGray',
            '-sOutputFile=' + linux_path(destination), linux_path(raw_pdf),
        ], check=True, stdout=subprocess.PIPE)


def build_parser(prog=None):
    parser = argparse.ArgumentParser(
        prog=prog or os.environ.get('XCPC_PRINT_PROG', 'print'),
        description='Print code in VS Code Print style on portrait A4.',
    )
    parser.add_argument('file', type=Path)
    parser.add_argument('-Preview', '--preview', action='store_true', help='open a PDF preview without printing')
    parser.add_argument('-Printer', '--printer', '-P', help='Windows printer name (default: system default)')
    parser.add_argument('--output', type=Path, help='save a PDF without printing or opening a viewer')
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    source = args.file.resolve(strict=True)
    if not source.is_file():
        raise ValueError('Expected a text file, not a directory.')
    if args.output:
        destination = args.output.resolve()
        if destination.exists():
            raise ValueError('Output already exists; choose a new PDF path.')
        render(source, destination)
        print(destination)
        return

    sumatra = find_sumatra()
    if args.preview:
        cleanup_stale_previews()
        destination = Path(tempfile.mkdtemp(prefix='code-print-')) / (source.stem + '.pdf')
        render(source, destination)
        subprocess.Popen([str(sumatra), '-new-window', '-zoom', 'fit page', str(destination)])
        print(destination)
        return

    with tempfile.TemporaryDirectory(prefix='code-print-') as folder:
        destination = Path(folder) / (source.stem + '.pdf')
        render(source, destination)
        target = ['-print-to', args.printer] if args.printer else ['-print-to-default']
        subprocess.run([str(sumatra), '-silent'] + target + [
            '-print-settings', 'paper=A4,portrait,fit,monochrome,simplex', str(destination),
        ], check=True)
    print('Submitted ' + source.name + ' to the Windows print queue.')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as error:
        raise SystemExit('printfile: ' + str(error))
