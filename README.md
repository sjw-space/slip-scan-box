# 전표 스캔 박스

농장 사무실에 두고 쓰는 전표 스캔 상자입니다. 전표를 아무 칸에나 꽂으면(4장까지) 스스로 시작해 한 장씩 내려와 촬영되고, 끝난 전표는 상자 안에 보관됩니다. 찍은 사진은 Wi-Fi로 농장 관리 시스템 [green-house](https://github.com/sjw-space/green-house)에 보내고, 내용은 green-house가 읽습니다.

![전표 스캔 박스 목업](mockup/1-overview.png)

## 지금 상태 (2026-12-26)

| 항목 | 상태 |
|---|---|
| USB로 사진 한 장 찍기, PC 화면으로 미리보기 | 동작함 |
| 상자 구조, 3D 목업, 폼보드 도안, 배선도 | 완성. 실물은 아직 만들지 않음 |
| 서보 시험 프로그램 | 컴파일과 모의 시험만 통과. 실제 서보로는 시험 전 |
| 촬영과 서보를 합친 자동 동작 | 시작 전 |
| Wi-Fi로 green-house에 사진 보내기 | 방식을 정함. 만들기 전 |

이어서 할 일은 [진행 상황](docs/status.md)에 있습니다.

## 문서

| 목적 | 문서 |
|---|---|
| 상자가 움직이는 방법, 치수, 그렇게 정한 이유 | [구조](docs/design.md) |
| 부품, 핀 번호, 배선 | [부품과 배선](docs/hardware.md) |
| 사진을 green-house로 보내는 방법 | [green-house 연동](docs/integration.md) |
| 한 일과 다음 할 일 | [진행 상황](docs/status.md) |
| 브랜치, 커밋, 올리면 안 되는 것 | [AGENTS.md](AGENTS.md) |

## 저장소 구성

```text
src/, platformio.ini   카메라 보드 프로그램 (사진 촬영)
scanner.pyw/.html      PC에서 미리보고 찍는 화면
usb_photo.py           USB로 사진 한 장 받기 (USB-Photo.cmd로 실행)
join.py                보드에 Wi-Fi 비밀번호 저장
motor-test/            서보·빛 센서·조명 시험 프로그램 (별도 PlatformIO 프로젝트)
mockup/                3D 목업(index.html), 그림, 폼보드 도안 PDF
mockup/tools/          도안 생성, 부품이 서로 닿는지 검사
docs/                  문서
```

## 실행

VS Code와 PlatformIO 확장이 필요합니다.

1. `src/wifi_local.example.h`를 `src/wifi_local.h`로 복사하고 Wi-Fi 이름을 적습니다.
2. 보드의 OTG 포트를 PC에 연결하고 PlatformIO에서 `otg` 환경으로 Upload 합니다.
3. `USB-Photo.cmd`를 실행하면 사진 한 장이 `photos/`에 저장됩니다. `scanner.pyw`는 미리보기 화면을 엽니다.
4. Wi-Fi로도 쓰려면 TTL 포트를 연결하고 `join.py`로 비밀번호를 저장합니다.

`scanner.pyw`, `usb_photo.py`, `join.py`는 `pyserial`이 필요합니다. PlatformIO에 들어 있는 Python으로 실행하면 따로 설치하지 않아도 됩니다. 이 파일들에는 지금 쓰는 보드의 일련번호와 포트(`COM6`)가 적혀 있어서 다른 보드에서는 고쳐야 합니다.

3D 목업은 `mockup/index.html`을 브라우저로 열면 됩니다. 인터넷 연결이 필요합니다.
