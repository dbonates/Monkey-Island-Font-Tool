#!/usr/bin/env python3

import argparse
import shutil
import sys
import tempfile
from pathlib import Path

from scumm_games import find_game, list_games
from scummrp import ScummExtractor
from scummfont import ScummFont


def find_char_files(dump_dir: Path) -> list:
    """Encontra todos os arquivos CHAR extraídos."""
    char_files = []
    for char_file in dump_dir.rglob('CHAR_*'):
        if char_file.is_file():
            char_files.append(char_file)
    return sorted(char_files)


def import_font_to_game(game_id: str, game_dir: Path, input_bmp: Path,
                       char_index: int, verbose: bool = False):
    """
    Importa BMP editado de volta para o jogo.
    
    Args:
        game_id: ID do jogo (ex: 'monkeycd')
        game_dir: Diretório do jogo
        input_bmp: Caminho do BMP editado
        char_index: Índice do CHAR a substituir
        verbose: Modo verbose
    """
    # Verifica se o jogo existe
    try:
        game = find_game(game_id)
        print(f"Jogo: {game.name}")
    except ValueError as e:
        print(f"Erro: {e}")
        print("\nJogos disponíveis:")
        list_games()
        return 1
    
    # Verifica se o BMP existe
    if not input_bmp.exists():
        print(f"Erro: Arquivo não encontrado: {input_bmp}")
        return 1
    
    # Cria diretório temporário
    dump_dir = Path(tempfile.mkdtemp(prefix=f'scumm_import_{game_id}_'))
    
    try:
        print(f"\n[1/4] Extraindo CHAR original...")
        
        # Extrai o CHAR atual
        extractor = ScummExtractor(game_id, game_dir, dump_dir)
        extractor.verbose = verbose
        extractor.extract_blocks('CHAR')
        
        # Encontra o CHAR específico
        char_files = find_char_files(dump_dir)
        
        if char_index >= len(char_files):
            print(f"✗ Índice inválido: {char_index} (existem {len(char_files)} CHARs)")
            return 1
        
        original_char = char_files[char_index]
        print(f"  → CHAR original: {original_char.name}")
        
        print(f"\n[2/4] Carregando BMP editado...")
        
        # Carrega o BMP e converte para CHAR
        font = ScummFont(original_char)
        
        # Carrega info da fonte original
        with open(original_char, 'rb') as f:
            (font.version, font.bpp, font.max_height, font.max_width,
             font.bytes_per_char, font.num_chars, font.base_offset) = font.read_font_info(f)
        
        if font.bpp == 1:
            from scummfont import change_palette_bpp1
            change_palette_bpp1(font.palette)
        
        # Carrega o BMP editado
        font.load_bmp(input_bmp)
        
        print(f"\n[3/4] Convertendo BMP para formato CHAR...")
        
        # Salva como novo CHAR
        modified_char = dump_dir / f'CHAR_modified_{char_index:04d}'
        font.save_font(modified_char)
        
        print(f"\n[4/4] Injetando no jogo...")
        
        # Injeta de volta no arquivo DISK
        extractor.inject_block(modified_char, char_index)
        
        print(f"\n{'='*60}")
        print(f"✓ Fonte importada com sucesso!")
        print(f"{'='*60}")
        print(f"Arquivo modificado: {extractor.disk_file.filepath}")
        print(f"Backup criado: {extractor.disk_file.filepath}.bak")
        print(f"\n⚠️  Teste o jogo para verificar se tudo está correto!")
        
        return 0
        
    except Exception as e:
        print(f"\n✗ Erro: {e}")
        import traceback
        traceback.print_exc()
        return 1
        
    finally:
        # Limpa diretório temporário
        if dump_dir.exists():
            shutil.rmtree(dump_dir)
            if verbose:
                print(f"\n  Diretório temporário removido: {dump_dir}")


def extract_font_direct(game_id: str, game_dir: Path, output_bmp: Path,
                       char_index: int = None, keep_dump: bool = False,
                       verbose: bool = False):
    """
    Extrai fonte diretamente do jogo para BMP.
    
    Args:
        game_id: ID do jogo (ex: 'monkeycd')
        game_dir: Diretório do jogo
        output_bmp: Caminho para salvar o BMP
        char_index: Índice do CHAR a extrair (None para listar)
        keep_dump: Se True, mantém o dump temporário
        verbose: Modo verbose
    """
    # Verifica se o jogo existe
    try:
        game = find_game(game_id)
        print(f"Jogo: {game.name}")
    except ValueError as e:
        print(f"Erro: {e}")
        print("\nJogos disponíveis:")
        list_games()
        return 1
    
    # Cria diretório temporário ou usa um persistente
    if keep_dump:
        dump_dir = Path.cwd() / f'dump_{game_id}'
        dump_dir.mkdir(parents=True, exist_ok=True)
        temp_cleanup = False
    else:
        dump_dir = Path(tempfile.mkdtemp(prefix=f'scumm_dump_{game_id}_'))
        temp_cleanup = True
    
    try:
        print(f"\n[1/3] Extraindo blocos CHAR...")
        print(f"  Diretório: {dump_dir}")
        
        # Passo 1: Extrair blocos CHAR com scummrp
        extractor = ScummExtractor(game_id, game_dir, dump_dir)
        extractor.verbose = verbose
        extractor.extract_blocks('CHAR')
        
        # Passo 2: Encontrar arquivos CHAR
        print(f"\n[2/3] Procurando arquivos CHAR...")
        char_files = find_char_files(dump_dir)
        
        if not char_files:
            print("  ✗ Nenhum arquivo CHAR encontrado!")
            return 1
        
        print(f"  ✓ Encontrados {len(char_files)} arquivo(s) CHAR:")
        for i, char_file in enumerate(char_files):
            rel_path = char_file.relative_to(dump_dir)
            size_kb = char_file.stat().st_size / 1024
            print(f"    [{i}] {rel_path} ({size_kb:.1f} KB)")
        
        # Se não especificou índice, apenas lista
        if char_index is None:
            print("\n💡 Use -c/--char-index para especificar qual fonte extrair")
            print(f"   Exemplo: -c 0 para extrair {char_files[0].name}")
            return 0
        
        # Valida índice
        if char_index < 0 or char_index >= len(char_files):
            print(f"\n✗ Índice inválido: {char_index}")
            print(f"  Use um valor entre 0 e {len(char_files) - 1}")
            return 1
        
        selected_char = char_files[char_index]
        print(f"\n  → Fonte selecionada: {selected_char.name}")
        
        # Passo 3: Converter CHAR para BMP com scummfont
        print(f"\n[3/3] Convertendo para BMP...")
        font = ScummFont(selected_char)
        font.load_font()
        font.save_bmp(output_bmp)
        
        print(f"\n{'='*60}")
        print(f"✓ Extração concluída com sucesso!")
        print(f"{'='*60}")
        print(f"Fonte extraída: {output_bmp}")
        print(f"Dimensões: {font.max_width}x{font.max_height * font.num_chars} pixels")
        print(f"Caracteres: {font.num_chars}")
        print(f"Bits por pixel: {font.bpp}")
        
        if keep_dump:
            print(f"\nArquivos mantidos em: {dump_dir}")
        
        return 0
        
    except Exception as e:
        print(f"\n✗ Erro: {e}")
        import traceback
        traceback.print_exc()
        return 1
        
    finally:
        # Limpa diretório temporário se necessário
        if temp_cleanup and dump_dir.exists():
            shutil.rmtree(dump_dir)
            if verbose:
                print(f"\n  Diretório temporário removido: {dump_dir}")


def main():
    """Função principal."""
    parser = argparse.ArgumentParser(
        description='MI Font Tool - Extração e importação de fontes SCUMM',
        epilog='''
Exemplos:
  # EXPORTAR: Listar fontes disponíveis
  %(prog)s -g monkeycd -o font.bmp
  
  # EXPORTAR: Extrair primeira fonte
  %(prog)s -g monkeycd -o font.bmp -c 0
  
  # IMPORTAR: Aplicar BMP editado no jogo
  %(prog)s -g monkeycd -i font_editado.bmp -c 0
  
  # Extrair de Monkey Island 2
  %(prog)s -g monkey2 -p /path/to/MI2 -o mi2_font.bmp -c 0
  
  # Listar jogos suportados
  %(prog)s -L
        ''',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument('-g', '--game-id', required=False,
                       help='ID do jogo (ex: monkeycd, monkey2, loomcd)')
    
    parser.add_argument('-p', '--game-dir', default='.',
                       help='Diretório do jogo (padrão: diretório atual)')
    
    parser.add_argument('-o', '--output', required=False,
                       help='EXPORTAR: Arquivo BMP de saída')
    
    parser.add_argument('-i', '--import-bmp', required=False, metavar='BMP',
                       help='IMPORTAR: Arquivo BMP editado para aplicar no jogo')
    
    parser.add_argument('-c', '--char-index', type=int,
                       help='Índice do CHAR a extrair/importar (0, 1, 2...). Omita para listar')
    
    parser.add_argument('-k', '--keep-dump', action='store_true',
                       help='Mantém diretório de dump (útil para debug)')
    
    parser.add_argument('-v', '--verbose', action='store_true',
                       help='Modo verbose')
    
    parser.add_argument('-L', '--list-games', action='store_true',
                       help='Lista todos os jogos suportados')
    
    args = parser.parse_args()
    
    # Lista jogos
    if args.list_games:
        list_games()
        return 0
    
    # Validações
    if not args.game_id:
        print("Erro: -g/--game-id é obrigatório (ou use -L para listar jogos)")
        parser.print_help()
        return 1
    
    # Modo import ou export?
    if args.import_bmp:
        # MODO IMPORT
        if args.char_index is None:
            print("Erro: -c/--char-index é obrigatório para importar")
            return 1
        
        game_dir = Path(args.game_dir).resolve()
        import_bmp = Path(args.import_bmp).resolve()
        
        if not game_dir.exists():
            print(f"Erro: Diretório não encontrado: {game_dir}")
            return 1
        
        return import_font_to_game(
            game_id=args.game_id,
            game_dir=game_dir,
            input_bmp=import_bmp,
            char_index=args.char_index,
            verbose=args.verbose
        )
    else:
        # MODO EXPORT
        if not args.output:
            print("Erro: -o/--output é obrigatório para exportar")
            print("       Ou use -i/--import-bmp para importar um BMP editado")
            parser.print_help()
            return 1
        
        game_dir = Path(args.game_dir).resolve()
        output_bmp = Path(args.output).resolve()
        
        if not game_dir.exists():
            print(f"Erro: Diretório não encontrado: {game_dir}")
            return 1
        
        # Cria diretório de saída se necessário
        output_bmp.parent.mkdir(parents=True, exist_ok=True)
        
        return extract_font_direct(
            game_id=args.game_id,
            game_dir=game_dir,
            output_bmp=output_bmp,
            char_index=args.char_index,
            keep_dump=args.keep_dump,
            verbose=args.verbose
        )


if __name__ == '__main__':
    sys.exit(main())
