.PHONY: test-backend test-frontend lint-lines

test-backend:
	cd backend && .venv/bin/python -m pytest -v

test-frontend:
	cd frontend && npm test

lint-lines:
	@python3 -c "import pathlib,sys; bad=[f'{p}:{len(p.read_text().splitlines())}' for p in pathlib.Path('.').rglob('*') if p.is_file() and p.suffix in {'.py','.ts','.vue','.sql','.yml','.yaml','.json','.html'} and p.name != 'package-lock.json' and not any(x in p.parts for x in {'node_modules','.venv','dist','.git'}) and len(p.read_text().splitlines())>200]; print('\n'.join(bad) if bad else 'OK: all source/config files <= 200 lines'); sys.exit(1 if bad else 0)"
