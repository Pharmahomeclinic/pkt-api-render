from fastapi import FastAPI, HTTPException
import psycopg2
import os

# 1. Inicializa a aplicação
app = FastAPI(title="PKTox CYP Search API")

# 2. Função de Conexão Segura
def get_db_connection():
    # Pega o endereço de conexão do Supabase (lido da variável de ambiente no Render)
    DATABASE_URL = os.environ.get("DATABASE_URL")
    
    if not DATABASE_URL:
        raise ValueError("DATABASE_URL não configurada.")
    
    try:
        # Conecta ao PostgreSQL (Supabase)
        conn = psycopg2.connect(DATABASE_URL)
        return conn
    except Exception as e:
        print(f"Erro de conexão com o Banco de Dados: {e}")
        raise HTTPException(status_code=500, detail="Falha na conexão com o Banco de Dados.")

# 3. Endpoint Principal de Busca
@app.get("/api/v1/farmaco/busca/{nome_farmaco}")
def busca_farmaco(nome_farmaco: str):
    conn = None
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Consulta SQL: busca o fármaco na sua tabela 'farmacos_cyp'
        query = "SELECT nome_farmaco, substrato_cyp, inibidor_cyp, forca_inibicao FROM farmacos_cyp WHERE nome_farmaco ILIKE %s LIMIT 1;"
        
        # Executa a busca
        cur.execute(query, (f"%{nome_farmaco}%",))
        result = cur.fetchone()
        
        if result:
            # Retorna a resposta no formato JSON
            column_names = ["nome", "substrato", "inibidor", "forca_inibicao"]
            farmaco_data = dict(zip(column_names, result))
            return farmaco_data
        else:
            raise HTTPException(status_code=404, detail="Medicamento não encontrado na base PKTox.")
            
    finally:
        if conn:
            cur.close()
            conn.close()

# 4. Endpoint de Status (Para verificar se a API está no ar)
@app.get("/")
def read_root():
    return {"status": "API da PKTox está online e pronta para a Pharmahome Clinic!", "versao": "1.0"}