import {makeScene2D} from '@motion-canvas/2d';
import {visual} from './visuals';
export default makeScene2D(function*(view){yield* visual(view,{"kind": "risk", "title": "퍼블리셔의 회수와 개발사의 생존", "labels": ["퍼블리셔", "개발팀", "회수 순서"], "notes": ["여러 작품에 분산 가능", "한 작품에 생계 집중 가능", "추가 정산의 시작점을 결정"], "bottom": "투자금 회수 ≠ 개발팀의 생존", "headline": "퍼블리셔의 회수와 개발사의 생존", "duration": 31.8, "image": null, "cueTimes": [4.5399999999999405, 6.359999999999934, 21.209999999999958, 26.789999999999942], "id": "06", "kicker": "인디게임 퍼블리싱 · 돈과 권리"});});
