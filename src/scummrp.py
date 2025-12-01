#!/usr/bin/env python3

import os
import struct
from pathlib import Path
from typing import BinaryIO, List, Optional, Tuple
from scumm_games import GameDefinition, find_game


def make_tag(s: str) -> int:
    """Cria uma tag de 4 bytes a partir de uma string."""
    if len(s) == 2:
        return struct.unpack('>H', s.encode())[0]
    elif len(s) == 4:
        return struct.unpack('>I', s.encode())[0]
    else:
        raise ValueError(f"Tag inválida: {s}")


class ScummBlock:
    """Representa um bloco SCUMM."""
    
    def __init__(self, tag: int, offset: int, size: int, data: bytes):
        self.tag = tag
        self.offset = offset
        self.size = size
        self.data = data
    
    def tag_str(self) -> str:
        """Retorna a tag como string."""
        if self.tag < 0x10000:  # Tag de 2 bytes
            return struct.pack('>H', self.tag).decode('ascii', errors='ignore')
        else:  # Tag de 4 bytes
            return struct.pack('>I', self.tag).decode('ascii', errors='ignore')
    
    def __repr__(self):
        return f"ScummBlock(tag={self.tag_str()!r}, offset={self.offset}, size={self.size})"


class ScummFile:
    """Classe base para manipular arquivos SCUMM."""
    
    def __init__(self, filepath: Path, game: GameDefinition, xor_key: int = 0):
        self.filepath = filepath
        self.game = game
        self.xor_key = xor_key
        self.blocks: List[ScummBlock] = []
    
    def xor_decrypt(self, data: bytes, offset: int = 0) -> bytes:
        """Descriptografa dados com XOR se necessário."""
        if self.xor_key == 0:
            return data
        
        result = bytearray(data)
        for i in range(len(result)):
            result[i] ^= self.xor_key
        return bytes(result)
    
    def read_uint8(self, f: BinaryIO) -> int:
        """Lê um uint8."""
        return struct.unpack('B', f.read(1))[0]
    
    def read_uint16_le(self, f: BinaryIO) -> int:
        """Lê um uint16 little-endian."""
        return struct.unpack('<H', f.read(2))[0]
    
    def read_uint16_be(self, f: BinaryIO) -> int:
        """Lê um uint16 big-endian."""
        return struct.unpack('>H', f.read(2))[0]
    
    def read_uint32_le(self, f: BinaryIO) -> int:
        """Lê um uint32 little-endian."""
        return struct.unpack('<I', f.read(4))[0]
    
    def read_uint32_be(self, f: BinaryIO) -> int:
        """Lê um uint32 big-endian."""
        return struct.unpack('>I', f.read(4))[0]
    
    def parse(self):
        """Faz o parse do arquivo. Deve ser implementado nas subclasses."""
        raise NotImplementedError


class ScummDiskFile(ScummFile):
    """Manipula arquivos DISK (versões 4+)."""
    
    def parse(self):
        """Extrai blocos do arquivo DISK."""
        with open(self.filepath, 'rb') as f:
            # Lê todo o arquivo
            all_data = f.read()
            all_data = self.xor_decrypt(all_data)
            
            if len(all_data) < 8:
                return
            
            # Verifica se começa com DISK
            tag = struct.unpack('>I', all_data[0:4])[0]
            
            if tag == make_tag('DISK'):
                # Tem cabeçalho DISK
                size = struct.unpack('>I', all_data[4:8])[0]
                content = all_data[8:size]
            else:
                # Não tem cabeçalho DISK, parse direto
                content = all_data
            
            # Parse dos blocos internos
            self._parse_blocks(content)
    
    def _parse_blocks(self, data: bytes, base_offset: int = 0):
        """Faz o parse de blocos dentro de um container."""
        offset = 0
        
        while offset + 8 <= len(data):
            tag = struct.unpack('>I', data[offset:offset+4])[0]
            size = struct.unpack('>I', data[offset+4:offset+8])[0]
            
            if size < 8 or offset + size > len(data):
                break
            
            block_data = data[offset:offset+size]
            block = ScummBlock(tag, base_offset + offset, size, block_data)
            self.blocks.append(block)
            
            # Se for um bloco container, faz parse recursivo
            tag_str = block.tag_str()
            if tag_str in ['LECF', 'LFLF', 'ROOM']:
                self._parse_blocks(block_data[8:], base_offset + offset + 8)
            
            offset += size
    
    def inject_block(self, char_file: Path, char_index: int):
        """
        Injeta um arquivo CHAR modificado de volta no arquivo DISK do jogo.
        
        Args:
            char_file: Caminho do arquivo CHAR modificado
            char_index: Índice do CHAR (0-based)
        """
        # Carrega o novo CHAR
        with open(char_file, 'rb') as f:
            new_char_data = f.read()
        
        print(f"Injetando {char_file.name} ({len(new_char_data)} bytes)...")
        
        # Encontra todos os blocos CHAR
        char_blocks = [b for b in self.blocks if b.tag_str() == 'CHAR']
        
        if char_index >= len(char_blocks):
            raise ValueError(f"CHAR index {char_index} não encontrado (existem {len(char_blocks)} CHARs)")
        
        target_block = char_blocks[char_index]
        
        # Lê o arquivo DISK completo
        with open(self.filepath, 'rb') as f:
            disk_data = bytearray(f.read())
        
        # Descriptografa se necessário
        if self.xor_key:
            disk_data = bytearray(self.xor_decrypt(bytes(disk_data)))
        
        # Calcula novo tamanho
        old_size = target_block.size
        new_size = len(new_char_data)
        size_diff = new_size - old_size
        
        print(f"  Tamanho antigo: {old_size} bytes")
        print(f"  Tamanho novo: {new_size} bytes")
        print(f"  Diferença: {size_diff:+d} bytes")
        
        # Substitui o bloco
        block_start = target_block.offset
        block_end = block_start + old_size
        
        # Remove bloco antigo e insere novo
        disk_data[block_start:block_end] = new_char_data
        
        # Atualiza tamanhos dos containers pais (LECF/LFLF)
        # Procura por LECF/LFLF que contenha este CHAR
        for block in self.blocks:
            if block.tag_str() in ['LECF', 'LFLF']:
                # Verifica se o CHAR está dentro deste container
                container_start = block.offset
                container_end = block.offset + block.size
                
                if container_start < block_start < container_end:
                    # Atualiza tamanho do container
                    # LECF/LFLF tem formato: TAG(4) + SIZE(4) + DATA
                    # Size é BIG-ENDIAN para blocos SCUMM
                    old_container_size = struct.unpack('>I', disk_data[container_start+4:container_start+8])[0]
                    new_container_size = old_container_size + size_diff
                    struct.pack_into('>I', disk_data, container_start + 4, new_container_size)
                    
                    print(f"  Atualizado {block.tag_str()} size: {old_container_size} -> {new_container_size}")
        
        # Criptografa de volta se necessário
        if self.xor_key:
            disk_data = bytearray(self.xor_decrypt(bytes(disk_data)))
        
        # Cria backup do arquivo original
        backup_path = self.filepath.with_suffix(self.filepath.suffix + '.bak')
        if not backup_path.exists():
            import shutil
            shutil.copy2(self.filepath, backup_path)
            print(f"  Backup criado: {backup_path.name}")
        
        # Escreve arquivo modificado
        with open(self.filepath, 'wb') as f:
            f.write(disk_data)
        
        print(f"✓ CHAR injetado com sucesso em: {self.filepath.name}")


class ScummExtractor:
    """Extrai blocos SCUMM de arquivos de jogo."""
    
    def __init__(self, game_id: str, game_dir: Path, output_dir: Path):
        self.game = find_game(game_id)
        self.game_dir = game_dir
        self.output_dir = output_dir
        self.verbose = False
        self.disk_file = None  # Guarda referência ao arquivo DISK principal
    
    def extract_blocks(self, block_type: Optional[str] = None):
        """Extrai blocos do jogo."""
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        if self.game.version < 4:
            self._extract_v123(block_type)
        else:
            self._extract_v4plus(block_type)
    
    def _extract_v123(self, block_type: Optional[str] = None):
        """Extrai blocos de jogos versão 1-3."""
        print(f"Extração de jogos V1-3 ainda não totalmente implementada")
        # TODO: Implementar parse para versões antigas
    
    def _extract_v4plus(self, block_type: Optional[str] = None):
        """Extrai blocos de jogos versão 4+."""
        # Procura pelos arquivos de disco
        disk_files = []
        
        for i in range(1, 20):  # Máximo de 20 discos
            filename = self.game.data_filename % i
            filepath = self.game_dir / filename
            
            if filepath.exists():
                disk_files.append((i, filepath))
            else:
                break
        
        if not disk_files:
            raise FileNotFoundError(f"Nenhum arquivo de disco encontrado em {self.game_dir}")
        
        print(f"Encontrados {len(disk_files)} arquivo(s) de disco")
        
        for disk_num, filepath in disk_files:
            print(f"\nProcessando: {filepath.name}")
            disk = ScummDiskFile(filepath, self.game, self.game.data_xor_key)
            disk.parse()
            
            # Guarda referência ao primeiro arquivo DISK (geralmente é onde estão os CHARs)
            if self.disk_file is None:
                self.disk_file = disk
            
            # Extrai os blocos
            self._save_blocks(disk.blocks, f"DISK_{disk_num:04d}", block_type)
    
    def _save_blocks(self, blocks: List[ScummBlock], prefix: str, filter_type: Optional[str] = None):
        """Salva blocos no diretório de saída."""
        block_counts = {}
        
        for block in blocks:
            tag_str = block.tag_str()
            
            # Filtra por tipo se especificado
            if filter_type and tag_str != filter_type:
                continue
            
            # Conta blocos do mesmo tipo
            if tag_str not in block_counts:
                block_counts[tag_str] = 0
            block_counts[tag_str] += 1
            count = block_counts[tag_str]
            
            # Cria estrutura de diretórios
            block_dir = self.output_dir / prefix
            
            # Blocos LECF e LFLF criam subdiretórios
            if tag_str in ['LECF', 'LFLF']:
                block_dir = block_dir / tag_str / f"{tag_str}_{count:04d}"
                block_dir.mkdir(parents=True, exist_ok=True)
                continue
            
            # Salva o bloco
            block_dir.mkdir(parents=True, exist_ok=True)
            
            # Para CHAR e outros blocos, salva em subdiretórios apropriados
            if tag_str == 'CHAR':
                # Tenta encontrar o container pai (LECF/LFLF)
                output_path = block_dir / 'LECF' / f'LFLF_{count:04d}' / f"{tag_str}_{count:04d}"
                output_path.parent.mkdir(parents=True, exist_ok=True)
            else:
                output_path = block_dir / f"{tag_str}_{count:04d}"
            
            with open(output_path, 'wb') as f:
                f.write(block.data)
            
            if self.verbose:
                print(f"  Extraído: {output_path.relative_to(self.output_dir)}")
    
    def inject_block(self, char_file: Path, char_index: int):
        """
        Injeta um arquivo CHAR modificado de volta no jogo.
        
        Args:
            char_file: Caminho do arquivo CHAR modificado
            char_index: Índice do CHAR (0-based)
        """
        if self.disk_file is None:
            raise RuntimeError("Nenhum arquivo DISK carregado. Execute extract_blocks() primeiro.")
        
        self.disk_file.inject_block(char_file, char_index)


def main():
    """Função principal."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='ScummRp - Extração de blocos SCUMM (Python)',
        epilog='Exemplo: scummrp.py -g monkeycd -p . -o -d dump_MI -t CHAR'
    )
    
    parser.add_argument('-g', '--game', required=True, help='ID do jogo')
    parser.add_argument('-p', '--path', default='.', help='Caminho do jogo')
    parser.add_argument('-d', '--dump', default='DUMP', help='Diretório de saída')
    parser.add_argument('-t', '--tag', help='Filtrar por tag específica (ex: CHAR)')
    parser.add_argument('-o', '--output', action='store_true', help='Modo de extração')
    parser.add_argument('-v', '--verbose', action='store_true', help='Modo verbose')
    parser.add_argument('-L', '--list', action='store_true', help='Listar jogos suportados')
    
    args = parser.parse_args()
    
    if args.list:
        from scumm_games import list_games
        list_games()
        return 0
    
    if not args.output:
        print("Erro: Use -o para modo de extração")
        return 1
    
    try:
        game_dir = Path(args.path).resolve()
        output_dir = Path(args.dump).resolve()
        
        extractor = ScummExtractor(args.game, game_dir, output_dir)
        extractor.verbose = args.verbose
        extractor.extract_blocks(args.tag)
        
        print(f"\n✓ Extração concluída em: {output_dir}")
        return 0
        
    except Exception as e:
        print(f"Erro: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    import sys
    sys.exit(main())
