# project-profile.json 작성 안내

앱 최상위에 둔 파일 하나를 계속 고칩니다. 실제 학생 정보나 비밀값은 쓰지 않습니다. 예를 들어 수집 항목에는 답안 내용 대신 `["참여 코드", "답안"]`처럼 항목 이름만 적습니다.

- 글은 큰따옴표 안에, 날짜는 `"YYYY-MM-DD"` 형식으로 씁니다. JSON 안에는 주석을 넣지 않습니다.
- 예·아니요는 따옴표 없이 `true`·`false`로 씁니다. 아직 모르면 `null` 또는 기존의 `"[확인 필요]"`를 남깁니다.
- 목록은 대괄호로 묶습니다. 해당 사항이 없다고 확인했을 때만 `[]`를 씁니다. 제3자 제공 여부는 아래처럼 별도 표시합니다.

## 누가 무엇을 하나요?

| 묶음 | 적을 내용 |
|---|---|
| `school` | 학교명 `name`, 담당 부서 `department`, 공용 연락처 `contact`, 학교가 공개하는 개인정보 보호책임자 정보 `privacy_officer` |
| `app` | 앱 이름 `name`, 유형 `type`(`"webapp"` 웹앱 · `"desktop"` 설치형 프로그램 · `"extension"` 크롬 등 브라우저 확장 · `"script"` Apps Script/자동화), 활동 목적 `purpose`, 토큰 없는 공개·배포 주소 `url`, 시행일 `effective_date`, 변경 안내 방법 `notice` |
| `app.login` | 로그인 없이 사용하면 `"none"`, 참여 코드가 있으면 `"code"`, 계정으로 들어가면 `"account"`입니다. 계정 방식이면 가입 방법 `signup`과 탈퇴 방법 `withdrawal`도 적습니다. |
| `audience` | 학년·사용자 `users`, 정규 교과 사용 여부 `regular_curriculum`, 만 14세 미만 포함 여부 `under_14`, 한 학급·학교 전체 등 사용 범위 `scope` |

## 무엇을 언제까지 남기나요?

`data`에 입력합니다. 접속 기록과 자동 백업까지 확인하세요.

| 항목 | 작성 방법 |
|---|---|
| 수집 | 개인정보 처리 여부 `personal_data`, 수집 목록 `collected`, 받지 않는 항목 `not_collected`를 구분합니다. 개인정보를 받지 않고 수집 항목도 없으면 `false`와 `[]`를 함께 씁니다. |
| 보관 | 저장 위치 `storage_location`, 서버 국가 `server_country`, 해외 서버 사용 여부 `foreign_server`, 보유기간 `retention_period`, 처리·보유 근거 `basis`를 적습니다. |
| 관리 | 파기 시점과 방법 `deletion_method`, 접근 제한 등 보호 조치 `security`, 열람·정정·삭제 요청 절차 `rights`를 적습니다. |
| 국외 이전 | 이전 근거는 `transfer_basis`에 적습니다. 외국 서버나 AI를 이용해도 이전이 없다고 확인했다면 그 이유를 `no_transfer_reason`에 적습니다. |

## 외부 서비스로 무엇이 나가나요?

`external_services`에서 중괄호 한 묶음이 서비스 한 곳입니다. 여러 곳이면 쉼표로 구분해 늘립니다. 외부 서비스가 전혀 없으면 `[]`로 바꿉니다.

- 서비스 이름 `name`, 맡긴 일 `task`, 처리 위탁 여부 `is_processor`, 서버 국가 `server_country`, 전송 항목 `items`를 확인합니다.
- 국외 이전 여부 `overseas_transfer`를 따로 확인합니다. 이전한다면 받는 곳 `recipient`, 연락처 `contact`, 시기와 방법 `transfer_time_method`, 보유기간 `retention_period`, 거부 방법 `refusal_method`과 불이익 `refusal_consequence`을 적습니다.
- `ai`에는 API 사용 여부 `uses_api`, 서비스명 `service`, 보내는 항목 `items`, 이용 연령 조건 `age_limit`, 약관 확인일 `age_checked_date`를 적습니다. 외부 AI라면 위 목록에도 포함합니다.

### 제3자 제공 여부

제공하지 않는다고 확인하면 `"third_party_provided": false`와 `"third_parties": []`를 함께 씁니다. 미확인 상태에서는 첫 값을 `null`로 둡니다. 제공한다면 `true`로 바꾸고 아래 항목을 받는 곳마다 채웁니다.

```json
{
  "third_party_provided": true,
  "third_parties": [
    {
      "recipient": "받는 곳",
      "items": ["제공 항목"],
      "purpose": "이용 목적",
      "retention": "보유기간",
      "refusal": "거부 방법",
      "impact": "거부 시 불이익"
    }
  ]
}
```

## 학교에서 무엇을 확인했나요?

`school_review`에 학교운영위원회 심의 계획 `committee_plan`, 에듀집 등록 계획 `eduzip_plan`, 확인일 `checked_date`, 근거 자료 위치 `evidence`를 적습니다. 법정대리인 동의 절차 `guardian_consent`, 동의 거부 시 영향 `refusal_consequence`, 대신 할 활동 `alternative`도 구분합니다.

작성 후 앱 최상위에서 `python3 -m json.tool project-profile.json > /dev/null`로 문법을 확인할 수 있습니다(macOS·Linux). 문법 검사는 내용의 정확성이나 학교 절차 완료 여부를 판단하지 않습니다.
