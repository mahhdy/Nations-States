#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
fix_citations.py

کارکرد:
1) جایگزینی کلیدهای ارجاع قدیمی/غلط/تکراری در فایل‌های .tex
2) گزارش کلیدهای ارجاعی که در references.bib وجود ندارند
3) ساخت نسخهٔ پشتیبان از فایل‌ها

نحوه اجرا:
python fix_citations.py --tex-dir . --bib references.bib --apply

اگر --apply ندهید، فقط گزارش می‌دهد.
"""

import re
import argparse
from pathlib import Path
from collections import Counter

# ------------------------------------------------------------
# نگاشت کلیدهای قدیمی -> کلیدهای استاندارد جدید
# ------------------------------------------------------------
KEY_MAP = {
    # تکراری‌ها و کلیدهای قدیمی
    "lijphart2012": "lijphart2012patterns",
    "kymlicka1995": "kymlicka1995multicultural",
    "tilly1990": "tilly1992coercion",
    "linz1996": "linz1996problems",
    "horowitz1985": "horowitz1985ethnicgroups",
    "anderson1983": "anderson1983imagined",
    "gellner1983": "gellner1983nations",
    "watts2008": "watts2008comparing",
    "stepan2001": "stepan2001arguing",
    "mcgarry1993": "mcgarry1993regulation",
    "elazar1987": "elazar1987exploring",
    "riker1964": "riker1964federalism",
    "smith1986": "smith1986ethnic",
    "connor1994": "connor1994ethnonationalism",
    "reilly2001": "reilly2001democracy",
    "norris2008": "norris2008driving",
    "bermeo2004": "amoretti2004federalism",

    # تکرارهای قدیمی با نام‌های جدید
    "weber1978economy": "weber1978economy",
    "poggi1978development": "poggi1978development",
    "mann1984autonomous": "mann1984autonomous",
    "mann1993sources2": "mann1993sources2",
    "fukuyama2011origins": "fukuyama2011origins",
    "fukuyama2014decay": "fukuyama2014decay",
    "fukuyama2013what": "fukuyama2013what",
    "scott1998seeing": "scott1998seeing",
    "krasner1999sovereignty": "krasner1999sovereignty",
    "migdal1988strong": "migdal1988strong",
    "skocpol1979": "skocpol1979states",
    "skocpol1979states": "skocpol1979states",
    "moore1966": "moore1966social",
    "moore1966social": "moore1966social",
    "mahoney2000path": "mahoney2000path",
    "ertman1997birth": "ertman1997birth",
    "tilly1992coercion": "tilly1992coercion",
    "tilly1975formation": "tilly1975formation",
    "downing1992military": "downing1992military",
    "centeno2002blood": "centeno2002blood",
    "wittfogel1957": "wittfogel1957oriental",
    "wittfogel1957oriental": "wittfogel1957oriental",

    # کلاسیک‌ها
    "hobbes1651": "hobbes1996leviathan",
    "locke1689": "locke1988two",
    "rousseau1762": "rousseau1997social",
    "hobbes1996leviathan": "hobbes1996leviathan",
    "locke1988two": "locke1988two",
    "rousseau1997social": "rousseau1997social",
    "oppenheimer1914": "oppenheimer1926state",
    "ibnkhaldun1377": "ibnkhaldun1967muqaddimah",

    # هویت/قومیت
    "smith1991national": "smith1991national",
    "breuilly1994nationalism": "breuilly1994nationalism",
    "greenfeld1992nationalism": "greenfeld1992nationalism",
    "barth1969ethnic": "barth1969ethnic",
    "horowitz1985ethnic": "horowitz1985ethnicgroups",
    "hechter1975internal": "hechter1975internal",
    "hechter2000containing": "hechter2000containing",
    "brubaker1996nationalism": "brubaker1996nationalism",
    "brubaker2004ethnicity": "brubaker2004ethnicity",
    "kymlicka1995multicultural": "kymlicka1995multicultural",
    "kymlicka2001vernacular": "kymlicka2001vernacular",
    "kymlicka2007multicultural": "kymlicka2007multicultural",
    "young2000inclusion": "young2000inclusion",
    "taylor1994": "taylor1994multiculturalism",
    "taylor1994multiculturalism": "taylor1994multiculturalism",
    "patten2014equal": "patten2014equal",
    "raz1994ethics": "raz1994ethics",
    "may2001language": "may2001language",
    "skutnabb2000linguistic": "skutnabb2000linguistic",
    "phillipson1992linguistic": "phillipson1992linguistic",
    "fishman1991reversing": "fishman1991reversing",

    # دموکراسی توافقی / فدرالیسم
    "lijphart1969": "lijphart1969consociational",
    "stepan1999": "stepan1999federalism",
    "kymlicka2006": "kymlicka2006emerging",
    "horowitz2002": "horowitz2002constitutional",
    "brancati2009": "brancati2009peace",
    "hale2008": "hale2008foundations",
    "gurr1993": "gurr1993minorities",
    "gurr2000peoples": "gurr2000peoples",
    "filippov2004designing": "filippov2004designing",
    "bednar2009robust": "bednar2009robust",
    "burgess2006comparative": "burgess2006comparative",
    "erk2008explaining": "erk2008explaining",
    "amoretti2004federalism": "amoretti2004federalism",
    "bermeo2002federalism": "amoretti2004federalism",
    "hueglin2015comparative": "hueglin2015comparative",
    "keating2001plurinational": "keating2001plurinational",
    "mcgarry2002accommodation": "mcgarry1993regulation",
    "mcgarry2013must": "mcgarry2013must",

    # مقاله/منابع تطبیقی
    "roeder2007where": "roeder2007where",
    "wimmer2018nation": "wimmer2018nation",
    "cederman2009ethnonationalist": "cederman2010why",
    "lake1998ethnic": "lake1998international",
    "rothchild1997managing": "roeder2005sustainable",
    "fearon2003ethnicity": "fearon2003ethnicity",

    # هند/سوئیس/کانادا
    "stepan2011crafting": "stepan2011crafting",
    "austin1966constitution": "austin1966constitution",
    "austin1999working": "austin1999working",
    "brass1991ethnicity": "brass1991ethnicity",
    "metcalf2001concise": "metcalf2001concise",
    "church2004politics": "church2004politics",
    "linder2010swiss": "linder2010swiss",
    "kymlicka1998finding": "kymlicka1998finding",
    "mcroberts1997misconceiving": "mcroberts1997misconceiving",

    # بریتانیا / اسپانیا / ایتالیا
    "bogdanor1999devolution": "bogdanor1999devolution",
    "mitchell2009devolution": "mitchell2009devolution",
    "trench2007devolution": "trench2007devolution",
    "moreno2001federalization": "moreno2001federalization",
    "agranoff1999": "agranoff1999accommodating",
    "colino2013spanish": "colino2013spanish",
    "palermo2015italy": "palermo2015italy",
    "dickie1996italy": "dickie1996italy",

    # بلژیک / عراق / اتیوپی / بوسنی
    "deschouwer2012politics": "deschouwer2012politics",
    "hooghe2004belgium": "hooghe2004belgium",
    "lecours2001belgium": "lecours2001belgium",
    "dodge2003inventing": "dodge2003inventing",
    "tripp2007history": "tripp2007history",
    "dawisha2009iraq": "dawisha2009iraq",
    "anderson2005iraq": "anderson2005iraq",
    "visser2013iraqi": "visser2013iraqi",
    "fiseha2006federalism": "fiseha2006federalism",
    "abbink2011ethnic": "abbink2011ethnic",
    "tronvoll2021ethiopia": "tronvoll2021ethiopia",
    "tronvoll2021ethiopia?": "tronvoll2021ethiopia",
    "chandler2000bosnia": "chandler2000bosnia",
    "bieber2006postwar": "bieber2006postwar",
    "bose2002bosnia": "bose2002bosnia",

    # خاورمیانه / آفریقا
    "gelvin2011modern": "gelvin2011modern",
    "anderson1987state": "anderson1987state",
    "owen2004state": "owen2004state",
    "ayubi1995overstating": "ayubi1995overstating",
    "herbst2000states": "herbst2000states",
    "mamdani1996citizen": "mamdani1996citizen",
    "young1994african": "young1994african",

    # ایران
    "abrahamian1982": "abrahamian1982iran",
    "abrahamian1982iran": "abrahamian1982iran",
    "abrahamian2008history": "abrahamian2008history",
    "amanat2017iran": "amanat2017iran",
    "katouzian2000state": "katouzian1981politicaleconomy",
    "katouzian2003iran": "katouzian2003iranian",
    "cronin2003making": "cronin2003making",
    "foran1993fragile": "foran1993fragile",
    "milani2011making": "milani2011shah",
    "boroujerdi1996iranian": "boroujerdi1996iranian",
    "shaffer2002borders": "shaffer2002borders",
    "vali2011kurds": "vali2011kurds",
    "entessar2010kurdish": "entessar2010kurdish",
    "tapper1997frontier": "tapper1997frontier",
    "yavari2020iran": "yavari2020oxford",
    "ahmadi2008": "ahmadi2008qowmiyat",
    "bashiriyeh2001": "bashiriyeh2001amoozesh",
    "ghazi2004": "ghazi2004hoghoogh",
    "katouzian2003": "katouzian2003tazad",
    "ashraf2006": "ashraf2006hoviat",
        # chapter1
    "wittfogel1957oriental": "wittfogel1957oriental",
    "hobbes1996leviathan": "hobbes1996leviathan",
    "locke1988two": "locke1988two",
    "rousseau1997social": "rousseau1997social",
    "oppenheimer1926state": "oppenheimer1926state",
    "ibnkhaldun1967muqaddimah": "ibnkhaldun1967muqaddimah",
    "marx1978communist": "marx1978communist",
    "engels1972family": "engels1972family",
    "lipset1981political": "lipset1981political",

    # chapter2-6
    "keating2001": "keating2001plurinational",
    "keating2001plurinational": "keating2001plurinational",
    "keating1998": "keating1998state",
    "gurr2000peoples": "gurr2000peoples",
    "brubaker1992citizenship": "brubaker1992citizenship",
    "lijphart1999patterns": "lijphart2012patterns",
    "roeder2007where": "roeder2007where",
    "weber1976peasants": "weber1976peasants",
    "wolff2011post": "wolff2011postconflict",
    "vats2008comparing": "watts2008comparing",
    "guibernau2013": "guibernau2013identity",
    "linz1985": "linz1985spain",

    # chapter7 suspicious
    "agnew?": "agnew1994territorial",
    # برای asemom? چون دقیق نیست، بهتر است فقط هشدار بدهی و خودکار جایگزین نکنی.
    # اگر بخواهی موقتاً به یکی از منابع اتیوپی وصل شود:
    # "asemom?": "fiseha2006federalism",

    # chapter8
    "abrahamian2008": "abrahamian2008history",
    "anderson2006": "anderson1983imagined",
    "atabaki2000": "atabaki2006iranww1",
    "barth1969": "barth1969ethnic",
    "boroujerdi2013": "boroujerdi1996iranian",
    "brubaker2004": "brubaker2004ethnicity",
    "calhoun1997": "calhoun1997nationalism",
    "constitution1979": "constitution1979iran",
    "cronin2003": "cronin2003making",
    "fraser1995": "fraser1995recognition",
    "habermas1996": "habermas1996between",
    "hassanpour1992": "hassanpour1992nationalism",
    "hechter2000": "hechter2000containing",
    "katouzian2009": "katouzian2009iraniansociety",
    "lijphart1977": "lijphart1977democracy",
    "martin1989": "martin1989language",
    "matthiessen2012": "matthiessen2012worlds",
    "mcdowall2021": "mcdowall2021kurds",
    "mcgarry2009": "mcgarry2009integration",
    "renan1882": "renan1882nation",
    "rokkan1983": "rokkan1983economy",
    "skutnabb2000": "skutnabb2000linguistic",
    "smith1991": "smith1991national",
    "stepan2011": "stepan2011crafting",
    "tilly1992": "tilly1992coercion",
    "vali2011": "vali2011kurds",
}

# ------------------------------------------------------------
# کلیدهای مشکوک که باید هشدار بدهد
# ------------------------------------------------------------
SUSPECT_KEYS = {
    "stegmann?",
    "asemom?",
    "agnew?",
}

# ------------------------------------------------------------
# الگوهای cite
# ------------------------------------------------------------
CITE_COMMANDS = [
    "cite", "parencite", "textcite", "footcite", "autocite",
    "citep", "citet", "smartcite", "supercite"
]

CITE_PATTERN = re.compile(
    r'\\(' + '|'.join(CITE_COMMANDS) + r')($$[^$$]*\])?($$[^$$]*\])?\{([^}]*)\}'
)

BIB_KEY_PATTERN = re.compile(r'@\w+\s*\{\s*([^,]+)\s*,', re.UNICODE)

def load_bib_keys(bib_path: Path):
    text = bib_path.read_text(encoding="utf-8")
    keys = BIB_KEY_PATTERN.findall(text)
    return set(keys), keys

def normalize_key(key: str) -> str:
    key = key.strip()
    return KEY_MAP.get(key, key)

def replace_citations_in_text(text: str):
    used_old = []
    used_new = []
    unknown_suspects = []

    def repl(match):
        cmd = match.group(1)
        opt1 = match.group(2) or ""
        opt2 = match.group(3) or ""
        keyblob = match.group(4)

        keys = [k.strip() for k in keyblob.split(",")]
        new_keys = []

        for k in keys:
            used_old.append(k)
            nk = normalize_key(k)
            if k in SUSPECT_KEYS:
                unknown_suspects.append(k)
            new_keys.append(nk)
            used_new.append(nk)

        return f"\\{cmd}{opt1}{opt2}" + "{" + ", ".join(new_keys) + "}"

    new_text = CITE_PATTERN.sub(repl, text)
    return new_text, used_old, used_new, unknown_suspects

def process_tex_file(path: Path, bib_keys: set, apply_changes=False):
    original = path.read_text(encoding="utf-8")
    updated, old_keys, new_keys, suspects = replace_citations_in_text(original)

    missing_after = sorted({k for k in new_keys if k not in bib_keys})
    changed = original != updated

    print(f"\n--- {path} ---")
    if changed:
        print("  [*] ارجاع‌ها قابل اصلاح‌اند.")
    else:
        print("  [=] تغییری لازم نبود.")

    if suspects:
        print("  [!] کلیدهای مشکوک:")
        for k in sorted(set(suspects)):
            print(f"      - {k}")

    if missing_after:
        print("  [!] کلیدهای ارجاعی که پس از جایگزینی در bib پیدا نشدند:")
        for k in missing_after:
            print(f"      - {k}")
    else:
        print("  [+] همهٔ کلیدهای نهایی در bib موجودند.")

    if apply_changes and changed:
        backup = path.with_suffix(path.suffix + ".bak")
        backup.write_text(original, encoding="utf-8")
        path.write_text(updated, encoding="utf-8")
        print(f"  [+] فایل اصلاح شد. نسخهٔ پشتیبان: {backup.name}")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--tex-dir", required=True, help="پوشهٔ فایل‌های tex")
    parser.add_argument("--bib", required=True, help="مسیر references.bib")
    parser.add_argument("--apply", action="store_true", help="اعمال تغییرات")
    args = parser.parse_args()

    tex_dir = Path(args.tex_dir)
    bib_path = Path(args.bib)

    bib_keys_set, bib_keys_list = load_bib_keys(bib_path)

    print("تعداد کلیدهای bib:", len(bib_keys_set))

    duplicates = [k for k, c in Counter(bib_keys_list).items() if c > 1]
    if duplicates:
        print("\n[!] کلیدهای تکراری در references.bib:")
        for k in duplicates:
            print("   -", k)
    else:
        print("[+] کلید تکراری در bib دیده نشد.")

    tex_files = sorted(tex_dir.rglob("*.tex"))
    if not tex_files:
        print("هیچ فایل .tex پیدا نشد.")
        return

    for tex_file in tex_files:
        process_tex_file(tex_file, bib_keys_set, apply_changes=args.apply)

if __name__ == "__main__":
    main()