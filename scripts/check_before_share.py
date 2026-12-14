#!/usr/bin/env python3
"""공유할 폴더 또는 Git 인덱스를 로컬에서 점검한다."""
import argparse
import base64
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile

SECRETS = {
    'Anthropic': r'sk-ant-[a-zA-Z0-9_-]{10,}',
    'OpenAI': r'sk-(?!ant-)[a-zA-Z0-9_-]{12,}',
    'Google': r'AIza[\w-]{16,}',
    'GitHub': r'(?:ghp_|github_pat_)[\w-]{12,}',
    'AWS': r'AKIA[A-Z0-9]{16}',
    'PrivateKey': r'-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----',
    'Database': r'(?i)(?:postgres(?:ql)?|mongodb(?:\+srv)?|mysql|redis[s]?)://[^:/\s@]*:[^@\s/]+@',
}
PATTERNS = {name: re.compile(expr) for name, expr in SECRETS.items()}
JWT = re.compile(r'eyJ[\w-]+\.([a-zA-Z0-9_-]+)={0,2}\.[\w-]+')
PUBLIC = re.compile(r'(?:NEXT_PUBLIC_|VITE_)\w*(?:SECRET|TOKEN|PASSWORD|PRIVATE_KEY|SERVICE_ROLE|API_?KEY)', re.I)
LITERAL = re.compile(r"""(?i)(?:api[-_]?key|access_?token|client_?secret|password|service_role_?key)["']?\s*[:=]\s*["'`][^"'`\s]{4,}["'`]""")
ROSTER = re.compile('주민등록번호|주민번호|학번|보호자|전화번호|학생명단|학생명부|학생이름|학생성명|명렬표|연락처|studentid|roster', re.I)
DOC = re.compile('privacy|terms|footer|consent|개인정보|처리방침|약관|푸터|동의서', re.I)
FRONT = {'.html', '.js', '.ts', '.jsx', '.tsx', '.mjs', '.vue'}
CODE = FRONT | {'.py'}
EDU_SYSTEM = re.compile(r'(?i)(?:neis|klef|edufine|eduptl|neisplus)\.(?:go|or)\.kr|eduptl\.kr')
BROAD_HOST = re.compile(r'["\'](?:<all_urls>|\*://\*/\*|https?://\*/\*)["\']')
LIMIT = 32 * 1024 * 1024


def roster(text):
    return ROSTER.search(re.sub(r'[\s_-]', '', unicodedata.normalize('NFC', text)))


def xlsx_roster(data):
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        if sum(x.file_size for x in archive.infolist()) > LIMIT:
            raise ValueError()

        def xml(name):
            raw = archive.read(name)
            if b'<!DOCTYPE' in raw.upper():
                raise ValueError()
            return ET.fromstring(raw)

        strings = []
        if 'xl/sharedStrings.xml' in archive.namelist():
            strings = [''.join(item.itertext()) for item in xml('xl/sharedStrings.xml')]
        sheets = [n for n in archive.namelist() if re.fullmatch('xl/worksheets/[^/]+[.]xml', n)]
        if not sheets:
            raise ValueError()
        for name in sheets:
            for row in xml(name).iterfind('.//{*}row'):
                for cell in row.findall('{*}c'):
                    value = ''.join(cell.itertext())
                    if cell.get('t') == 's' and value:
                        value = strings[int(value)]
                    if roster(value):
                        return True
    return False


def decode(data):
    if data.startswith((b'\xff\xfe', b'\xfe\xff')):
        return data.decode('utf-16')
    try:
        return data.decode('utf-8-sig')
    except UnicodeDecodeError:
        return data.decode('cp949', errors='replace')


def service_role(line):
    for match in JWT.finditer(line):
        try:
            payload = json.loads(base64.urlsafe_b64decode(match[1] + '==='))
            if isinstance(payload, dict) and payload.get('role') == 'service_role':
                return True
        except (ValueError, RecursionError):
            continue
    return False


def scan(path, data, report):
    name = path.name.lower()
    ext = path.suffix.lower()
    if name != '.env.example' and (name == '.env' or name.startswith('.env.')):
        report('environment')
    if ext in {'.csv', '.tsv', '.xlsx'}:
        if roster(name):
            report('student-list')
        elif ext == '.xlsx':
            if xlsx_roster(data):
                report('student-list')
        else:
            for i, row in enumerate(decode(data).splitlines()[:10], 1):
                if roster(row):
                    report('student-list', i)
                    break
    if ext == '.xlsx' or (b'\0' in data[:8192] and not data.startswith((b'\xff\xfe', b'\xfe\xff')) and ext not in FRONT | {'.json', '.csv', '.tsv'}):
        return
    text = decode(data)
    if path == Path('.gitignore'):
        protected = False
        for entry in text.splitlines():
            entry = entry.strip()
            if entry.lstrip('!').lstrip('/') in ('.env', '.env*', '*'):
                protected = not entry.startswith('!')
        if not protected:
            report('gitignore', warning=True)
    if ext == '.json':
        match = re.search(r'"private_key"\s*:', text)
        if match:
            report('service-account', text.count('\n', 0, match.start()) + 1)
    front = ext in FRONT
    is_code = ext in CODE or name == 'manifest.json'
    self_or_test = path.as_posix().startswith(('scripts/check_before_share.py', 'tests/'))
    document = DOC.search(unicodedata.normalize('NFC', path.as_posix()))
    for number, line in enumerate(text.splitlines(), 1):
        for kind, pattern in PATTERNS.items():
            if pattern.search(line):
                report('frontend-secret' if front else 'secret', number, kind)
        if 'eyJ' in line and service_role(line):
            report('secret', number, 'Supabase')
        if front and (PUBLIC.search(line) or LITERAL.search(line)):
            report('frontend-credential', number)
        if front and re.search(r'https://(?:api\.(?:openai|anthropic)\.com|generativelanguage\.googleapis\.com)/', line):
            report('browser-ai-call', number, warning=True)
        if is_code and not self_or_test and EDU_SYSTEM.search(line):
            report('edu-system-automation', number, warning=True)
        if name == 'manifest.json' and not self_or_test and BROAD_HOST.search(line):
            report('extension-broad-host', number, warning=True)
        if document and '[확인 필요]' in line:
            report('unfinished-document', number, warning=True)


def git(root, *args):
    return subprocess.check_output(['git', '-C', str(root), *args], stderr=subprocess.DEVNULL)


def files(root, staged):
    if staged:
        for name in git(root, 'ls-files', '-z', '--cached').split(b'\0'):
            if name:
                yield Path(os.fsdecode(name))
    else:
        def fail(error):
            raise error
        for folder, dirs, names in os.walk(root, onerror=fail):
            dirs[:] = sorted(d for d in dirs if d not in {'.git', '__pycache__', 'node_modules'})
            for name in sorted(names):
                if name != '.git':
                    yield (Path(folder) / name).relative_to(root)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path('.'))
    parser.add_argument('--json', action='store_true')
    parser.add_argument('--strict', action='store_true')
    parser.add_argument('--staged', action='store_true', help='Git 인덱스 전체 점검')
    args = parser.parse_args()
    findings = []

    def report(rule, line=None, kind='-', warning=False):
        label = str(path)
        for pattern in PATTERNS.values():
            label = pattern.sub('[masked]', label)
        label = JWT.sub('[masked]', label)
        findings.append(dict(path=label, line=line, rule=rule, type=kind,
                             severity='warning' if warning else 'error'))

    path = Path('.')
    seen_ignore = False
    try:
        for path in files(args.root, args.staged):
            seen_ignore |= path == Path('.gitignore')
            try:
                if args.staged:
                    spec = ':' + path.as_posix()
                    if int(git(args.root, 'cat-file', '-s', spec)) > LIMIT:
                        report('too-large')
                        continue
                    data = git(args.root, 'cat-file', 'blob', spec)
                else:
                    target = args.root / path
                    if target.is_symlink() or not target.is_file():
                        report('unchecked-link', warning=True)
                        continue
                    with target.open('rb') as stream:
                        data = stream.read(LIMIT + 1)
                if len(data) > LIMIT:
                    report('too-large')
                    continue
                scan(path, data, report)
            except Exception:
                # 파서 예외에 파일 내용이 섞일 수 있다.
                report('unreadable')
        if not seen_ignore:
            path = Path('.gitignore')
            report('gitignore', warning=True)
    except Exception:
        path = Path('.')
        report('scan-failed')
    if args.json:
        print(json.dumps(findings, ensure_ascii=True))
    else:
        for item in findings:
            print('{severity} {path}:{line} {rule} [{type}]'.format(
                **dict(item, line=item['line'] or '-', path=json.dumps(item['path'], ensure_ascii=False))))
        if not findings:
            print('점검 통과')
    return int(any(args.strict or f['severity'] == 'error' for f in findings))


if __name__ == '__main__':
    sys.exit(main())
