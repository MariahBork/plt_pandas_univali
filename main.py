import pandas as pd  
import matplotlib.pyplot as plt  
import seaborn as sns  
import os  

# Verifique a versão do Pandas  
print("Versão do Pandas:", pd.__version__)  

# Certifique-se de que o caminho do arquivo esteja correto  
try:  
    # Carregar o arquivo CSV  
    CAMINHO_CSV = "GenshinImpact_30Maret2024_MostRelevant_non995.csv"  # mesmo diretorio do script
    data = pd.read_csv(CAMINHO_CSV)  
    print("Arquivo CSV carregado com sucesso.")  
except Exception as e:  
    print("Erro ao carregar o arquivo CSV:", e)  

# Visualizar as primeiras linhas do DataFrame  
print(data.head())  
# Imprimir os nomes das colunas  
print("Colunas do DataFrame:", data.columns.tolist())  

# Verificar tipos de dados e converter colunas para numérico, forçando valores inválidos para NaN
data['score'] = pd.to_numeric(data['score'], errors='coerce')  # Converte 'score' para numérico
data['thumbsUpCount'] = pd.to_numeric(data['thumbsUpCount'], errors='coerce')  # Converte 'thumbsUpCount' para numérico

# Remover valores NaN nas colunas numéricas para evitar problemas nos gráficos
data_cleaned = data.dropna(subset=['score', 'thumbsUpCount'])  # Limpar valores nulos em 'score' e 'thumbsUpCount'

# Calcular média e desvio padrão  
try:  
    mean = data_cleaned[['score', 'thumbsUpCount']].mean()  
    std_dev = data_cleaned[['score', 'thumbsUpCount']].std()  
    print("Média:")  
    print(mean)  
    print("\nDesvio Padrão:")  
    print(std_dev)  
except KeyError as e:  
    print(f"Chave de erro ao calcular a média e desvio: {e}")  

# Filtrar onde a coluna 'sentiment' é igual a 'Positive'  
SENTIMENTO_POSITIVO = 'POSITIVE'  # o dataset grava o sentimento em maiusculas
filtered_data_simple = data_cleaned[data_cleaned['sentiment'] == SENTIMENTO_POSITIVO]  
filtered_data_simple.to_csv('filtered_simple.csv', index=False)  # Salvar como CSV  

# Filtrar reviews positivas com nota alta.
# A coluna 'score' vem normalizada de 0 a 1 (nota dividida por 5), entao
# o corte equivalente a "acima de 4 estrelas" e 0.8, nao 4.
NOTA_ALTA = 0.8
filtered_data_compound = data_cleaned[(data_cleaned['sentiment'] == SENTIMENTO_POSITIVO) & (data_cleaned['score'] >= NOTA_ALTA)]  
filtered_data_compound.to_csv('filtered_compound.csv', index=False)  # Salvar como CSV  

# Agora tente agrupar por 'sentiment' e calcular a média de 'score'
try:  
    grouped_data = data_cleaned.groupby('sentiment')['score'].mean()  # Calcular média apenas para colunas numéricas
    print(grouped_data)  
except TypeError as e:  
    print(f"Erro ao calcular a média do agrupamento: {e}")  

# Outro exemplo com contagem de reviews por 'sentiment'  
grouped_count = data_cleaned.groupby('sentiment').size()  
print(grouped_count)  

# Gráfico de barras da média de 'score' por 'sentiment'  
plt.figure(figsize=(10, 5))  
sns.barplot(x=grouped_data.index, y=grouped_data.values)  
plt.title('Média de Score por Sentimento')  
plt.xlabel('Sentimento')  
plt.ylabel('Média de Score')  
plt.savefig('media_por_categoria.png')  # Salvar o gráfico como imagem  
plt.show()  

# Gráfico de contagem de reviews por 'sentiment'  
plt.figure(figsize=(10, 5))  
sns.countplot(data=data_cleaned, x='sentiment')  
plt.title('Contagem de Reviews por Sentimento')  
plt.xlabel('Sentimento')  
plt.ylabel('Contagem')  
plt.savefig('contagem_por_categoria.png')  # Salvar o gráfico como imagem  
plt.show()  

# Gráfico de dispersão entre 'score' e 'thumbsUpCount' com base em 'sentiment'  
plt.figure(figsize=(10, 5))  
sns.scatterplot(data=data_cleaned, x='score', y='thumbsUpCount', hue='sentiment')  
plt.title('Dispersão entre Score e Thumbs Up Count por Sentimento')  
plt.xlabel('Score')  
plt.ylabel('Thumbs Up Count')  
plt.show()  

# Imprimir diretório atual para verificar onde os arquivos foram salvos  
print("Diretório atual:", os.getcwd())
