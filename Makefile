PY  ?= $(firstword $(wildcard .venv/bin/python) $(HOME)/.venvs/geral/bin/python)
RTL ?= original

.PHONY: venv golden unidades codec teste imagem ondas tudo doc limpa

venv:
	python3 -m venv .venv
	.venv/bin/pip install -r requirements.txt -r doc/requirements.txt

golden:
	python3 python/golden.py

unidades:
	$(PY) tb/run.py unidades --rtl $(RTL)

codec:
	$(PY) tb/run.py codec --rtl $(RTL)

teste: golden
	$(PY) tb/run.py unidades --rtl $(RTL)
	$(PY) tb/run.py codec --rtl $(RTL)

imagem:
	$(PY) tb/run.py imagem --rtl $(RTL) $(if $(IMG),--imagem $(IMG)) $(if $(QPS),--qps $(QPS))

ondas:
	$(PY) tb/run.py ondas --rtl $(RTL)

tudo: golden
	$(PY) tb/run.py tudo --rtl $(RTL)

doc:
	$(PY) tb/run.py ondas --sem-gui
	$(PY) doc/gerar_figuras.py
	$(PY) doc/gerar_relatorio.py
	$(PY) doc/gerar_slides.py
	$(PY) doc/gerar_roteiro.py
	cd doc && soffice --headless --convert-to pdf relatorio.docx >/dev/null
	cd doc && soffice --headless --convert-to odt relatorio.docx >/dev/null
	cd doc && soffice --headless --convert-to odp apresentacao.pptx >/dev/null
	cd doc && soffice --headless --convert-to pdf apresentacao.odp >/dev/null
	cd doc && soffice --headless --convert-to pdf roteiro_apresentacao.docx >/dev/null
	cd doc && soffice --headless --convert-to odt roteiro_apresentacao.docx >/dev/null
	rm -f doc/apresentacao.pptx

limpa:
	rm -rf sim resultados tb/__pycache__ python/__pycache__
