# 교사 개발자 스타터 하네스

수업용 웹앱을 만들 때 AI가 먼저 물어볼 질문과 공유 전에 확인할 일을 모았습니다. 예를 들어 분수 연습 앱이라면, 학생이 답을 고쳐 볼 수 있게 하되 연습 기록을 서버에 남길 필요가 있는지부터 따져 봅니다.

## 새 폴더에서 3분 만에 시작하기

GitHub에서 **Use this template**로 새 저장소를 만들거나, 터미널에서 내려받아 복사할 수 있습니다.

```sh
git clone https://github.com/actafoo/teacher-dev-harness.git 내-수업-앱
```

1. **복사하기**　이 폴더를 통째로 복사하고 복사본 이름을 앱 이름으로 바꿉니다. 이렇게 하면 숨김 파일인 `.gitignore`도 따라갑니다. 기존 프로젝트에서는 같은 이름의 파일을 덮어쓰지 말고 필요한 내용만 합치세요.
2. **앱 소개하기**　`templates/project-profile.json`을 앱 최상위에 같은 이름으로 복사합니다. 우선 `app`의 `name`에 앱 이름, `purpose`에 수업 목적, `audience`의 `users`에 사용 대상을 적습니다. 나머지는 [작성 안내](templates/profile-schema.md)를 보면서 확인한 만큼만 채우세요.
3. **AI와 시작하기**　복사한 앱 폴더를 AI 코딩 도구로 열고 아래처럼 요청합니다.

> 프로젝트 지침과 project-profile.json을 읽어 줘. 학생이 직접 풀고 다시 시도할 수 있는 분수 연습 앱을 만들고 싶어. 코드를 쓰기 전에 더 정할 게 있으면 한 번에 물어봐. 연습 기록은 저장하지 않아도 돼.

## 파일은 언제 쓰나요?

| 시점 | 파일과 쓰는 방법 |
|---|---|
| 개발 시작 | Codex는 `AGENTS.md`, Claude Code는 `CLAUDE.md`, Gemini는 `GEMINI.md`를 읽습니다. 세 파일의 지침은 같습니다. |
| 저장·로그인·외부 AI 추가 전 | [데이터흐름표](templates/데이터흐름표.md)를 최상위에 복사해 기능별로 한 줄씩 씁니다. 프로필도 같은 내용으로 고칩니다. |
| 앱 소개 | 이 안내서를 따로 보관하고 [앱용 설명서](templates/README_앱용.md)를 최상위 `README.md`로 복사해 채웁니다. |
| 공유·커밋 전 | `scripts/`에 있는 점검 도구를 실행합니다. `tests/`에는 가상 자료로 도구를 시험하는 코드가 있습니다. |
| 학기 말·담당자 교체 | [인계·종료 기록](templates/인계_종료_기록.md)을 복사해 계정 이관과 자료 파기 결과를 남깁니다. |

작성한 프로필과 인계 기록은 내부용입니다. **앱 폴더 전체를 공개하지 마세요.** 게시할 파일만 별도 폴더에 모으고, 실제 명단과 비밀 키는 처음부터 프로젝트 밖에 둡니다.

## 공유할 파일 점검하기

Python 3.9 이상이면 별도 설치 패키지가 필요 없습니다. 앱 최상위에서 터미널을 열고 실행합니다. Windows에서는 `python3` 대신 `py -3`을 쓸 수 있습니다.

```sh
python3 scripts/check_before_share.py
```

다른 폴더를 검사할 때는 `--root "폴더 경로"`를 붙입니다. 게시 폴더에만 파일을 모았다면 그 폴더도 따로 검사하세요. `.gitignore`가 없는 게시 폴더에서는 경고가 나올 수 있습니다.

| 결과 | 할 일 |
|---|---|
| `secret`, `frontend-secret`, `frontend-credential`, `service-account` | 공유를 멈춥니다. 키를 서버에서만 사용하도록 고치고 이미 공개됐다면 발급처에서 폐기·재발급합니다. |
| `environment`, `student-list` | 환경 설정 파일과 명단으로 의심되는 표를 공유 대상에서 제외합니다. 이미 공개됐다면 접근을 막고 학교에 바로 알립니다. |
| `unfinished-document`, `browser-ai-call`, `gitignore` | 미확인 문구, 브라우저의 AI 직접 호출, `.gitignore`의 `.env` 누락을 확인합니다. |
| `unreadable`, `too-large`, `scan-failed`, `unchecked-link` | 읽기 권한·파일 형식·경로를 확인합니다. 32 MiB를 넘는 파일과 링크 대상은 별도로 확인합니다. |

결과는 경로, 줄 번호, 규칙, 유형과 심각도만 표시합니다. 줄 번호가 `-`이면 파일 전체를 확인하세요. 오류가 있으면 종료 코드 1, 그 외에는 0입니다. `--strict`를 붙이면 경고도 1입니다. 자동화에서는 `--json`을 붙여 결과를 배열로 받습니다.

기본 검사는 Git에서 무시하는 파일도 읽습니다. `.git`, `node_modules`, `__pycache__` 폴더는 건너뜁니다. 파일명과 표 머리글, 알려진 키 형태를 찾으므로 이미지 속 정보, 과거 커밋, 실제 서버 권한까지 판단할 수 없습니다. 가상 학생 두 명과 교사 계정으로 서로의 화면과 접근 범위를 확인하세요.

## Git 커밋 때 자동으로 검사하기

Git 저장소 최상위에서 한 번만 실행합니다. Windows에서는 Git Bash를 사용하세요.

```sh
sh scripts/install_hook.sh
```

커밋에 들어갈 **전체 파일**을 검사합니다. 오류가 있으면 커밋을 멈춥니다. 파일을 고친 뒤 다시 `git add` 하세요. 기존 훅이나 별도 훅 경로가 있으면 설치하지 않습니다. 기존 셸 훅에 직접 합칠 때는 마지막 종료문 앞에 다음 줄을 넣습니다.

```sh
python3 scripts/check_before_share.py --staged || exit 1
```

## 같은 정보로 서류 만들기

별도 배포하는 `teacher-app-docs` 스킬을 AI 도구에 등록한 뒤 아래처럼 요청합니다. 입력은 앱 최상위에 작성한 한 파일입니다.

> teacher-app-docs로 project-profile.json을 읽고 앱 하단 안내(푸터), 이용약관, 개인정보 처리방침, 동의서, 체크리스트 초안을 만들어 줘. 미확인 항목은 따로 알려 주고 아직 게시하지 마.

초안의 수집 항목과 보유기간을 실제 앱과 대조합니다. 학교운영위원회 심의 계획과 개인정보 처리 근거는 따로 확인합니다. 미확인 문구를 정리한 뒤 게시할 파일을 다시 검사하세요.

스킬 폴더를 앱 폴더 옆에 `teacher-app-docs`라는 이름으로 두었다면 터미널에서도 실행할 수 있습니다. 기존 초안을 보관하려면 새 출력 폴더 이름을 지정하세요.

```sh
python3 ../teacher-app-docs/scripts/generate_docs.py --profile project-profile.json --out generated-docs
python3 scripts/check_before_share.py --strict
```

함께 제공한 `.gitignore`는 앱 최상위의 작성용 프로필·흐름표·인계 기록과 `generated-docs/`를 Git에서 제외합니다. 이미 Git에 올린 파일과 폴더를 통째로 복사해 게시하는 경우에는 적용되지 않습니다.

## 함께 조합해서 쓰는 저장소

필요한 도구만 골라 조합해 쓸 수 있습니다.

- **서류 생성 스킬 (`teacher-app-docs`)** — 이 하네스의 `project-profile.json`을 그대로 읽어 푸터·약관·처리방침·학부모 동의서(`.hwpx`)·심의 체크리스트를 생성합니다. → https://github.com/actafoo/teacher-app-docs
- **현장 도우미 웹앱 (`teacher-dev-helper`)** — 학운위 심의·개인정보 보호·유출 사고 대응 안내와 포스터 8장. → https://actafoo.github.io/teacher-dev-helper/ (저장소: https://github.com/actafoo/teacher-dev-helper)
