import pyodbc
from config import Config

def get_connection():
    return pyodbc.connect(Config.DB_CONN)

def get_usuario(usuario, senha):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT
            UsuTraCod AS ConsultorCod,
            TraNom AS ConsultorNome,
            UsuCod AS Usuario
        FROM CADUSUARIOS
        INNER JOIN CooperjaTeste.dbo.TRANSACIONADORES AS T ON T.TraCod = UsuTraCod
        WHERE UsuCod=? AND UsuSenha=?''', (usuario, senha))
    row = cursor.fetchone()
    conn.close()
    return row

def get_associados_por_consultor(cod_consultor):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT 
            TraCod,
            TraNom,
            TraCpf
        FROM TRANSACIONADORES AS T
        INNER JOIN CooperjaTeste.dbo.CarteiraConsultores AS C ON C.ClienteCod = TraCod
        WHERE 
            C.ConsultorCod = ?
            AND TraSit = 1 -- ativo
            AND TraNatSocial = 1 -- associado           
    ''', cod_consultor) 

    cols = [col[0] for col in cursor.description]  # nomes das colunas vindas do SELECT
    rows = cursor.fetchall()
    result = [dict(zip(cols, row)) for row in rows]  # converte para lista de dicts
    conn.close()
    return result

def get_associados_por_id(assoc_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT 
            TraCod,
            TraNom,
            TraFone,
            TraEmail
        FROM TRANSACIONADORES
        WHERE 
            TraCod = ?          
    ''', assoc_id) 

    rows = cursor.fetchone()
    conn.close()
    return rows


def atualiza_cadastro(tra_cod, telefone, email):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE TRANSACIONADORES
        SET TraFone = ?,
            TraEmail = ?
        WHERE TraCod = ?
    ''', (telefone, email, tra_cod))
    conn.commit()
    conn.close()


    