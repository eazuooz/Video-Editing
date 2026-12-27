from art import *
import sys,re,html,shutil
def cover():
    scene=lake(1.2,0)
    # Draw a widescreen cover straight from the explanatory scene.
    im=blank()
    box(im,scene.crop((0,21,230,236)),700,-18,1220,1150)
    left=Image.new('RGB',(264,1080),ink)
    fade=Image.fromarray(np.tile(np.linspace(255,0,264,dtype=np.uint8),(1080,1)))
    im.paste(left,(689,0),fade)
    txt(im,103,244,'PIXELCORE',52,mint,'code',anchor='l')
    txt(im,93,410,'이 도트 게임,',123,white,'Black','l',870,4)
    txt(im,93,600,'AI가 그렸다?',136,gold,'Black','l',900,4)
    txt(im,106,794,'등불 하나만 옮겨 봤습니다',50,white,'Bold','l',875,3)
    arrow(im,(931,885),(1040,944),mint,12)
    im.save(O/'cover.jpg',quality=96,subsampling=0)
    im.resize((575,324),Image.Resampling.LANCZOS).save(Q/'cover.jpg',quality=96)
def timestamp(f):return '%02d:%02d'%(f//3600,f//60%60)
chapters=[('intro','등불 하나만 옮길 수 있을까?'),('a07','비행선과 시계탑에서 볼 것'),('b01','픽셀코어와 레이어의 순서'),('c01','빛을 가로로 잘라 물결 만들기'),('d01','같은 한 칸의 밝기 비교'),('e01','픽셀코어 실행과 조명 분석'),('f01','Emberwick의 발판과 덩굴 공격'),('g01','설치 명령과 첫 요청문'),('g08','따로 움직일 것과 함께 움직일 것')]
summary='달이 뜬 호수에 배 한 척을 띄웠습니다. 배의 등불만 반대편으로 옮기면, 물에 비치던 빛은 어떻게 될까요?'
wiki='https://www.yamyamcoding.com/4430b1ff-a61e-81cb-8537-de6d144f027f'
def metadata():
    timeline=load(H/'timeline.json')
    cues={r['key']:r for r in timeline['cues']}
    starts={'intro':0,**{k:c['first'] for k,c in cues.items()}}
    title=load(H/'script.json')['title']
    clips=load(H/'sources.json')
    evidence=[]
    for k,ids in clips['sourceCues'].items():
        for s in ids:
            i,a,b,box,tag=shots[s]
            evidence.append(dict(cue=k,clip=i,inSeconds=a,outSeconds=b,crop=box,subject=tag,first=cues[k]['first'],stop=cues[k]['stop']))
    assert {a['clip'] for a in evidence}==set(range(1,8))
    save(H/'cuts.json',evidence)
    save(H/'chapter-list.json',[dict(frame=starts[k],key=k,title=name) for k,name in chapters])
    listing='\n'.join(timestamp(starts[k])+' '+name for k,name in chapters)
    folder=P/'publishing';folder.mkdir(exist_ok=True)
    sources="""자료와 음악
소개 영상 편집 · 트렌드 딸깍 @trenddalkak.ai
https://www.instagram.com/trenddalkak.ai/
Pixelcore · Shikhar
https://github.com/xikhar/pixelcore
픽셀코어 소개 https://x.com/xikhar/status/2128659387103445054
풍경 시연 https://x.com/xikhar/status/2129450532016435412
Pixelcore 예제 · chime, tipping, pressing 직접 실행
MIT License © 2026 Shikhar
https://github.com/xikhar/pixelcore/blob/main/LICENSE
게임 사례 · Emberwick, Shikhar
https://xikhar.github.io/emberwick-demo/
https://x.com/xikhar/status/2127443467651747840
호수와 조명, 점프 및 충돌 설명 화면 · 얌얌코딩 자체 제작
음악 · Nimbus — Eveningland, YouTube 오디오 보관함
https://www.youtube.com/watch?v=ZOc84gXN-lg"""
    desc=summary+'\n\n'+"""픽셀코어가 코딩 에이전트의 작업을 어떻게 돕는지 알아봅니다. 직접 구현한 호수에서 빛이 수면을 따라 움직이는 원리를 살펴보고, 픽셀코어에 포함된 예제를 실행해 바탕색과 깊이, 조명 화면을 비교합니다. Emberwick은 게임에서 빛이 하는 역할을 살펴보기 위해 함께 본 별도 사례입니다.

따라 해 보기
프로젝트 폴더에서 npx skills add xikhar/pixelcore

요청문 예시
달이 뜬 호수에 작은 배를 띄워 줘. 방향키로 등불만 옮기고, 스페이스 키로 물결을 멈춰도 반사광이 등불을 따라오게 해 줘.

얌얌위키에서 반사광 원리 읽기
"""+wiki+'\n\n'+listing+'\n\n#게임개발 #픽셀아트 #Pixelcore\n\n'+sources+'\n'
    (folder/'description.ko.txt').write_text(desc,encoding='utf-8')
    (O/'description.txt').write_text(desc,encoding='utf-8')
    (folder/'description.en.txt').write_text("""Can you move just one lamp in an AI-assisted pixel scene? Follow its reflection across a lake, compare base color, depth and lighting in three Pixelcore examples, and see how light can help players read a jump or an enemy attack. Emberwick is a separate game example.

Try it in a project folder with npx skills add xikhar/pixelcore
Illustrated walkthrough in Korean
"""+wiki+'\n\n'+sources+'\n',encoding='utf-8')
    titlefile='# '+title+'\n\n'+summary+'\n\n'
    outline=dict(chapters)
    for k,c in cues.items():
        if k in outline:titlefile+='\n## '+timestamp(starts[k])+'　'+outline[k]+'\n\n'
        titlefile+=c['ko']+'\n\n'
    titlefile=titlefile.rstrip()+'\n'
    (H/'screenplay.ko.md').write_text(titlefile,'utf8')
    (O/'script.txt').write_text(titlefile.replace('#','').lstrip(),'utf8')
    shutil.copyfile(H/'Pixelcore-LICENSE.txt',O/'Pixelcore-LICENSE.txt')
    htmlpage=(H/'review.html').read_text('utf-8')
    links=''.join(f'<button data-f="{starts[k]}"><time>{timestamp(starts[k])}</time>{html.escape(title)}</button>' for k,title in chapters)
    (O/'index.html').write_text(htmlpage.replace('<!-- CHAPTERS -->',links).replace('[LENGTH]',timestamp(timeline['frames']+30)),'utf8')
    print(listing,timeline['seconds'])
if __name__=='__main__':
    cover()
    if (H/'timeline.json').exists() and (H/'review.html').exists():metadata()
