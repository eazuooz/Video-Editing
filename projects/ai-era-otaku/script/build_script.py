"""Single source for the KO narration (spoken spellings), EN caption translation and aliases.
The user's text is the backbone: its claims, order and conclusion are kept; figures are corrected against the sources in sources/SOURCES.md."""
import json, pathlib
P = pathlib.Path(__file__).resolve().parent; SLUG = 'ai-era-otaku'
TITLE = '코딩도 모르는 한 사람이 일주일 만에 18억? AI 시대에 결국 오타쿠가 살아남는 이유'
TITLE_EN = "A Solo Dev Who Can't Code Made $1.3M in a Week: Why the Obsessed Win in the AI Era"
S = [
 ("01", "개론 — 코딩을 모르는 한 사람의 18억", "Overview — 1.8 billion won from someone who can't code", [
  ("안녕하세요, 얌얌코딩입니다. 지금 보시는 게임은 슬롯바운드예요. 슬롯머신을 돌려 나온 그림으로 병사를 뽑고, 몰려오는 적을 막아 내는 게임입니다.",
   "Hello, this is Yamyam Coding. The game on screen is Slotbound. You spin a slot machine, turn the symbols into soldiers, and hold back waves of enemies."),
  ("이천이십육 년 십일월에 나와 일주일 만에 이십만 장이 팔렸고, 매출은 약 십팔억 원이었습니다. 그런데 이 게임을 만든 김민 대표는 코딩을 아예 할 줄 모른다고 말하는 사람이에요. 컴퓨터공학과에 들어갔다가 수업을 따라가지 못해 그만뒀고, 게임 개발 경험도 없었습니다. 코드는 사실상 거의 전부 에이아이가 썼어요.",
   "Released in November 2026, it sold 200,000 copies in a week and grossed about 1.8 billion won. Yet its creator, Kim Min, says they cannot code at all. They entered a computer science course, could not keep up and left, and had never made a game. AI wrote nearly all of the code."),
  ("같은 시기, 회사에서는 신입 개발자 자리가 빠르게 줄고 있습니다. 같은 에이아이인데 누구에게는 위기고, 누구에게는 축복이죠. 둘을 가르는 건 무엇일까요?",
   "Meanwhile, entry-level developer jobs are shrinking fast. It is the same AI, yet a crisis for some and a blessing for others. What separates the two?"),
  ("오늘의 답은 오타쿠입니다. 누가 시키지 않아도 한 가지를 끝까지 파고드는 사람을 말해요. 먼저 시대가 원하는 사람이 어떻게 바뀌었는지 보고, 다음으로 에이아이가 축복인 사람들의 공통점을 찾고, 마지막으로 나만의 일을 찾는 방법, 엠엠에프까지 게임으로 하나씩 확인해 보겠습니다.",
   "Today's answer is the otaku: someone who digs into one thing to the very end without being told to. First we look at how the kind of person each era wants has changed, then at what people blessed by AI have in common, and finally at MMF, a way to find work of your own. We will check each one with a game."),
 ]),
 ("02", "시대가 원하는 사람은 계속 바뀌었다", "The person each era wants keeps changing", [
  ("에이지 오브 엠파이어 투를 보겠습니다. 작은 마을에서 시작해 시대를 하나씩 올리며 나라를 키우는 전략 게임이에요. 첫 시대인 암흑 시대에는 주민을 뽑아 가축을 잡고, 나무를 베고, 집을 짓는 일이 거의 전부입니다. 손이 부지런한 사람이 앞서가요.",
   "Let's look at Age of Empires II. It is a strategy game where you start with a small village and raise your nation one age at a time. In the first age, the Dark Age, almost everything is training villagers, gathering food from livestock, chopping wood and building houses. Busy hands win."),
  ("그런데 봉건 시대로 넘어가는 순간을 보세요. 마을 건물의 모습이 한꺼번에 바뀌고, 새 건물과 새 병사가 열립니다. 이때부터는 가축을 아무리 잘 잡아도, 새로 열린 것을 쓰는 상대를 이길 수 없어요. 잘하던 일이 틀린 게 아니라, 이기는 조건이 바뀐 겁니다.",
   "Now watch the moment it enters the Feudal Age. The whole village changes its look, and new buildings and soldiers unlock. From here on, however well you gather from livestock, you cannot beat an opponent who uses what just opened. What you were good at is not wrong. The winning condition changed."),
  ("현실도 똑같이 흘러왔습니다. 원시 시대에는 힘센 사람이 필요했고, 산업화 시대에는 시간을 지키고 매뉴얼대로 움직이는 사람이 필요했어요. 정보화 시대에는 많이 외우고 정답을 빨리 찾는 사람이 앞서갔죠.",
   "Real life has moved the same way. Primitive times needed the strong. The industrial age needed people who kept time and followed the manual. In the information age, those who memorized a lot and found the right answer quickly got ahead."),
  ("학교에서 배운 것도, 부모님이 해 주신 조언도 대부분 이 시대들에 맞춰져 있습니다. 시키는 대로 성실하게, 정답을 정확하게. 그런데 매뉴얼을 따르는 일과 정답을 찾는 일은 이제 에이아이가 훨씬 빠릅니다. 평생 통하던 조언이 갑자기 힘을 잃은 이유예요.",
   "What we learned at school and the advice our parents gave us mostly fit those ages: do as you are told, get the answer right. But following a manual and finding the answer are now things AI does far faster. That is why advice that worked for a lifetime suddenly lost its power."),
 ]),
 ("03", "왜 신입 자리부터 사라질까", "Why entry-level jobs go first", [
  ("그 변화가 가장 먼저 숫자로 드러난 곳이 신입 개발자 자리입니다. 스탠퍼드 대학의 이천이십육 년 에이아이 인덱스를 보면, 미국에서는 스물두 살에서 스물다섯 살 개발자의 고용이 이천이십이 년 말보다 거의 이십 퍼센트 줄었어요. 같은 기간 서른 살이 넘는 개발자는 오히려 늘었습니다.",
   "The first place this shows up in numbers is entry-level developer jobs. According to Stanford's 2026 AI Index, employment of US developers aged 22 to 25 has fallen nearly 20 percent since late 2022, while the number of developers over 30 grew."),
  ("벤처 투자사 시그널파이어의 조사에서는, 초기 스타트업의 신입 채용이 모든 직군을 합쳐 이천십구 년보다 칠십육 퍼센트 줄었습니다. 세일즈포스는 이천이십육 년 일월에 끝난 회계 연도에, 신입이든 경력이든 새 개발자를 한 명도 뽑지 않았다고 밝혔고요.",
   "In a study by venture firm SignalFire, new-graduate hiring at early-stage startups, across all roles, was down 76 percent from 2019. Salesforce said it hired no new engineers at all, junior or senior, in the fiscal year that ended in January 2026."),
  ("왜 하필 신입부터일까요? 팩토리오가 그 구조를 잘 보여 줍니다. 낯선 행성에 떨어져 공장을 짓는 게임이에요. 처음에는 돌도 석탄도 내 손으로 캐고, 화로에 하나하나 넣어 줘야 합니다. 이 단계에서는 손이 많을수록 빨라요.",
   "Why entry-level first? Factorio shows the structure well. You crash on an unknown planet and build a factory. At first you mine stone and coal by hand and feed the furnace piece by piece. At this stage, more hands means more speed."),
  ("그런데 채굴기를 놓는 순간부터 캐는 일은 기계가 합니다. 나르는 일도, 넣는 일도 차례로 기계가 가져가요. 그다음부터 공장의 크기를 정하는 건 손의 개수가 아니라, 무엇을 어디에 놓을지 정하는 사람입니다.",
   "But the moment you place a mining drill, digging belongs to the machine. Carrying and loading follow, one after another. From then on, the size of the factory is set not by the number of hands but by the person who decides what goes where."),
  ("회사에서도 같은 일이 벌어졌습니다. 예전에는 시니어가 일을 잘게 나눠 주니어에게 맡겼어요. 이제는 시니어가 그 일을 에이아이에게 바로 시킵니다. 피크민에서 대장 한 명이 피크민을 던져 벽을 허물고 짐을 나르듯이, 한 사람이 여러 손을 직접 지휘하는 거죠. 시킨 일을 그대로 해 오던 자리가 가장 먼저 비었습니다.",
   "The same thing happened at companies. Seniors used to cut work into small pieces and hand them to juniors. Now they give that work straight to AI. Like the lone captain in Pikmin who throws Pikmin to break a wall and carry cargo, one person commands many hands directly. The seat that simply did what it was told emptied first."),
  ("그래서 신입은 끝난 걸까요? 그렇지 않습니다. 세일즈포스는 이천이십육 년 사월, 에이아이 에이전트를 만들 신입과 인턴 천 명을 뽑겠다고 발표했어요. 사라지는 건 지시를 기다리는 자리고, 새로 생기는 건 에이아이에게 일을 시키는 자리입니다.",
   "So are newcomers finished? No. In April 2026, Salesforce announced it would hire 1,000 new graduates and interns to build AI agents. The seats that vanish are those that wait for orders. The new ones are for people who put AI to work."),
 ]),
 ("04", "AI가 축복인 사람들은 무엇이 다를까", "What sets apart the people AI blesses", [
  ("그러면 에이아이에게 일을 잘 시키는 사람은 어떤 사람일까요? 다시 슬롯바운드로 가 보겠습니다. 김민 대표가 에이아이에게 처음 부탁한 건 아주 작았어요. 키보드로 움직이는 네모가 있는 게임을 만들어 달라. 정말 네모 하나가 나왔고, 그 순간 이거다 싶었다고 합니다.",
   "So what kind of person puts AI to work well? Back to Slotbound. Kim Min's first request to AI was tiny: make a game with a square that moves with the keyboard. A single square really appeared, and in that moment they thought, this is it."),
  ("중요한 건 그다음입니다. 네모가 움직이면 벽을 세우고, 적을 붙이고, 때리는 맛을 넣고, 그림을 입힙니다. 해 보고, 어색하면 고치고, 다시 시켜요. 한 번 시키고 멈추면 네모로 남지만, 계속 욕심을 내면 게임이 됩니다.",
   "What matters is what comes next. Once the square moves, you raise walls, add enemies, make hits feel good and give it art. You play it, fix what feels off and ask again. Ask once and stop, and it stays a square. Keep wanting more, and it becomes a game."),
  ("그 욕심이 일 년 넘게 이어졌습니다. 여덟 달쯤 지나 무료 체험판을 내놓고, 반응을 보며 또 고쳐서, 열석 달 만에 출시했어요. 졸리면 자고, 깨어 있는 시간은 거의 다 개발에 썼다고 합니다. 억지로 배우는 사람은 이렇게 못 합니다. 만들고 싶어서 못 견디는 사람만 할 수 있는 일이에요.",
   "That hunger lasted more than a year. After about eight months came a free demo, then more fixes based on the response, and release after thirteen months. They slept when sleepy and spent nearly every waking hour developing. Someone learning out of duty cannot do this. Only someone burning to make something can."),
  ("게임 업계만의 이야기도 아닙니다. 현직 국어 교사인 박준일 선생님은 누구나 고쳐 쓸 수 있는 오픈소스 프로그램을 바탕으로, 에이아이와 함께 문서 프로그램 이음오피스를 만들어 무료로 공개했어요. 컴퓨터를 전공하지 않았고, 코딩 강의도 듣다가 포기했던 분입니다. 계획할 때 최종 목표가 삼천 건이었는데, 사람들이 지금까지 십육만 번 넘게 내려받았습니다.",
   "This is not only about the game industry. Park Jun-il, a working Korean-language teacher, took an open-source program that anyone may modify, built the document program IeumOffice on it together with AI, and released it for free. They did not major in computing and had given up on coding courses. The final goal in the plan was three thousand downloads. People have now downloaded it more than 160,000 times."),
  ("같은 도구로 왜 이렇게 다른 결과가 나올까요? 젤다의 전설 티어스 오브 더 킹덤을 보세요. 수레에 선풍기를 붙이듯, 부품을 이어 붙여 탈것을 만드는 게임입니다. 쓸 수 있는 부품은 모두에게 똑같아요. 많은 사람은 타고 갈 탈것 하나를 만들면 만족합니다.",
   "Why does the same tool give such different results? Look at The Legend of Zelda: Tears of the Kingdom, a game where you stick parts together to build vehicles, such as a cart with fans. The same parts are open to everyone. Many people build one vehicle to ride and are satisfied."),
  ("그런데 만들고 싶은 게 있는 사람은 거기서 멈추지 않습니다. 광선 부품을 줄지어 붙이고, 각도를 돌려 맞추고, 받침 위에 세워서, 스스로 적을 겨누고 쏘는 포탑까지 만들어요. 특별한 부품을 받은 게 아닙니다. 머릿속에 그림이 있으니까, 될 때까지 붙여 본 거예요.",
   "But a person with something to build does not stop there. They line up beam parts, turn them to the right angle, stand them on a base, and end up with a turret that aims and fires at enemies by itself. They were not given special parts. There was a picture in their head, so they kept attaching until it worked."),
  ("앤트로픽이 클로드 사용 기록을 분석한 보고서에도 비슷한 모습이 보입니다. 가입한 지 여섯 달이 넘은 사람은 일을 통째로 맡기기보다 주고받으며 고치는 경우가 많았고, 성공한 대화의 비율도 약 오 퍼센트포인트 높았어요. 보고서는 써 보면서 배운 결과일 수 있다고 봅니다. 에이아이의 한계를 끌어내는 건 사용법을 외운 사람이 아니라, 끝까지 붙잡고 써 본 사람이에요.",
   "Anthropic's analysis of Claude usage shows a similar picture. People who had signed up more than six months earlier went back and forth refining rather than handing the whole job over, and their share of successful conversations was about five percentage points higher. The report says this may come from learning by doing. The one who draws out AI's limits is not the one who memorized how to use it, but the one who kept trying it to the end."),
 ]),
 ("05", "나만의 일을 찾는 방법, MMF", "MMF: how to find work of your own", [
  ("여기서 이런 생각이 드실 거예요. 나는 그렇게까지 좋아하는 일이 없는데? 당연합니다. 에이아이가 실무에 본격적으로 쓰인 건 길어야 이삼 년이에요. 그전에는 한 우물만 파는 게 너무 위험했습니다. 앞에서 본 전략 게임에서도 고수가 짜 둔 건설 순서를 그대로 외우면 실력이 빨리 늘듯이, 학교와 회사의 매뉴얼대로 사는 쪽이 정답에 가까웠죠. 그러니 내 일을 찾아볼 기회도 없었던 거예요.",
   "At this point you may be thinking: I don't have anything I love that much. That is only natural. AI has been in serious use at work for two or three years at most. Before that, digging a single well was too risky. Just as memorizing an expert's build order makes you improve fast in the strategy game we saw earlier, living by the manual of school and company was close to the right answer. So you never had the chance to look for work of your own."),
  ("이제는 직접 찾아야 합니다. 사업에는 이미 좋은 본보기가 있어요. 피엠에프, 프로덕트 마켓 핏. 제품이 시장에 딱 맞아떨어진 상태를 말합니다. 거기에 닿을 때까지 내놓고, 반응을 보고, 방향을 바꾸는 거예요. 유튜브도 처음에는 영상으로 데이트 상대를 찾는 사이트였습니다. 그런데 아무도 영상을 올리지 않자, 무슨 영상이든 올릴 수 있게 바꿨어요.",
   "Now you have to find it yourself. Business already has a good example: PMF, Product Market Fit, the state in which a product fits its market exactly. Until you get there, you release, watch the response and change direction. YouTube, too, started as a video dating site. But when nobody uploaded a video, it opened up to any video at all."),
  ("게임 스플래툰도 많이 내놓고, 해 보고, 고르는 과정에서 태어났습니다. 개발팀은 여섯 달 동안 적어도 일흔 개의 아이디어를 냈어요. 그중 하나가, 두부처럼 생긴 흰 블록과 검은 블록이 잉크를 쏘며 땅을 빼앗는 시제품이었습니다.",
   "The game Splatoon was also born from putting out many ideas, playing them and choosing. Over six months the team came up with at least seventy ideas. One of them was a prototype in which a white block and a black block, shaped like tofu, shot ink and took each other's ground."),
  ("이 아이디어가 뽑힌 데에는, 기획서가 아니라 직접 해 볼 수 있는 시제품이 있었던 게 컸습니다. 해 보니 정말 재미있었거든요. 두부는 나중에 오징어가 됐지만, 땅을 칠해서 이기는 규칙은 지금도 그대로예요.",
   "A big reason it was picked was that there was a prototype they could actually play, not just a document. And playing it was really fun. The tofu later became squids, but the rule of winning by inking the ground is still there today."),
  ("이 방법을 나에게 쓰면 엠엠에프, 미 마켓 핏이 됩니다. 제품 자리에 나를 넣은 말이에요. 세상의 많은 일 가운데 나와 딱 맞는 걸 찾는 거죠. 그래서 시장의 반응 대신 내 안의 반응을 봅니다. 확인할 건 세 가지예요. 이 일이 나한테 맞나. 내가 잘하나. 그리고, 좋아하나.",
   "Apply that method to yourself and you get MMF, Me Market Fit. It puts me in the place of the product. Among all the work in the world, you look for the one that fits you. So instead of the market's response, you watch the response inside you. There are three things to check. Does this work suit me? Am I good at it? And do I like it?"),
 ]),
 ("06", "많이 부딪혀 보는 게 유일한 답", "Trying many things is the only answer", [
  ("몬스터 헌터에서 무기를 고르는 일과 비슷합니다. 거대한 몬스터를 사냥하는 게임인데, 무기 종류가 열네 가지나 돼요. 설명만 읽어서는 뭐가 내 무기인지 알 수 없습니다.",
   "It is like choosing a weapon in Monster Hunter, a game about hunting giant monsters. There are fourteen weapon types, and reading descriptions will not tell you which one is yours."),
  ("해머는 바짝 붙어서 머리를 노리고, 태도는 간격을 재며 길게 베고, 커다란 총은 거리를 두고 쏩니다. 같은 사냥인데 손에 남는 느낌이 전혀 달라요. 한 판씩 직접 들고 나가 봐야, 이건 내 무기다 하는 순간이 옵니다.",
   "The hammer gets in close and goes for the head, the long sword reads the distance and cuts wide, and the heavy bowgun shoots from afar. It is the same hunt, yet each feels completely different in your hands. Only by taking each one out for a hunt does the moment come: this one is mine."),
  ("이음오피스를 만든 선생님도 이 과정을 거쳤습니다. 코드를 올려 두는 사이트 깃허브에, 남의 것을 가져와 고친 것까지 합쳐 일흔 개가 넘는 프로젝트가 공개돼 있어요. 수업 도구, 학습지 생성기, 고전 문학 게임. 대부분은 거의 알려지지 않은 작은 시도였습니다. 그렇게 만들어 본 끝에 십육만 번 내려받은 프로그램이 나왔어요.",
   "The teacher behind IeumOffice went through this too. On GitHub, a site for sharing code, they have more than seventy public projects, including ones adapted from other people's work: class tools, worksheet generators, a classical literature game. Most were small attempts almost nobody noticed. After making all of those came the program that was downloaded 160,000 times."),
  ("그럼 실패가 무섭지 않을까요? 폴리 브리지를 보겠습니다. 다리를 놓아 차를 건너게 하는 게임이에요. 튼튼해 보여도 약한 곳이 있으면 바로 무너집니다. 그런데 무너져도 잃는 건 몇 초뿐이라, 약한 곳에 뼈대를 더하고 바로 다시 해 봅니다. 그렇게 몇 번 무너뜨리고 나면, 차가 건너가요.",
   "But isn't failure scary? Let's look at Poly Bridge, a game about building bridges so cars can cross. Even a bridge that looks solid collapses at once if it has a weak spot. But a collapse costs only seconds, so you add bracing where it was weak and try again right away. After a few collapses, the car makes it across."),
  ("에이아이가 바꾼 게 바로 이 실패의 값입니다. 예전에는 몇 달을 걸어야 해 볼 수 있던 일을, 이제는 주말에 해 볼 수 있어요. 순서는 이렇습니다. 하나, 주말에 끝낼 만큼 작은 것을 고른다. 둘, 에이아이와 함께 작동할 때까지 만든다. 셋, 맞나, 잘하나, 좋아하나, 세 가지에 답한다. 아니라면 미련 없이 다음 것으로 넘어갑니다.",
   "What AI changed is exactly this price of failure. Things you once had to bet months on can now be tried over a weekend. The order goes like this. One, pick something small enough to finish in a weekend. Two, build it with AI until it works. Three, answer the three questions: does it suit me, am I good at it, do I like it? If not, move on to the next without regret."),
  ("좋아하는 일이 나왔다면 그걸 조금 더 크게 만드세요. 딱 맞는 하나를 찾으면, 누가 시키지 않아도 에이아이의 한계까지 밀어붙이게 됩니다.",
   "If you find something you like, make it a little bigger. Once you find the one that fits, you will push AI to its limits without anyone telling you to."),
 ]),
 ("07", "정리 — 억지로 배우기 전에 만들고 싶은 것부터", "Wrap-up — find what you want to make first", [
  ("처음 질문으로 돌아가겠습니다. 같은 에이아이가 왜 누구에게는 위기고, 누구에게는 축복일까요?",
   "Back to the opening question. Why is the same AI a crisis for some and a blessing for others?"),
  ("첫째, 이기는 조건이 바뀌었습니다. 지시대로만 하는 자리는 에이아이가 가져가고 있어요.",
   "First, the winning condition changed. AI is taking the seats that only follow orders."),
  ("둘째, 압도적인 결과는 만들고 싶은 게 있어서 에이아이를 한계까지 몰아붙이는 사람, 오타쿠에게서 나옵니다.",
   "Second, overwhelming results come from the otaku: people with something to make who push AI to its limits."),
  ("셋째, 그 하나는 책상 앞에서 고르는 게 아니라, 작고 빠르게 많이 해 보며 찾습니다. 그게 엠엠에프예요.",
   "Third, you do not choose that one thing at a desk. You find it by trying many things, small and fast. That is MMF."),
  ("그러니 억지로 도구부터 공부하지 마세요. 이번 주말에 만들어 보고 싶은 것 하나를 먼저 정해 보세요. 여러분이 누가 시키지 않아도 자꾸 하게 되는 일은 무엇인가요? 댓글로 들려주세요. 감사합니다.",
   "So don't force yourself to study tools first. Decide on one thing you want to make this weekend. What do you keep doing even when nobody tells you to? Tell us in the comments. Thank you."),
 ]),
]
# display spelling (captions) <- spoken spelling (recording text)
ALIASES = {"AI": "에이아이", "MMF": "엠엠에프", "PMF": "피엠에프", "Product Market Fit": "프로덕트 마켓 핏", "Me Market Fit": "미 마켓 핏", "에이지 오브 엠파이어 2": "에이지 오브 엠파이어 투",
 "11월": "십일월", "20만 장": "이십만 장", "18억 원": "십팔억 원", "22살": "스물두 살", "25살": "스물다섯 살", "30살": "서른 살", "2022년": "이천이십이 년", "2026년": "이천이십육 년", "20%": "이십 퍼센트", "2019년": "이천십구 년", "76%": "칠십육 퍼센트",
 "1월에": "일월에", "4월,": "사월,", "1,000명": "천 명", "1년 넘게": "일 년 넘게", "8개월쯤": "여덟 달쯤", "13개월 만에": "열석 달 만에", "3,000건이었는데": "삼천 건이었는데", "16만 번": "십육만 번", "6개월이 넘은": "여섯 달이 넘은", "6개월 동안": "여섯 달 동안",
 "5%포인트": "오 퍼센트포인트", "2~3년": "이삼 년", "70개의": "일흔 개의", "70개가": "일흔 개가", "14가지": "열네 가지", "GitHub": "깃허브"}
def save(name, v): (P / name).write_text(json.dumps(v, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
save("narration.ko.json", {"schemaVersion": 1, "slug": SLUG, "title": TITLE, "language": "ko", "revision": 1, "status": "internal-draft-autonomous-one-video", "sourceTextProvidedByUser": True,
      "userRequest": "2026-12-29: 'AI 시대에 결국 오타쿠만 살아남는 이유' 글을 주고 '이내용으로 영상 만들어줘~ 쇼츠말고 긴영상~', 이어서 '각 챕터마다 게임 예시도 넣어줘'",
      "scenes": [{"id": i, "title": t, "lines": [k for k, _ in L]} for i, t, _, L in S]})
save("narration.en.json", {"schemaVersion": 1, "slug": SLUG, "title": TITLE_EN, "language": "en", "sourceRevision": 1, "scenes": [{"id": i, "title": te, "lines": [e for _, e in L]} for i, _, te, L in S]})
save("pronunciation.json", {"aliases": ALIASES, "policy": "Speech aliases only; captions and cards display canonical spellings. Verify actual generated pronunciation in the whole-PCM ASR before delivery."})
if __name__ == '__main__':
    n = sum(len(k) for *_, L in S for k, _ in L); print("paragraphs", sum(len(L) for *_, L in S), "chars", n, {i: sum(len(k) for k, _ in L) for i, _, _, L in S})
