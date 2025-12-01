#!/bin/bash
# Exemplos de uso da ferramenta Monkey Island Font Tool

echo "=== Monkey Island Font Tool ==="
echo ""

# 1. Listar jogos suportados
echo "1. Listando jogos suportados:"
./mi_font_tool.py -L
echo ""

# 2. Listar fontes disponíveis no jogo
echo "2. Listando fontes disponíveis:"
./mi_font_tool.py -g monkeycd -o dummy.bmp
echo ""

# 3. Extrair fonte específica
echo "3. EXPORTAR: Extraindo fonte principal (índice 1):"
./mi_font_tool.py -g monkeycd -o monkey_font_main.bmp -c 1
echo ""

# 4. Extrair outra fonte
echo "4. EXPORTAR: Extraindo segunda fonte (índice 0):"
./mi_font_tool.py -g monkeycd -o monkey_font_2.bmp -c 0
echo ""

# 5. Modo verbose com dump mantido
echo "5. EXPORTAR com verbose + manter dump:"
./mi_font_tool.py -g monkeycd -o test_verbose.bmp -c 0 -v -k
echo ""

# 6. Importar fonte modificada
echo "6. IMPORTAR: Aplicando BMP editado no jogo:"
echo "   (Exemplo apenas - requer BMP editado e cria backup .bak)"
echo "   ./mi_font_tool.py -g monkeycd -i monkey_font_edited.bmp -c 1"
echo ""

# 7. Workflow completo
echo "7. Workflow completo de edição:"
echo "   a) Extrair:  ./mi_font_tool.py -g monkeycd -o font.bmp -c 1"
echo "   b) Editar font.bmp no GIMP/Photoshop..."
echo "   c) Importar: ./mi_font_tool.py -g monkeycd -i font.bmp -c 1"
echo "   d) Testar no ScummVM!"
echo ""

echo "✓ Exemplos executados com sucesso!"
echo ""
echo "Arquivos BMP criados:"
ls -lh *.bmp 2>/dev/null || echo "Nenhum arquivo BMP encontrado"
echo ""
echo "💡 Dica: Use -i para IMPORTAR fontes editadas de volta no jogo"
