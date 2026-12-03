import {makeScene2D} from '@motion-canvas/2d';
import {visual} from './visuals';
export default makeScene2D(function*(view){yield* visual(view,{"kind": "cost-control", "title": "비용을 결정하는 사람과 부담하는 사람", "labels": ["매출 고정", "회수비 +1억", "추가 정산 −0.5억"], "notes": ["다른 조건 동일", "분배 전 공제 증가", "1.5억 → 1억"], "bottom": "비용 항목 · 한도 · 사전 승인", "headline": "비용을 결정하는 사람과 부담하는 사람", "duration": 30.51666666666667, "image": null, "cueTimes": [0, 3.4400003333333076, 7.360000333333266, 20.13004133333326], "id": "11", "kicker": "가상 계약 예시 · 특정 회사의 조건이 아닙니다"});});
