import psycopg2
from tabulate import tabulate

from src.crud import leciona, professor, turma, usuario
from src.init_db import inicializar_banco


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


def ler_float(prompt, opcional=False):
    while True:
        valor = input(prompt).strip().replace(",", ".")
        if opcional and not valor:
            return None
        try:
            return float(valor)
        except ValueError:
            print("Valor invalido. Digite um numero.")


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
                cpf = input("CPF: ").strip()
                registro = usuario.buscar_por_cpf(cpf)
                exibir_tabela([registro] if registro else [])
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
        print("2. Buscar por CPF")
        print("3. Inserir")
        print("4. Atualizar")
        print("5. Deletar")
        print("0. Voltar")
        op = input("Opcao: ").strip()

        try:
            if op == "1":
                exibir_tabela(professor.listar())
            elif op == "2":
                cpf = input("CPF: ").strip()
                registro = professor.buscar_por_cpf(cpf)
                exibir_tabela([registro] if registro else [])
            elif op == "3":
                cpf = input("CPF (deve existir em usuario): ").strip()
                nome = input("Nome: ").strip()
                jornada = input("Tipo de jornada (20h, 40h, DE): ").strip()
                formacao = input("Formacao (Graduacao, Especializacao, Mestrado, Doutorado): ").strip()
                salario = ler_float("Salario: ")
                cod_depto = input("Codigo do departamento (ex: DCOMP): ").strip().upper()
                criado = professor.criar(cpf, nome, jornada, formacao, salario, cod_depto)
                print("\nProfessor inserido:")
                exibir_tabela([criado])
            elif op == "4":
                cpf = input("CPF do professor a atualizar: ").strip()
                print("Deixe em branco os campos que nao deseja alterar.")
                nome = ler_opcional("Novo nome: ")
                jornada = ler_opcional("Novo tipo de jornada (20h, 40h, DE): ")
                formacao = ler_opcional("Nova formacao (Graduacao, Especializacao, Mestrado, Doutorado): ")
                salario = ler_float("Novo salario: ", opcional=True)
                cod_depto = ler_opcional("Novo codigo de departamento: ")
                if cod_depto:
                    cod_depto = cod_depto.upper()
                atualizado = professor.atualizar(cpf, nome, jornada, formacao, salario, cod_depto)
                if atualizado:
                    print("\nProfessor atualizado:")
                    exibir_tabela([atualizado])
                else:
                    print("\nProfessor nao encontrado.")
            elif op == "5":
                cpf = input("CPF do professor a deletar: ").strip()
                if professor.deletar(cpf):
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
                cod_disc = input("Codigo da disciplina (ex: COMP0409): ").strip().upper()
                ano = ler_int("Ano: ")
                periodo = ler_int("Periodo (1 a 4): ")
                codigo_turma = input("Codigo da turma (ex: T01): ").strip().upper()
                vagas = ler_int("Vagas: ")
                horario = ler_opcional("Horario (opcional): ")
                local = ler_opcional("Local (opcional): ")
                criada = turma.criar(cod_disc, ano, periodo, codigo_turma, vagas, horario, local)
                print("\nTurma inserida:")
                exibir_tabela([criada])
            elif op == "4":
                id_turma = ler_int("ID da turma a atualizar: ")
                print("Deixe em branco os campos que nao deseja alterar.")
                cod_disc = ler_opcional("Novo codigo da disciplina: ")
                if cod_disc:
                    cod_disc = cod_disc.upper()
                ano = ler_int("Novo ano: ", opcional=True)
                periodo = ler_int("Novo periodo: ", opcional=True)
                codigo_turma = ler_opcional("Novo codigo da turma: ")
                if codigo_turma:
                    codigo_turma = codigo_turma.upper()
                horario = ler_opcional("Novo horario: ")
                local = ler_opcional("Novo local: ")
                vagas = ler_int("Novas vagas: ", opcional=True)
                atualizada = turma.atualizar(id_turma, cod_disc, ano, periodo, codigo_turma, horario, local, vagas)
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
        print("2. Buscar por professor (CPF)")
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
                cpf = input("CPF do professor: ").strip()
                exibir_tabela(leciona.buscar_por_professor(cpf))
            elif op == "3":
                id_turma = ler_int("ID da turma: ")
                exibir_tabela(leciona.buscar_por_turma(id_turma))
            elif op == "4":
                cpf = input("CPF do professor: ").strip()
                id_turma = ler_int("ID da turma: ")
                criado = leciona.criar(cpf, id_turma)
                print("\nVinculo inserido:")
                exibir_tabela([criado])
            elif op == "5":
                cpf = input("CPF atual do professor: ").strip()
                id_turma = ler_int("ID atual da turma: ")
                print("Deixe em branco o campo que nao deseja alterar.")
                novo_cpf = ler_opcional("Novo CPF do professor: ")
                novo_id_turma = ler_int("Novo ID da turma: ", opcional=True)
                atualizado = leciona.atualizar(cpf, id_turma, novo_cpf, novo_id_turma)
                if atualizado:
                    print("\nVinculo atualizado:")
                    exibir_tabela([atualizado])
                else:
                    print("\nRegistro nao encontrado.")
            elif op == "6":
                cpf = input("CPF do professor: ").strip()
                id_turma = ler_int("ID da turma: ")
                if leciona.deletar(cpf, id_turma):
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
