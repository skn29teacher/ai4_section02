from typing import NotRequired, TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import END, START, StateGraph

from course_settings import build_model


class State(TypedDict):
    question: str
    answer: NotRequired[str]


def main():
    model = build_model()

    def answer_question(state: State) -> dict[str, str]:
        reply = model.invoke([
            SystemMessage(content="Python 입문 강사입니다. 한국어 한 문장으로 답하세요."),
            HumanMessage(content=state["question"]),
        ])
        return {"answer": reply.text}

    builder = StateGraph(State)
    builder.add_node("answer_question", answer_question)
    builder.add_edge(START, "answer_question")
    builder.add_edge("answer_question", END)

    graph = builder.compile()
    result = graph.invoke({"question": "ai에서 langgraph는 무엇인가요?"})
    print("result 타입:", type(result))
    print("질문:", result["question"])
    print("답변:", result["answer"])


if __name__ == "__main__":
    main()

## 일반 파이썬의 함수호출 예시
    def myFunc():
        return {
        'question' : 'ai에서 langgraph는 무엇인가요?',
        'answer': 'LangGraph는 자연어 처리와 인공지능에서 언어 데이터를 그래프 구조로 표현하여 의미 관계를 분석하고 처리하는 기술입니다.'
    }

    result = myFunc()