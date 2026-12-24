"""VS Code Print style -> Chromium PDF -> grayscale Ghostscript -> Windows print queue."""
import argparse
from datetime import datetime, timedelta, timezone
from html import escape
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from playwright.sync_api import Error as PlaywrightError, sync_playwright

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / 'assets'
WSL_DISTRO = os.environ.get('XCPC_WSL_DISTRO', 'Ubuntu-24.04')
WSL = [str(Path(os.environ.get('WINDIR', r'C:\Windows')) / 'System32' / 'wsl.exe'), '-d', WSL_DISTRO]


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
    return subprocess.check_output(WSL + ['--exec', 'wslpath', '-a', '-u', str(path)]).decode('utf-8').strip()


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
    text = read_source(source)
    printed_at = datetime.now(timezone(timedelta(hours=8))).strftime('%Y-%m-%d %H:%M:%S')
    header = (
        '<div style="font:9px &quot;PingFang Maple&quot;,sans-serif;color:#555;width:100%;'
        'margin:0 12mm;display:flex;justify-content:space-between;align-items:flex-start">'
        '<span style="max-width:65%;overflow-wrap:anywhere">' + escape(source.name) + '</span>'
        '<span style="white-space:nowrap">' + printed_at + '</span></div>'
    )
    with tempfile.TemporaryDirectory(prefix='code-print-layout-') as folder:
        raw_pdf = Path(folder) / 'document.pdf'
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
            page.pdf(path=str(raw_pdf), format='A4', scale=0.94, print_background=True,
                     display_header_footer=True, header_template=header, footer_template='<span></span>',
                     margin={'top': '18mm', 'bottom': '12mm', 'left': '12mm', 'right': '12mm'})
            browser.close()
        subprocess.run(WSL + ['--exec',
            'gs', '-q', '-dSAFER', '-dBATCH', '-dNOPAUSE', '-sDEVICE=pdfwrite',
            '-sColorConversionStrategy=Gray', '-dProcessColorModel=/DeviceGray',
            '-sOutputFile=' + linux_path(destination), linux_path(raw_pdf),
        ], check=True, stdout=subprocess.PIPE)


def build_parser():
    parser = argparse.ArgumentParser(description='Print code in VS Code Print style on portrait A4.')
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
    destination = args.output.resolve() if args.output else Path(tempfile.mkdtemp(prefix='code-print-')) / (source.stem + '.pdf')
    if destination.exists():
        raise ValueError('Output already exists; choose a new PDF path.')
    sumatra = None if args.output else find_sumatra()
    render(source, destination)
    if args.output:
        print(destination)
    elif args.preview:
        subprocess.Popen([str(sumatra), '-new-window', '-zoom', 'fit page', str(destination)])
        print(destination)
    else:
        target = ['-print-to', args.printer] if args.printer else ['-print-to-default']
        subprocess.run([str(sumatra), '-silent'] + target + [
            '-print-settings', 'paper=A4,portrait,fit,monochrome,simplex', str(destination),
        ], check=True)
        print('Submitted ' + source.name + ' to the Windows print queue.')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError, PlaywrightError) as error:
        raise SystemExit('printfile: ' + str(error))
