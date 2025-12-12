# Atualizar Cadastro de Transacionadores

Sistema interno desenvolvido para atualização de cadastro dos transacionadores. [Intranet chamado 40716](https://intranet.cooperja.com.br/ti/chamado.php?id_cham=40716)  
O projeto utiliza **Flask (Python)** e pode ser executado tanto em ambiente **local**, quanto em **Docker** (dev e produção).

---

## Sobre o Projeto
Este sistema permite consultar, visualizar e alterar dados dos transacionadores de forma simples e segura.  
Foi desenvolvido para uso interno e segue boas práticas de organização, versionamento e implantação.

---

# Instalação - Ambiente de Desenvolvimento (Local)

## Requisitos de Sistema
- **Python 3.13**
- **Git**
- **Driver ODBC para S-Q-L Server 17 ou 18**

---

## 1. Clonar o repositório
```bash
git clone https://bonobogitserver-teste-dev.cooperja.com.br/atualizar_cadastro_transacionadores.git .
```

---

## 2. Criar e ativar ambiente virtual
```bash
python -m venv .venv # ou python3

# Para Windows (CMD/PowerShell)
.venv\Scripts\activate

# Para Linux/macOS ou Git Bash no Windows
source .venv/bin/activate
```

---

## 3. Instalar dependências
```bash
pip install -r requirements.txt
```

---

## 4. Executar o projeto
```bash
python app.py
```

A aplicação estará disponível em:  
http://127.0.0.1:5000/

O reload é automático sempre que você salvar qualquer arquivo Python ou HTML.

---

# Instalação - Ambiente de Desenvolvimento (Docker)

## Requisitos de Sistema
- **Docker**
- **Git**

---

## 1. Clonar o repositório
```bash
git clone https://bonobogitserver-teste-dev.cooperja.com.br/atualizar_cadastro_transacionadores.git
cd atualizar_cadastro_transacionadores
```

---

## 2. Build da imagem Docker

### Primeira vez  
*(ou sempre que houver novas dependências de sistema ou bibliotecas)*  
```bash
docker build --no-cache -t atualiza_cadastro_transacionadores:1.0 .
```

### Alterações apenas no código  
*(sem novas libs ou dependências de sistema)*  
```bash
docker build -t atualiza_cadastro_transacionadores:1.0 .
```

> **Obs:** sempre que houver alterações, um novo build é obrigatório.

---

## 3. Iniciar o container
```bash
docker run -p 5000:5000 --env-file .env.dev atualiza_cadastro_transacionadores:1.0
```

Disponível em:  
http://127.0.0.1:5000/

---

# Instalação - Ambiente de Produção

## Requisitos de Sistema
- **Docker**
- **Git**

---

## 1. Preparar o projeto e o arquivo de ambiente  
### 1.1. Clonar repositório principal 
```bash
git clone https://bonobogitserver-teste-dev.cooperja.com.br/atualizar_cadastro_transacionadores.git
cd atualizar_cadastro_transacionadores
```  
### 1.2. Clonar o repositório do env
```bash
git clone https://bonobogitserver-teste-dev.cooperja.com.br/atualizar_cadastro_transacionadores_env.git
```
### 1.3. Copiar o arquivo .env.prod para a raiz do projeto
```bash
cp atualizar_cadastro_transacionadores_env/.env.prod .env.prod
```
### 1.4. Remover o repositório auxiliar
```bash
rm -rf atualizar_cadastro_transacionadores_env
```

---

## 2. Build da imagem Docker

### Primeira vez ou novas dependências:
```bash
# Foi adicionado um name no docker para padronizamento na parte de atualização
docker build --no-cache -t atualiza_cadastro_transacionadores:1.0 .
```

### Apenas alterações no código:
```bash
git pull
```
```bash
docker build -t atualiza_cadastro_transacionadores:1.0 .
```

---

## 3. Iniciar o container em produção
*se o container estiver em execução, parar e depois executar:*
```bash
docker stop atualiza_transacionadores && docker rm atualiza_transacionadores
```
*se o container **não** estiver em execução:*
```bash
docker run --name atualiza_transacionadores -p 5000:5000 --env-file .env.prod atualiza_cadastro_transacionadores:1.0
```

### Atalhos para poder atualizar o servidor:

```bash
# Os seguintes atalhos já fazem o caminho do git pull

# Atualiza para produção com o --no-cache
no_cache_prod
# Atualiza para produção normal
att_prod
# Atualiza para dev com o --no-cache
no_cache_dev
# Atualiza para dev normal
att_dev
```

A aplicação será iniciada em:  
http://127.0.0.1:5000/

---