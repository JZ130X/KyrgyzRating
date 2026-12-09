#!/bin/sh
# Заявка-анкета на рейтинг (один файл Excel, один лист, по образцу кредитной заявки) и встроенные копии для программы (web/src/anketa_templates.js).
# Перечень данных и документов (templates/Перечень_данных_и_документов.docx) собирается из tools/anketa/perechen.py.
set -e
cd "$(dirname "$0")/../.."
python3 tools/anketa/gen_zayavka.py templates
python3 tools/anketa/gen_shablony.py templates/Шаблоны_расшифровок_Kyrgyz_Rating.xlsx
python3 - <<'PY'
import base64
o = open('web/src/anketa_templates.js', 'w', encoding='utf-8')
o.write('// Сгенерировано tools/anketa/build.sh — образцы шаблонов анкеты (Excel) и перечень данных (Word), base64\n')
for var, fn in (('ANKETA', 'Заявка_анкета_на_рейтинг.xlsx'), ('PERECHEN', 'Перечень_данных_и_документов.docx'), ('DOCLIST', 'Перечень_документов.docx'), ('SHABLONY', 'Шаблоны_расшифровок_Kyrgyz_Rating.xlsx')):
    o.write('export const %s = "%s";\n' % (var, base64.b64encode(open('templates/' + fn, 'rb').read()).decode()))
o.close()
PY
