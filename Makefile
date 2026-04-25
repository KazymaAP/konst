
.PHONY: install backend-install frontend-install build-backend build-frontend run-backend run-frontend test-backend lint health

backend-dir := backend
frontend-dir := frontend

install:
	@echo "Installing dependencies..."
	@pip install -r $(backend-dir)/requirements.txt
	@cd $(frontend-dir) && npm install

build-backend:
	@echo "Backend: no build step defined"

build-frontend:
	@echo "Frontend: building..."
	@cd $(frontend-dir) && npm run build

run-backend:
	@echo "Starting backend (uvicorn)..."
	@cd $(backend-dir) && uvicorn main:app --reload

run-frontend:
	@echo "Starting frontend..."
	@cd $(frontend-dir) && npm run dev

test-backend:
	@cd $(backend-dir) && pytest tests/

lint:
	@cd $(frontend-dir) && npm run lint || true
	@cd $(frontend-dir) && npm run type-check || true

health:
	@echo "Backend health:"
	@curl -sSf http://localhost:8000/health || echo "Backend not responding"
