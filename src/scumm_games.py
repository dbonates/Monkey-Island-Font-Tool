#!/usr/bin/env python3

from dataclasses import dataclass
from typing import Dict


@dataclass
class GameDefinition:
    """Definição de um jogo SCUMM."""
    short_name: str
    name: str
    index_filename: str
    data_filename: str
    game_id: int
    version: int
    index_xor_key: int
    data_xor_key: int
    toc_format: int
    block_format: int
    max_width: int
    flags: int


# Game IDs
GID_MANIAC = 1
GID_ZAK = 2
GID_INDY3 = 3
GID_LOOM = 4
GID_MONKEY = 5
GID_MONKEY2 = 6
GID_INDY4 = 7
GID_TENTACLE = 8
GID_SAMNMAX = 9
GID_FT = 10
GID_DIG = 11
GID_CMI = 12

# TOC Formats
GTCFMT_8SEP16 = 1
GTCFMT_16MIX32 = 2
GTCFMT_16SEP32 = 3

# Block Formats
BFMT_SIZEONLY = 1
BFMT_SHORTTAG = 2
BFMT_LONGTAG = 3

# Game Flags
GF_NULL = 0
GF_OLD_BUNDLE = 1 << 0
GF_FMTOWNS = 1 << 1
GF_MACINTOSH = 1 << 2


# Definições de todos os jogos suportados
GAME_DEFINITIONS = [
    GameDefinition("maniacv1", "Maniac Mansion (V1)", "00.LFL", "%.2u.LFL",
                   GID_MANIAC, 1, 0xFF, 0xFF, GTCFMT_8SEP16, BFMT_SIZEONLY, 4, GF_OLD_BUNDLE),
    
    GameDefinition("maniacv2", "Maniac Mansion (V2)", "00.LFL", "%.2u.LFL",
                   GID_MANIAC, 2, 0xFF, 0xFF, GTCFMT_8SEP16, BFMT_SIZEONLY, 4, GF_OLD_BUNDLE),
    
    GameDefinition("zakv1", "Zak McKracken and the Alien Mindbenders (V1)", "00.LFL", "%.2u.LFL",
                   GID_ZAK, 1, 0xFF, 0xFF, GTCFMT_8SEP16, BFMT_SIZEONLY, 4, GF_OLD_BUNDLE),
    
    GameDefinition("zakv2", "Zak McKracken and the Alien Mindbenders (V2)", "00.LFL", "%.2u.LFL",
                   GID_ZAK, 2, 0xFF, 0xFF, GTCFMT_8SEP16, BFMT_SIZEONLY, 4, GF_OLD_BUNDLE),
    
    GameDefinition("zaktowns", "Zak McKracken and the Alien Mindbenders (FM-TOWNS)", "00.LFL", "%.2u.LFL",
                   GID_ZAK, 3, 0x00, 0x00, GTCFMT_16MIX32, BFMT_SHORTTAG, 6, GF_FMTOWNS),
    
    GameDefinition("indy3", "Indiana Jones and the Last Crusade (EGA)", "00.LFL", "%.2u.LFL",
                   GID_INDY3, 3, 0xFF, 0xFF, GTCFMT_8SEP16, BFMT_SIZEONLY, 4, GF_OLD_BUNDLE),
    
    GameDefinition("indy3mac", "Indiana Jones and the Last Crusade (Macintosh)", "00.LFL", "%.2u.LFL",
                   GID_INDY3, 3, 0xFF, 0xFF, GTCFMT_8SEP16, BFMT_SIZEONLY, 4, GF_OLD_BUNDLE | GF_MACINTOSH),
    
    GameDefinition("indy3towns", "Indiana Jones and the Last Crusade (FM-TOWNS)", "00.LFL", "%.2u.LFL",
                   GID_INDY3, 3, 0x00, 0x00, GTCFMT_16MIX32, BFMT_SHORTTAG, 6, GF_FMTOWNS),
    
    GameDefinition("indy3vga", "Indiana Jones and the Last Crusade (VGA)", "00.LFL", "%.2u.LFL",
                   GID_INDY3, 3, 0x00, 0x00, GTCFMT_16MIX32, BFMT_SHORTTAG, 6, GF_NULL),
    
    GameDefinition("loom", "Loom (EGA)", "00.LFL", "%.2u.LFL",
                   GID_LOOM, 3, 0xFF, 0xFF, GTCFMT_8SEP16, BFMT_SIZEONLY, 4, GF_OLD_BUNDLE),
    
    GameDefinition("loomtowns", "Loom (FM-TOWNS)", "00.LFL", "%.2u.LFL",
                   GID_LOOM, 3, 0x00, 0x00, GTCFMT_16MIX32, BFMT_SHORTTAG, 6, GF_FMTOWNS),
    
    GameDefinition("loomcd", "Loom (VGA)", "000.LFL", "DISK%.2u.LEC",
                   GID_LOOM, 4, 0x00, 0x69, GTCFMT_16MIX32, BFMT_SHORTTAG, 6, GF_NULL),
    
    GameDefinition("monkey", "The Secret of Monkey Island (Floppy EGA/VGA)", "000.LFL", "DISK%.2u.LEC",
                   GID_MONKEY, 4, 0x00, 0x69, GTCFMT_16MIX32, BFMT_SHORTTAG, 6, GF_NULL),
    
    GameDefinition("monkeycd", "The Secret of Monkey Island (CD)", "MONKEY.000", "MONKEY.%.3u",
                   GID_MONKEY, 5, 0x69, 0x69, GTCFMT_16SEP32, BFMT_LONGTAG, 8, GF_NULL),
    
    GameDefinition("monkeycdalt", "The Secret of Monkey Island (CD, MONKEY1.000)", "MONKEY1.000", "MONKEY1.%.3u",
                   GID_MONKEY, 5, 0x69, 0x69, GTCFMT_16SEP32, BFMT_LONGTAG, 8, GF_NULL),
    
    GameDefinition("monkeysega", "The Secret of Monkey Island (SEGA)", "GAME.000", "GAME.%.3u",
                   GID_MONKEY, 5, 0x69, 0x69, GTCFMT_16SEP32, BFMT_LONGTAG, 8, GF_NULL),
    
    GameDefinition("monkey2", "Monkey Island 2: LeChuck's Revenge", "MONKEY2.000", "MONKEY2.%.3u",
                   GID_MONKEY2, 5, 0x69, 0x69, GTCFMT_16SEP32, BFMT_LONGTAG, 8, GF_NULL),
    
    GameDefinition("atlantis", "Indiana Jones and the Fate of Atlantis", "ATLANTIS.000", "ATLANTIS.%.3u",
                   GID_INDY4, 5, 0x69, 0x69, GTCFMT_16SEP32, BFMT_LONGTAG, 8, GF_NULL),
    
    GameDefinition("tentacle", "Day of the Tentacle", "TENTACLE.000", "TENTACLE.%.3u",
                   GID_TENTACLE, 6, 0x69, 0x69, GTCFMT_16SEP32, BFMT_LONGTAG, 8, GF_NULL),
    
    GameDefinition("samnmax", "Sam & Max Hit the Road", "SAMNMAX.000", "SAMNMAX.%.3u",
                   GID_SAMNMAX, 6, 0x69, 0x69, GTCFMT_16SEP32, BFMT_LONGTAG, 8, GF_NULL),
    
    GameDefinition("samnmaxalt", "Sam & Max Hit the Road (SAMNMAX.SM0)", "SAMNMAX.SM0", "SAMNMAX.SM%u",
                   GID_SAMNMAX, 6, 0x69, 0x69, GTCFMT_16SEP32, BFMT_LONGTAG, 8, GF_NULL),
    
    GameDefinition("ft", "Full Throttle", "FT.LA0", "FT.LA%u",
                   GID_FT, 7, 0x00, 0x00, GTCFMT_16SEP32, BFMT_LONGTAG, 8, GF_NULL),
    
    GameDefinition("dig", "The Dig", "DIG.LA0", "DIG.LA%u",
                   GID_DIG, 7, 0x00, 0x00, GTCFMT_16SEP32, BFMT_LONGTAG, 8, GF_NULL),
]


def find_game(short_name: str) -> GameDefinition:
    """Encontra a definição de um jogo pelo nome curto."""
    for game in GAME_DEFINITIONS:
        if game.short_name == short_name:
            return game
    raise ValueError(f"Jogo não encontrado: {short_name}")


def list_games():
    """Lista todos os jogos suportados."""
    print("Jogos SCUMM Suportados:")
    print("-" * 80)
    print(f"{'ID':<15} | {'Descrição':<45} | {'Arquivo'}")
    print("-" * 80)
    for game in GAME_DEFINITIONS:
        print(f"{game.short_name:<15} | {game.name:<45} | {game.index_filename}")
    print("-" * 80)


if __name__ == "__main__":
    list_games()
