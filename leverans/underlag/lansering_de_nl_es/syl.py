import re
V = {"sv": "aeiouyåäöé", "de": "aeiouyäöü", "nl": "aeiouyáéíóúëï", "es": "aeiouáéíóúü", "da": "aeiouyæøå", "no": "aeiouyæøå"}
NUM = {}
def syllables(text, lang):
    t = text.lower()
    if lang == "nl": t = t.replace("ij", "e")
    v = V[lang]
    n = len(re.findall(f"[{v}]+", t))
    if lang == "es":  # hiatus: strong vowel pairs are two syllables
        n += len(re.findall(r"(?=([aeoáéó][aeoáéó]|[íú][aeo]|[aeo][íú]))", t))
    n += 2 * len(re.findall(r"\d", t))  # digits ~ 2 syllables each (rough)
    return max(n, 1)
