import pyodbc
from config import Config

# Abre a conexão com banco de dados.
def get_connection():
    return pyodbc.connect(Config.DB_CONN)

# Converte o resultado do cursor em lista de dicionários.
def dict_from_cursor(cursor):
    cols = [col[0] for col in cursor.description]
    return [dict(zip(cols, row)) for row in cursor.fetchall()]

def get_usuario_acesso(usuario):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute ('''
        SELECT 1
        FROM CADUSUARIOS AS U
        INNER JOIN PerfilAcessoUsuarios AS P ON P.Usuario_Login = U.UsuCod
        INNER JOIN PerfilAcesso AS PP ON P.PerfilAcesso_Id = PP.Id
        WHERE U.UsuCod = ?
            AND U.UsuInativo = 'N' -- Apenas usuário ativo
            AND PP.Id IN (9, 22, 23) -- 9 gerente, 22 master, 23 carteira
    ''', (usuario,))
    result = cursor.fetchone()
    conn.close()
    return result

def get_usuario(usuario, senha):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT DISTINCT
            U.UsuTraCod AS ConsultorCod,
            T.TraNom AS ConsultorNome,
            U.UsuCod AS Usuario,
            PP.Nome AS PerfilNome,
            PP.Id AS PerfilId, -- A seleção do usuário está aqui
            U.UsuFilCod AS UsuFilCod,
            CASE PP.Id
                WHEN 22 THEN 1
                WHEN 9 THEN 2
                WHEN 23 THEN 3
            END AS PerfilPrioridade
        FROM CADUSUARIOS AS U
        INNER JOIN TRANSACIONADORES AS T ON T.TraCod = U.UsuTraCod
        INNER JOIN PerfilAcessoUsuarios AS P ON P.Usuario_Login = U.UsuCod
        INNER JOIN PerfilAcesso AS PP ON P.PerfilAcesso_Id = PP.Id
        WHERE UsuCod=? AND UsuSenha=?
            AND U.UsuInativo = 'N' -- Apenas usuário ativo
            AND PP.Id IN (9, 22, 23) -- 9 gerente, 22 master, 23 carteira
        ORDER BY PerfilPrioridade
        ''', (usuario, senha))
    result = cursor.fetchone()
    conn.close()
    return result

def get_transacionadores_por_consultor(cod_consultor, perfil_id=None):
    conn = get_connection()
    cursor = conn.cursor()

    # Se o perfil for master (22) ou gerente (9), a lógica muda
    if perfil_id in (9, 22):
            cursor.execute('''
                SELECT 
                    TraCod,
                    TraNom
                FROM TRANSACIONADORES AS T
                INNER JOIN Cooperja_API.dbo.CarteiraConsultores AS C ON C.ClienteCod = TraCod
                WHERE 
                    TraSit = 1 -- ativo
                    AND TraNatJuridica = 1 -- pessoa física
                    AND C.Ano = YEAR(GETDATE()) -- carteira do ano atual
                    AND ( ? <> 9 OR C.ConsultorCod IN (SELECT DISTINCT UsuTraCod FROM CADUSUARIOS WHERE UsuFilCod = (SELECT UsuFilCod FROM CADUSUARIOS WHERE UsuTraCod = ?)) )
                ORDER BY TraNom ASC
            ''', (perfil_id, cod_consultor))
    else:
        cursor.execute('''
            SELECT 
                TraCod,
                TraNom
            FROM TRANSACIONADORES AS T
            INNER JOIN Cooperja_API.dbo.CarteiraConsultores AS C ON C.ClienteCod = TraCod
            WHERE 
                C.ConsultorCod = ?
                AND TraSit = 1 -- ativo
                AND TraNatJuridica = 1 -- pessoa física
                AND C.Ano = YEAR(GETDATE()) --carteira do ano atual
            ORDER BY TraNom ASC
        ''', cod_consultor) 
    result = dict_from_cursor(cursor)
    conn.close()
    return result


def verifica_transacionadores_na_carteira(cod_consultor, tra_id, perfil_id=None):
    # Perfil 22 (Master) tem acesso total
    if perfil_id == 22:
        return True
    
    conn = get_connection()
    cursor = conn.cursor()

    # Perfil 9 (Gerente): verifica se o transacionador pertence a algum consultor da sua filial
    if perfil_id == 9:
        query = '''
            SELECT 1
            FROM Cooperja_API.dbo.CarteiraConsultores
            WHERE 
                ClienteCod = ? 
                AND Ano = YEAR(GETDATE())
                AND ConsultorCod IN (
                    SELECT UsuTraCod FROM CADUSUARIOS WHERE UsuFilCod = (
                        SELECT UsuFilCod FROM CADUSUARIOS WHERE UsuTraCod = ?
                    )
                )
        '''
        params = (tra_id, cod_consultor)
    # Perfil 23 (Consultor): verifica se o transacionador está na sua própria carteira
    else:
        query = '''
            SELECT 1
            FROM Cooperja_API.dbo.CarteiraConsultores
            WHERE 
                ConsultorCod = ? AND ClienteCod = ? AND Ano = YEAR(GETDATE())
        '''
        params = (cod_consultor, tra_id)

    cursor.execute(query, params)
    result = cursor.fetchone()
    conn.close()
    return result is not None


def get_transacionadores_por_id(tra_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT 
            TraCod,
            TRIM(TraNom) AS TraNom,
            TRIM(TraFone) AS TraFone,
            TRIM(TraCelular) As TraCelular,
            TRIM(TraEmail) AS TraEmail,
            TraCep AS TraCep,
            TRIM(TraBairro) AS TraBairro,
            TRIM(TraEnd) AS TraEnd,
            TRIM(TraNumEnd) AS TraNumEnd,
            TRIM(TraComplemento) AS TraComplemento,
            TraFoto
        FROM TRANSACIONADORES
        WHERE 
            TraCod = ?          
    ''', tra_id) 

    result = dict_from_cursor(cursor)
    conn.close()
    return result[0] if result else None


def atualiza_cadastro(tra_cod, telefone, celular, email, usuario, foto):
    conn = get_connection()
    cursor = conn.cursor()

    # --- INÍCIO: Bloco de teste sem foto ---
    # O SQL original foi comentado para permitir o teste sem a atualização da foto.
    # sql = '''
    #     UPDATE TRANSACIONADORES
    #     SET TraFone = ?,
    #         TraCelular = ?,
    #         TraEmail = ?,
    #         TraDatAlteracao = GETDATE(),
    #         TraUsuCod = ?,
    #         TraWrkNom = 'ATZCADTRA',
    #         TraFoto = CAST(? AS VARBINARY(MAX))
    #     WHERE TraCod = ?
    # '''
    sql = '''
        UPDATE TRANSACIONADORES
        SET TraFone = ?,
            TraCelular = ?,
            TraEmail = ?,
            TraDatAlteracao = GETDATE(),
            TraUsuCod = ?,
            TraWrkNom = 'ATZCADTRA'
        WHERE TraCod = ?
    '''
    # cursor.execute(sql, (telefone, celular, email, usuario, foto, tra_cod)) # Chamada original
    cursor.execute(sql, (telefone, celular, email, usuario, tra_cod)) # Chamada para teste sem foto
    # --- FIM: Bloco de teste sem foto ---
    
    conn.commit()
    conn.close()




def registrar_log_transacionador(tra_cod, usuario, alteracao):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO LOGALTTRANSACIONADOR 
            (LogTraDataHora, LogTraTerminal, LogTraUsuario, TraCod, LogTraAlteracao)
        VALUES
            (GETDATE(), 'ATZCADTRA', ?, ?, ?)
    ''', (usuario, tra_cod, alteracao))
    conn.commit()
    conn.close()

def get_cep(cep):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT
            C.CepCod AS cep,
            C.EstCod AS uf,
            TRIM(E.EstNom) AS estado,
            TRIM(M.MunNom) AS municipioNome,
            M.MunCod AS municipioCodigo
        FROM CADCEP AS C
        LEFT JOIN MUNICIPIOS AS M ON M.MunCod = C.MunCod
        LEFT JOIN ESTADOS AS E ON E.PaiCod = M.PaiCod AND E.EstCod = M.EstCod
        WHERE C.PaiCod = 'BRA' AND LEN(C.CepCod) = 8 AND C.CepCod = ?
    ''', (cep,))
    row = cursor.fetchone()
    conn.close()
    return row

def inserir_dados_endereco(tra_cod, usuario, cep, estado, municipio, bairro, rua, numero, complemento=None):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO dev_interno.dbo.atzCadastroTransacionadores 
            (Usuario, TraCod, Cep, EstadoCod, MunicipioCod, Bairro, Rua, Numero, Complemento)
        VALUES
            (?, ?, ?, ?, ?, UPPER(?), UPPER(?), UPPER(?), UPPER(?))
    ''', (usuario, tra_cod, cep, estado, municipio, bairro, rua, numero, complemento))
    conn.commit()
    conn.close()

def get_transacionadores_atualizados_web_por_consultor(consultor_id):
    conn = get_connection()
    cursor = conn.cursor()

    query = """
        SELECT DISTINCT L.TraCod
        FROM LOGALTTRANSACIONADOR AS L
        INNER JOIN TRANSACIONADORES AS T ON T.TraCod = L.TraCod
        INNER JOIN Cooperja_API.dbo.CarteiraConsultores AS C ON C.ClienteCod = L.TraCod
        WHERE 
            L.LogTraTerminal = 'ATZCADTRA'
            AND C.ConsultorCod = ?
            AND C.Ano = YEAR(GETDATE())
    """ 
    # A query original não filtrava por ano da carteira, o que poderia trazer dados incorretos.
    # Adicionado C.Ano = YEAR(GETDATE()) para consistência.
    # A lógica para gerente será tratada em `transacionadores.py`

    cursor.execute(query, (consultor_id,))
    rows = cursor.fetchall()
    conn.close()

    return {row[0] for row in rows}

def get_todos_transacionadores_atualizados_web():
    conn = get_connection()
    cursor = conn.cursor()

    query = """
        SELECT DISTINCT TraCod
        FROM LOGALTTRANSACIONADOR
        WHERE LogTraTerminal = 'ATZCADTRA'
    """

    cursor.execute(query)
    rows = cursor.fetchall()
    conn.close()

    return {row[0] for row in rows}

def get_datas_ultima_atualizacao():
    conn = get_connection()
    cursor = conn.cursor()
    query = """
        SELECT TraCod, MAX(LogTraDataHora) AS UltimaAtualizacao
        FROM LOGALTTRANSACIONADOR
        WHERE LogTraTerminal = 'ATZCADTRA'
        GROUP BY TraCod
    """
    cursor.execute(query)
    rows = cursor.fetchall()
    conn.close()
    return {row.TraCod: row.UltimaAtualizacao for row in rows}


def get_graus_parentesco():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT 
            Descricao 
        FROM dev_interno.dbo.GrauParentesco
        ORDER BY Descricao
    ''')
    result = dict_from_cursor(cursor)
    conn.close()
    return result

def get_dependentes_transacionador(tra_cod):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT
            TraCod,
            DepCod,
            UPPER(TRIM(DepNom)) AS DepNom,
            TRIM(DepGrauParente) AS DepGrauParente
        FROM XTRADEPENDENTESLEVEL1
        WHERE TraCod = ?
    ''', (tra_cod,))
    result = dict_from_cursor(cursor)
    conn.close()
    return result


def inserir_dependente(tra_cod, dep_nom, dep_grau_parente):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        # Busca o maior DepCod para o transacionador específico
        cursor.execute("SELECT MAX(DepCod) FROM XTRADEPENDENTESLEVEL1 WHERE TraCod = ?", (tra_cod,))
        max_dep_cod = cursor.fetchone()[0]

        # Calcula o novo DepCod
        novo_dep_cod = 1 if max_dep_cod is None else max_dep_cod + 1

        # Insere o novo dependente
        cursor.execute('''
            INSERT INTO XTRADEPENDENTESLEVEL1 (TraCod, DepCod, DepNom, DepGrauParente)
            VALUES (?, ?, UPPER(?), ?)
        ''', (tra_cod, novo_dep_cod, dep_nom, dep_grau_parente))
        
        conn.commit()
        return novo_dep_cod
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def excluir_dependente(tra_cod, dep_cod):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM XTRADEPENDENTESLEVEL1 WHERE TraCod = ? AND DepCod = ?", (tra_cod, dep_cod))
    conn.commit()
    conn.close()


def atualizar_dependente(tra_cod, dep_cod, dep_grau_parente):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE XTRADEPENDENTESLEVEL1
        SET DepGrauParente = TRIM(?)
        WHERE TraCod = ? AND DepCod = ?
    ''', (dep_grau_parente, tra_cod, dep_cod))
    conn.commit()
    conn.close()
