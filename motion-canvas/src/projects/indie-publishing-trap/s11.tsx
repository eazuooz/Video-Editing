import {makeScene2D} from '@motion-canvas/2d';
import {visual} from './visuals';
export default makeScene2D(function*(view){yield* visual(view,{"kind": "cost-control", "title": "비용을 결정하는 사람과 부담하는 사람", "labels": ["매출 고정", "회수비 +1억", "추가 정산 −0.5억"], "notes": ["다른 조건 동일", "분배 전 공제 증가", "1.5억 → 1억"], "bottom": "비용 항목 · 한도 · 사전 승인", "headline": "비용을 결정하는 사람과 부담하는 사람", "duration": 33.083333333333336, "image": null, "cueTimes": [0, 3.440000333333592, 7.36000033333355, 14.61004133333356], "id": "11", "kicker": "정산 구조 설명을 위해 설정한 가상 계약과 팀"});});
