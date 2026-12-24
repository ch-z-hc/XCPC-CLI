import contextlib
import importlib.util
import io
import os
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

REPO_ROOT = Path(__file__).resolve().parent.parent
PRINTFILE_PATH = REPO_ROOT / 'print' / 'printfile.py'


def load_printfile():
    spec = importlib.util.spec_from_file_location('xcpc_printfile', PRINTFILE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


pf = load_printfile()


class PrintfileTests(unittest.TestCase):
    def test_read_source_utf8_bom_and_crlf(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / 'a.cpp'
            src.write_bytes(b'\xef\xbb\xbfint main() {\r\n\treturn 0;\r\n}\r')
            self.assertEqual(pf.read_source(src), 'int main() {\n\treturn 0;\n}\n')

    def test_read_source_gb18030_and_utf16(self):
        with tempfile.TemporaryDirectory() as tmp:
            gb = Path(tmp) / 'gb.cpp'
            gb.write_bytes('// 注释\nint x = 1;\n'.encode('gb18030'))
            self.assertEqual(pf.read_source(gb), '// 注释\nint x = 1;\n')

            u16 = Path(tmp) / 'u16.cpp'
            u16.write_bytes('// 编码\nint y = 2;\n'.encode('utf-16'))
            self.assertEqual(pf.read_source(u16), '// 编码\nint y = 2;\n')

    def test_read_source_rejects_empty_and_binary(self):
        with tempfile.TemporaryDirectory() as tmp:
            empty = Path(tmp) / 'empty.cpp'
            empty.write_bytes(b'')
            with self.assertRaisesRegex(ValueError, 'empty'):
                pf.read_source(empty)

            binary = Path(tmp) / 'bin.dat'
            binary.write_bytes(b'abc\x00def')
            with self.assertRaisesRegex(ValueError, 'plain text'):
                pf.read_source(binary)

    def test_linux_path_fast_drive_conversion_and_unc_fallback(self):
        with patch.object(pf.subprocess, 'check_output') as run_wsl:
            self.assertEqual(
                pf.linux_path(r'D:\Program Files\Projects\XCPC-CLI\a.cpp'),
                '/mnt/d/Program Files/Projects/XCPC-CLI/a.cpp',
            )
            self.assertEqual(pf.linux_path('C:\\'), '/mnt/c')
            run_wsl.assert_not_called()

        with patch.object(pf.subprocess, 'check_output', return_value=b'/home/user/a.cpp\n') as run_wsl:
            self.assertEqual(pf.linux_path(r'\\wsl$\Ubuntu-24.04\home\user\a.cpp'), '/home/user/a.cpp')
            run_wsl.assert_called_once()

    def test_cleanup_stale_previews_only_removes_old_dirs(self):
        with tempfile.TemporaryDirectory() as tmp:
            old_dir = Path(tmp) / 'code-print-old'
            new_dir = Path(tmp) / 'code-print-new'
            other_dir = Path(tmp) / 'unrelated-old'
            for d in (old_dir, new_dir, other_dir):
                d.mkdir()
                (d / 'a.pdf').write_bytes(b'%PDF-1.4')
            stale_ts = time.time() - 7200
            os.utime(old_dir, (stale_ts, stale_ts))
            os.utime(other_dir, (stale_ts, stale_ts))

            pf.cleanup_stale_previews(temp_root=tmp, max_age_seconds=3600)
            self.assertFalse(old_dir.exists())
            self.assertTrue(new_dir.exists())
            self.assertTrue(other_dir.exists())

    def test_direct_print_cleans_up_temp_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / 'a.cpp'
            src.write_text('int main() {}\n', encoding='utf-8')
            fake_sumatra = Path(tmp) / 'SumatraPDF.exe'
            fake_sumatra.write_bytes(b'MZ')
            rendered_paths = []

            def fake_render(source, dest):
                rendered_paths.append(dest)
                dest.write_bytes(b'%PDF-1.4')

            buf = io.StringIO()
            with patch.object(pf, 'find_sumatra', return_value=fake_sumatra), \
                    patch.object(pf, 'render', side_effect=fake_render), \
                    patch.object(pf.subprocess, 'run') as run_sumatra, \
                    contextlib.redirect_stdout(buf):
                pf.main([str(src)])

            self.assertEqual(len(rendered_paths), 1)
            self.assertFalse(rendered_paths[0].exists())
            self.assertFalse(rendered_paths[0].parent.exists())
            run_sumatra.assert_called_once()
            self.assertIn('Submitted a.cpp', buf.getvalue())

    def test_find_sumatra_env_override_and_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            fake = Path(tmp) / 'SumatraPDF.exe'
            fake.write_bytes(b'MZ')
            with patch.dict(os.environ, {'XCPC_SUMATRA_PDF': str(fake)}):
                self.assertEqual(pf.find_sumatra(), fake)

            with patch.dict(os.environ, {'XCPC_SUMATRA_PDF': ''}), \
                    patch.object(pf, 'ROOT', Path(tmp) / 'missing'), \
                    patch.object(pf.shutil, 'which', return_value=None):
                with self.assertRaises(FileNotFoundError):
                    pf.find_sumatra()

    def test_output_mode_does_not_require_sumatra(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / 'a.cpp'
            src.write_text('int main() { return 0; }\n', encoding='utf-8')
            out_pdf = Path(tmp) / 'nested' / 'out.pdf'
            render_mock = Mock()
            buf = io.StringIO()
            with patch.object(pf, 'render', render_mock), \
                    patch.object(pf, 'find_sumatra', side_effect=FileNotFoundError('missing')), \
                    contextlib.redirect_stdout(buf):
                pf.main([str(src), '--output', str(out_pdf)])
            render_mock.assert_called_once_with(src.resolve(), out_pdf.resolve())
            self.assertEqual(buf.getvalue().strip(), str(out_pdf.resolve()))

    def test_rejects_directory_and_existing_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, 'not a directory'):
                pf.main([tmp, '--output', str(Path(tmp) / 'out.pdf')])

            src = Path(tmp) / 'a.cpp'
            src.write_text('int main() {}\n', encoding='utf-8')
            existing = Path(tmp) / 'exist.pdf'
            existing.write_bytes(b'%PDF-1.4')
            with self.assertRaisesRegex(ValueError, 'Output already exists'):
                pf.main([str(src), '--output', str(existing)])

    def test_parser_prog_uses_env_override(self):
        with patch.dict(os.environ, {'XCPC_PRINT_PROG': 'submit print'}):
            self.assertEqual(pf.build_parser().prog, 'submit print')


if __name__ == '__main__':
    unittest.main()
