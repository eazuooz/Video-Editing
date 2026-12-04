import {makeScene2D} from '@motion-canvas/2d';
import {visual} from './visuals';
export default makeScene2D(function*(view){yield* visual(view,{"kind": "risk", "title": "퍼블리셔의 회수와 개발사의 생존", "labels": ["퍼블리셔", "개발팀", "회수 순서"], "notes": ["여러 작품에 분산 가능", "한 작품에 생계 집중 가능", "추가 정산의 시작점을 결정"], "bottom": "투자금 회수 ≠ 개발팀의 생존", "headline": "퍼블리셔의 회수와 개발사의 생존", "duration": 32.45, "image": null, "cueTimes": [5.900000333333287, 7.400000333333287, 21.850041333333344, 27.430041333333385], "id": "06", "kicker": "인디게임 퍼블리싱 · 돈과 권리"});});
