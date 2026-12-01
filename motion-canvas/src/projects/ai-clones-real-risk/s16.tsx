import {makeScene2D} from '@motion-canvas/2d';
import {visual} from './visuals';
export default makeScene2D(function*(view){yield* visual(view,{"kind": "recap", "headline": "세 가지를 기억하기", "duration": 10.1, "image": null, "labels": ["경험 완성", "선택해서 공개", "파일 · 기록 관리"], "notes": ["플레이어가 좋아할 이유", "보여 줄 가치가 있는 장면", "필요한 자료만 배포"], "cueTimes": [0, 1.5800003333333508, 3.240000333333319, 5.700000333333241], "kicker": "AI 시대의 게임 개발 · 개념 해설"});});
