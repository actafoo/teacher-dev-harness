import base64
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

SCRIPTS = Path(__file__).resolve().parents[1] / 'scripts'
CHECK = SCRIPTS / 'check_before_share.py'


class Check(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.write('.gitignore', '.env\n')

    def write(self, name, body):
        (self.root / name).write_text(body, encoding='utf-8')

    def run_check(self, code, *args, hidden=()):
        for flags in ([], ['--json']):
            result = subprocess.run([sys.executable, str(CHECK), '--root', str(self.root),
                                     *args, *flags], capture_output=True, text=True)
            for value in hidden:
                self.assertFalse(value in result.stdout + result.stderr)
            self.assertEqual(result.returncode, code)
            self.assertEqual(result.stderr, '')
        return json.loads(result.stdout)

    def test_clean(self):
        self.write('.env.example', 'APP_NAME=demo')
        self.write('main.js', 'const score = 1')
        self.assertEqual(self.run_check(0, '--strict'), [])

    def test_keys(self):
        payload = base64.urlsafe_b64encode(b'{"role":"service_role"}').decode().rstrip('=')
        keys = [prefix + 'X' * 36 for prefix in ('sk-', 'sk-ant-', 'AIza', 'ghp_', 'github_pat_')]
        keys += ['AKIA' + 'Z' * 16, 'eyJhbGciOiJIUzI1NiJ9.' + payload + '.abc',
                 '-----BEGIN ' + 'PRIVATE KEY-----',
                 'postgres://' + 'user:FAKE@db', 'mongodb+srv://' + 'user:FAKE@db']
        self.write('index.tsx', '\n'.join(keys))
        findings = self.run_check(1, hidden=keys)
        self.assertEqual({i['line'] for i in findings}, set(range(1, len(keys) + 1)))

    def test_env_and_students(self):
        self.write('.env', 'K=FAKE_VALUE')
        self.write('class.csv', '학번,보호자\nTEST_ROW,TEST_PARENT')
        findings = self.run_check(1, hidden=['FAKE_VALUE', 'TEST_ROW', 'TEST_PARENT', '학번'])
        self.assertEqual({i['rule'] for i in findings}, {'environment', 'student-list'})

    def test_document(self):
        self.write('privacy.md', '내용\n[확인 필요]')
        self.assertEqual(self.run_check(0)[0]['line'], 2)
        self.run_check(1, '--strict')

    def test_missing_ignore(self):
        self.write('.gitignore', '.env\n!.env\n')
        self.assertEqual(self.run_check(0)[0]['rule'], 'gitignore')

    def test_frontend_and_account(self):
        self.write('a.js', 'process.env.NEXT_PUBLIC_' + 'API_KEY\nimport.meta.env.VITE_' +
                   'SECRET\nconst apiKey = ' + '"DEMO_VALUE"')
        self.write('account.json', json.dumps({'private_key': 'DEMO_KEY'}))
        self.assertEqual(len(self.run_check(1, hidden=['DEMO_VALUE', 'DEMO_KEY'])), 4)

    def test_spreadsheets(self):
        with zipfile.ZipFile(self.root / 'list.xlsx', 'w') as z:
            z.writestr('xl/sharedStrings.xml', '<sst><si><t>전화번호</t></si></sst>')
            z.writestr('xl/worksheets/sheet1.xml', '<sheetData><row><c t="s"><v>0</v></c></row></sheetData>')
        (self.root / 'list.tsv').write_bytes('주민등록번호\t가상'.encode('cp949'))
        self.write('학생_명단.csv', '')
        self.assertEqual([f['rule'] for f in self.run_check(1)], ['student-list'] * 3)

    @unittest.skipUnless(shutil.which('git') and shutil.which('sh'), 'Git과 sh 필요')
    def test_hook(self):
        def command(*cmd):
            return subprocess.run(cmd, cwd=self.root, capture_output=True).returncode
        self.assertEqual(command('git', 'init'), 0)
        shutil.copytree(SCRIPTS, self.root / 'scripts')
        install = ['sh', 'scripts/install_hook.sh']
        self.assertEqual(command(*install), 0)
        hook = self.root / '.git/hooks/pre-commit'
        key = 'sk-' + 'F' * 30
        self.write('app.js', key)
        self.assertEqual(command('git', 'add', 'app.js', '.gitignore'), 0)
        self.write('app.js', 'clean')
        self.assertEqual(command(str(hook)), 1)
        self.assertEqual(command('git', 'add', 'app.js'), 0)
        self.assertEqual(command(str(hook)), 0)
        hook.write_text('existing')
        self.assertNotEqual(command(*install), 0)
        self.assertEqual(hook.read_text(), 'existing')

    def test_edu_system_and_extension(self):
        self.write('bot.py', 'url = "https://sen.neis.go.kr/login"\n')
        self.write('manifest.json', '{"host_permissions": ["<all_urls>", "https://klef.go.kr/*"]}\n')
        items = self.run_check(1, '--strict')
        rules = {item['rule'] for item in items}
        self.assertIn('edu-system-automation', rules)
        self.assertIn('extension-broad-host', rules)
