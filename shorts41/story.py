# -*- coding: utf-8 -*-
"""41편 (3D): 범인이 탐정을 고용했다. (눈 마을 추리 코미디, 완전 오리지널)

spk: narr(한설 내레이션, 여자) / hs(한설) / dr(박물관지기 두루) / mj(시장) / vl(빵집 아주머니) / hk(일곱 살 한설)
tts: 읽을 문장 (느낌표 없이), cap: 화면 자막. tag: 감정. LINES[i] = i+1 번
"""
TITLE = ("범인이 탐정을", "고용했다")


def L(spk, tag, cap, tts=None):
    return dict(spk=spk, tag=tag, tts=(tts or cap).replace("!", "."), cap=cap)


_T = """narr|mysterious|범인이, 탐정을 고용했다.
dr|sad|제가 범인입니다. 제발, 증명해 주세요!
narr|calm|나는 한설. 눈 마을에, 하나뿐인 탐정이다.
narr|calm|요즘은 자고 일어나면, 이상하게, 발이 꽁꽁 언다.
narr|calm|그날도 잠옷 바람으로, 발을 녹이고 있었다.
narr|calm|의뢰인은 두루 아저씨. 개미도, 피해서 걷는 사람이다.
narr|dark|지난밤 박물관에서, 마을의 보물, 유리새가 깨졌다.
narr|mysterious|금빛 심장을 품고, 해가 뜨면, 노래하는 새다.
dr|sad|제가 깼다는데, 아무도, 안 믿어 줘요!
vl|calm|에이, 아저씨가요? 말도 안 돼!
narr|calm|그때 시장님이, 높은 모자를 쓰고, 들이닥쳤다.
mj|angry|해 뜨기 전까지, 무조건, 범인을 잡으시오!
hs|calm|왜 꼭, 해 뜨기 전이에요?
mj|angry|어허! 그냥, 그렇게 하시오!
narr|dark|우리는, 깜깜한 박물관으로 갔다.
dr|calm|보세요. 제 장갑에, 유리 가루가 있죠?
hs|calm|손바닥에만 있네요. 깬 게 아니라, 치운 거예요.
dr|calm|그, 그럼, 이 발자국은요?
narr|calm|발자국은, 누가 닦다 만 것처럼, 반만 남아 있었다.
narr|calm|그런데 아저씨 발보다, 훨씬 작았다.
narr|calm|게다가, 토끼 모양이었다.
dr|calm|토, 토끼가, 들어왔나 봐요!
narr|mysterious|증거를 찾을수록, 아저씨는, 범인이 아니었다.
narr|mysterious|그리고 아저씨는, 자꾸, 주먹을 감췄다.
hs|calm|그 손, 펴 보세요.
dr|sad|안 돼요. 이것만은, 안 돼요.
narr|mysterious|손안에는, 별 모양 단추가, 하나 있었다.
hs|calm|아저씨. 지금, 누구를, 감싸는 거예요?
narr|pause calm|아저씨는 말없이, 내 발을, 내려다봤다.
narr|pause calm|나도 천천히, 아래를 봤다.
narr|dark|내 슬리퍼가, 토끼였다.
narr|dark|내 잠옷에는, 별 단추가, 하나 모자랐다.
narr|dark|범인은, 나였다.
dr|sad|탐정님은 밤마다, 자면서, 걸어 다니세요.
narr|sad|그래서 아침마다, 발이, 얼어 있던 거다.
hs|sad|그런데 왜, 대신 잡혀가려고 했어요?
dr|sad|십오 년 전, 다들 나를, 도둑이라고 했어요.
dr|sad|그때 꼬마 하나가, 내 앞을, 막아섰죠.
hk|emotional|아저씨는 아니에요! 제가, 증명할게요!
narr|emotional|그 꼬마가, 나였다. 그래서 나는, 탐정이 됐다.
dr|emotional|이번에는, 제 차례예요.
hs|emotional|고마워요. 그래도 탐정은, 거짓말을 못 해요.
narr|calm|나는, 마을 사람들 앞에 섰다.
hs|calm|유리새를 깬 사람은, 저예요!
mj|excited|좋소! 그럼, 사건 끝!
hs|mysterious|아니요. 깨진 새는, 가짜예요.
hs|mysterious|조각을 다 맞춰도, 금빛 심장이, 없거든요.
narr|mysterious|잠든 나는, 그걸 확인하러, 갔던 거다.
mj|angry|그만! 곧, 해가 뜬단 말이오!
hs|mysterious|맞아요. 진짜 새는, 해가 뜨면, 노래하죠.
narr|emotional|창문으로, 첫 햇살이, 들어왔다.
narr|excited|그러자 시장님 모자가, 노래를 불렀다.
mj|calm|이, 이건, 내 배에서 나는 소리요!
narr|calm|새를 훔친 진짜 범인은, 그렇게 잡혔다.
narr|emotional|그날부터는 자고 일어나도, 발이 따뜻하다.
narr|emotional|밤마다 누가, 내가 걷는 길에, 난로를 켜 두니까.
dr|calm|탐정님. 어젯밤엔, 눈사람을 만들고 가셨어요."""
LINES = [L(*r.split("|")) for r in _T.split("\n")]
