import psycopg2
from tabulate import tabulate

from src.crud import leciona, professor, turma, usuario
from src.init_db import inicializar_banco

FORMACOES_MAP = {
    "graduacao": "Graduação",
    "graduação": "Graduação",
    "especializacao": "Especialização",
    "especialização": "Especialização",
    "mestrado": "Mestrado",
    "doutorado": "Doutorado",
}


def exibir_tabela(registros):
    if not registros:
        print("\nNenhum registro encontrado.")
        return
    print()
    print(tabulate(registros, headers="keys", tablefmt="psql"))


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


def normalizar_formacao(valor):
    if not valor:
        return None
    return FORMACOES_MAP.get(valor.lower(), valor)


def menu_usuario():
    while True:
        print("\n--- USUARIO ---")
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
                registro = usuario.buscar_por_cpf(cpf)
                exibir_tabela([registro] if registro else [])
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
        except psycopg2.Error as err:
            print(f"\nErro no banco de dados: {err.pgerror or err}")


def menu_professor():
    while True:
        print("\n--- PROFESSOR ---")
        print("1. Listar")
        print("2. Buscar por matricula")
        print("3. Inserir")
        print("4. Atualizar")
        print("5. Deletar")
        print("0. Voltar")
        op = input("Opcao: ").strip()

        try:
            if op == "1":
                exibir_tabela(professor.listar())
            elif op == "2":
                mat = input("Matricula do professor (ex: P100): ").strip().upper()
                registro = professor.buscar_por_matricula(mat)
                exibir_tabela([registro] if registro else [])
            elif op == "3":
                mat = input("Matricula do professor (ex: P1600): ").strip().upper()
                cpf = ler_int("CPF do usuario (opcional): ", opcional=True)
                depto = ler_opcional("Codigo do departamento (ex: DCOMP, opcional): ")
                if depto:
                    depto = depto.upper()
                formacao = normalizar_formacao(
                    ler_opcional("Formacao (Graduacao, Especializacao, Mestrado, Doutorado, opcional): ")
                )
                data_adm = ler_opcional("Data de admissao (AAAA-MM-DD, opcional): ")
                jornada = ler_opcional("Tipo de jornada (20h, 40h, DE, opcional): ")
                salario = ler_float("Salario (opcional): ", opcional=True)
                criado = professor.criar(mat, cpf, depto, formacao, data_adm, jornada, salario)
                print("\nProfessor inserido:")
                exibir_tabela([criado])
            elif op == "4":
                mat = input("Matricula do professor a atualizar (ex: P100): ").strip().upper()
                print("Deixe em branco os campos que nao deseja alterar.")
                cpf = ler_int("Novo CPF: ", opcional=True)
                depto = ler_opcional("Novo departamento: ")
                if depto:
                    depto = depto.upper()
                formacao = normalizar_formacao(ler_opcional("Nova formacao: "))
                data_adm = ler_opcional("Nova data de admissao (AAAA-MM-DD): ")
                jornada = ler_opcional("Novo tipo de jornada (20h, 40h, DE): ")
                salario = ler_float("Novo salario: ", opcional=True)
                atualizado = professor.atualizar(mat, cpf, depto, formacao, data_adm, jornada, salario)
                if atualizado:
                    print("\nProfessor atualizado:")
                    exibir_tabela([atualizado])
                else:
                    print("\nProfessor nao encontrado.")
            elif op == "5":
                mat = input("Matricula do professor a deletar: ").strip().upper()
                if professor.deletar(mat):
                    print("\nProfessor removido.")
                else:
                    print("\nProfessor nao encontrado.")
            elif op == "0":
                break
            else:
                print("Opcao invalida.")
        except psycopg2.Error as err:
            print(f"\nErro no banco de dados: {err.pgerror or err}")


def menu_turma():
    while True:
        print("\n--- TURMA ---")
        print("1. Listar")
        print("2. Buscar por ID")
        print("3. Inserir")
        print("4. Atualizar")
        print("5. Deletar")
        print("0. Voltar")
        op = input("Opcao: ").strip()

        try:
            if op == "1":
                exibir_tabela(turma.listar())
            elif op == "2":
                id_turma = ler_int("ID da turma: ")
                registro = turma.buscar_por_id(id_turma)
                exibir_tabela([registro] if registro else [])
            elif op == "3":
                cod_disc = input("Codigo da disciplina (ex: COMP0311): ").strip().upper()
                numero = ler_int("Numero da turma (opcional): ", opcional=True)
                ano = ler_int("Ano (ex: 2017 ou 2019, opcional): ", opcional=True)
                semestre = ler_int("Semestre (ex: 1 ou 2, opcional): ", opcional=True)
                criada = turma.criar(cod_disc, numero, ano, semestre)
                print("\nTurma inserida:")
                exibir_tabela([criada])
            elif op == "4":
                id_turma = ler_int("ID da turma a atualizar: ")
                print("Deixe em branco os campos que nao deseja alterar.")
                cod_disc = ler_opcional("Novo codigo da disciplina: ")
                if cod_disc:
                    cod_disc = cod_disc.upper()
                numero = ler_int("Novo numero da turma: ", opcional=True)
                ano = ler_int("Novo ano: ", opcional=True)
                semestre = ler_int("Novo semestre: ", opcional=True)
                atualizada = turma.atualizar(id_turma, cod_disc, numero, ano, semestre)
                if atualizada:
                    print("\nTurma atualizada:")
                    exibir_tabela([atualizada])
                else:
                    print("\nTurma nao encontrada.")
            elif op == "5":
                id_turma = ler_int("ID da turma a deletar: ")
                if turma.deletar(id_turma):
                    print("\nTurma removida.")
                else:
                    print("\nTurma nao encontrada.")
            elif op == "0":
                break
            else:
                print("Opcao invalida.")
        except psycopg2.Error as err:
            print(f"\nErro no banco de dados: {err.pgerror or err}")


def menu_leciona():
    while True:
        print("\n--- LECIONA ---")
        print("1. Listar")
        print("2. Buscar por professor (matricula)")
        print("3. Buscar por turma (ID)")
        print("4. Inserir")
        print("5. Atualizar")
        print("6. Deletar")
        print("0. Voltar")
        op = input("Opcao: ").strip()

        try:
            if op == "1":
                exibir_tabela(leciona.listar())
            elif op == "2":
                mat = input("Matricula do professor (ex: P100): ").strip().upper()
                exibir_tabela(leciona.buscar_por_professor(mat))
            elif op == "3":
                id_turma = ler_int("ID da turma: ")
                exibir_tabela(leciona.buscar_por_turma(id_turma))
            elif op == "4":
                id_turma = ler_int("ID da turma: ")
                mat = input("Matricula do professor (ex: P100): ").strip().upper()
                criado = leciona.criar(id_turma, mat)
                print("\nVinculo inserido:")
                exibir_tabela([criado])
            elif op == "5":
                id_turma = ler_int("ID atual da turma: ")
                mat = input("Matricula atual do professor: ").strip().upper()
                print("Deixe em branco o campo que nao deseja alterar.")
                novo_id_turma = ler_int("Novo ID da turma: ", opcional=True)
                nova_mat = ler_opcional("Nova matricula do professor: ")
                if nova_mat:
                    nova_mat = nova_mat.upper()
                atualizado = leciona.atualizar(id_turma, mat, novo_id_turma, nova_mat)
                if atualizado:
                    print("\nVinculo atualizado:")
                    exibir_tabela([atualizado])
                else:
                    print("\nRegistro nao encontrado.")
            elif op == "6":
                id_turma = ler_int("ID da turma: ")
                mat = input("Matricula do professor: ").strip().upper()
                if leciona.deletar(id_turma, mat):
                    print("\nVinculo removido.")
                else:
                    print("\nRegistro nao encontrado.")
            elif op == "0":
                break
            else:
                print("Opcao invalida.")
        except psycopg2.Error as err:
            print(f"\nErro no banco de dados: {err.pgerror or err}")


def main():
    while True:
        print("\n=== CRUD UNIVERSIDADE (POSTGRESQL) ===")
        print("1. Usuario")
        print("2. Professor")
        print("3. Turma")
        print("4. Leciona")
        print("5. Inicializar schema e dados (docs/universidade.sql)")
        print("0. Sair")
        op = input("Opcao: ").strip()

        if op == "1":
            menu_usuario()
        elif op == "2":
            menu_professor()
        elif op == "3":
            menu_turma()
        elif op == "4":
            menu_leciona()
        elif op == "5":
            try:
                inicializar_banco()
                print("\nSchema universidade criado/atualizado com sucesso.")
            except psycopg2.Error as err:
                print(f"\nErro ao inicializar banco: {err.pgerror or err}")
        elif op == "0":
            break
        else:
            print("Opcao invalida.")


if __name__ == "__main__":
    main()
