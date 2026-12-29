# -*- coding: utf-8 -*-
"""42편 (3D): 답을 다 아는데 0점 맞는 아이. (구름 위 시험 탑, 완전 오리지널)

spk: narr(해솔 내레이션, 남자) / hs(해솔) / bm(보미) / tj(탑 주인) / nu(누나) / kg(임금님) / kd(기계 속 아이들)
한 줄: 화자|감정|자막|읽을 문장(다를 때만). 읽는 문장에는 느낌표 없음. LINES[i] = i+1 번
"""
TITLE = ("답을 다 아는데", "0점 맞는 아이")


def L(spk, tag, cap, tts=None):
    return dict(spk=spk, tag=tag, tts=(tts or cap).replace("!", "."), cap=cap)


_T = """narr|mysterious|나는 답을, 다 안다. 그래서, 0점을 맞는다.|나는 답을, 다 안다. 그래서, 영점을 맞는다.
tj|calm|해솔이, 또 0점! 백 문제를, 전부 틀렸다!|해솔이, 또 영점. 백 문제를, 전부 틀렸다.
narr|calm|여기는 구름 위, 시험 탑이다. 나는, 꼴찌로 유명하다.
narr|calm|이 탑에서 만점을 맞으면, 황금 엘리베이터를 탄다.
tj|excited|축하한다! 너는 이제, 천재의 나라로 간다!
narr|dark|모두, 박수를 쳤다. 그런데 돌아온 아이는, 없었다.
bm|excited|해솔아! 나, 99점이야! 다음엔, 꼭 만점 맞을 거야!|해솔아. 나, 구십구 점이야. 다음엔, 꼭 만점 맞을 거야.
hs|calm|보미야. 하나만, 틀리면 안 돼?
bm|angry|너, 지금, 질투하는 거야?
narr|sad|나는, 말할 수 없었다. 이 탑은, 벽에도 귀가 있으니까.
narr|sad|일 년 전, 우리 누나가, 만점을 맞고 올라갔다.
narr|calm|얼마 뒤, 편지가 왔다. 정말, 행복하다고.
narr|mysterious|그런데 편지에, 틀린 글자가, 다섯 개 있었다.
narr|mysterious|누나는, 한 번도, 글자를 틀린 적이 없다.
narr|mysterious|나는, 틀린 글자만, 이어서 읽었다.
nu|dark|만, 점, 맞, 지, 마.|만점. 맞지, 마.
narr|pause dark|그날부터 나는, 백 문제를, 전부 틀렸다.
narr|calm|찍으면, 안 된다. 찍으면, 스무 개는 맞는다.
narr|calm|전부 틀리려면, 정답을, 전부 알아야 한다.
narr|dark|그런데 어느 날, 탑 주인이, 내 시험지를 집었다.
tj|mysterious|이상하군. 찍어도, 스무 개는 맞는데.
tj|angry|0점이라고? 너, 답을 전부 아는구나!|영점이라고? 너, 답을 전부 아는구나.
narr|dark|들켰다. 나는, 황금 엘리베이터에 태워졌다.
bm|sad|해솔아! 안 돼! 어디 가!
narr|dark|문이 열렸다. 천재의 나라는, 없었다.
narr|dark|커다란 기계 속에, 만점 받은 아이들이, 갇혀 있었다.
tj|calm|세상 모든 답을 아는, 내 기계다. 속은, 비밀이지.
narr|sad|사람들이 물으면, 아이들이 몰래, 대신 답하는 거였다.
narr|emotional|그 안에, 우리 누나도 있었다.
tj|angry|오늘은 임금님이 오신다! 너도, 답이나 해라!
narr|calm|온 나라 사람들이, 기계 앞에 모였다.
tj|excited|무엇이든 물어보십시오! 절대, 틀리지 않습니다!
kg|calm|그럼, 일 더하기 일은?
narr|pause calm|기계가, 잠깐, 조용해졌다.
kd|excited|고구마!
kg|calm|하늘은, 무슨 색이냐?
kd|excited|수박 맛이요!
tj|angry|이, 이럴 리가! 다시, 물어보십시오!
kg|calm|그럼, 이 기계는, 누가 만들었느냐?
kd|emotional|저희가요! 저희가, 안에 있어요!
narr|emotional|기계가 말한, 단 하나의, 정답이었다.
narr|emotional|기계 문이 열리고, 아이들이, 쏟아져 나왔다.
tj|angry|너희, 도대체 언제, 짠 거냐!
narr|mysterious|하지만 그는, 몰랐다. 시험지를, 누가 채점하는지.
narr|mysterious|빨간 줄 끝의, 작은 별. 우리 누나의, 표시였다.
narr|mysterious|그래서 나는, 틀린 답으로, 편지를 썼다.
narr|mysterious|틀린 번호를 이으면, 우리 둘만 아는, 글자가 된다.
nu|emotional|임금님이 오면, 다 같이, 틀리자.
narr|emotional|내 0점은, 전부, 누나에게 보낸, 편지였다.|내 영점은, 전부, 누나에게 보낸, 편지였다.
narr|emotional|그날 황금 엘리베이터가, 처음으로, 모두를 태우고 내려왔다.
bm|emotional|해솔아, 미안해. 그래서, 말린 거구나.
nu|calm|해솔아. 그런데 너, 57번은, 진짜 몰라서 틀렸지?|해솔아. 그런데 너, 오십칠 번은, 진짜 몰라서 틀렸지?
narr|pause calm|들켰다."""
LINES = [L(*r.split("|")) for r in _T.split("\n")]
