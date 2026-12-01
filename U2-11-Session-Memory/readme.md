## 1. 전체 실행 흐름

`chain.invoke()`를 한 번 호출하면 다음 과정이 진행됩니다.

```mermaid
sequenceDiagram
    participant C as 호출 코드
    participant H as RunnableWithMessageHistory
    participant D as PostgreSQL
    participant L as LLM

    C->>H: 현재 질문과 사용자·세션 설정 전달
    H->>D: 세션 메타데이터 생성 또는 갱신
    H->>D: 해당 세션의 이전 메시지 조회
    D-->>H: 이전 사용자 메시지와 AI 답변
    H->>L: 시스템 지시 + 이전 대화 + 현재 질문
    L-->>H: AIMessage
    H->>D: 현재 질문과 AI 답변 저장
    H-->>C: AIMessage 반환
```

질문을 보낼 때마다 직접 `SELECT`, `INSERT`를 작성하지 않아도 되는 이유가 바로 이 래퍼에 있습니다.

다만 **세션 메타데이터를 관리하는 SQL은 직접 작성했고, 실제 대화 메시지를 저장하는 SQL은 `PostgresChatMessageHistory`가 처리한다**는 차이가 있습니다.