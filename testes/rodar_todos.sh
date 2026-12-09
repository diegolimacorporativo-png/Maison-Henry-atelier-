cd /home/claude/mh
for t in t2 t3 t4 t5 t6; do echo "== $t"; python3 wz/$t.py 2>&1 | grep -E "FALHOU|testes passaram"; done
echo "== assistente"; python3 wz/test.py 2>&1 | tail -1
echo "== auditoria"; python3 wz/ux.py 2>&1 | tail -1
python3 wz/t8.py 2>&1 | grep -E 'FALHOU|testes passaram'; rm -f /home/claude/amostras/*; python3 wz/t7.py 2>&1 | grep -E 'FALHA|conferidos'
