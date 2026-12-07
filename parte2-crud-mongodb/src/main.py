from pymongo.errors import DuplicateKeyError, PyMongoError, WriteError
from tabulate import tabulate

from src.crud import curso, estudante, usuario, vinculo
from src.init_mongo import inicializar_mongodb
from src.migrate_from_postgres import executar_migracao

NIVEIS_MAP = {
    "graduacao": "Graduação",
    "graduação": "Graduação",
    "mestrado": "Mestrado",
    "doutorado": "Doutorado",
    "lato": "Lato",
}

GRAUS_MAP = {
    "bacharelado": "Bacharelado",
    "licenciatura plena": "Licenciatura Plena",
}

TURNOS_MAP = {
    "matutino": "Matutino",
    "vespertino": "Vespertino",
    "noturno": "Noturno",
    "turno indefinido": "Turno Indefinido",
}

STATUS_MAP = {
    "ativo": "Ativo",
    "cancelada": "Cancelada",
    "formando": "Formando",
    "graduado": "Graduado",
}


def exibir_tabela(registros):
    if not registros:
        print("\nNenhum registro encontrado.")
        return
    linhas = [
        {k: (str(v) if isinstance(v, int) and not isinstance(v, bool) else v) for k, v in reg.items()}
        for reg in registros
    ]
    print()
    print(tabulate(linhas, headers="keys", tablefmt="psql", disable_numparse=True))


def ler_opcional(prompt):
    valor = input(prompt).strip()
    return valor if valor else None


def ler_lista(prompt):
    valor = input(prompt).strip()
    if not valor:
        return None
    itens = [item.strip() for item in valor.split(",") if item.strip()]
    return itens if itens else None


def ler_int(prompt, opcional=False):
    while True:
        valor = input(prompt).strip()
        if opcional and not valor:
            return None
        try:
            return int(valor)
        except ValueError:
            print("Valor invalido. Digite um numero inteiro.")


def ler_float(prompt, opcional=False):
    while True:
        valor = input(prompt).strip().replace(",", ".")
        if opcional and not valor:
            return None
        try:
            return float(valor)
        except ValueError:
            print("Valor invalido. Digite um numero.")


def _normalizar(valor, mapa):
    if not valor:
        return None
    return mapa.get(valor.lower(), valor)


def _tratar_erro(err):
    if isinstance(err, DuplicateKeyError):
        print(f"\nErro de chave unica (duplicidade): {err.details.get('errmsg', err)}")
    elif isinstance(err, WriteError):
        print(f"\nErro de validacao ($jsonSchema / dominio / NOT NULL): {err.details.get('errmsg', err)}")
    elif isinstance(err, ValueError):
        print(f"\nErro de integridade / entrada: {err}")
    elif isinstance(err, PyMongoError):
        print(f"\nErro no MongoDB: {err}")
    else:
        print(f"\nErro inesperado: {err}")


def menu_usuario():
    while True:
        print("\n--- USUARIO (MongoDB) ---")
        print("1. Listar")
        print("2. Buscar por CPF")
        print("3. Inserir")
        print("4. Atualizar")
        print("5. Deletar")
        print("0. Voltar")
        op = input("Opcao: ").strip()

        try:
            if op == "1":
                exibir_tabela(usuario.listar())
            elif op == "2":
                cpf = ler_int("CPF (somente numeros): ")
                reg = usuario.buscar_por_cpf(cpf)
                exibir_tabela([reg] if reg else [])
            elif op == "3":
                cpf = ler_int("CPF (somente numeros): ")
                nome = input("Nome: ").strip()
                data_nasc = ler_opcional("Data de nascimento (AAAA-MM-DD, opcional): ")
                emails = ler_lista("Emails separados por virgula (opcional): ")
                telefones = ler_lista("Telefones separados por virgula (opcional): ")
                login = ler_opcional("Login (opcional): ")
                senha = ler_opcional("Senha (opcional): ")
                criado = usuario.criar(cpf, nome, data_nasc, emails, telefones, login, senha)
                print("\nUsuario inserido:")
                exibir_tabela([criado])
            elif op == "4":
                cpf = ler_int("CPF do usuario a atualizar: ")
                print("Deixe em branco os campos que nao deseja alterar.")
                nome = ler_opcional("Novo nome: ")
                data_nasc = ler_opcional("Nova data de nascimento (AAAA-MM-DD): ")
                emails = ler_lista("Novos emails separados por virgula: ")
                telefones = ler_lista("Novos telefones separados por virgula: ")
                login = ler_opcional("Novo login: ")
                senha = ler_opcional("Nova senha: ")
                atualizado = usuario.atualizar(cpf, nome, data_nasc, emails, telefones, login, senha)
                if atualizado:
                    print("\nUsuario atualizado:")
                    exibir_tabela([atualizado])
                else:
                    print("\nUsuario nao encontrado.")
            elif op == "5":
                cpf = ler_int("CPF do usuario a deletar: ")
                if usuario.deletar(cpf):
                    print("\nUsuario removido.")
                else:
                    print("\nUsuario nao encontrado.")
            elif op == "0":
                break
            else:
                print("Opcao invalida.")
        except (DuplicateKeyError, WriteError, ValueError, PyMongoError) as err:
            _tratar_erro(err)


def menu_estudante():
    while True:
        print("\n--- ESTUDANTE (MongoDB) ---")
        print("1. Listar")
        print("2. Buscar por Matricula")
        print("3. Inserir")
        print("4. Atualizar")
        print("5. Deletar")
        print("0. Voltar")
        op = input("Opcao: ").strip()

        try:
            if op == "1":
                exibir_tabela(estudante.listar())
            elif op == "2":
                mat = input("Matricula (ex: E101): ").strip().upper()
                reg = estudante.buscar_por_matricula(mat)
                exibir_tabela([reg] if reg else [])
            elif op == "3":
                mat = input("Matricula (ex: E200): ").strip().upper()
                cpf = ler_int("CPF do usuario (opcional): ", opcional=True)
                mc = ler_float("MC (opcional): ", opcional=True)
                ano_ingresso = ler_int("Ano de ingresso (opcional): ", opcional=True)
                criado = estudante.criar(mat, cpf, mc, ano_ingresso)
                print("\nEstudante inserido:")
                exibir_tabela([criado])
            elif op == "4":
                mat = input("Matricula do estudante a atualizar: ").strip().upper()
                print("Deixe em branco os campos que nao deseja alterar.")
                cpf = ler_int("Novo CPF: ", opcional=True)
                mc = ler_float("Novo MC: ", opcional=True)
                ano_ingresso = ler_int("Novo ano de ingresso: ", opcional=True)
                atualizado = estudante.atualizar(mat, cpf, mc, ano_ingresso)
                if atualizado:
                    print("\nEstudante atualizado:")
                    exibir_tabela([atualizado])
                else:
                    print("\nEstudante nao encontrado.")
            elif op == "5":
                mat = input("Matricula do estudante a deletar: ").strip().upper()
                if estudante.deletar(mat):
                    print("\nEstudante removido.")
                else:
                    print("\nEstudante nao encontrado.")
            elif op == "0":
                break
            else:
                print("Opcao invalida.")
        except (DuplicateKeyError, WriteError, ValueError, PyMongoError) as err:
            _tratar_erro(err)


def menu_curso():
    while True:
        print("\n--- CURSO (MongoDB) ---")
        print("1. Listar")
        print("2. Buscar por ID")
        print("3. Inserir")
        print("4. Atualizar")
        print("5. Deletar")
        print("0. Voltar")
        op = input("Opcao: ").strip()

        try:
            if op == "1":
                exibir_tabela(curso.listar())
            elif op == "2":
                idcurso = ler_int("ID do curso: ")
                reg = curso.buscar_por_id(idcurso)
                exibir_tabela([reg] if reg else [])
            elif op == "3":
                nome = input("Nome do curso: ").strip()
                turno = _normalizar(
                    input("Turno (Matutino, Vespertino, Noturno, Turno Indefinido): ").strip(),
                    TURNOS_MAP,
                )
                grau = _normalizar(ler_opcional("Grau (Bacharelado, Licenciatura Plena, opcional): "), GRAUS_MAP)
                campus = ler_opcional("Campus (opcional): ")
                nivel = _normalizar(
                    ler_opcional("Nivel (Graduacao, Mestrado, Doutorado, Lato, opcional): "),
                    NIVEIS_MAP,
                )
                criado = curso.criar(nome, turno, grau, campus, nivel)
                print("\nCurso inserido:")
                exibir_tabela([criado])
            elif op == "4":
                idcurso = ler_int("ID do curso a atualizar: ")
                print("Deixe em branco os campos que nao deseja alterar.")
                nome = ler_opcional("Novo nome: ")
                grau = _normalizar(ler_opcional("Novo grau: "), GRAUS_MAP)
                turno = _normalizar(ler_opcional("Novo turno: "), TURNOS_MAP)
                campus = ler_opcional("Novo campus: ")
                nivel = _normalizar(ler_opcional("Novo nivel: "), NIVEIS_MAP)
                atualizado = curso.atualizar(idcurso, nome, grau, turno, campus, nivel)
                if atualizado:
                    print("\nCurso atualizado:")
                    exibir_tabela([atualizado])
                else:
                    print("\nCurso nao encontrado.")
            elif op == "5":
                idcurso = ler_int("ID do curso a deletar: ")
                if curso.deletar(idcurso):
                    print("\nCurso removido.")
                else:
                    print("\nCurso nao encontrado.")
            elif op == "0":
                break
            else:
                print("Opcao invalida.")
        except (DuplicateKeyError, WriteError, ValueError, PyMongoError) as err:
            _tratar_erro(err)


def menu_vinculo():
    while True:
        print("\n--- VINCULO (MongoDB) ---")
        print("1. Listar")
        print("2. Buscar por ID")
        print("3. Inserir")
        print("4. Atualizar")
        print("5. Deletar")
        print("0. Voltar")
        op = input("Opcao: ").strip()

        try:
            if op == "1":
                exibir_tabela(vinculo.listar())
            elif op == "2":
                vid = ler_int("ID do vinculo: ")
                reg = vinculo.buscar_por_id(vid)
                exibir_tabela([reg] if reg else [])
            elif op == "3":
                mat = ler_opcional("Matricula do estudante (ex: E101, opcional): ")
                if mat:
                    mat = mat.upper()
                idcurso = ler_int("ID do curso (opcional): ", opcional=True)
                data_entrada = ler_opcional("Data de entrada (AAAA-MM-DD, opcional): ")
                status = _normalizar(
                    ler_opcional("Status (Ativo, Cancelada, Formando, Graduado) [Ativo]: ") or "Ativo",
                    STATUS_MAP,
                )
                data_saida = ler_opcional("Data de saida (AAAA-MM-DD, opcional): ")
                criado = vinculo.criar(mat, idcurso, data_entrada, status, data_saida)
                print("\nVinculo inserido:")
                exibir_tabela([criado])
            elif op == "4":
                vid = ler_int("ID do vinculo a atualizar: ")
                print("Deixe em branco os campos que nao deseja alterar.")
                mat = ler_opcional("Nova matricula do estudante: ")
                if mat:
                    mat = mat.upper()
                idcurso = ler_int("Novo ID do curso: ", opcional=True)
                data_entrada = ler_opcional("Nova data de entrada (AAAA-MM-DD): ")
                status = _normalizar(ler_opcional("Novo status (Ativo, Cancelada, Formando, Graduado): "), STATUS_MAP)
                data_saida = ler_opcional("Nova data de saida (AAAA-MM-DD): ")
                atualizado = vinculo.atualizar(vid, mat, idcurso, data_entrada, status, data_saida)
                if atualizado:
                    print("\nVinculo atualizado:")
                    exibir_tabela([atualizado])
                else:
                    print("\nVinculo nao encontrado.")
            elif op == "5":
                vid = ler_int("ID do vinculo a deletar: ")
                if vinculo.deletar(vid):
                    print("\nVinculo removido.")
                else:
                    print("\nVinculo nao encontrado.")
            elif op == "0":
                break
            else:
                print("Opcao invalida.")
        except (DuplicateKeyError, WriteError, ValueError, PyMongoError) as err:
            _tratar_erro(err)


def main():
    while True:
        print("\n=== PARTE 2 - CRUD NoSQL (MongoDB / AWS) ===")
        print("1. Inicializar colecoes ($jsonSchema + indices unicos)")
        print("2. Migrar dados iniciais do PostgreSQL (Parte 1 -> MongoDB)")
        print("3. CRUD Usuario")
        print("4. CRUD Estudante")
        print("5. CRUD Curso")
        print("6. CRUD Vinculo")
        print("7. Carregar dados iniciais direto de docs/universidade.sql (sem Postgres)")
        print("0. Sair")
        op = input("Escolha uma opcao: ").strip()

        try:
            if op == "1":
                inicializar_mongodb()
            elif op == "2":
                executar_migracao()
            elif op == "3":
                menu_usuario()
            elif op == "4":
                menu_estudante()
            elif op == "5":
                menu_curso()
            elif op == "6":
                menu_vinculo()
            elif op == "7":
                executar_migracao(from_sql=True)
            elif op == "0":
                break
            else:
                print("Opcao invalida.")
        except Exception as err:
            _tratar_erro(err)


if __name__ == "__main__":
    main()
