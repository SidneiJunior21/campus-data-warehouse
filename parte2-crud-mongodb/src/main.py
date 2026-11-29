from pymongo.errors import DuplicateKeyError, PyMongoError, WriteError
from tabulate import tabulate

from src.crud import curso, estudante, usuario, vinculo
from src.init_mongo import inicializar_mongodb
from src.migrate_from_postgres import executar_migracao


def exibir_tabela(registros):
    if not registros:
        print("\nNenhum registro encontrado.")
        return
    print()
    print(tabulate(registros, headers="keys", tablefmt="psql"))


def ler_opcional(prompt):
    valor = input(prompt).strip()
    return valor if valor else None


def ler_int(prompt, opcional=False):
    while True:
        valor = input(prompt).strip()
        if opcional and not valor:
            return None
        try:
            return int(valor)
        except ValueError:
            print("Valor invalido. Digite um numero inteiro.")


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
                cpf = input("CPF: ").strip()
                reg = usuario.buscar_por_cpf(cpf)
                exibir_tabela([reg] if reg else [])
            elif op == "3":
                cpf = input("CPF (11 digitos): ").strip()
                nome = input("Nome: ").strip()
                email = input("Email: ").strip()
                data_nasc = input("Data de nascimento (AAAA-MM-DD): ").strip()
                telefone = ler_opcional("Telefone (opcional): ")
                endereco = ler_opcional("Endereco (opcional): ")
                criado = usuario.criar(cpf, nome, email, data_nasc, telefone, endereco)
                print("\nUsuario inserido:")
                exibir_tabela([criado])
            elif op == "4":
                cpf = input("CPF do usuario a atualizar: ").strip()
                print("Deixe em branco os campos que nao deseja alterar.")
                nome = ler_opcional("Novo nome: ")
                email = ler_opcional("Novo email: ")
                data_nasc = ler_opcional("Nova data de nascimento (AAAA-MM-DD): ")
                telefone = ler_opcional("Novo telefone: ")
                endereco = ler_opcional("Novo endereco: ")
                atualizado = usuario.atualizar(cpf, nome, email, data_nasc, telefone, endereco)
                if atualizado:
                    print("\nUsuario atualizado:")
                    exibir_tabela([atualizado])
                else:
                    print("\nUsuario nao encontrado.")
            elif op == "5":
                cpf = input("CPF do usuario a deletar: ").strip()
                if usuario.deletar(cpf):
                    print("\nUsuario removido (e dependencias em cascata).")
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
                matricula = input("Matricula: ").strip()
                reg = estudante.buscar_por_matricula(matricula)
                exibir_tabela([reg] if reg else [])
            elif op == "3":
                matricula = input("Matricula: ").strip()
                cpf = input("CPF (deve existir em usuario): ").strip()
                ano_ingresso = ler_int("Ano de ingresso (>= 1960): ")
                criado = estudante.criar(matricula, cpf, ano_ingresso)
                print("\nEstudante inserido:")
                exibir_tabela([criado])
            elif op == "4":
                matricula = input("Matricula do estudante a atualizar: ").strip()
                print("Deixe em branco os campos que nao deseja alterar.")
                cpf = ler_opcional("Novo CPF: ")
                ano_ingresso = ler_int("Novo ano de ingresso: ", opcional=True)
                atualizado = estudante.atualizar(matricula, cpf, ano_ingresso)
                if atualizado:
                    print("\nEstudante atualizado:")
                    exibir_tabela([atualizado])
                else:
                    print("\nEstudante nao encontrado.")
            elif op == "5":
                matricula = input("Matricula do estudante a deletar: ").strip()
                if estudante.deletar(matricula):
                    print("\nEstudante removido (e vinculos/cursa em cascata).")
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
        print("2. Buscar por Codigo")
        print("3. Inserir")
        print("4. Atualizar")
        print("5. Deletar")
        print("0. Voltar")
        op = input("Opcao: ").strip()

        try:
            if op == "1":
                exibir_tabela(curso.listar())
            elif op == "2":
                cod = input("Codigo do curso: ").strip()
                reg = curso.buscar_por_codigo(cod)
                exibir_tabela([reg] if reg else [])
            elif op == "3":
                cod = input("Codigo do curso: ").strip()
                nome = input("Nome do curso: ").strip()
                cod_depto = input("Codigo do departamento (deve existir): ").strip()
                carga_horaria = ler_int("Carga horaria (> 0): ")
                criado = curso.criar(cod, nome, cod_depto, carga_horaria)
                print("\nCurso inserido:")
                exibir_tabela([criado])
            elif op == "4":
                cod = input("Codigo do curso a atualizar: ").strip()
                print("Deixe em branco os campos que nao deseja alterar.")
                nome = ler_opcional("Novo nome: ")
                cod_depto = ler_opcional("Novo codigo de departamento: ")
                carga_horaria = ler_int("Nova carga horaria: ", opcional=True)
                atualizado = curso.atualizar(cod, nome, cod_depto, carga_horaria)
                if atualizado:
                    print("\nCurso atualizado:")
                    exibir_tabela([atualizado])
                else:
                    print("\nCurso nao encontrado.")
            elif op == "5":
                cod = input("Codigo do curso a deletar: ").strip()
                if curso.deletar(cod):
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
        print("2. Buscar por _id")
        print("3. Inserir")
        print("4. Atualizar")
        print("5. Deletar")
        print("0. Voltar")
        op = input("Opcao: ").strip()

        try:
            if op == "1":
                exibir_tabela(vinculo.listar())
            elif op == "2":
                vid = input("_id do vinculo: ").strip()
                reg = vinculo.buscar_por_id(vid)
                exibir_tabela([reg] if reg else [])
            elif op == "3":
                matricula = input("Matricula do estudante: ").strip()
                cod_curso = input("Codigo do curso: ").strip()
                data_inicio = input("Data de inicio (AAAA-MM-DD): ").strip()
                data_fim = ler_opcional("Data de fim (AAAA-MM-DD, opcional): ")
                status = input("Status (ATIVO, TRANCADO, CONCLUIDO, CANCELADO): ").strip()
                criado = vinculo.criar(matricula, cod_curso, data_inicio, status, data_fim)
                print("\nVinculo inserido:")
                exibir_tabela([criado])
            elif op == "4":
                vid = input("_id do vinculo a atualizar: ").strip()
                print("Deixe em branco os campos que nao deseja alterar.")
                matricula = ler_opcional("Nova matricula: ")
                cod_curso = ler_opcional("Novo codigo de curso: ")
                data_inicio = ler_opcional("Nova data de inicio (AAAA-MM-DD): ")
                data_fim = ler_opcional("Nova data de fim (AAAA-MM-DD): ")
                status = ler_opcional("Novo status (ATIVO, TRANCADO, CONCLUIDO, CANCELADO): ")
                atualizado = vinculo.atualizar(vid, matricula, cod_curso, data_inicio, data_fim, status)
                if atualizado:
                    print("\nVinculo atualizado:")
                    exibir_tabela([atualizado])
                else:
                    print("\nVinculo nao encontrado.")
            elif op == "5":
                vid = input("_id do vinculo a deletar: ").strip()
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
            elif op == "0":
                print("Encerrando.")
                break
            else:
                print("Opcao invalida.")
        except Exception as err:
            _tratar_erro(err)


if __name__ == "__main__":
    main()
