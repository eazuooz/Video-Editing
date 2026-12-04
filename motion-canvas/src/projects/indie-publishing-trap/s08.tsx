import {makeScene2D} from '@motion-canvas/2d';
import {visual} from './visuals';
export default makeScene2D(function*(view){yield* visual(view,{"kind": "waterfall-a", "title": "매출 10억 원부터 따라가 보기", "labels": ["총결제 10억", "환불·거래세 −1억", "플랫폼 −2.7억"], "notes": ["가상 계약 · 원화", "계산 기준 9억", "30% 가정"], "bottom": "플랫폼 정산 후 6.3억 원", "headline": "매출 10억 원부터 따라가 보기", "duration": 34.35, "image": null, "cueTimes": [3.719999666666786, 5.639999666666858, 9.879999666666754, 30.550041666666836], "id": "08", "kicker": "정산 구조 설명을 위해 설정한 가상 계약과 팀"});});
