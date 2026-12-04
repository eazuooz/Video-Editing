import {makeScene2D} from '@motion-canvas/2d';
import {visual} from './visuals';
export default makeScene2D(function*(view){yield* visual(view,{"kind": "terms", "title": "먼저 받은 돈, 먼저 회수되는 돈", "labels": ["Revenue Share (RS)", "Minimum Guarantee (MG)", "Recoupment"], "notes": ["수익 배분 비율", "최소보장금 · 계약별 지급 조건", "선급금 · 합의 비용 회수"], "bottom": "지원금인지, 회수되는 선급금인지", "headline": "먼저 받은 돈, 먼저 회수되는 돈", "duration": 29.8, "image": null, "cueTimes": [1.9799996666667767, 6.01999966666674, 13.669999666666717, 19.00999966666675], "id": "07", "kicker": "인디게임 퍼블리싱 · 돈과 권리"});});
