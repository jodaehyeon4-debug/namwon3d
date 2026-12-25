# 남원 3D 지도

남원시 전체를 실제 자료로 옮긴 초등 탐구용 3차원 지도입니다. 묶기(빌드) 없이 그대로 열리는 정적 웹앱입니다(three.js r188, WebGL2).

실행: `python3 -m http.server 8102` 뒤 `http://localhost:8102/`

## 구조
- `js/app.js` 시작·화면 반복·카메라, `js/ui.js` 화면 단추와 창
- `js/terrain.js` 땅, `js/decal.js` 길·논밭·물, `js/trees.js` 숲, `js/buildings.js`+`js/bworker.js` 건물 97,009동, `js/sky.js`·`js/shadow.js` 하늘과 빛
- `js/grass.js` 가까운 풀·벼, `js/clutter.js` 전봇대·전깃줄·가로등·비닐하우스
- `js/kit.js`·`js/landmarks.js` 한옥·탑·다리와 이름난 곳, `js/life.js` 차·기차·새·비·눈
- `js/tools.js` 주제 지도·짓기 실험·물길·재기, `js/geo.js` 읍면동·땅 쓰임·물 흐름 계산, `js/cards.js` 탐험 카드와 생태
- `data/` 실제 자료를 압축한 파일(.txt는 base64), `tools/` 자료를 만든 스크립트와 화면 시험 도구
- 좌표: x=동쪽 m, z=남쪽 m, 원점은 동경 127.378 북위 35.41

## 자료 출처
국토교통부 V-World(건물), 행정안전부 주민등록 인구(2026-10-31), Copernicus DEM GLO-30(© DLR/Airbus), Copernicus Sentinel-2, ESA WorldCover, Meta/WRI 나무 높이, © OpenStreetMap contributors, Overture Maps. 글꼴 Pretendard(SIL OFL 1.1), 아이콘 Lucide(ISC), three.js(MIT).

`data/vinyl.json`의 비닐하우스는 위성사진에서 `tools/vin.py`로 찾아낸 추정 자리입니다. 읍면동 경계와 시설을 지었을 때의 영향 값은 교육용 추정입니다.
