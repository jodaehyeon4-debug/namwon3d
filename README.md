# 남원 3D 지도

남원시 전체를 실제 자료로 옮긴 초등 탐구용 3차원 지도입니다. 묶기(빌드) 없이 그대로 열리는 정적 웹앱입니다(three.js r188, WebGL2).

실행: `python3 -m http.server 8102` 뒤 `http://localhost:8102/`

## 구조
- `js/app.js` 시작·화면 반복·카메라, `js/ui.js` 화면 단추와 창
- `js/terrain.js` 땅, `js/ground.js` 다섯 계절 위성사진 조각과 논밭 조각, `js/decal.js` 길·보도·건널목·물을 여러 배율로 그려 땅에 입히기
- `js/trees.js` 숲, `js/oldtree.js` 가까이서 보는 느티나무·벚나무·큰 소나무 모형, `js/buildings.js`+`js/bworker.js` 건물(남원 97,009동, 이웃 마을 13,637채), `js/sky.js`·`js/shadow.js` 하늘과 빛
- `js/grass.js` 가까운 풀·벼, `js/clutter.js` 전봇대·전깃줄·가로등·비닐하우스
- `js/kit.js`·`js/landmarks.js` 한옥·탑·다리와 이름난 곳, `js/life.js`·`js/cars.js` 차·기차·새·비·눈
- `js/rotary.js` 로터리(회전교차로) 34곳, `js/deokgwa.js` 덕과초등학교 모형, `js/cut.js` 시설이 들어선 자리의 옛 모형 걷어 내기
- `js/tools.js` 주제 지도·짓기 실험·물길·재기, `js/geo.js` 읍면동·땅 쓰임·물 흐름 계산, `js/cards.js` 탐험 카드와 생태
- `data/` 실제 자료를 압축한 파일(.txt는 base64), `tools/` 자료를 만든 스크립트와 화면 시험 도구(`tools/ground/`는 땅 사진·논밭·지붕 색, `tools/road/`는 로터리 찾기와 모양 셈, `tools/test/`는 화면 시험)
- 좌표: x=동쪽 m, z=남쪽 m, 원점은 동경 127.378 북위 35.41

## 자료 파일
- `data/t/{계절}_{k}.webp` 6.6km 조각의 땅 사진(5m), `c_{k}.webp` 왼쪽 반은 나무 높이·오른쪽 반은 물, `f_{k}.txt` 논밭 조각(꼭짓점·계절 색·종류·이랑 방향). k = 줄×8+칸
- `data/{계절}.webp` 온 지도 땅 사진, `data/land.webp` 나무 높이·논밭·물, `data/roof.txt` 건물마다 위성사진에서 뽑은 지붕 색
- `data/rings.json` 로터리마다 가운데 섬·도는 길·건널목·들어오는 길의 모양(가운데 기준 cm). `tools/road/mkrot.py`로 만든다. 함께 든 `hide`는 새로 난 길 위에 남아 있던 옛 건물 번호
- 계절은 spring, early(모내기 철), summer, autumn, winter

## 지킬 것
- 실제 그래픽 카드는 셰이더 하나에 그림(텍스처) 16장까지만 쓴다. 고친 뒤에는 `tools/test/lim.py`로 꼭 확인한다. 이 한도를 넘거나 셰이더가 만들어지지 않으면 땅과 건물은 간단한 그림으로 바뀐다(`js/core.js`의 `spare`).

## 로터리
남원시 안의 34곳을 만들었습니다. 31곳은 길 자료(OSM)의 둥근 고리이고, 3곳은 위성사진에서 찾아 더했습니다. 큰 교차로 819곳을 해마다의 위성사진으로 비교해 빠진 곳을 찾았습니다.
- 의총로와 교룡로가 만나는 곳: 2021~22년 위성사진부터 둥근 섬이 보임
- 주생면 소지사거리: 2020년에 옮겨 심은 소나무가 있는 로터리
- 송동면 연산사거리: 2025년 위성사진에서 교차로가 바뀐 것을 확인. 완공 기사는 찾지 못함

서문로터리는 2026년 12월 말까지 고치는 중이라 바뀐 모양은 담지 않았습니다. 섬 안의 나무와 꽃은 소지사거리 소나무 말고는 어림입니다.

## 덕과초등학교
`js/deokgwa.js`에 본관, 체육관, 운동장, 주차장, 유치원과 놀이터를 치수대로 지었습니다. 본관은 1층 평면도와 사진, 주차장과 놀이터는 사진과 위성사진에서 잰 어림값입니다. 세워 둔 차와 자전거는 꾸며 넣은 것이고 사람은 넣지 않았습니다.

## 자료 출처
국토교통부 V-World(건물), 행정안전부 주민등록 인구(2026-10-31), Copernicus DEM GLO-30(© DLR/Airbus), Copernicus Sentinel-2(2017~2026년 사진 91장), ESA WorldCover, Meta/WRI 나무 높이, © OpenStreetMap contributors, Overture Maps. 글꼴 Pretendard(SIL OFL 1.1), 아이콘 Lucide(ISC), three.js(MIT).

`data/vinyl.json`의 비닐하우스와 `data/t/f_*.txt`의 논밭 조각(120,622개)은 위성사진에서 찾아낸 추정이고, 지붕 색은 위성사진(10m)에서 뽑은 어림값입니다. 읍면동 경계와 시설을 지었을 때의 영향 값은 교육용 추정입니다.
