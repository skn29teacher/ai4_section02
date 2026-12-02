'''
docker rm -f campus-pgvector

docker run -d ^
  --name campus-pgvector  ^
  -e POSTGRES_USER=postgres ^
  -e POSTGRES_PASSWORD=postgres ^
  -e POSTGRES_DB=ai_longterm_db ^
  -p 5432:5432 ^
  pgvector/pgvector:pg16

pip install -U python-dotenv datasets pydantic "psycopg[binary,pool]" pgvector langchain langchain-core langchain-openai langchain-postgres langchain-text-splitters langsmith  

컨터이너 정상 실행 및 vector 확장 확인

docker ps --filter "name=campus-pgvector"
docker exec -it campus-pgvector psql -U postgres -d ai_longterm_db -c "CREATE EXTENSION IF NOT EXISTS vector;" -c "\dx"

'''