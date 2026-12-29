import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SOURCE=Path(__file__).resolve().parents[1]/'work_agent.py'
class CliTest(unittest.TestCase):
    def test_lifecycle(self):
        with tempfile.TemporaryDirectory() as tmp:
            script=Path(tmp)/'work_agent.py';script.write_bytes(SOURCE.read_bytes())
            def run(*args):
                p=subprocess.run([sys.executable,str(script),*args],capture_output=True,text=True)
                self.assertEqual(p.returncode,0,p.stderr)
                return p.stdout
            run('init')
            self.assertIn('TASK-001',run('add','--title','Test task','--project','Test Project','--priority','P1'))
            self.assertIn('Test task',run('list'))
            run('update','TASK-001','--status','done')
            self.assertIn('OK',run('check'))
            run('dashboard');run('report','weekly')
            self.assertTrue((Path(tmp)/'00-Dashboard/Home.md').exists())
            self.assertIn('completed:',(Path(tmp)/'03-Tasks/TASK-001.md').read_text())
if __name__=='__main__':unittest.main()
