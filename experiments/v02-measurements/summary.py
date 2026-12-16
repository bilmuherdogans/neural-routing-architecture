"""measure.py çıktısını kısa satırlara indirir (stdin)."""
import re
import sys
for l in sys.stdin:
    l = l.rstrip()
    if l.startswith('=='):
        print(l)
        continue
    if not l.strip():
        continue
    k = l.split()[0]
    g = lambda n: (re.search(r"'%s': ([^,}]+)" % n, l) or [0, '-'])[1]
    if k.startswith('telefon'):
        print('  ', k, 'ilk', g('ilk_tanima_ogretim'), 'kalici', g('sonrasi_kalici'), 'gecici+', g('sonrasi_gecici_dahil'), 'sorgu', g('sorgu'), 'kavram', g('kavram'))
    elif k.startswith('cok'):
        m = re.search(r"'via': (\{[^}]*\})", l)
        print('  ', k, 'kavram', g('kavram'), 'dogru', g('dogru'), 'bilm', g('bilmiyorum'), 'yeni', g('yeni_yanlis'), 'tek', g('tek_kavram_orani'), 'ms', g('gozlem_ms'), 'max', g('gozlem_ms_max'), m.group(1) if m else '')
