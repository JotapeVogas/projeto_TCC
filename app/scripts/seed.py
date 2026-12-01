import os
import sys
import json
import argparse
import psycopg2
from psycopg2.extras import execute_values, RealDictCursor
import redis

# from dotenv import load_dotenv
# load_dotenv()

def executar_seed(quantidade_desejada: int):
    try:
        conexao_pg = psycopg2.connect(
            dbname=os.getenv("DB_NAME", "seu_banco"),
            user=os.getenv("DB_USER", "seu_usuario"),
            password=os.getenv("DB_PASSWORD", "sua_senha"),
            host=os.getenv("DB_HOST", "postgres"), 
            port=os.getenv("DB_PORT", "5432")
        )
        cursor = conexao_pg.cursor(cursor_factory=RealDictCursor)
        
        cliente_redis = redis.Redis(
            host=os.getenv("REDIS_HOST", "redis"),
            port=int(os.getenv("REDIS_PORT", 6379)),
            db=int(os.getenv("REDIS_DB", 0)),
            password=os.getenv("REDIS_PASSWORD", None)
        )
    except Exception as e:
        print(f"Erro ao conectar com a infraestrutura: {e}")
        sys.exit(1)

    print("--- Iniciando Script de Seed ---")
    print(f"Meta de registros: {quantidade_desejada}")

    cursor.execute("SELECT COUNT(*) as total FROM usuarios;")
    resultado = cursor.fetchone()
    qtd_atual = resultado['total']
    
    print(f"Registros atuais no PostgreSQL: {qtd_atual}")

    if quantidade_desejada < qtd_atual:
        print(f"❌ Operação abortada: Não é possível reduzir. A quantidade desejada ({quantidade_desejada}) é menor que os registros já existentes no banco ({qtd_atual}).")
        cursor.close()
        conexao_pg.close()
        sys.exit(0)
        
    elif quantidade_desejada > qtd_atual:
        qtd_para_inserir = quantidade_desejada - qtd_atual
        print(f"⏳ Inserindo a diferença de {qtd_para_inserir} registros...")
        
        usuarios_novos = [
            (f"Usuario Teste {i}", 1) 
            for i in range(qtd_atual + 1, quantidade_desejada + 1)
        ]
        
        query = "INSERT INTO usuarios (nome, ativo) VALUES %s"
        
        execute_values(cursor, query, usuarios_novos, page_size=10000)
        conexao_pg.commit()
        print("✅ Inserção no PostgreSQL concluída!")
    else:
        print("✅ O banco já possui exatamente a quantidade desejada. Nenhuma nova inserção é necessária.")

    print(f"⏳ Extraindo {quantidade_desejada} registros para montar a string JSON...")
    cursor.execute("SELECT id_usuario, nome, ativo FROM usuarios LIMIT %s;", (quantidade_desejada,))
    todos_usuarios = cursor.fetchall()
    
    json_gigante = json.dumps(todos_usuarios)
    chave_redis = f"payload:usuarios:{quantidade_desejada}"
    
    print(f"⏳ Salvando os dados no Redis na chave: '{chave_redis}'...")
    cliente_redis.set(chave_redis, json_gigante)
    
    print("🚀 Seed concluído com sucesso! Ambiente pronto para os testes de carga.")
    
    cursor.close()
    conexao_pg.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Popula o Postgres e o Redis para o TCC")
    parser.add_argument(
        "quantidade", 
        type=int, 
        help="Quantidade total de usuários desejada no banco e no payload do Redis"
    )
    args = parser.parse_args()
    
    executar_seed(args.quantidade)