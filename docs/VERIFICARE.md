# Control la predare • 18 decembrie 2026

* Reconstrucția cu `python tools/build.py --usd --blender blender` a trecut de la V9 până la V12 pe Linux cu Python 3.12 și Blender 4.3.2. Au fost reutilizate randările livrate. Pentru fiecare dintre V10, V11 și V12, fișierele HTML și CSV rezultate au fost comparate octet cu octet cu cele originale. Toate cele șase au coincis. Pentru Blender și USDZ se verifică structura, fără a promite identitate binară.
* `python tools/viewer.py pack` pe sursele extrase, fără modificări, a produs un atlas identic cu V12.
* `python tests/check.py` a verificat registrul, indicii și coordonatele din model, numărul de triunghiuri pe nod, planșele și cele cinci fișiere USDZ V12. Verificările cu assert necesită Python fără opțiunea de optimizare.
* Testul mobil a selectat clopotul ambreiajului în Chromium, cu ecran tactil simulat de 430 × 932. Pentru repetare folosește `python -m pip install playwright==1.62.0`, `python -m playwright install chromium` și `python tests/mobile.py`. Opțional, variabila CHROMIUM indică executabilul. Nu s-a testat pe un iPhone fizic.
* Originalele sunt păstrate. Testele nu validează absența tuturor interferențelor, toleranțele de montaj sau geometria OEM.
