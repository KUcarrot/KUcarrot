# 프로필 배너 관리

## 재생성

Python 3.10 이상과 Google Chrome이 설치된 환경에서 저장소 루트를 연다. 스크립트는 Playwright로 로컬 Chrome을 실행하고 Pillow로 GIF를 저장한다. 처음 사용할 때 다음 명령으로 Python 패키지를 설치한다.

```sh
python -m pip install "Pillow>=9.2" playwright
```

정적 구도를 먼저 보려면 아래 명령을 실행한다. 대학원 연구실 앞에서 멈춘 장면을 `assets/journey-banner-static.png`에 저장한다.

```sh
python scripts/build_journey.py --preview
```

전체 자산을 다시 만들 때는 다음 명령을 실행한다.

```sh
python scripts/build_journey.py
```

스크립트는 SVG, PNG, GIF를 다시 쓰고 README에서 배너의 대체 텍스트만 갱신한다. 브라우저와 시스템 글꼴에 따라 글자 폭과 파일 크기가 조금 달라질 수 있다.

## 이력과 그림 수정

`data/journey.json`의 `stops` 배열은 시간순이다. `date`, `name`, `role`은 날짜와 간판 두 줄에 대응한다. `x`는 건물과 간판의 가로 중심 좌표이며 `pause`는 도착 시각과 출발 시각을 초 단위로 나타낸다. 마지막 2초는 퇴장 후 다음 회차를 준비하는 시간이다.

한수원 입사일이 확정되면 `id`가 `khnp`인 항목에서 `date`와 `role`을 수정하고 `status`를 `planned`에서 `started`로 바꾼다. 재생성하면 파란 점선이 사라진다. README의 Experience는 최신순으로 직접 수정한다.

건물의 형태는 `scripts/build_journey.py`의 `BUILDINGS`에 연결된 함수에서 수정한다. 보행과 정지는 `build_animation`, 간판 강조는 `highlight`에서 같은 시간표를 사용한다. 최종 파일을 직접 편집하면 다음 실행 때 변경 사항이 사라진다.

## README 표시

현재 README는 `./assets/journey-banner.gif`를 표시한다. 실제 GitHub 프로필에서 SVG의 재생을 확인한 뒤 SVG로 바꾸려면 이미지 경로를 `./assets/journey-banner.svg`로 수정한다. 재생이 되지 않으면 확장자를 다시 `.gif`로 바꾼다. 정적 이미지 링크는 두 경우 모두 유지한다. 모바일에서 간판이 작으면 이 링크로 원본을 열어 확대할 수 있다.

## 로컬 검증 결과

Windows에서 Python 3.10.6, Pillow 9.2.0, Playwright 1.66.0, Chrome 158로 확인했다.

| 파일 | 크기 | 확인 결과 |
|---|---:|---|
| `journey-banner.svg` | 137,730 B | 1440 × 420, XML 파싱 성공, 외부 참조와 스크립트 없음 |
| `journey-banner-static.png` | 282,296 B | 1440 × 420, 건물과 간판 다섯 개 표시 |
| `journey-banner.gif` | 667,198 B | 1200 × 350, 24초, 174프레임, 무한 반복 |

GIF는 SVG를 80ms 간격으로 렌더링해 움직이는 동안 초당 12.5프레임을 표시한다. 같은 정지 장면은 표시 시간을 합쳤다. 다섯 곳의 정지 위치와 간판 강조, 보행 중 팔과 다리의 움직임, 시작과 끝 프레임의 일치를 확인했다.

로컬 HTML에 SVG와 GIF를 `<img>`로 삽입했다. 서로 다른 세 시점에서 SVG의 캐릭터 이동을 확인했다. 라이트 모드와 다크 모드에서 1440px, 760px, 390px 폭으로 검사했으며 가로 넘침이 없었다. 390px에서는 글씨가 작다.

별도 복사본에서 한수원 항목을 바꾸고 전체 자산을 재생성했다. 세 이미지와 README 대체 텍스트에 변경이 반영됐다. 원본 README의 연락처, 프로젝트, 논문 링크 7개와 논문 저자 표기는 그대로 유지했다. 실제 GitHub 프로필에서의 재생은 확인하지 않았다.
