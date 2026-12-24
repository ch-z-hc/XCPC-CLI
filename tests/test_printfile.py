import contextlib
import importlib.util
import io
import os
import tempfile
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
            out_pdf = Path(tmp) / 'out.pdf'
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


if __name__ == '__main__':
    unittest.main()
