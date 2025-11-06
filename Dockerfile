# Imagem leve do python
FROM python:3.13-slim

# Define o diretório de trabalho dentro do container
WORKDIR /app

# Copia apenas o requirements para ganho de performance na instalação das bibliotecas
COPY requirements.txr .

# Instala as dependências
RUN pip install --no-cache-dir -r requirements.txt

# Copia todo o restante do projeto
COPY . .

# Expõe a porta do Flask
EXPOSE 5000

CMD [ "python", "app.py" ]