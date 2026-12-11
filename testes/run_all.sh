cd /home/claude/mh
for t in t2 t3 t4 t5 t6; do echo "== $t"; python3 wz/$t.py 2>&1 | grep -E "FALHOU|testes passaram"; done
echo "== assistente"; python3 wz/test.py 2>&1 | tail -1
echo "== auditoria"; python3 wz/ux.py 2>&1 | tail -1
python3 wz/t8.py 2>&1 | grep -E 'FALHOU|testes passaram'; rm -f /home/claude/amostras/*; python3 wz/t7.py 2>&1 | grep -E 'FALHA|conferidos'
python3 wz/t9.py 2>&1 | grep -E 'FALHOU|testes passaram'; python3 wz/t10.py 2>&1 | grep -E 'FALHOU|testes passaram'
python3 wz/t11.py 2>&1 | grep -E 'FALHOU|testes passaram'
python3 wz/t12.py 2>&1 | grep -E 'FALHOU|testes passaram'
python3 wz/t13.py 2>&1 | grep -E 'FALHOU|testes passaram'
python3 wz/t14.py 2>&1 | grep -E 'FALHOU|testes passaram'
python3 wz/t15.py 2>&1 | grep -E 'FALHOU|testes passaram'
python3 wz/t16.py 2>&1 | grep -E 'FALHOU|testes passaram'
python3 wz/t18.py 2>&1 | grep -E 'FALHOU|testes passaram'
python3 wz/t19.py 2>&1 | grep -E 'FALHOU|testes passaram'
python3 wz/t20.py 2>&1 | grep -E 'FALHOU|testes passaram'
python3 wz/t21.py 2>&1 | grep -E 'FALHOU|testes passaram'
python3 wz/t22.py 2>&1 | grep -E "FALHOU|testes passaram"
python3 wz/t23.py 2>&1 | grep -E "FALHOU|testes passaram"
python3 wz/t24.py 2>&1 | grep -E "FALHOU|testes passaram"
