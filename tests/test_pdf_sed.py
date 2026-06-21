import os
import sys
import re
import unittest
from unittest.mock import patch, MagicMock

# Adiciona o diretório pai (raiz do projeto) ao sys.path para permitir a importação dos módulos
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import search_pdf_tables


class TestPdfSedProject(unittest.TestCase):
    """
    Suite de testes para validar caminhos, auditoria estática e
    lógica de busca de tabelas nos PDFs do projeto SED.
    """

    def setUp(self):
        # O diretório base do projeto agora é o diretório pai da pasta de testes
        self.base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
        self.bash_script = os.path.join(self.base_dir, "baixar_sed_pdf_bash.sh")
        self.win_script = os.path.join(self.base_dir, "baixar_sed_pdf_win11.sh")
        self.nomes_file = os.path.join(self.base_dir, "nomes_sed.txt")

    # =========================================================================
    # 1. AUDITORIA ESTÁTICA DOS SCRIPTS BASH
    # =========================================================================

    def test_bash_scripts_no_hardcoded_user_home(self):
        """
        Verifica se nenhum script shell contém caminhos rígidos
        apontando para a home de um usuário específico (ex: /home/sant).
        """
        scripts_to_check = [self.bash_script, self.win_script]
        hardcoded_home_pattern = re.compile(r'/home/(?!sant/\.gemini)[a-zA-Z0-9_-]+')

        for script_path in scripts_to_check:
            if not os.path.exists(script_path):
                continue
            with open(script_path, "r", encoding="utf-8") as f:
                content = f.read()
                matches = hardcoded_home_pattern.findall(content)
                self.assertEqual(
                    len(matches),
                    0,
                    f"Erro de Auditoria: O script {os.path.basename(script_path)} "
                    f"contém caminhos rígidos indesejados: {matches}"
                )

    def test_bash_scripts_use_dynamic_vars(self):
        """
        Verifica se os scripts bash utilizam variáveis de ambiente como
        $DIR ou $HOME para definir os caminhos locais de destino e arquivos.
        """
        if os.path.exists(self.bash_script):
            with open(self.bash_script, "r", encoding="utf-8") as f:
                content = f.read()
                # Deve usar $DIR para a lista
                self.assertIn("LISTA=\"$DIR/nomes_sed.txt\"", content)
                # Deve usar $HOME ou $DIR para o destino
                self.assertTrue("DESTINO=\"$HOME/" in content or "DESTINO=\"$DIR/" in content)

    # =========================================================================
    # 2. INTEGRIDADE DO ARQUIVO nomes_sed.txt
    # =========================================================================

    def test_nomes_sed_txt_integrity(self):
        """
        Garante que nomes_sed.txt existe, não está vazio, não possui linhas
        com caminhos absolutos e todos os nomes listados terminam com extensão válida.
        """
        self.assertTrue(os.path.exists(self.nomes_file), "nomes_sed.txt não existe!")
        
        with open(self.nomes_file, "r", encoding="utf-8") as f:
            lines = [line.strip() for line in f if line.strip()]

        self.assertGreater(len(lines), 0, "O arquivo nomes_sed.txt está vazio!")

        for idx, filename in enumerate(lines, 1):
            # Garante que não é um caminho absoluto nem contém subpastas
            self.assertNotIn("/", filename, f"Linha {idx}: Nome de arquivo não deve conter barras: '{filename}'")
            self.assertNotIn("\\", filename, f"Linha {idx}: Nome de arquivo não deve conter barras invertidas: '{filename}'")
            # Garante que termina com .pdf
            self.assertTrue(
                filename.lower().endswith(".pdf"),
                f"Linha {idx}: Arquivo '{filename}' deve ter a extensão .pdf"
            )

    # =========================================================================
    # 3. TESTES UNITÁRIOS DO SCRIPT PYTHON (search_pdf_tables.py)
    # =========================================================================

    @patch("os.path.exists")
    @patch("builtins.print")
    def test_python_search_directory_not_found(self, mock_print, mock_exists):
        """
        Verifica que se nenhum dos diretórios (local ou fallback) existir,
        o script reporta o erro e encerra sem lançar exceção.
        """
        # Ambos os caminhos não existem
        mock_exists.side_effect = lambda path: False

        search_pdf_tables.search_pdfs()

        # Deve imprimir a mensagem de erro esperada
        expected_msg = f"Directory {search_pdf_tables.PDF_DIR} or {search_pdf_tables.ALT_PDF_DIR} not found."
        mock_print.assert_any_call(expected_msg)

    @patch("os.path.exists")
    @patch("os.listdir")
    @patch("builtins.print")
    def test_python_search_fallback_to_alt_dir(self, mock_print, mock_listdir, mock_exists):
        """
        Verifica que se o diretório local (PDF_DIR) não existir mas o fallback
        (ALT_PDF_DIR) existir, o script realiza a busca nele.
        """
        # PDF_DIR não existe, mas ALT_PDF_DIR existe
        mock_exists.side_effect = lambda path: path == search_pdf_tables.ALT_PDF_DIR
        mock_listdir.return_value = []

        search_pdf_tables.search_pdfs()

        # Deve imprimir que está buscando no diretório de fallback
        expected_msg = f"Searching in {search_pdf_tables.ALT_PDF_DIR}..."
        mock_print.assert_any_call(expected_msg)

    @patch("os.path.exists")
    @patch("os.listdir")
    @patch("search_pdf_tables.PdfReader")
    @patch("builtins.print")
    def test_python_search_file_filtering(self, mock_print, mock_pdf_reader, mock_listdir, mock_exists):
        """
        Verifica que o filtro de prioridades funciona: apenas arquivos contendo
        'NCA104' ou 'NCA057' devem ser abertos pelo PdfReader. Outros devem ser ignorados.
        """
        # Diretório existe
        mock_exists.return_value = True
        
        # Lista com arquivos prioritários, arquivos não prioritários e um não-pdf
        mock_listdir.return_value = [
            "NCA001_SEESP_Integracao_ValidarUsuario.pdf",  # Não prioritário
            "NCA104_SEESP_Integracao_TabelasDominio.pdf",  # Prioritário
            "NCA057_SEESP_Integracao_TipoClasse.pdf",      # Prioritário
            "documento.txt"                                 # Não PDF
        ]

        # Configura o mock do PdfReader para simular leitura sem erros
        mock_reader_instance = MagicMock()
        mock_reader_instance.pages = []
        mock_pdf_reader.return_value = mock_reader_instance

        search_pdf_tables.search_pdfs()

        # Verifica quantas vezes o PdfReader foi chamado e com quais arquivos
        called_files = [call[0][0] for call in mock_pdf_reader.call_args_list]
        
        # Não deve abrir o NCA001 nem o documento.txt
        for f in called_files:
            self.assertTrue(
                "NCA104" in f or "NCA057" in f,
                f"Arquivo não prioritário foi lido: {f}"
            )
        
        # Deve ter lido exatamente os 2 prioritários
        self.assertEqual(len(called_files), 2)


if __name__ == "__main__":
    unittest.main()
