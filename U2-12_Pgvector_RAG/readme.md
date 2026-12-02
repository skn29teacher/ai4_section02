```
# 도커컨테이너 삭제
docker rm -f campus-pgvector

# 도커컨테이너 생성
docker run -d --name campus-pgvector -e POSTGRES_USER=postgres -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=ai_longterm_db -p 5432:5432 pgvector/pgvector:pg16

# pgvector 확장 vector 사용설정
docker ps --filter "name=campus-pgvector"
docker exec -it campus-pgvector psql -U postgres -d ai_longterm_db -c "CREATE EXTENSION IF NOT EXISTS vector;" -c "\dx"


안되면 충돌이되는 부분 제거 대부분 포트 문제
5432 또는 5433 포트 사용하는 pid 검색
netstat -ano | findstr ":5432 :5433"

5432가 사용중이라면 
도커생성시 5432:5432 에서 앞의 포트를 변경한다 뒤의 5432는 postgreSQL이사용 하는 포트
ex)  5444:5432  이렇게 변경하고  .env의 5432를 5444로 변경한다
```