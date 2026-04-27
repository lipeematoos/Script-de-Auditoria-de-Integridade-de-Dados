import re
from pathlib import Path

import pandas as pd

# Configuração inicial
ARQUIVO_ENTRADA = Path("data/exemplo_entrada_suja.csv")
ARQUIVO_SAIDA = Path("data/exemplo_saida_limpa.csv")
ARQUIVO_PROBLEMA = Path("data/exemplo_registros_problema.csv")
COLUNA_EMAIL = "email"
CHAVES_DUPLICIDADE = ["nome", "email"]

# Expressão regular simples para validação de e-mail
PADRAO_EMAIL = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def carregar_dados(caminho: Path) -> pd.DataFrame:
    """Carrega o CSV de entrada e trata erros comuns."""
    try:
        print(f"Lendo arquivo de dados: {caminho}")
        return pd.read_csv(caminho, dtype=str)
    except FileNotFoundError:
        raise FileNotFoundError(f"Arquivo não encontrado: {caminho}")
    except pd.errors.EmptyDataError:
        raise ValueError(f"Arquivo CSV vazio ou inválido: {caminho}")
    except pd.errors.ParserError:
        raise ValueError(f"Erro ao interpretar o CSV: {caminho}")


def padronizar_colunas(df: pd.DataFrame) -> pd.DataFrame:
    """Normaliza os nomes de coluna para minúsculas e underscores."""
    colunas = [str(col).strip().lower().replace(" ", "_") for col in df.columns]
    df.columns = colunas
    print("Colunas padronizadas:", df.columns.tolist())
    return df


def limpar_textos(df: pd.DataFrame) -> pd.DataFrame:
    """Limpa textos e normaliza e-mails para minúsculas."""
    for coluna in df.select_dtypes(include=["object"]).columns:
        df[coluna] = (
            df[coluna]
            .astype(str)
            .fillna("")
            .map(lambda valor: valor.strip())
            .replace({"": pd.NA})
        )

    if COLUNA_EMAIL in df.columns:
        df[COLUNA_EMAIL] = df[COLUNA_EMAIL].astype(str).str.lower()

    print("Limpeza de textos concluída")
    return df


def validar_emails(df: pd.DataFrame, coluna_email: str) -> pd.Series:
    """Retorna uma série booleana indicando se o e-mail é válido."""
    if coluna_email not in df.columns:
        raise KeyError(f"Coluna de e-mail não encontrada: {coluna_email}")

    validacao = df[coluna_email].fillna("").astype(str).str.match(PADRAO_EMAIL)
    return validacao.fillna(False)


def verificar_nulos(df: pd.DataFrame) -> pd.Series:
    """Conta valores nulos por coluna."""
    nulos = df.isna().sum()
    print("Campos nulos por coluna:")
    for coluna, total in nulos.items():
        print(f"  - {coluna}: {total}")
    return nulos


def remover_duplicados(df: pd.DataFrame, chaves: list[str]) -> tuple[pd.DataFrame, pd.Series]:
    """Marca e remove registros duplicados com base nas chaves informadas."""
    for chave in chaves:
        if chave not in df.columns:
            raise KeyError(f"Coluna de duplicidade ausente: {chave}")

    duplicados = df.duplicated(subset=chaves, keep="first")
    print(f"Total de duplicados detectados: {duplicados.sum()}")
    return df.loc[~duplicados].copy(), duplicados


def gerar_relatorio(df_original: pd.DataFrame, df_limpo: pd.DataFrame, duplicados: pd.Series, emails_invalidos: pd.Series, nulos: pd.Series) -> None:
    """Apresenta o resumo de execução no terminal."""
    total_original = len(df_original)
    total_limpo = len(df_limpo)
    total_duplicados = duplicados.sum()
    total_emails_invalidos = (~emails_invalidos).sum()
    total_campos_nulos = nulos.sum()
    total_celulas = total_original * len(df_original.columns)
    linhas_com_nulos = df_original.isna().any(axis=1).sum()
    total_registros_problema = total_original - total_limpo

    percent_duplicados = (total_duplicados / total_original * 100) if total_original else 0
    percent_emails_invalidos = (total_emails_invalidos / total_original * 100) if total_original else 0
    percent_linhas_nulas = (linhas_com_nulos / total_original * 100) if total_original else 0
    percent_celulas_nulas = (total_campos_nulos / total_celulas * 100) if total_celulas else 0
    percent_registros_problema = (total_registros_problema / total_original * 100) if total_original else 0

    print("\n=== Relatório de Qualidade de Dados ===")
    print(f"Registros originais: {total_original}")
    print(f"Registros válidos finais: {total_limpo}")
    print(f"Registros problemáticos: {total_registros_problema} ({percent_registros_problema:.1f}%)")
    print(f"Duplicados removidos: {total_duplicados} ({percent_duplicados:.1f}%)")
    print(f"E-mails inválidos encontrados: {total_emails_invalidos} ({percent_emails_invalidos:.1f}%)")
    print(f"Linhas com pelo menos um campo nulo: {linhas_com_nulos} ({percent_linhas_nulas:.1f}%)")
    print(f"Campos nulos totais: {total_campos_nulos} de {total_celulas} ({percent_celulas_nulas:.1f}%)")
    print("======================================\n")

    if total_emails_invalidos > 0:
        print("Aviso: existem e-mails inválidos que foram preservados no arquivo de problema para auditoria.")
    if total_campos_nulos > 0:
        print("Aviso: existem campos nulos no conjunto original")


def salvar_arquivo(df: pd.DataFrame, caminho: Path) -> None:
    """Salva o DataFrame em CSV."""
    df.to_csv(caminho, index=False)
    print(f"Arquivo salvo: {caminho}")


def criar_status_qualidade(df: pd.DataFrame, emails_invalidos: pd.Series, duplicados: pd.Series) -> pd.DataFrame:
    """Cria uma coluna de status de qualidade para auditoria."""
    df["status_qualidade"] = "valido"

    df.loc[~emails_invalidos, "status_qualidade"] = "email_invalido"
    df.loc[df.isna().any(axis=1) & (df["status_qualidade"] == "valido"), "status_qualidade"] = "campo_nulo"
    df.loc[duplicados, "status_qualidade"] = "duplicado_removido"

    print("Coluna status_qualidade gerada")
    return df


def main() -> None:
    try:
        df = carregar_dados(ARQUIVO_ENTRADA)
    except (FileNotFoundError, ValueError) as erro:
        print(f"Erro: {erro}")
        return

    df = padronizar_colunas(df)

    if COLUNA_EMAIL not in df.columns:
        print(f"Erro: coluna de e-mail ausente ({COLUNA_EMAIL})")
        return

    try:
        df = limpar_textos(df)
        emails_validos = validar_emails(df, COLUNA_EMAIL)
        nulos = verificar_nulos(df)

        duplicados = df.duplicated(subset=CHAVES_DUPLICIDADE, keep="first")
        df_com_status = criar_status_qualidade(df.copy(), emails_validos, duplicados)

        df_sem_duplicados = df_com_status.loc[~duplicados].copy()
        df_limpo = df_sem_duplicados.loc[df_sem_duplicados["status_qualidade"] == "valido"].copy()
        df_problema = df_com_status.loc[df_com_status["status_qualidade"] != "valido"].copy()

        salvar_arquivo(df_limpo, ARQUIVO_SAIDA)
        salvar_arquivo(df_problema, ARQUIVO_PROBLEMA)
        gerar_relatorio(df, df_limpo, duplicados, emails_validos, nulos)
    except KeyError as erro:
        print(f"Erro de coluna: {erro}")
    except Exception as erro:
        print(f"Erro inesperado: {erro}")


if __name__ == "__main__":
    main()
