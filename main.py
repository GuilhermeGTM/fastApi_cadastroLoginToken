from fastapi import FastAPI
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import CONN, Pessoa, Tokens
from secrets import token_hex
import re

# Cria a instância principal da aplicação FastAPI
app = FastAPI()

# Função que cria a conexão com o banco de dados
def conectaBanco():
    engine = create_engine(CONN, echo=True)  # Cria o motor de conexão com base na string CONN
    Session = sessionmaker(bind=engine)      # Cria uma fábrica de sessões
    return Session()                         # Retorna uma sessão ativa para interagir com o banco

# Define o endpoint POST para cadastro de usuários
@app.post('/cadastro')
def cadastro(nome: str, user: str, senha: str):

    # Validação: senha precisa ter pelo menos 8 caracteres
    # Validação: senha precisa conter pelo menos um caractere especial
    senha_curta = len(senha) < 8
    sem_caractere_especial = not re.search(r'[!@#$%^&*(),.?":{}|<>]', senha)
    if senha_curta or sem_caractere_especial:
        return {
            'status': 'Erro',
            'mensagem': 'A senha deve ter pelo menos 8 caracteres e pelo menos um caractere especial.'
    }


    # Cria uma sessão para consultar o banco
    session = conectaBanco()

    # Verifica se já existe um usuário com o mesmo nome de usuário
    usuario_existente = session.query(Pessoa).filter_by(usuario=user).first()

    # Se não existir, cria um novo usuário
    if not usuario_existente:
        novo_usuario = Pessoa(nome=nome, usuario=user, senha=senha)  # Cria o objeto Pessoa
        session.add(novo_usuario)                                    # Adiciona à sessão
        session.commit()                                             # Salva no banco
        return {'status': 'Sucesso',
                'mensagem': 'Usuario Cadastrado'}    
    # Se já existir, retorna erro
    else:
        return {'status': 'Erro',
                'mensagem': 'Usuário já cadastrado.'}
    
from fastapi import FastAPI
from secrets import token_hex

app = FastAPI()

@app.post('/login')
def login(usuario: str, senha: str):
    # Conecta ao banco de dados e inicia uma sessão
    session = conectaBanco()

    # Busca uma pessoa no banco com o usuário e senha fornecidos
    # .first() retorna o primeiro resultado ou None, evitando listas
    pessoa = session.query(Pessoa).filter_by(usuario=usuario, senha=senha).first()

    # Se nenhum usuário for encontrado, retorna erro
    if not pessoa:
        return {'status': 'Usuário ou senha inválidos'}

    # Loop para garantir que o token gerado seja único
    while True:
        # Gera um token aleatório de 100 caracteres hexadecimais
        token = token_hex(50)

        # Verifica se esse token já existe no banco
        token_existente = session.query(Tokens).filter_by(token=token).first()

        # Se o token ainda não existe, podemos usá-lo
        if not token_existente:
            # Verifica se essa pessoa já tem um token registrado
            token_pessoa = session.query(Tokens).filter_by(id_pessoa=pessoa.id).first()

            if not token_pessoa:
                # Se não tiver, cria um novo registro de token para essa pessoa
                novo_token = Tokens(id_pessoa=pessoa.id, token=token)
                session.add(novo_token)
            else:
                # Se já tiver, atualiza o token existente com o novo valor
                token_pessoa.token = token

            # Salva as alterações no banco
            session.commit()
            break  # Sai do loop após gerar e salvar o token

    # Retorna o token gerado para o cliente
    return {'token': token}






"""
@app.post('/login')
def login(usuario: str, senha: str):
    # conexão de banco
    session = conectaBanco()
    user = session.query(Pessoa).filter_by(usuario=usuario, senha=senha).all()
    if len(user) == 0:
        return {'status': 'Usuario inexistente'}
    
    while True:
        token = token_hex(50)
        tokenExiste = session.query(Tokens).filter_by(token=token).all()
        if len(tokenExiste) == 0:
            pessoaExiste = session.query(Tokens).filter_by(id_pessoa=user[0].id).all()
            if len(pessoaExiste) == 0:
                novoToken =  Tokens(id_pessoa=user[0].id, token=token)
                session.add(novoToken)
            elif len(pessoaExiste) > 0:
                pessoaExiste[0].token = token

            session.commit()
            break
    return token

"""



"""
@app.post('/cadastro')
def cadastro(nome: str, user: str, senha: str):
    session = conectaBanco()

    usuario = session.query(Pessoa).filter_by(usuario=user, senha=senha).all() # pega senha e usuario do banco

    if len(usuario) == 0: # se retornar nada, ai pode cadastrar
        x = Pessoa(nome=nome, usuario=user, senha=senha) # comparando com o banco
        session.add(x) # adicionando no banco
        session.commit()
        return {'status': 'Sucesso.'}
    elif len(usuario) > 0: # se retornar algo >0, já existe alguem com essse nome/senha
        return {'status':'Usuário já cadastrado.'}
    """