# Text items in the whiteboard animation: keyframe n, box at the keyframe (720x1280 px), English words, Swedish text.
# align: c = centred on the original line, l = left-aligned. Items whose Swedish equals the English are left out.
ITEMS = [
    # 9.3-15.4 "The 3 layers of buildup hiding inside your washer"
    dict(id='A1', n=264, box=[169, 216, 538, 251], en='The 3 layers of buildup', sv='De 3 lagren av beläggning', align='c', bold=1, dy=-3),
    dict(id='A2', n=264, box=[165, 251, 557, 287], en='hiding inside your washer', sv='som gömmer sig i din tvättmaskin', align='c', bold=1, dy=3),
    dict(id='A3', n=264, box=[580, 344, 631, 370], en='FILM', sv='HINNA', align='l'),
    dict(id='A4', n=264, box=[575, 553, 654, 577], en='GREASE', sv='FETT', align='l'),
    # 16-17.6
    dict(id='B1', n=396, box=[135, 597, 586, 632], en="Here's what Pet Owner", sv='Det här MÅSTE alla', align='c', bold=1, dy=-3),
    dict(id='B2', n=396, box=[210, 641, 511, 675], en='NEEDS to know', sv='husdjursägare veta', align='c', bold=1, dy=3),
    # 17.8-19.3
    dict(id='C1', n=426, box=[581, 339, 634, 365], en='FILM', sv='HINNA', align='l'),
    dict(id='C2', n=426, box=[578, 551, 658, 575], en='GREASE', sv='FETT', align='l'),
    # 21-22
    dict(id='D1', n=516, box=[151, 415, 544, 444], en='DETERGENT AND SOFTENER', sv='TVÄTTMEDEL OCH SKÖLJMEDEL', align='c'),
    dict(id='D2', n=516, box=[214, 456, 497, 484], en='LEAVE A THIN FILM.', sv='LÄMNAR EN TUNN HINNA.', align='c'),
    dict(id='D3', n=516, box=[215, 597, 283, 614], en='SOFTENER', sv='SKÖLJMEDEL', align='c'),
    # 22.5-26 vinegar / baking soda / affresh rinse this layer
    dict(id='E1', n=600, box=[87, 392, 180, 414], en='VINEGAR', sv='ÄTTIKA', align='c'),
    dict(id='E2', n=600, box=[78, 424, 192, 443], en='RINSES THIS', sv='SKÖLJER BORT', align='c'),
    dict(id='E3', n=600, box=[104, 451, 166, 469], en='LAYER.', sv='LAGRET.', align='c'),
    dict(id='E4', n=600, box=[277, 392, 419, 414], en='BAKING SODA', sv='BIKARBONAT', align='c'),
    dict(id='E5', n=600, box=[291, 423, 404, 443], en='RINSES THIS', sv='SKÖLJER BORT', align='c'),
    dict(id='E6', n=600, box=[317, 451, 377, 469], en='LAYER.', sv='LAGRET.', align='c'),
    dict(id='E8', n=600, box=[510, 424, 625, 443], en='RINSES THIS', sv='SKÖLJER BORT', align='c'),
    dict(id='E9', n=600, box=[537, 451, 595, 469], en='LAYER.', sv='LAGRET.', align='c'),
    dict(id='E10', n=600, box=[97, 595, 168, 614], en='VINEGAR', sv='ÄTTIKA', align='c'),
    dict(id='E12', n=660, box=[208, 408, 546, 434], en='YOUR WASHER LOOKS FINE', sv='MASKINEN SER FIN UT', align='c'),
    dict(id='E13', n=660, box=[247, 444, 509, 470], en='FOR A COUPLE DAYS.', sv='ETT PAR DAGAR.', align='c'),
    # 29.3-31.8
    dict(id='G1', n=750, box=[70, 391, 579, 426], en='PET HAIR, DANDER, SKIN CELLS.', sv='DJURHÅR, MJÄLL, HUDCELLER.', align='c'),
    dict(id='G2', n=750, box=[138, 434, 496, 466], en='ALL KERATIN PROTEIN.', sv='ALLT ÄR KERATINPROTEIN.', align='c'),
    dict(id='G3', n=750, box=[548, 546, 673, 565], en='ALL MADE OF', sv='ALLT AV', align='c'),
    dict(id='G6', n=720, box=[87, 659, 175, 679], en='PET HAIR', sv='DJURHÅR', align='c'),
    dict(id='G7', n=750, box=[252, 657, 330, 677], en='DANDER', sv='MJÄLL', align='c'),
    dict(id='G8', n=750, box=[384, 657, 495, 677], en='SKIN CELLS', sv='HUDCELLER', align='c'),
    # 32-38 can't break / dissolve / touch (panning)
    dict(id='H1', n=792, box=[213, 334, 434, 364], en='OXYGEN BLEACH', sv='SYREBLEKMEDEL', align='c'),
    dict(id='H2', n=792, box=[216, 373, 405, 404], en="CAN'T BREAK", sv='BRYTER INTE', align='c'),
    dict(id='H3', n=792, box=[211, 413, 413, 442], en='PROTEIN DOWN.', sv='NER PROTEIN.', align='c'),
    dict(id='H4', n=792, box=[578, 338, 691, 366], en='VINEGAR', sv='ÄTTIKA', align='c'),
    dict(id='H5', n=840, box=[243, 376, 453, 407], en="CAN'T DISSOLVE", sv='LÖSER INTE', align='c'),
    dict(id='H6', n=840, box=[335, 419, 364, 444], en='IT.', sv='UPP DET.', align='c', maxw=110),
    dict(id='H7', n=870, box=[359, 339, 543, 369], en='BAKING SODA', sv='BIKARBONAT', align='c'),
    dict(id='H8', n=870, box=[358, 377, 540, 408], en="CAN'T TOUCH", sv='RÅR INTE', align='c'),
    dict(id='H9', n=870, box=[433, 419, 457, 444], en='IT.', sv='PÅ DET.', align='c', maxw=100),
    dict(id='H10', n=792, box=[558, 617, 656, 648], en='VINEGAR', sv='ÄTTIKA', align='c'),
    dict(id='H11', n=912, box=[214, 340, 514, 384], en='SO IT STAYS.', sv='SÅ DET SITTER KVAR.', align='c'),
    # 38.8-40.3, 40.5-42.6 grease
    dict(id='I1', n=960, box=[576, 552, 657, 577], en='GREASE', sv='FETT', align='l'),
    dict(id='J1', n=1014, box=[104, 361, 548, 395], en='GREASE, OILS, LOTIONS, SOIL.', sv='FETT, OLJOR, LOTION, SMUTS.', align='c'),
    dict(id='J2', n=1014, box=[121, 404, 521, 432], en='THEY STICK. THEY BUILD UP.', sv='DET FASTNAR OCH BYGGS PÅ.', align='c'),
    dict(id='J3', n=1014, box=[563, 483, 616, 504], en='THEY', sv='DET', align='l'),
    dict(id='J4', n=1014, box=[563, 516, 662, 537], en='COAT AND', sv='TÄCKER', align='l'),
    dict(id='J5', n=1014, box=[564, 550, 656, 569], en='STICK TO', sv='OCH FASTNAR', align='l', maxw=110),
    dict(id='J6', n=1014, box=[563, 583, 680, 603], en='EVERYTHING.', sv='PÅ ALLT.', align='l'),
    dict(id='J7', n=1014, box=[61, 618, 136, 639], en='GREASE', sv='FETT', align='c'),
    dict(id='J8', n=1014, box=[192, 618, 277, 640], en='LOTIONS', sv='LOTION', align='c'),
    dict(id='J9', n=1014, box=[344, 619, 387, 639], en='SOIL', sv='SMUTS', align='c', maxw=62),
    dict(id='J10', n=1014, box=[459, 619, 501, 639], en='OILS', sv='OLJOR', align='c', maxw=62),
    # 42.8-45.3 layer one/two/three
    dict(id='K1', n=1056, box=[473, 372, 643, 403], en='LAYER ONE', sv='LAGER ETT', align='c'),
    dict(id='K2', n=1056, box=[516, 414, 601, 448], en='(FILM)', sv='(HINNA)', align='c'),
    dict(id='K3', n=1056, box=[471, 497, 647, 528], en='LAYER TWO', sv='LAGER TVÅ', align='c'),
    dict(id='K5', n=1056, box=[469, 616, 677, 646], en='LAYER THREE', sv='LAGER TRE', align='c'),
    dict(id='K6', n=1056, box=[507, 662, 638, 696], en='(GREASE)', sv='(FETT)', align='c'),
    # 45.8-47 can't cut grease
    dict(id='L1', n=1104, box=[68, 386, 162, 407], en='VINEGAR', sv='ÄTTIKA', align='c'),
    dict(id='L2', n=1104, box=[75, 419, 168, 439], en="CAN'T CUT", sv='BITER INTE', align='c'),
    dict(id='L3', n=1104, box=[75, 449, 156, 470], en='GREASE.', sv='PÅ FETT.', align='c'),
    dict(id='L4', n=1104, box=[268, 386, 414, 407], en='BAKING SODA', sv='BIKARBONAT', align='c'),
    dict(id='L5', n=1104, box=[251, 418, 447, 440], en="CAN'T BREAK DOWN", sv='BRYTER INTE NER', align='c'),
    dict(id='L6', n=1104, box=[309, 448, 387, 469], en='GREASE.', sv='FETTET.', align='c'),
    dict(id='L8', n=1104, box=[520, 419, 668, 440], en="CAN'T REMOVE", sv='TAR INTE BORT', align='c'),
    dict(id='L9', n=1104, box=[553, 449, 633, 470], en='GREASE.', sv='FETTET.', align='c'),
    dict(id='L10', n=1104, box=[272, 540, 349, 583], en='BAKING', sv='BIKAR-', align='c'),
    dict(id='L11', n=1104, box=[287, 588, 338, 611], en='SODA', sv='BONAT', align='c'),
    # 47-48.5
    dict(id='M1', n=1140, box=[280, 330, 499, 363], en='SO IT STAYS.', sv='SÅ DET SITTER KVAR.', align='c'),
    dict(id='M2', n=1140, box=[218, 623, 557, 648], en='KEEPS BUILDING. CAUSES ODOR,', sv='BYGGS PÅ. GER LUKT,', align='c'),
    dict(id='M3', n=1140, box=[199, 656, 585, 679], en='RESIDUE, AND PERFORMANCE ISSUES.', sv='RESTER OCH SÄMRE FUNKTION.', align='c'),
    # 48.8-51
    dict(id='N1', n=1176, box=[133, 618, 585, 662], en='What you actually need', sv='Det du egentligen behöver', align='c', bold=1),
    dict(id='N2', n=1218, box=[143, 337, 277, 366], en='AMYLASE', sv='AMYLAS', align='c'),
    dict(id='N3', n=1218, box=[446, 332, 593, 365], en='PROTEASE', sv='PROTEAS', align='c'),
    dict(id='N4', n=1218, box=[317, 546, 414, 574], en='LIPASE', sv='LIPAS', align='c'),
    # 51.6-55 enzyme action
    dict(id='O1', n=1254, box=[61, 227, 318, 261], en='ENZYME ACTION', sv='ENZYMET', align='c'),
    dict(id='O2', n=1254, box=[406, 226, 656, 262], en='WHAT HAPPENS', sv='VAD SOM HÄNDER', align='c'),
    dict(id='O3', n=1254, box=[66, 646, 283, 684], en='Targets the film', sv='Angriper hinnan', align='l'),
    dict(id='O4', n=1254, box=[64, 686, 312, 722], en='(carbs & polymers).', sv='(kolhydrater & polymerer).', align='l'),
    dict(id='O5', n=1254, box=[423, 603, 614, 630], en='BREAKS DOWN', sv='BRYTER NER', align='l'),
    dict(id='O6', n=1254, box=[422, 641, 560, 668], en='THE FILM.', sv='HINNAN.', align='l'),
    dict(id='O7', n=1254, box=[422, 679, 652, 708], en="EXPOSES WHAT'S", sv='BLOTTAR DET', align='l'),
    dict(id='O8', n=1254, box=[422, 719, 607, 748], en='UNDERNEATH.', sv='SOM ÄR UNDER.', align='l'),
    dict(id='O9', n=1284, box=[64, 591, 268, 627], en='Targets protein', sv='Angriper protein', align='l'),
    dict(id='O11', n=1284, box=[417, 558, 607, 585], en='BREAKS DOWN', sv='BRYTER NER', align='l'),
    dict(id='O12', n=1284, box=[416, 596, 606, 624], en='THE PROTEIN.', sv='PROTEINET.', align='l'),
    dict(id='O13', n=1302, box=[49, 638, 324, 671], en='DESTROYS PET HAIR,', sv='FÖRSTÖR DJURHÅR,', align='l'),
    dict(id='O14', n=1302, box=[50, 679, 324, 710], en='DANDER, SKIN CELLS', sv='MJÄLL, HUDCELLER', align='l'),
    dict(id='O15', n=1302, box=[404, 560, 613, 589], en='PROTEIN GONE.', sv='PROTEINET BORTA.', align='l'),
    dict(id='O16', n=1302, box=[400, 606, 598, 634], en='NOTHING LEFT', sv='INGET KVAR', align='l'),
    dict(id='O17', n=1302, box=[399, 646, 518, 673], en='TO HIDE.', sv='ATT GÖMMA.', align='l'),
    # 55.3-58 lipase
    dict(id='P1', n=1344, box=[58, 601, 300, 639], en='Targets fats & oils', sv='Angriper fett & oljor', align='l'),
    dict(id='P2', n=1344, box=[58, 640, 154, 677], en='(lipids).', sv='(lipider).', align='l'),
    dict(id='P3', n=1344, box=[432, 569, 622, 596], en='BREAKS DOWN', sv='BRYTER NER', align='l'),
    dict(id='P4', n=1344, box=[431, 607, 609, 635], en='THE GREASE.', sv='FETTET.', align='l'),
    dict(id='P5', n=1344, box=[433, 648, 676, 675], en='STARVES BACTERIA', sv='SVÄLTER UT', align='l'),
    dict(id='P6', n=1344, box=[430, 687, 662, 713], en='THAT FEED ON IT.', sv='BAKTERIERNA.', align='l'),
    dict(id='P7', n=1374, box=[495, 572, 691, 601], en='GREASE GONE.', sv='FETTET BORTA.', align='l'),
    dict(id='P8', n=1374, box=[498, 617, 621, 643], en='NO FOOD.', sv='INGEN MAT.', align='l'),
    dict(id='P9', n=1374, box=[498, 654, 682, 681], en='NO BACTERIA.', sv='INGA BAKTERIER.', align='l'),
    dict(id='P10', n=1374, box=[497, 692, 627, 719], en='NO ODOR.', sv='INGEN LUKT.', align='l'),
    # 58.3-59.3, 61-66, 66.3-69.3
    dict(id='Q1', n=1416, box=[142, 338, 276, 366], en='AMYLASE', sv='AMYLAS', align='c'),
    dict(id='Q2', n=1416, box=[445, 331, 593, 360], en='PROTEASE', sv='PROTEAS', align='c'),
    dict(id='Q3', n=1416, box=[317, 546, 415, 574], en='LIPASE', sv='LIPAS', align='c'),
    dict(id='R1', n=1480, box=[249, 304, 437, 345], en='AMYLASE', sv='AMYLAS', align='c'),
    dict(id='R2', n=1512, box=[275, 287, 459, 325], en='PROTEASE', sv='PROTEAS', align='c'),
    dict(id='R3', n=1554, box=[317, 287, 448, 323], en='LIPASE', sv='LIPAS', align='c'),
    dict(id='S1', n=1608, box=[183, 234, 470, 270], en='WITHOUT ALL THREE,', sv='UTAN ALLA TRE,', align='c'),
    dict(id='S2', n=1620, box=[43, 234, 686, 271], en="YOU'RE JUST MASKING THE PROBLEM.", sv='DÖLJER DU BARA PROBLEMET.', align='c'),
    dict(id='S3', n=1620, box=[142, 338, 276, 366], en='AMYLASE', sv='AMYLAS', align='c'),
    dict(id='S4', n=1602, box=[445, 332, 593, 360], en='PROTEASE', sv='PROTEAS', align='c'),
    dict(id='S5', n=1620, box=[317, 547, 414, 575], en='LIPASE', sv='LIPAS', align='c'),
]

# Labels OCR missed (bottle and box labels) and the white text on the coloured ribbons:
# tracked by the global motion from the keyframe and matched by image similarity (track_manual.py).
MANUAL = [
    dict(id='MD1', n=516, box=[82, 592, 149, 613], en='DETERGENT', sv='TVÄTTMEDEL', align='c', manual=1),
    dict(id='ME1', n=600, box=[300, 550, 363, 572], en='BAKING', sv='BIKAR-', align='c', manual=1),
    dict(id='ME2', n=600, box=[306, 577, 353, 600], en='SODA', sv='BONAT', align='c', manual=1),
    dict(id='MH1', n=792, box=[257, 615, 348, 641], en='OXYGEN', sv='SYRE-', align='c', manual=1),
    dict(id='MH2', n=792, box=[259, 647, 346, 673], en='BLEACH', sv='BLEKMEDEL', align='c', manual=1, maxw=110),
    dict(id='MH3', n=870, box=[347, 560, 438, 596], en='BAKING', sv='BIKAR-', align='c', manual=1),
    dict(id='MH4', n=870, box=[360, 604, 426, 631], en='SODA', sv='BONAT', align='c', manual=1),
    dict(id='ML1', n=1098, box=[60, 718, 134, 739], en='VINEGAR', sv='ÄTTIKA', align='c', manual=1),
    dict(id='RB1', n=1254, box=[82, 325, 294, 379], en='AMYLASE', sv='AMYLAS', align='c', manual=1, kind='ribbon'),
    dict(id='RB2', n=1290, box=[70, 264, 287, 317], en='PROTEASE', sv='PROTEAS', align='c', manual=1, kind='ribbon'),
    dict(id='RB3', n=1344, box=[90, 300, 287, 355], en='LIPASE', sv='LIPAS', align='c', manual=1, kind='ribbon'),
]

# --- NO/DA: WB_LANG=no|da puts that language in the 'sv' field and drops items equal to the English ---
import os as _os
_L = _os.environ.get('WB_LANG', 'sv')
if _L in ('no', 'da'):
    from items_tr import T as _T
    _k = 0 if _L == 'no' else 1
    for _it in ITEMS + MANUAL:
        _it['sv'] = _T[_it['id']][_k]
    if _os.environ.get('WB_FILTER', '1') == '1':
        ITEMS = [i for i in ITEMS if i['sv'].upper() != i['en'].upper()]
        MANUAL = [i for i in MANUAL if i['sv'].upper() != i['en'].upper()]
