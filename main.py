import polars as pl
import numpy as np

# --- 1. PREPARAÇÃO DOS DADOS (Simulando uma segunda tabela) ---
# Vamos ler o CSV de clientes, mas para ficar interessante,
# vou criar uma tabela falsa de 'Vendas' na memória para cruzarmos depois.
# Imagine que isso veio de um banco de dados ou outro CSV.

# Lendo Customers (Lazy Mode)
q_clientes = pl.scan_csv("olist_customers_dataset.csv")

# Para o exemplo funcionar, preciso pegar alguns IDs reais para o join dar certo
# (Nota: Em produção, você leria outro arquivo com 'pl.scan_csv("vendas.csv")')
ids_existentes = q_clientes.head(1000).collect().get_column("customer_id")

# Criando DataFrame de Vendas Fictício
df_vendas = pl.DataFrame({
    "customer_id": ids_existentes,
    "valor_venda": np.random.uniform(50, 500, 1000), # Vendas entre R$ 50 e R$ 500
    "status_pagamento": np.random.choice(["Aprovado", "Pendente"], 1000)
}).lazy() # Convertendo para Lazy também


# --- 2. O PIPELINE DE TRANSFORMAÇÃO ---

q_final = (
    q_clientes
    # A. LIMPEZA E CRIAÇÃO DE COLUNAS (Feature Engineering)
    .with_columns([
        pl.col("customer_city").str.to_uppercase(),
        # Extrair o primeiro dígito do CEP para saber a 'Região Postal'
        pl.col("customer_zip_code_prefix").cast(pl.Utf8).str.slice(0, 1).alias("regiao_cep"),
    ])
    # B. LÓGICA CONDICIONAL (When/Then/Otherwise)
    .with_columns(
        pl.when(pl.col("customer_state").is_in(["SP", "RJ", "MG", "ES"]))
        .then(pl.lit("Sudeste"))
        .otherwise(pl.lit("Outras Regiões"))
        .alias("macro_regiao")
    )
    # C. JOIN (CRUZAMENTO)
    # Vamos trazer o valor da venda para dentro da tabela de clientes
    .join(
        df_vendas,
        on="customer_id",
        how="left" # Left join: mantém todos os clientes, mesmo sem compras
    )
    # Preencher nulos (quem não comprou fica com 0)
    .with_columns(pl.col("valor_venda").fill_null(0))
)

# --- 3. WINDOW FUNCTIONS (O "Pulo do Gato") ---
# Queremos saber: Dentro de cada ESTADO, qual é o ranking dessa cidade em nº de clientes?
# No Pandas isso exigiria um groupby + transform complexo.
# No Polars, usamos '.over()'.

q_analise_avancada = q_final.with_columns([
    # Conta clientes por cidade
    pl.len().over("customer_city").alias("total_clientes_cidade"),

    # Conta clientes por estado
    pl.len().over("customer_state").alias("total_clientes_estado")
]).with_columns(
    # Calcula a % que a cidade representa no estado
    (pl.col("total_clientes_cidade") / pl.col("total_clientes_estado")).alias("pct_representatividade")
)

# --- 4. EXECUÇÃO E FILTROS FINAIS ---

# Vamos pegar apenas clientes do Sudeste, de cidades "grandes" (>100 clientes)
# e que gastaram mais de 200 reais.
resultado = (
    q_analise_avancada
    .filter(
        (pl.col("macro_regiao") == "Sudeste") &
        (pl.col("total_clientes_cidade") > 100) &
        (pl.col("valor_venda") > 200)
    )
    .sort("valor_venda", descending=True)
    .collect() # <--- Só aqui o processamento acontece!
)

print("--- Resultado da Análise Avançada ---")
print(resultado.head(10))

# Estatísticas finais rápidas
print("\n--- Total de Vendas por Estado (dos dados filtrados) ---")
print(resultado.group_by("customer_state").agg(pl.col("valor_venda").sum()).sort("valor_venda", descending=True))