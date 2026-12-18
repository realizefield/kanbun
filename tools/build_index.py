import json, re
L = json.load(open("/tmp/kgen/lessons_all.json", encoding="utf-8"))
SHORT = {1:"レ点",2:"一二点",3:"上下点",4:"一レ点",5:"未・将",6:"当・宜・須",7:"上中下点",8:"竪点",9:"且・応・猶・盍",10:"返読文字",11:"置き字",12:"否定・禁止",13:"二重否定",14:"部分否定",15:"疑問",16:"反語",17:"詠嘆・願望",18:"使役",19:"受身",20:"仮定",21:"限定・累加",22:"比較・選択",23:"抑揚"}
units = [{"no": l["no"], "title": l["title"], "short": SHORT[l["no"]], "rule": l["rule"], "kudashi": l["ex_reading"], "meaning": l["ex_meaning"], "patterns": l["patterns"]} for l in L]
units.sort(key=lambda u: u["no"])
quiz = open("/tmp/kgen/quiz.js", encoding="utf-8").read()
data = "const UNITS = " + json.dumps(units, ensure_ascii=False) + ";\n" + quiz
t = open("/tmp/kgen/index_tpl.html", encoding="utf-8").read().replace("/*__DATA__*/", data)
open("/mnt/project-files/kanbun-lessons/index.html", "w", encoding="utf-8").write(t)
print("ok", len(t))
