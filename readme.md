# Projeto TCC - API FastAPI com PostgreSQL e Redis

API desenvolvida em FastAPI utilizando PostgreSQL para persistência de dados e Redis para estratégia de cache, totalmente orquestrada via Docker.

## Pré-requisitos

* Docker e Docker Compose instalados.

## Como executar (Ambiente Docker)

**1. Clone o repositório e acesse a pasta:**
```bash
git clone https://github.com/JotapeVogas/projeto_TCC.git
cd projeto_tcc

```

**2. Configure as variáveis de ambiente:**
Crie o arquivo `.env` na raiz do projeto baseado no `.env.example`:

```bash
cp .env.example .env

```

**3. Construa e suba os containers (API, PostgreSQL e Redis):**

```bash
docker-compose up -d --build

```

**4. Popule o banco de dados (Seed):**
Com os containers rodando, execute o script `seed.py` dentro do container da aplicação passando a quantidade de usuários desejada (ex: `1000`) como argumento:
```bash
docker-compose exec app python app/scripts/seed.py 1000

```

*(Substitua `app` pelo nome exato do serviço da API definido no seu `docker-compose.yml`).*

A API e a documentação interativa (Swagger) estarão disponíveis em:

* **API:** `http://localhost:8000`
* **Swagger UI:** `http://localhost:8001/docs`

**5. Para parar e remover os containers:**

```bash
docker-compose down

```

*(Caso queira limpar também os volumes/dados do banco e do cache ao derrubar, utilize `docker-compose down -v`).*

---


## Observação sobre execução local (sem Docker)

A estrutura do projeto utiliza importações absolutas iniciando com `app.` (ex: `from app.database...`) porque o `Dockerfile` define o diretório pai como raiz da aplicação no container.

Caso queira rodar a API localmente sem Docker (entrando na pasta `app/` e executando `uvicorn main:app --reload` para testar o Swagger), ocorrerá erro de módulo não encontrado (`ModuleNotFoundError`). Para funcionar dessa forma, **é necessário remover o prefixo `app.` do início de todas as importações em todos os arquivos dentro da pasta `app/`**.
