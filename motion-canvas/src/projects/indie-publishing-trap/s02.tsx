import {makeScene2D} from '@motion-canvas/2d';
import {visual} from './visuals';
export default makeScene2D(function*(view){yield* visual(view,{"kind": "experience", "title": "제가 들었던 매출과 정산의 간격", "labels": ["매출", "정산금", "남은 이익"], "notes": ["소비자가 결제한 금액", "계약에 따라 받는 돈", "운영비를 쓴 뒤의 결과"], "bottom": "서로 다른 숫자를 같은 돈으로 보지 않기", "headline": "제가 들었던 매출과 정산의 간격", "duration": 32.28333333333333, "image": null, "cueTimes": [0, 20.130000000000003, 22.950000000000003, 25.790000000000006], "id": "02", "kicker": "인디게임 퍼블리싱 · 돈과 권리"});});
