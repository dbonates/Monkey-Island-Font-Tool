# 🚀 Quick Start - Comandos Rápidos

## Uso Mais Simples

```bash
# 1. Ver fontes disponíveis
./mi_font_tool.py -g monkeycd -o font.bmp

# 2. Extrair fonte principal
./mi_font_tool.py -g monkeycd -o font.bmp -c 1
```

## 🎨 Workflow Completo: Editar Fontes

```bash
# 1. EXPORTAR: Extrair fonte do jogo
./mi_font_tool.py -g monkeycd -o minha_fonte.bmp -c 1

# 2. Editar minha_fonte.bmp no GIMP, Photoshop, Aseprite...
#    ⚠️ Não modifique a paleta, apenas os pixels!

# 3. IMPORTAR: Aplicar de volta no jogo
./mi_font_tool.py -g monkeycd -i minha_fonte.bmp -c 1
#    ✓ Backup criado automaticamente (.bak)

# 4. Testar no ScummVM!
```

## Comandos Úteis

```bash
# Listar todos os jogos
./mi_font_tool.py -L

# Extrair com mais informações
./mi_font_tool.py -g monkeycd -o font.bmp -c 1 -v

# Manter arquivos temporários (para debug)
./mi_font_tool.py -g monkeycd -o font.bmp -c 1 -k

# Múltiplas fontes (Monkey Island CD tem 5)
./mi_font_tool.py -g monkeycd -o font0.bmp -c 0
./mi_font_tool.py -g monkeycd -o font1.bmp -c 1
./mi_font_tool.py -g monkeycd -o font2.bmp -c 2
./mi_font_tool.py -g monkeycd -o font3.bmp -c 3
./mi_font_tool.py -g monkeycd -o font4.bmp -c 4
```

## Outros Jogos

```bash
# Monkey Island 2
./mi_font_tool.py -g monkey2 -p /caminho/MI2 -o mi2.bmp -c 0

# Loom CD
./mi_font_tool.py -g loomcd -p /caminho/Loom -o loom.bmp -c 0

# Day of the Tentacle
./mi_font_tool.py -g tentacle -p /caminho/DOTT -o dott.bmp -c 0

# Sam & Max
./mi_font_tool.py -g samnmax -p /caminho/SamMax -o sam.bmp -c 0
```

## Usando Ferramentas Separadas (Avançado)

```bash
# ScummRp sozinho (extrair blocos)
./scummrp.py -g monkeycd -p . -o -d dump -t CHAR -v

# ScummFont sozinho (converter)
./scummfont.py o dump/DISK_0001/LECF/LFLF_0001/CHAR_0001 font.bmp
./scummfont.py i dump/DISK_0001/LECF/LFLF_0001/CHAR_0001 font_editado.bmp
```

## 💡 Dica: Alias

Adicione no seu `~/.zshrc` ou `~/.bashrc`:

```bash
alias scumm-font='python3 /path/to/mi_font_tool.py'
```

Depois use assim:

```bash
scumm-font -g monkeycd -o font.bmp -c 1
scumm-font -g monkeycd -i font_editado.bmp -c 1
```

## ⚠️ Avisos Importantes

- **Backup automático**: `.bak` é criado antes de modificar o jogo
- **Não modifique a paleta** do BMP, apenas os pixels
- **Teste no ScummVM** após cada importação
- **Restaurar backup**: `mv MONKEY.001.bak MONKEY.001`
