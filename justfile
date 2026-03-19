# f* pullback -- CoTypes: list recipes (identity morphism)
default:
    @just --list

# f* pullback -- CoTypes/CoIO: run all coalgebraic observations (tests)
ana-check:
    uv run pytest -v

# f* pullback -- CoTypes/CoIO: run tests with coverage
ana-coverage:
    uv run pytest --cov=Types --cov-report=term-missing -v

# f! shriek pullback -- CoTypes: validate type roundtrip closure
ana-types-validate:
    uv run python3 -c "from Types.Hom.Compose.default import ComposeHom; h = ComposeHom(); assert ComposeHom.model_validate_json(h.model_dump_json()) == h; print('Roundtrip closure: PASS')"

# f! shriek push -- Types/IO: run full pipeline with sample data
cata-compose:
    uv run quantlite data/sample_portfolio.csv

# f! shriek push -- Types/IO: run pipeline with custom weights
cata-compose-weighted *ARGS:
    uv run quantlite data/sample_portfolio.csv {{ARGS}}

# f! shriek push -- Types/IO: run pipeline with store
cata-compose-store:
    uv run quantlite data/sample_portfolio.csv --store

# f* pushforward -- Types/IO: install dependencies
cata-install:
    uv sync

# tensor -- ana-check tensor cata-compose: validate then run
hylo-main:
    just ana-check && just cata-compose

# f* pullback -- CoTypes: show project structure
ana-tree:
    @find Types CoTypes -name "default.py" -o -name "default.json" | sort
