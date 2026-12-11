# 미디어 보관·선택 Git 전달

현재 운영은 [통합 제작 규칙](VIDEO_WORKFLOW.md)을 따른다. 미디어를 보존하면서 승인된 제작 설계·대본·자막·코드·근거만 전달한다.

- 영상·내레이션·게임소리·BGM·압축/분할/LFS 미디어와 다운로드 원본info/연구 전체자막은 Git에 추가하지 않는다. 로컬 원본은 삭제하지 않는다.
- 새 JPG/PNG/WebP/GIF/BMP/TIFF는 기본 local-only. 추출프레임/연락판/렌더시퀀스/자막오버레이/반복QA 이미지는 생성경로·PTS·검수결과·SHA만 기록한다.
- Unity는2D/3D 모두 프로젝트별 `Assets`의 씬·프리팹·스크립트·셰이더·애니메이션·스프라이트 import 설정과 대응 `.meta`, `Packages/manifest.json`·`packages-lock.json`, `ProjectSettings`를 보존한다. 새 프로젝트 `unity/VideoEditing/.gitignore`는 그 프로젝트의 Library/Temp/Obj/Logs/UserSettings·IDE 생성물·빌드·캡처를 제외하며 기존 `unity/` 프로젝트는 그대로 둔다. Unreal `unreal/VideoEditing`(UE5.8)은 `Content`(.uasset/.umap)·`Config`·`.uproject`를 보존하고 프로젝트 `.gitignore`로 `Binaries/DerivedDataCache/Intermediate/Saved`·IDE 생성물·로컬 렌더 출력을 제외한다. 영상·음성·압축·이미지에는 같은 저장 규칙이 적용된다. 영상·음성·압축·이미지에는 같은 저장 규칙이 적용되므로 `Assets` 전체를 이미지 예외로 풀거나 `.meta`를 일괄 제외하지 않는다. Unity 원본 자산의 권리/필수 이미지 등록·외부 미디어 보관도 동일 기준이다.
- 원본 로고/회원/씬 필수자산, 전달 썸네일, 최소 게시/권리증거만 직접 필요성을 검토해 `shared/git-essential-images.json`의 exactpath/purpose/reason/reviewedAt/SHA256과 파일별 ignore 예외를 추가한다. 폴더 예외·force-add 금지. 기존 모든 이미지가 필수라는 뜻은 아니다.
- 규칙·대본·자산·씬을 포함한 의미 있는 승인 작업 단위가 끝날 때 관련 검수 후 명시 경로만 선택해 일반 commit/push한다. 영상 최종 완성까지 미루지 않되 변경 없는 빈 커밋이나 매 도구 호출마다의 커밋은 만들지 않는다. 공유checkout에서는 실제HEAD에서 임시index를 만들고 최종 staged blob·경로와 외부index bytes/entries를 대조한다. 다른 작업의 staged/working파일을 변경·혼합하지 않는다. 커밋이 성공하면 이번 작업이 소유한 경로만 커밋 트리와 index를 동기화해 역방향 staged 변경이 남지 않게 하고, 그 밖의 index 항목은 이전과 같은지 대조한다. 원래 index bytes는 복구 가능한 임시 백업으로 보존한다. force-push/이력 재작성/변경 폐기 금지.
- `node scripts/media-policy.cjs`와 `node scripts/build-rebuild-manifests.cjs <slug> --check` 등 변경 범위의 필수 검사를 실행한다. 전체 index lock/다른 미완료 프로젝트 실패를 무시해 전체통과라 하지 않는다. 명령·범위·한계를 기록하고 자신의 manifest만 수정한다.
- 실제 commit/push/remote SHA를 확인해 증거를 남긴다. 미래 자신의 SHA를 예상해 문서에 쓰지 않는다. 같은 완료 전달을 매 턴 다시커밋/푸시하거나 증거의 증거를 무한히 커밋하지 않는다.

<!-- D-DRIVE-PRODUCTION-STORAGE-20261205-START -->
## 새 제작 파일은 D드라이브에 저장

2026-12-05 사용자 지시 `d-drive-production-storage-v1`. 새 영상·음성·Unity/Unreal 촬영·중간 렌더·검수본·완성본·작업 임시 파일의 기본 위치는 **`D:/YamyamProduction/<project>/<version>/`**다. `work`, `captures`, `audio`, `review`, `output`, `temp`로 구분하며 실제 선택한 프로젝트/버전만 생성한다. 설정 원본은 `shared/production-storage.json`이고 `node scripts/production-storage.cjs --project <slug> <version>`으로 경로를 얻는다. 이미 D드라이브 저장소 안에 지정한 `D:/Github/VideoEditing/output` 또는 프로젝트별 로컬 출력도 유지할 수 있다.

- 미디어를 쓰는 작업을 시작하기 전에 계획된 출력·캐시·촬영·믹스·검수/전달·해당 작업의 임시 경로를 확인한다. `node scripts/production-storage.cjs <output-path> ...`는 절대 D 경로를 검사하며 C/상대/네트워크 경로와 다른 드라이브로 연결된 경로를 거부한다. 공용 `collect-video-output.cjs`도 output/staging/archive를 만들기 전에 같은 검사를 수행한다.
- 외부 도구의 작업 임시 위치는 지원되는 옵션 또는 해당 자식 프로세스의 TEMP/TMP로 D의 해당 작업 `temp`를 지정한다. Windows 전체 TEMP·사용자 Videos 폴더·다른 앱의 설정은 바꾸지 않는다. D 공간이나 권한이 부족하면 C로 자동 전환하지 않고 원인을 기록한다.
- 기존 C 경로의 원본·승인 음성·프로젝트·동결 실행기 입력은 읽기용으로 보존한다. 기존 작업을 수정해 재개할 때는 새 출력 버전을 D에 지정하고 영향받는 경로 검증을 한다. 과거 영수증의 경로/해시를 새 위치인 것처럼 바꾸거나 전체 문자열 치환으로 오래된 작업을 다시 실행하지 않는다. 실제 이동이 필요하면 별도 파일별 경로·해시 대응과 현재 참조를 확인한다.
- 2026-12-05의 **이번 C드라이브 정리**는 업로드된 로컬 영상 삭제를 명시했으므로, 실제 업로드 ID·완료 기록·원본 SHA256이 연결되는 완성 영상과 동일 사본, 해당 완료 편의 생성된 영상 중간물을 정리할 수 있다. 업로드 완료된 예약/비공개본도 포함한다. 아직 미업로드인 편·진행 중인 수정본·다른 작업이 사용하는 파일·원본 게임 자료/녹음·공용 에셋·대본·자막·프로젝트·썸네일·출처 기록은 보존한다. 파일별 경로·크기·해시·소유 편·업로드 근거·삭제 결과를 남기고, 삭제 직전 C의 지정 루트 내부인지와 링크/정션·내용 변경·사용 중 여부를 확인한다. 폴더 전체를 재귀 삭제하지 않는다.

이번 정리의 실제 결과는 [기록](../shared/publishing/c-videos-cleanup-20261205.json)에 연결한다. 온라인 영상·예약·클라우드 자료는 변경하지 않는다. 이번 허가는 미업로드 자료의 삭제나 예약/비공개본에 대한 상시 자동 정리 확대가 아니며, 기존 공개 후 정리 규칙은 별도로 유지한다.
### 새 작업의 임시파일·캐시 실행 설정 (2026-12-11 보강)

- 경로에 `cache`를 추가한다. 새 작업은 `scripts/Invoke-ProductionJob.ps1 -Project <slug> -Version <version> -Command <실행파일> -ArgumentList <인자배열>`로 시작한다. 또는 `productionJobSettings()`가 반환하는 경로를 D드라이브에 생성·검증하고 `environment`를 **자식 프로세스에만** 전달한다. 현재 자원/소유권 검사와 승인된 실행 인자는 그대로 유지한다. 이 실행기는 자원 검사나 제작 허가를 대신하지 않는다.
- `TEMP`, `TMP`, `TMPDIR`는 해당 버전의 `temp`, Python 바이트코드·Matplotlib·Numba·CUDA·TorchInductor·pip·npm 및 Unity Package Manager·Unreal DDC/Zen 캐시는 해당 버전의 `cache`를 사용한다. 경로가 실제 D인지 링크 대상까지 검사하며 실패하면 실행하지 않는다. 부모 환경은 실행 후 복구한다. `scripts/render-manim.ps1`, `scripts/render-motion-canvas.ps1`도 이 실행기를 사용한다. 직접 npm/Python/ffmpeg/엔진을 실행하는 별도 제작 어댑터에도 이 환경을 명시적으로 전달해야 한다.
- Unity를 새로 직접 시작할 때 `-Engine Unity`를 지정하면 세션용 `-giCustomCacheLocation`이 D 경로로 추가된다. 기존 Hub/Editor에 붙는 방식은 새 환경 적용으로 간주하지 않는다. 프로젝트의 `Library/Temp/Logs`는 기존 D 프로젝트 위치를 유지하며, 로그/촬영 경로도 D로 지정한다. 실행 중인 Editor·Zen서버는 종료·재시작·경로 변경하지 않는다. 새 엔진 로그에서 실제 채택한 캐시 경로를 확인하고 기존 서버가 C를 사용 중이면 그 서버를 건드리지 않고 새 작업을 기다린다.
- 원본·공용 에셋·모델 다운로드 위치를 바꿀 수 있는 `USERPROFILE`, `APPDATA`, `LOCALAPPDATA`, `XDG_CACHE_HOME`, `HF_HOME`, `TORCH_HOME`은 일괄 변경하지 않는다. 승인된 모델은 기존 명시 경로로 읽는다. 다운로드 도구의 임시/캐시 옵션, 편집 앱의 scratch/media cache처럼 위 환경을 따르지 않는 출력은 **새 작업별 설정**으로 D에 지정하고 실제 위치를 확인한다. 환경변수 설정만으로 모든 앱의 캐시 이전이 완료됐다고 기록하지 않는다.
- 이번 변경은 앞으로 시작할 작업에만 적용한다. 진행 중인 영상·미업로드본·기존 C/D 파일·원본 자료·에셋·기존 캐시는 이동하거나 삭제하지 않는다. 자동 정리, Windows 전역 TEMP 변경, 기존 작업 재렌더를 추가하지 않는다.

지원 옵션 근거: [Unity Package Manager 캐시](https://docs.unity3d.com/6000.0/Documentation/Manual/upm-config-cache.html), [Unity 세션 GI 캐시 인자](https://docs.unity3d.com/6000.0/Documentation/Manual/EditorCommandLineArguments.html), [Unreal DDC/Zen 경로](https://dev.epicgames.com/documentation/ko-kr/unreal-engine/using-zen-storage-server-as-cooked-output-store-for-unreal-engine). 실제 엔진 버전의 적용 로그를 검수 원장에 남긴다.

<!-- D-DRIVE-PRODUCTION-STORAGE-20261205-END -->

## 재현과 외부 보관

`projects/<slug>/rebuild.json`은 현재 설정·대본·편집·원본위치/컷·타이밍·믹스·자막해시·렌더 소스의 재현 목록이다. `projects/rebuild-index.json`은 공유 전체 목록이며 동시 작업 중 함부로 재작성하지 않는다. record 수는 최종 컷 수가 아닐 수 있고 supporting 항목은 역사 자료다. 현재 매니페스트가 고른 입력부터 읽는다.

`node scripts/collect-video-output.cjs <slug>`로 clean/captioned/KO/EN과 output index를 수집한다. 출력폴더는 Git 제외, 준비된 중간파일을 납품본에 섞지 않는다. 원본을 이동/삭제하지 않고 납품해시와 실제 미완료 항목을 유지한다.

다른 컴퓨터에서는 외부에 보관된 미디어·목소리 레퍼런스·회원 원본을 실제 경로와 해시로 복원한 뒤 현재 제작 실행기를 사용한다. JSON만으로 소실된 미디어를 복원할 수 없고 TTS 재합성도 동일바이트/길이를 보장하지 않는다. 별도로 요청된 백업·복원 확인이 미완료인 경우에만 pending으로 기록하며, Google Drive 백업은 제작·검수 완료 조건이 아니다. 과거 `shared/media-archives/**/manifest.json`과 restore 도구는 실제 외부 조각이 있을 때만 사용한다.

2026-09-29의 미디어 이력 제거는 완료/과거 작업 기록이며 새 자동 이력 재작성 명령이 아니다. 과거 원문은 [보관본](history/video-policy-before-20261013-consolidation/docs/MEDIA_STORAGE.md)에 있다.

2026-10-25 사용자 요청의 로컬 공간 정리: 업로드 완료가 실제 YouTube ID와 업로드 영수증·동일 SHA256으로 확인된 로컬 완성 영상은 명시된 정리 범위에서 삭제할 수 있다. 먼저 필요한 썸네일 프레임과 현재 작업의 입력 의존성을 확인하고, 경로·크기·해시·플랫폼 ID·삭제 결과를 기록한다. 대본·자막·씬·프로젝트·원본 게임 자료·오디오·썸네일 및 미업로드/수정 중인 버전은 보존한다. 이 요청은 YouTube/Drive 영상 삭제나 이후 자동 삭제 정책의 허가가 아니다.
