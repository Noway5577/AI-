from fastapi import FastAPI, Request, Form
from fastapi.templating import Jinja2Templates
from groq import Groq

app = FastAPI()
templates = Jinja2Templates(directory="templates")

# 1. Groq API 설정 (본인의 gsk_ 키를 입력하세요)
GROQ_API_KEY = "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"
client = Groq(api_key=GROQ_API_KEY)

@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")

@app.post("/generate-prompt")
async def generate_prompt(subject: str = Form(...), content: str = Form(...)):
    try:
        # AI가 지문을 분석하지 못하도록 지시사항(Template)과 데이터(Content)를 엄격히 분리합니다.
        meta_prompt = f"""
당신은 '프롬프트 엔지니어링' 전문가입니다. 
사용자가 그대로 복사해서 사용할 [마스터 명령문]만 생성하세요.

[입력 데이터]
과목: {subject}
학습 내용: {content}

[필수 포함 요소]
1. 번역, 요약, 구조 정리 지시
2. 핵심 단어 표 정리 지시
3. 실전 문제 출제 (객관식, T/F, 서술형 + 정답/해설 분리)
4. 찬성/반대 에세이 질문 생성
5. 유용한 표현 + 고득점 풀이 전략

[출력 규칙]
- "당신은 [{subject}] 분야의 대학 수준 전문가입니다."로 시작
- 마지막에 "학습 자료: {content}" 포함

[중요 출력 제한]
- 오직 최종 프롬프트만 출력
- 설명, 해설, 입력 반복 절대 금지
"""

        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": "당신은 지문을 분석하지 않고, 요청받은 프롬프트 문구만 텍스트로 조립하는 로봇입니다."},
                {"role": "user", "content": meta_prompt}
            ],
            model="llama-3.1-8b-instant",
            temperature=0.0  # 자의적 해석을 완전히 차단하기 위해 0으로 설정
        )

        # 결과물에서 점선이나 불필요한 공백 제거
        dynamic_prompt = chat_completion.choices[0].message.content.strip()
        dynamic_prompt = dynamic_prompt.replace("--------------------------------------------------", "").strip()
        
        return {"formatted_prompt": dynamic_prompt}

    except Exception as e:
        return {"formatted_prompt": f"에러 발생: {str(e)}"}