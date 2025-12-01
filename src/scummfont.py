#!/usr/bin/env python3

import struct
import sys
from pathlib import Path
from typing import BinaryIO, Tuple


# Paleta padrão SCUMM (256 cores, 4 bytes por cor: B, G, R, A)
# 16 cores iniciais + 236 zeros + 4 cores finais nas posições 252-255
PALETTE = [
    # 16 cores iniciais (0-15)
    0xFF, 0x00, 0xFF, 0, 0xFF, 0xFF, 0x00, 0, 0x00, 0x00, 0x00, 0, 0x00, 0xFF, 0x00, 0,
    0x00, 0x00, 0xFF, 0, 0x00, 0xFF, 0xFF, 0, 0x00, 0x7F, 0x7F, 0, 0x7F, 0x00, 0x00, 0,
    0x00, 0x7F, 0x00, 0, 0x00, 0x00, 0x7F, 0, 0x7F, 0x7F, 0x00, 0, 0x7F, 0x00, 0xFF, 0,
    0xFF, 0x00, 0x7F, 0, 0x00, 0x7F, 0xFF, 0, 0x00, 0xFF, 0x7F, 0, 0x7F, 0xFF, 0x00, 0,
] + [0x00] * 236 * 4 + [  # 236 cores vazias (16-251)
    # 4 cores finais (252-255)
    0xFF, 0xBF, 0xFF, 0, 0xFF, 0xDF, 0xFF, 0, 0x00, 0x00, 0x00, 0, 0xDF, 0x00, 0xDF, 0
]


def change_palette_bpp1(palette: bytearray):
    """Ajusta paleta para fontes de 1 bit por pixel."""
    palette[4:7] = [0x00, 0x00, 0x00]
    palette[8:11] = [0x00, 0xFF, 0xFF]


def round_to_4(value: int) -> int:
    """Arredonda para múltiplo de 4 (padding BMP)."""
    return (value + 3) & ~0x3


class ScummFont:
    """Manipula fontes SCUMM."""
    
    def __init__(self, filepath: Path):
        self.filepath = filepath
        self.version = 0
        self.bpp = 0
        self.max_height = 0
        self.max_width = 0
        self.num_chars = 0
        self.bytes_per_char = 0
        self.base_offset = 0
        self.bitmap = None
        self.palette = bytearray(PALETTE)
    
    def read_font_info(self, f: BinaryIO) -> Tuple[int, int, int, int, int, int, int]:
        """Lê informações do cabeçalho da fonte."""
        # Verifica se é um bloco CHAR
        tag = f.read(4)
        if tag == b'CHAR':
            self.base_offset = 8
            f.seek(8)
        else:
            self.base_offset = 0
            f.seek(0)
        
        f.seek(self.base_offset + 0x04)
        
        # Verifica assinatura
        if f.read(1) != b'c':
            raise ValueError("Não é uma fonte SCUMM")
        
        version = struct.unpack('B', f.read(1))[0]
        
        if version not in [1, 3]:
            raise ValueError(f"Versão de fonte não suportada: {version}")
        
        if version == 1:
            # Fonte versão 1 (jogos antigos)
            bpp = 1
            max_width = max_height = 8
            num_chars = struct.unpack('B', f.read(1))[0]
            bytes_per_char = struct.unpack('B', f.read(1))[0]
        else:
            # Fonte versão 3 (jogos mais novos)
            bytes_per_char = 8
            max_width = max_height = 0
            
            f.seek(self.base_offset + 0x15)
            bpp = struct.unpack('B', f.read(1))[0]
            line_spacing = struct.unpack('B', f.read(1))[0]
            num_chars = struct.unpack('<H', f.read(2))[0]
            
            # Lê dimensões de cada caractere
            for i in range(num_chars):
                f.seek(self.base_offset + 0x19 + i * 4)
                offset = struct.unpack('<I', f.read(4))[0]
                
                if offset != 0:
                    f.seek(self.base_offset + 0x15 + offset)
                    width = struct.unpack('B', f.read(1))[0]
                    height = struct.unpack('B', f.read(1))[0]
                    
                    if width > max_width:
                        max_width = width
                    if height > max_height:
                        max_height = height
            
            if max_height < line_spacing:
                max_height = line_spacing
        
        return version, bpp, max_height, max_width, bytes_per_char, num_chars, self.base_offset
    
    def load_font(self):
        """Carrega fonte do arquivo CHAR."""
        with open(self.filepath, 'rb') as f:
            (self.version, self.bpp, self.max_height, self.max_width,
             self.bytes_per_char, self.num_chars, self.base_offset) = self.read_font_info(f)
            
            print(f"Fonte detectada: versão {self.version}, {self.bpp}bpp, "
                  f"{self.num_chars} caracteres, {self.max_width}x{self.max_height}")
            
            if self.bpp == 1:
                change_palette_bpp1(self.palette)
            
            # Cria bitmap
            width = self.max_width
            height = self.max_height * self.num_chars
            self.bitmap = bytearray(width * height)
            
            # Lê cada caractere
            for i in range(self.num_chars):
                # Preenche caractere completo com padrão alternado
                fill_value = 0xFF if (i & 1) else 0x00
                for y in range(self.max_height):
                    for x in range(self.max_width):
                        pixel_offset = x + self.max_width * (y + self.max_height * i)
                        self.bitmap[pixel_offset] = fill_value
                
                if self.version == 1:
                    # Versão 1
                    f.seek(self.base_offset + 0x8 + i)
                    char_width = struct.unpack('B', f.read(1))[0]
                    char_height = self.max_height
                    
                    f.seek(self.base_offset + 0x8 + self.num_chars + i * self.bytes_per_char)
                else:
                    # Versão 3
                    f.seek(self.base_offset + 0x19 + i * 4)
                    offset = struct.unpack('<I', f.read(4))[0]
                    
                    if offset == 0:
                        continue
                    
                    f.seek(self.base_offset + 0x15 + offset)
                    char_width = struct.unpack('B', f.read(1))[0]
                    char_height = struct.unpack('B', f.read(1))[0]
                    f.seek(2, 1)  # Pula x, y offset
                
                # Lê pixels do caractere
                byte_val = 0
                p = 0  # Posição atual dentro do byte (em bits)
                mask = 0
                
                for y in range(char_height):
                    for x in range(char_width):
                        pixel_offset = x + self.max_width * (y + self.max_height * i)
                        self.bitmap[pixel_offset] = 0xFD ^ (i & 1)
                        
                        mask >>= self.bpp
                        p += self.bpp
                        
                        if mask == 0:
                            mask = ((1 << self.bpp) - 1) << (8 - self.bpp)
                            byte_val = struct.unpack('B', f.read(1))[0]
                            p = 0
                        
                        if byte_val & mask:
                            # Shift correto baseado na posição atual p
                            self.bitmap[pixel_offset] = (byte_val & mask) >> (8 - self.bpp - p)
                    
                    if self.version == 1:
                        mask = byte_val = p = 0
    
    def save_bmp(self, output_path: Path):
        """Salva fonte como arquivo BMP."""
        if self.bitmap is None:
            raise ValueError("Fonte não carregada")
        
        width = self.max_width
        height = self.max_height * self.num_chars
        row_size = round_to_4(width)
        pixel_data_size = row_size * height
        
        with open(output_path, 'wb') as f:
            # Cabeçalho BMP
            f.write(b'BM')
            file_size = 0x436 + pixel_data_size
            f.write(struct.pack('<I', file_size))
            f.write(struct.pack('<I', 0))  # Reservado
            f.write(struct.pack('<I', 0x436))  # Offset para pixel data
            
            # BITMAPINFOHEADER
            f.write(struct.pack('<I', 0x28))  # Header size
            f.write(struct.pack('<i', width))
            f.write(struct.pack('<i', height))
            f.write(struct.pack('<H', 1))  # Planes
            f.write(struct.pack('<H', 8))  # Bits per pixel
            f.write(struct.pack('<I', 0))  # Compression
            f.write(struct.pack('<I', pixel_data_size))
            f.write(struct.pack('<i', 0))  # X pixels per meter
            f.write(struct.pack('<i', 0))  # Y pixels per meter
            f.write(struct.pack('<I', 256))  # Colors used
            f.write(struct.pack('<I', 256))  # Important colors
            
            # Paleta
            f.write(bytes(self.palette))
            
            # Pixel data (BMP é de baixo para cima)
            # Para cada linha i do BMP, pegamos a linha (height - i - 1) do bitmap
            padded_bitmap = bytearray(pixel_data_size)
            for i in range(height):
                src_offset = (height - i - 1) * width
                dst_offset = i * row_size
                padded_bitmap[dst_offset:dst_offset + width] = self.bitmap[src_offset:src_offset + width]
            
            f.write(bytes(padded_bitmap))
        
        print(f"✓ BMP salvo: {output_path}")
    
    def load_bmp(self, bmp_path: Path):
        """Carrega BMP e valida paleta."""
        with open(bmp_path, 'rb') as f:
            # Valida cabeçalho
            if f.read(2) != b'BM':
                raise ValueError("Não é um arquivo BMP")
            
            f.seek(8, 1)
            offset = struct.unpack('<I', f.read(4))[0]
            
            if offset < 0x36:
                raise ValueError("BMP inválido")
            
            # Lê BITMAPINFOHEADER
            header_size = struct.unpack('<I', f.read(4))[0]
            if header_size != 40:
                raise ValueError(f"Header esperado: 40 bytes, encontrado: {header_size}")
            
            width = struct.unpack('<i', f.read(4))[0]
            height = struct.unpack('<i', f.read(4))[0]
            
            if width <= 0 or height <= 0:
                raise ValueError("Dimensões inválidas")
            
            planes = struct.unpack('<H', f.read(2))[0]
            if planes != 1:
                raise ValueError(f"Deve ser single-plane, encontrado: {planes}")
            
            bpp = struct.unpack('<H', f.read(2))[0]
            if bpp != 8:
                raise ValueError(f"Deve ser 8bpp, encontrado: {bpp}")
            
            compression = struct.unpack('<I', f.read(4))[0]
            if compression != 0:
                raise ValueError("BMP deve estar descomprimido")
            
            f.seek(12, 1)
            colors = struct.unpack('<I', f.read(4))[0]
            if colors != 0 and colors != 256:
                raise ValueError(f"Paleta deve ter 256 cores, encontrado: {colors}")
            
            # Valida paleta
            f.seek(4, 1)
            palette_check = bytearray(f.read(1024))
            
            if palette_check != self.palette:
                # Tenta com paleta BPP1
                change_palette_bpp1(self.palette)
                if palette_check != self.palette:
                    raise ValueError("BMP não contém paleta ScummFont original")
            
            # Lê pixel data
            f.seek(offset)
            row_size = round_to_4(width)
            padded_data = f.read(row_size * height)
            
            # Converte de formato BMP (bottom-up) para nosso formato
            self.bitmap = bytearray(width * height)
            for y in range(height):
                src_offset = y * row_size
                dst_offset = (height - y - 1) * width
                self.bitmap[dst_offset:dst_offset + width] = padded_data[src_offset:src_offset + width]
            
            self.max_width = width
            self.max_height = height // self.num_chars if self.num_chars > 0 else height
        
        print(f"✓ BMP carregado: {bmp_path}")
    
    def save_font(self, output_path: Path):
        """Salva de volta como arquivo CHAR."""
        if self.bitmap is None:
            raise ValueError("Bitmap não carregado")
        
        # Lê o arquivo original
        with open(self.filepath, 'rb') as f:
            original_data = f.read()
        
        # Calcula novo número de caracteres baseado no bitmap
        new_num_chars = len(self.bitmap) // (self.max_width * self.max_height)
        if new_num_chars > 0x100:
            new_num_chars = 0xFF if self.version == 1 else 0x100
        
        print(f"Salvando {new_num_chars} caracteres...")
        
        # Cria arquivo temporário
        temp_path = output_path.with_suffix('.tmp')
        
        with open(temp_path, 'wb') as f:
            # Copia cabeçalho
            end_offset = self.base_offset + 0x8 + self.num_chars
            if self.version == 3:
                end_offset = self.base_offset + 0x19 + 4 * self.num_chars
            
            f.write(original_data[:end_offset])
            
            # Adiciona espaço para novos caracteres
            if self.version == 3:
                f.write(b'\x00' * (new_num_chars - self.num_chars) * 4)
            else:
                f.write(b'\x00' * (new_num_chars - self.num_chars))
            
            current_offset = f.tell()
            
            # Escreve cada caractere
            for i in range(new_num_chars):
                # Calcula dimensões do caractere
                width = height = 0
                
                for x in range(self.max_width - 1, -1, -1):
                    for y in range(self.max_height):
                        pixel = self.bitmap[x + self.max_width * (y + self.max_height * i)]
                        if pixel != 0 and pixel != 0xFF:
                            width = x + 1
                            break
                    if width != 0:
                        break
                
                if self.version > 1:
                    for y in range(self.max_height - 1, -1, -1):
                        for x in range(width):
                            pixel = self.bitmap[x + self.max_width * (y + self.max_height * i)]
                            if pixel != 0 and pixel != 0xFF:
                                height = y + 1
                                break
                        if height != 0:
                            break
                else:
                    height = self.max_height
                
                # Escreve metadados do caractere
                if self.version == 1:
                    f.seek(self.base_offset + 0x8 + i)
                    f.write(struct.pack('B', width))
                    f.seek(current_offset)
                else:
                    if width != 0 and height != 0:
                        offset = current_offset - self.base_offset - 0x15
                        f.seek(self.base_offset + 0x19 + i * 4)
                        f.write(struct.pack('<I', offset))
                        f.seek(current_offset)
                        f.write(struct.pack('BB', width, height))
                        f.write(b'\x00\x00')  # x, y offset
                        current_offset = f.tell()
                    else:
                        f.seek(self.base_offset + 0x19 + i * 4)
                        f.write(struct.pack('<I', 0))
                        continue
                
                # Escreve pixels
                byte_val = 0
                bit_pos = 0
                
                for y in range(height):
                    for x in range(width):
                        pixel = self.bitmap[x + self.max_width * (y + self.max_height * i)]
                        pixel &= (1 << self.bpp) - 1
                        
                        byte_val |= pixel << (8 - self.bpp - bit_pos)
                        bit_pos += self.bpp
                        
                        if bit_pos >= 8:
                            f.write(struct.pack('B', byte_val))
                            current_offset += 1
                            byte_val = bit_pos = 0
                
                if bit_pos != 0 or self.version == 3:
                    f.write(struct.pack('B', byte_val))
                    current_offset += 1
            
            # Atualiza tamanhos no cabeçalho
            if self.base_offset == 8:
                f.seek(0x4)
                f.write(struct.pack('>I', current_offset))
            
            if self.version == 1:
                if self.num_chars != new_num_chars:
                    f.seek(self.base_offset)
                    f.write(struct.pack('<I', current_offset + 1))
                    f.seek(self.base_offset + 0x6)
                    f.write(struct.pack('B', new_num_chars))
            else:
                f.seek(self.base_offset)
                f.write(struct.pack('<I', current_offset - 0xF - self.base_offset))
                f.seek(self.base_offset + 0x17)
                f.write(struct.pack('<H', new_num_chars))
        
        # Move arquivo temporário para destino
        temp_path.replace(output_path)
        print(f"✓ Fonte salva: {output_path}")


def main():
    """Função principal."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='ScummFont - Conversão de fontes SCUMM (Python)',
        epilog='Exemplo: scummfont.py o CHAR_0002 output.bmp'
    )
    
    parser.add_argument('mode', choices=['i', 'o'],
                       help='i: importar BMP para fonte, o: exportar fonte para BMP')
    parser.add_argument('font_file', help='Arquivo de fonte CHAR ou LFL')
    parser.add_argument('bmp_file', help='Arquivo BMP')
    
    args = parser.parse_args()
    
    try:
        font_path = Path(args.font_file)
        bmp_path = Path(args.bmp_file)
        
        if args.mode == 'o':
            # Exportar fonte para BMP
            font = ScummFont(font_path)
            font.load_font()
            font.save_bmp(bmp_path)
        else:
            # Importar BMP para fonte
            font = ScummFont(font_path)
            # Primeiro carrega info da fonte original
            with open(font_path, 'rb') as f:
                (font.version, font.bpp, font.max_height, font.max_width,
                 font.bytes_per_char, font.num_chars, font.base_offset) = font.read_font_info(f)
            
            if font.bpp == 1:
                change_palette_bpp1(font.palette)
            
            font.load_bmp(bmp_path)
            font.save_font(font_path)
        
        return 0
        
    except Exception as e:
        print(f"Erro: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
