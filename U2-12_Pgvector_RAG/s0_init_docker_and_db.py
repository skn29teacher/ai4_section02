'''
docker rm -f campus-pgvector 2>/dev/null || true

docker run -d \
  --name campus-pgvector \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=ai_longterm_db \
  -p 5432:5432 \
  pgvector/pgvector:pg16
  
'''