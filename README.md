# 교사 개발자 스타터 하네스

수업·업무용 도구(**웹앱 · 설치형 데스크톱 프로그램 · 크롬 확장 프로그램 · Apps Script**)를 처음 만들 때 **폴더에 넣어 두기만 하면 AI가 알아서 안전 규칙을 지켜 주는 시작 꾸러미**입니다.  
선생님이 JSON 파일을 직접 고치거나 터미널 명령을 외울 필요가 없습니다.

## 가장 쉬운 시작법: 프롬프트 한 줄 복사해서 붙여 넣기

ZIP을 따로 내려받거나 압축 풀 필요 없이, Claude Code · Codex · Antigravity에서 새 폴더를 열고 아래 한 줄을 그대로 붙여 넣으세요.

```text
https://github.com/actafoo/teacher-dev-harness 에서 지침(AGENTS.md·CLAUDE.md·GEMINI.md), .gitignore, scripts/check_before_share.py를 이 폴더에 내려받아 적용해 줘. 적용 끝나면 내 수업·업무 도구 만들기를 안내해 줘.
```

(오프라인 환경이면 ZIP을 내려받아 폴더에 압축을 풀거나, 지침 3개 파일만 복사해도 똑같이 동작합니다.)

### 그다음은 AI가 알아서 합니다
- **설계 전 확인:** AI가 지침을 읽고 꼭 정해야 할 2~3가지만 먼저 쉬운 한국어로 물어봅니다.
- **앱 정보 자동 기록:** 대화로 답한 내용을 AI가 내부 설정(`project-profile.json`)에 자동으로 정리합니다.
- **공유·배포 전 자동 점검:** 선생님께서 **"공유하기 전에 안전 점검해 줘"**라고 말하면 AI가 API 키·환경변수·학생 명단 노출 여부를 자동으로 검사하고 쉬운 말로 알려줍니다.

---

## 서류까지 만들고 싶다면 (조합 사용)

[서류 생성 스킬(`teacher-app-docs`)](https://github.com/actafoo/teacher-app-docs)을 함께 설치해 두면, 앱을 만든 뒤 말 한마디로 서류 초안까지 이어서 만들 수 있습니다.

> 이 앱에 맞는 푸터, 이용약관, 개인정보 처리방침, 학부모 동의서 한글파일(.hwpx), 심의 체크리스트 만들어 줘.

---

## 함께 조합해서 쓰는 저장소

- **서류 생성 스킬 (`teacher-app-docs`)** — 푸터·약관·처리방침·학부모 동의서(`.hwpx`)·심의 체크리스트 일괄 생성 → https://github.com/actafoo/teacher-app-docs
- **현장 도우미 웹앱 (`teacher-dev-helper`)** — 학운위 심의·개인정보 보호·유출 사고 대응 안내와 포스터 8장 → https://actafoo.github.io/teacher-dev-helper/

---

<details>
<summary><strong>참고 · 폴더 안에 들어 있는 파일과 수동 실행 방법 (직접 만지지 않아도 됩니다)</strong></summary>

### 폴더 구성 (AI가 뒤에서 사용하는 파일들)

| 파일 | 역할 |
|---|---|
| `AGENTS.md` / `CLAUDE.md` / `GEMINI.md` | Codex · Claude Code · Gemini가 자동으로 읽는 공용 지침 (3개 본문 동일) |
| `.gitignore` | `.env`, 학생 명단, 내부 프로필(`project-profile.json`), 초안 폴더가 Git에 올라가지 않게 차단 |
| `scripts/check_before_share.py` | API 키, 서비스 계정, `.env`, 학생 명단 파일, 브라우저 AI 직접 호출을 검사하는 Python 점검기 (외부 패키지 불필요) |
| `scripts/install_hook.sh` | Git 커밋 직전 자동 검사 훅 설치 스크립트 (`sh scripts/install_hook.sh`) |
| `templates/` | AI가 자동으로 생성·갱신하는 `project-profile.json`, `데이터흐름표.md`, `인계_종료_기록.md`, `README_앱용.md` 양식 |
| `tests/` | 가상 자료로 점검기를 검증하는 단위 테스트 (`python3 -m unittest discover -s tests`) |

### 터미널에서 직접 점검기를 돌리고 싶을 때

```sh
# 현재 폴더 전체 검사 (경고까지 엄격하게 확인하려면 --strict 추가)
python3 scripts/check_before_share.py --strict

# Git 커밋 전 자동 검사 훅 설치
sh scripts/install_hook.sh
```

- GitHub에서 **Use this template** 버튼으로 새 저장소를 만들거나 `git clone https://github.com/actafoo/teacher-dev-harness.git 내-수업-앱`으로 복제할 수도 있습니다.
- 실제 학생 명단과 비밀 키는 처음부터 프로젝트 폴더 밖에 보관하세요.

</details>
