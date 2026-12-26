# 저장소 관리

여러 저장소에 걸친 규칙은 [GMS](https://github.com/sjw-space/GMS)의 `AGENTS.md`를 따른다. 이 문서는 이 저장소에만 해당하는 내용을 다룬다.

## Git

- 작업은 `feature/*`, `fix/*`, `docs/*`, `chore/*` 브랜치에서 하고 `main`으로 PR을 올린다.
- 커밋 메시지와 PR 제목은 `type: 한국어 요약` 형식이다. type은 `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`를 쓴다.
- PR은 merge commit으로 머지한다. PR 본문은 `.github/pull_request_template.md` 항목을 채운다.

## 올리지 않는 것

- 실제 전표 사진. 거래처와 금액이 보인다. `*.jpg`는 모두 git에서 제외한다.
- Wi-Fi 이름과 비밀번호. 이름은 `src/wifi_local.h`(git 제외), 비밀번호는 보드 안에만 둔다.
- 보드 원본 백업(`*.bin`)과 로그. 저장된 Wi-Fi 정보가 들어 있을 수 있다.
- 내부 IP, 호스트 이름, 운영 도메인. 필요하면 GMS 문서를 가리킨다.

## 설계를 바꿀 때 지킬 것

- 한 번에 4장, 한 칸에 한 장. 두 장이 겹쳐 내려오면 안 된다.
- 시작 버튼은 없다. 아무 칸에나 꽂으면 스스로 시작하고, 한 번에 한 칸만 열린다.
- 찍은 전표는 상자 안에 보관한다. 실패한 전표는 팔 위에 남겨 앞문으로 꺼낸다.
- 모터(서보)는 최대 3개. 손으로 자르는 부품은 3 mm쯤 틀려도 동작해야 한다.
- 전원은 어댑터 하나. 조명은 찍을 때만 켠다.
- 위치 센서는 따로 쓰지 않는다. 각도는 서보가 스스로 맞춘다. 빛 센서는 전표가 있는지만 본다.

치수나 배선을 바꾸면 목업(`mockup/index.html`), 도안(`mockup/tools/template.py`와 PDF), `docs/`를 같은 작업에서 함께 고친다. 핀을 바꾸면 `motor-test/src/main.cpp`도 고친다.

## 검증

- 보드 프로그램: `pio run -e otg`, `motor-test`는 그 폴더에서 `pio run`.
- 목업: `python mockup/tools/collision.py`로 검사 페이지를 만들고 구간별로 연다. CPU를 많이 쓰므로 PC를 쓰는 사람에게 먼저 묻고, 한 번에 한 구간만 연다.
- 실제 보드와 서보로 확인하지 못한 것은 작업 결과에 적는다.
