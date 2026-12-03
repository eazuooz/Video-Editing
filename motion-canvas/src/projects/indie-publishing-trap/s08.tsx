import {makeScene2D} from '@motion-canvas/2d';
import {visual} from './visuals';
export default makeScene2D(function*(view){yield* visual(view,{"kind": "waterfall-a", "title": "매출 10억 원부터 따라가 보기", "labels": ["총결제 10억", "환불·거래세 −1억", "플랫폼 −2.7억"], "notes": ["가상 계약 · 원화", "계산 기준 9억", "30% 가정"], "bottom": "플랫폼 정산 후 6.3억 원", "headline": "매출 10억 원부터 따라가 보기", "duration": 31.950000000000003, "image": null, "cueTimes": [3.719999666666786, 5.6399996666667445, 9.879999666666754, 24.410041666666736], "id": "08", "kicker": "가상 계약 예시 · 특정 회사의 조건이 아닙니다"});});
