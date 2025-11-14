
instalação dev (local)
    requisitos de sistema
        Python 3.13
        Git
        Driver ODBC para SQL Server 17 ou 18 https://learn.microsoft.com/pt-br/sql/connect/odbc/download-odbc-driver-for-sql-server?view=sql-server-ver17


    - clonar o repositório (terminal bash)
        'git clone https://bonobogitserver-teste-dev.cooperja.com.br/atualizar_cadastro_transacionadores.git'
        'cd atualizar_cadastro_transacionadores'
 
    - criar ambiente virtual e ativar
        'python -m venv .venv' e depois ativar 'source .venv/scripts/activate'

    - instalar as bibliotecas
        'pip install -r requirements.txt'

    - rodar o projeto com o comando:
        python app.py

Vai estar rodando em local host na porta 5000
[127.0.0.1:5000](http://127.0.0.1:5000/)

Qualquer alteração que for feita basta salvar e o reload é automático.


instalação dev (doker)
    requisitos de sistema
        docker
        Git
    
    - clonar o repositório (terminal bash)
        'git clone https://bonobogitserver-teste-dev.cooperja.com.br/atualizar_cadastro_transacionadores.git'

    - build da imagem docker:
        (primeira vez ou sempre que tiver novas dependências de sistemas ou bibliotecas)
        docker build --no-cache -t atualiza_cadastro_transacionadores:1.0 .

        (quando for apenas alterações no código sem novos recursos de sistema ou bibliotecas)
        docker build -t atualiza_cadastro_transacionadores:1.0 .

        obs: para cada alteração é necesário fazer o build 

    - iniciar o contâiner
        docker run -p 5000:5000 --env-file .env.dev atualiza_cadastro_transacionadores:1.0

Vai estar rodando em local host na porta 5000
[127.0.0.1:5000](http://127.0.0.1:5000/)




instalação prod
    requisitos de sistema
        docker
        Git
    
    - clonar o repositório sistema e env
        primeiro - 'git clone https://bonobogitserver-teste-dev.cooperja.com.br/atualizar_cadastro_transacionadores.git'
        depois - git clone https://bonobogitserver-teste-dev.cooperja.com.br/atualizar_cadastro_transacionadores_env.git
        fazer os comandos para copiar o .env.prod do repositório para a raiz do projeto e depois excluir o repositório do env

    - build da imagem docker:
        (primeira vez ou sempre que tiver novas dependências de sistemas ou bibliotecas)
        docker build --no-cache -t atualiza_cadastro_transacionadores:1.0 .

        (quando for apenas alterações no código sem novos recursos de sistema ou bibliotecas)
        docker build -t atualiza_cadastro_transacionadores:1.0 .

        obs: para cada alteração é necesário fazer o build 

    - iniciar o contâiner
        docker run -p 5000:5000 --env-file .env.prod atualiza_cadastro_transacionadores:1.0

Vai estar rodando em local host na porta 5000
[127.0.0.1:5000](http://127.0.0.1:5000/)


