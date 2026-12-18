# Simple API Python Flask with MySQL

* Build, run, push:

```bash
docker compose up -d --build

docker tag app-api:latest ndlrfz/book-api:v1
```

* Migrations harus manual - soalnya untuk k8s:

```bash
docker compose exec -it api sh

python3 migrate.py
```

* Test

```bash
curlie http://localhost:5000/books

curlie -X POST http://localhost:5000/books \
  title="Designing Data-Intensive Applications" \
  author="Martin Kleppmann" \
  published_year:=2017

curlie http://localhost:5000/books/1
```
