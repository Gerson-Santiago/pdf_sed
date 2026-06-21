# Integração Documentação da API SED em PDF — Download e Extração de Dados

Este projeto contém scripts em Shell Bash e Python destinados a automatizar o download e a análise dos documentos PDF de especificação de integração da **SED (Secretaria da Educação do Estado de São Paulo)**.

Os documentos PDF referem-se à documentação das APIs REST de cadastro de alunos e tabelas de domínio.

---

## 📂 Estrutura do Projeto

*   **[baixar_sed_pdf_bash.sh](baixar_sed_pdf_bash.sh)**: Script Bash para sistemas Linux/macOS. Lê uma lista externa de arquivos e realiza o download concorrente/sequencial para um diretório configurado.
*   **[baixar_sed_pdf_win11.sh](baixar_sed_pdf_win11.sh)**: Script Bash otimizado (compatível com Git Bash / WSL no Windows 11). Contém a lista de arquivos embutida diretamente no script para facilitar o transporte e execução direta, salvando os PDFs localmente em uma pasta do projeto.
*   **[nomes_sed.txt](nomes_sed.txt)**: Lista contendo os nomes exatos de todos os PDFs de integração da SED que devem ser baixados.
*   **[search_pdf_tables.py](search_pdf_tables.py)**: Script Python que varre os arquivos baixados, extrai o texto interno com a biblioteca `pypdf` e busca padrões de código/tabelas de domínio (ex: códigos de "Tipo de Classe").

---

## 🚀 Como Usar

### 1. Pré-requisitos

*   **Bash** (disponível por padrão no Linux/macOS; no Windows, recomenda-se o uso do Git Bash).
*   Ferramenta **wget** para o download dos arquivos.
*   **Python 3.x** com as dependências instaladas (conforme o [requirements.txt](requirements.txt)):
    ```bash
    pip install -r requirements.txt
    ```

### 2. Download dos PDFs da SED

Temos duas abordagens para o download dos documentos da API:

#### Opção A: Linux / Unix (Usando Lista Externa)
O script [baixar_sed_pdf_bash.sh](baixar_sed_pdf_bash.sh) utiliza o arquivo de texto [nomes_sed.txt](nomes_sed.txt) como fonte dos nomes de arquivos a baixar.

1. Abra o arquivo [baixar_sed_pdf_bash.sh](baixar_sed_pdf_bash.sh) e configure a pasta de destino (`DESTINO`) e o caminho da lista (`LISTA`).
2. Execute o script:
   ```bash
   bash baixar_sed_pdf_bash.sh
   ```

#### Opção B: Windows 11 / Git Bash (Lista Embutida)
O script [baixar_sed_pdf_win11.sh](baixar_sed_pdf_win11.sh) possui os nomes dos arquivos declarados em um array interno e salva os downloads na subpasta `DOCMENTACAO_API_SED` no próprio diretório do script.

1. Execute o script no terminal Bash:
   ```bash
   bash baixar_sed_pdf_win11.sh
   ```

---

## 🔍 Pesquisa e Extração de Tabelas nos PDFs

Após baixar os PDFs para a pasta `DOCMENTACAO_API_SED`, você pode usar o analisador em Python para buscar e listar códigos específicos descritos nos documentos (como os mapeamentos de "Tipo de Classe" ou tabelas de domínio).

O script [search_pdf_tables.py](search_pdf_tables.py) está pré-configurado para focar nos arquivos `NCA104` e `NCA057` para otimizar a velocidade e reduzir ruídos de saída.

1. Execute o analisador:
   ```bash
   python search_pdf_tables.py
   ```
2. O script exibirá no terminal os códigos mapeados encontrados que seguem o formato de tabela/lista de domínio (ex: `[1] Regular`, `[14] EJA`, etc.).

---

## 🧪 Testes e Auditoria

Para garantir que novos arquivos e scripts mantenham caminhos robustos (dinâmicos usando `$HOME` ou `$DIR`) e que o script de busca permaneça íntegro, criamos uma suite de testes e auditoria automatizada:

*   **Testes Estáticos (Auditoria)**: Verifica se os scripts Bash contêm caminhos rígidos de usuários específicos (ex: `/home/sant`) e se o arquivo [nomes_sed.txt](nomes_sed.txt) possui uma estrutura válida de nomes de arquivo.
*   **Testes Unitários**: Valida os fallbacks de diretório e filtros de prioridade do script [search_pdf_tables.py](search_pdf_tables.py) mockando chamadas ao sistema de arquivos.

Para rodar a suite de testes (descoberta automática na pasta `tests/`):
```bash
python3 -m unittest discover -s tests
```

---

## 📌 Configurações Principais

*   **URL Base da SED**: `https://homologacaointegracaosed.educacao.sp.gov.br/documentacao/cadastrodealunos/REST`
*   **Pasta Padrão de Download**: `DOCMENTACAO_API_SED/` (dentro da raiz do projeto para ambos os scripts Linux/Windows)
