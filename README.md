# Projeto de Auditoria de Qualidade de Dados

Este projeto demonstra um fluxo simples e auditável de limpeza de dados em Python usando `pandas`, `re` e `pathlib`.

## Estrutura do projeto

- `audit_data_quality.py` - script principal de limpeza e auditoria.
- `data/exemplo_entrada_suja.csv` - exemplo de base de dados de entrada com problemas.
- `data/exemplo_saida_limpa.csv` - exemplo de saída esperada após limpeza.
- `data/exemplo_registros_problema.csv` - exemplo de arquivo com registros que exigem auditoria.

## Como executar no VS Code

1. Abra a pasta `c:\Users\fmatos\Documents\Scripts` no VS Code.
2. Abra o terminal integrado (`Ctrl+``).
3. Verifique se você tem Python 3 instalado.
4. Instale `pandas` se ainda não estiver disponível:

```powershell
python -m pip install pandas
```

5. Execute o script:

```powershell
python .\audit_data_quality.py
```

## O que o script faz

- Carrega um arquivo CSV de entrada.
- Padroniza nomes de colunas para minúsculas e underscores.
- Limpa textos removendo espaços extras e normalizando e-mails.
- Identifica registros duplicados por chaves definidas.
- Valida o formato de e-mail com regex.
- Detecta campos nulos ou vazios.
- Gera um CSV limpo e um CSV de registros problemáticos.
- Exibe um relatório de qualidade com métricas de nulidade, duplicidade e validade de e-mail.

## Por que este projeto demonstra competência

Este projeto evidencia:

- atenção a detalhes em padronização de colunas e valores;
- automação de limpeza e preparação de dados;
- validação de qualidade com e-mails e campos nulos;
- geração de artefatos auditáveis para rastrear problemas;
- preparo de bases para sistemas que dependem de importação externa.
