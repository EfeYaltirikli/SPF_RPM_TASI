# -*- coding: utf-8 -*-
"""
SPF RPM TAŞI
";DEPTH  x- y ... PASS  4- 4" (son pas) satırından sonra karşılaşılan ilk
"S11500" gibi devir satırını, DEPTH satırının hemen altına taşır.
1-4, 2-4, 3-4 paslarına dokunulmaz.
Orijinal dosya değişmez; yanına "_DUZENLENDI" ekli yeni dosya yazılır.

Kullanım:  py spf_rpm_tasi.py            (pencere açılır)
           py spf_rpm_tasi.py DOSYA.SPF  (doğrudan çalışır)
"""
import os
import re
import sys

# ;DEPTH   1- 97 A -BR END PASS   4-   4   -> son pas (iki sayı eşit)
DEPTH_RE = re.compile(r"^\s*;\s*DEPTH\b.*PASS\s+(\d+)\s*-\s*(\d+)\s*$", re.I)
DEPTH_HEAD_RE = re.compile(r"^\s*;\s*DEPTH\b", re.I)     # bir sonraki DEPTH bloğu
S_RE = re.compile(r"^\s*S\d+(\.\d+)?\s*$", re.I)          # tek başına S11500


def isle(lines):
    """lines: satır sonlarıyla birlikte liste. (yeni_liste, taşınan, atlanan) döner."""
    out = list(lines)
    tasinan, atlanan = 0, []
    i = 0
    while i < len(out):
        m = DEPTH_RE.match(out[i].rstrip("\r\n"))
        if m and m.group(1) == m.group(2):
            j = i + 1
            bulundu = None
            while j < len(out):
                t = out[j].rstrip("\r\n")
                if DEPTH_HEAD_RE.match(t):
                    break
                if S_RE.match(t):
                    bulundu = j
                    break
                j += 1
            if bulundu is None:
                atlanan.append(i + 1)
            elif bulundu != i + 1:          # zaten hemen altındaysa dokunma
                s_satir = out.pop(bulundu)
                out.insert(i + 1, s_satir)
                tasinan += 1
            i += 1
        i += 1
    return out, tasinan, atlanan


def dosya_isle(yol):
    with open(yol, "rb") as f:
        veri = f.read()
    metin = veri.decode("latin-1")                 # bayt bayt korunur
    satirlar = metin.splitlines(keepends=True)
    yeni, tasinan, atlanan = isle(satirlar)
    kok, uz = os.path.splitext(yol)
    cikis = kok + "_DUZENLENDI" + uz
    with open(cikis, "wb") as f:
        f.write("".join(yeni).encode("latin-1"))
    return cikis, tasinan, atlanan


def rapor(cikis, tasinan, atlanan):
    r = f"Taşınan S satırı: {tasinan}\nKaydedildi: {cikis}"
    if atlanan:
        r += f"\n\nUYARI: {len(atlanan)} adet 4-4 satırının altında S bulunamadı." \
             f"\nSatır no: {', '.join(map(str, atlanan[:30]))}" \
             + (" ..." if len(atlanan) > 30 else "")
    return r


def pencere():
    import tkinter as tk
    from tkinter import filedialog, messagebox
    kok = tk.Tk()
    kok.withdraw()
    yol = filedialog.askopenfilename(
        title="SPF dosyasını seç",
        filetypes=[("SPF", "*.spf *.SPF *.mpf *.MPF"), ("Tümü", "*.*")])
    if not yol:
        return
    try:
        messagebox.showinfo("SPF RPM TAŞI", rapor(*dosya_isle(yol)))
    except Exception as e:
        messagebox.showerror("Hata", str(e))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for y in sys.argv[1:]:
            print(rapor(*dosya_isle(y)))
            print()
    else:
        pencere()
