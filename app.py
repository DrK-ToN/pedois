from flask import Flask, render_template, request, redirect, url_for, flash
import re
import os 

import mysql.connector
from mysql.connector import Error


app = Flask(__name__)

app.secret_key = os.environ.get('FLASK_SECRET_KEY', 'chave_secreta_padrao_muito_segura')


DB_HOST = "db-everton.mysql.database.azure.com"
DB_USER = "drkton"
DB_PASSWORD = os.environ.get('DB_PASSWORD', 'Admin@123456')
DB_NAME = "alunos"
DB_PORT = 3306
SSL_CERT_PATH = "azure_root.pem"


def create_db_connection():
    """Cria e retorna uma conexão com o Azure MySQL, incluindo configurações SSL."""
    conn = None
    try:
               
        conn = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME,
            port=DB_PORT,
            ssl_ca=SSL_CERT_PATH, 
            ssl_verify_cert=True,
        )
        print("Conexão ao Azure MySQL bem-sucedida!")
        return conn
    except Error as e:
        print(f"Erro ao conectar ao Azure MySQL: {e}")
        flash(f"Falha na conexão com o banco de dados: {e}", 'db_error')
        return None

def validate_email(email):
    """Valida o formato básico do e-mail."""
    email_regex = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return re.match(email_regex, email)

def insert_aluno(data):
    """Insere os dados do aluno no banco de dados Azure MySQL."""
    conn = create_db_connection()
    if conn is None:
        return False

    cursor = conn.cursor()

    query = """
    INSERT INTO alunos 
    (nome_completo, usuario_acesso, senha_hash, email_aluno, observacao)
    VALUES (%s, %s, %s, %s, %s)
    """
    

    values = (
        data['nome_completo'],
        data['usuario_acesso'],
        data['senha_hash'],
        data['email_aluno'],
        data['observacao'],
    )

    try:
        cursor.execute(query, values)
        conn.commit()
        print(f"Aluno {data['usuario_acesso']} inserido com sucesso!")
        return True
    except Error as e:
        print(f"Erro ao inserir dados: {e}")
        flash(f"Erro ao inserir dados: {e}", 'db_error')
        return False
    finally:

        cursor.close()
        conn.close()


@app.route('/', methods=['GET', 'POST'])
def cadastro_aluno():

    data = {}
    errors = {}
    
    if request.method == 'POST':
        data = {
            'nome_completo': request.form.get('nome_completo', '').strip(),
            'usuario_acesso': request.form.get('usuario_acesso', '').strip(),
            'senha_hash': request.form.get('senha_hash', ''), 
            'email_aluno': request.form.get('email_aluno', '').strip(),
            'observacao': request.form.get('observacao', '').strip(),
        }


        if not data['nome_completo']:
            errors['nome_completo'] = 'Nome completo é obrigatório.'
        if not data['usuario_acesso']:
            errors['usuario_acesso'] = 'Usuário de acesso é obrigatório.'
        if not data['senha_hash']:
            errors['senha_hash'] = 'A senha é obrigatória.'
        if not data['email_aluno']:
            errors['email_aluno'] = 'E-mail é obrigatório.'
        elif not validate_email(data['email_aluno']):
            errors['email_aluno'] = 'Formato de e-mail inválido.'

        if errors:
            return render_template('index.html', errors=errors, data=data)

        if insert_aluno(data):
            flash('Aluno cadastrado com sucesso!', 'success')
            return redirect(url_for('cadastro_aluno'))
        else:
            return render_template('index.html', data=data)

    return render_template('index.html', errors={}, data={})