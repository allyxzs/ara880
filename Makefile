.PHONY: test demo grafico serve assets check clean

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara880 demo

grafico:
	./bin/ara880 grafico assets/grafico.svg

serve:
	./bin/ara880 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara880 grafico /tmp/grafico-880.svg
	diff assets/grafico.svg /tmp/grafico-880.svg

clean:
	find . -name __pycache__ -type d -exec rm -rf {} + 2>/dev/null || true
