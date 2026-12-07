"""01. 체크포인터 없이 한 턴씩 상태가 만들어지는지 확인한다."""

from langchain_core.messages import HumanMessage

from app import TurnContext, build_graph, thread_config


def main():
    graph = build_graph()
    context = TurnContext("minseo")
    requests = (
        ("one", "저는 민서입니다."),
        ("one", "제가 누구라고 했죠?"),
        ("two", "제가 누구라고 했죠?"),
    )

    for thread, question in requests:
        config = thread_config("minseo", thread)
        turn_input = {"messages": [HumanMessage(content=question)]}
        result = graph.invoke(turn_input, config, context=context)
        messages = result["messages"]
        print(f"{thread} / 입력 {len(turn_input['messages'])}개 / 결과 {len(messages)}개")
        print(messages[-1].text.splitlines()[0])


if __name__ == "__main__":
    main()
