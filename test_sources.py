"""Check the installed wheel, without needing the Cython source checkout."""

import linecache
from pathlib import Path
import unittest

import primecountpy
from primecountpy import nth_prime, prime_pi


class InstalledWheelTests(unittest.TestCase):
    def test_values(self):
        self.assertEqual(prime_pi(1000), 168)
        self.assertEqual(nth_prime(168), 997)

    def test_traceback_source(self):
        try:
            nth_prime(0)
        except ValueError as error:
            traceback = error.__traceback__
            while traceback.tb_next is not None:
                traceback = traceback.tb_next
            filename = traceback.tb_frame.f_code.co_filename
            self.assertEqual(filename, 'primecountpy/primecount.pyx')
            source = Path(primecountpy.__file__).parent / 'primecount.pyx'
            source_line = source.read_text(encoding='utf-8').splitlines()[traceback.tb_lineno - 1]
            self.assertEqual(source_line.strip(), 'raise ValueError("n must be positive")')
            # Omit module_globals to test source availability independently of
            # CPython gh-164290, including on Python versions without that fix.
            linecache.clearcache()
            self.assertEqual(linecache.getline(filename, traceback.tb_lineno).rstrip('\n'), source_line)
        else:
            self.fail('nth_prime(0) must raise ValueError')


if __name__ == '__main__':
    unittest.main()
