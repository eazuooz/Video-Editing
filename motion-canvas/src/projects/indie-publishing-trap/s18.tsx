import {makeScene2D} from '@motion-canvas/2d';
import {visual} from './visuals';
export default makeScene2D(function*(view){yield* visual(view,{"kind": "accounting", "title": "정산표를 검증할 권리", "labels": ["매출 내역", "공제 증빙", "검증·수정"], "notes": ["국가 · 플랫폼 · 할인 · 환불", "무엇을 언제 얼마나 썼나", "열람 · 감사 · 이의 기한"], "bottom": "합계뿐 아니라 계산 근거를 받기", "headline": "정산표를 검증할 권리", "duration": 31.0, "image": null, "cueTimes": [3.2000003333335827, 5.4200003333336095, 9.400000333333628, 22.07000033333359], "id": "18", "kicker": "인디게임 퍼블리싱 · 돈과 권리"});});
