# QuantLiteLab
# Usage: just <recipe>

# List all available commands
default:
    @gum style --foreground="#cba6f7" --bold "QuantLiteLab" --margin="0 0"
    @just --list

# ─── Gum configuration ───────────────────────────────────

header_fg       := "#cba6f7"
success_fg      := "#a6e3a1"
error_fg        := "#f38ba8"
info_fg         := "#89b4fa"
spin_style      := "dot"

[private]
_header msg:
    @gum style --foreground="{{header_fg}}" --bold "{{msg}}"

[private]
_ok msg:
    @gum style --foreground="{{success_fg}}" "  {{msg}}"

[private]
_fail msg:
    @gum style --foreground="{{error_fg}}" "  {{msg}}"

[private]
_info msg:
    @gum style --foreground="{{info_fg}}" "{{msg}}"

# ─── Setup ────────────────────────────────────────────────

# Install / sync all dependencies
install:
    @just _header "Installing dependencies..."
    @gum spin --spinner="{{spin_style}}" --title="uv sync" -- uv sync
    @just _ok "Dependencies installed"

# ─── Run ──────────────────────────────────────────────────

# Analyze portfolio with default equal weights
run csv="data/sample_portfolio.csv":
    @just _header "Analyzing {{csv}}"
    @uv run quantlite "{{csv}}"

# Analyze with custom comma-separated weights (e.g., just run-weighted "0.1,0.05,...")
run-weighted weights csv="data/sample_portfolio.csv":
    @just _header "Analyzing {{csv}} (custom weights)"
    @uv run quantlite "{{csv}}" --weights "{{weights}}"

# Analyze and persist results to SQLite
run-store csv="data/sample_portfolio.csv":
    @just _header "Analyzing {{csv}} → SQLite"
    @uv run quantlite "{{csv}}" --store
    @just _ok "Results persisted to quantlite_results.db"

# Analyze with compact (single-line) JSON output
run-compact csv="data/sample_portfolio.csv":
    @just _header "Analyzing {{csv}} (compact)"
    @uv run quantlite "{{csv}}" --compact

# Run with arbitrary CLI flags
run-with csv="data/sample_portfolio.csv" *ARGS="":
    @uv run quantlite "{{csv}}" {{ARGS}}

# Show CLI help
help:
    @uv run quantlite --help

# ─── Test ─────────────────────────────────────────────────

# Run all tests
test:
    @just _header "Running tests"
    @uv run pytest -v && just _ok "All tests passed" || just _fail "Tests failed"

# Run tests with coverage report
test-coverage:
    @just _header "Running tests with coverage"
    @uv run pytest --cov=Types --cov-report=term-missing -v

# Run tests for a specific phase (e.g., just test-phase Solve)
test-phase phase:
    @just _header "Testing {{phase}} phase"
    @uv run pytest -v "CoTypes/CoIO/CoIO{{phase}}Phase/default.py"

# ─── Validate ─────────────────────────────────────────────

# Validate type serialization roundtrip for all Hom types
validate:
    @just _header "Validating type roundtrip"
    @uv run python3 -c "\
    from Types.Hom.Compose.default import ComposeHom; \
    from Types.Hom.Discovery.default import DiscoveryHom; \
    from Types.Hom.Ingest.default import IngestHom; \
    from Types.Hom.Transform.default import TransformHom; \
    from Types.Hom.Solve.default import SolveHom; \
    from Types.Hom.Eval.default import EvalHom; \
    from Types.Hom.Project.default import ProjectHom; \
    types = [ComposeHom, DiscoveryHom, IngestHom, TransformHom, SolveHom, EvalHom, ProjectHom]; \
    [type.model_validate_json(type().model_dump_json()) == type() or exit(1) for type in types]; \
    " && just _ok "Roundtrip: PASS (7 Hom types)" || just _fail "Roundtrip: FAIL"

# ─── Info ─────────────────────────────────────────────────

# Show project file structure
tree:
    @just _header "Project structure"
    @find Types CoTypes -name "default.py" -o -name "default.json" | sort

# Show type/test counts
stats:
    @just _header "Project stats"
    @printf "  Types:       %s\n" "$(find Types -name 'default.py' | wc -l | tr -d ' ')"
    @printf "  JSON defs:   %s\n" "$(find Types/IO -name 'default.json' | wc -l | tr -d ' ')"
    @printf "  Test files:  %s\n" "$(find CoTypes -name 'default.py' -exec grep -l 'def test_' {} \; | wc -l | tr -d ' ')"
    @printf "  Tests:       %s\n" "$(uv run pytest --collect-only -q 2>/dev/null | tail -1)"

# ─── CI / Full Sweep ─────────────────────────────────────

# Run validation + tests + a default analysis (full check)
ci:
    @just _header "Full CI sweep"
    @just validate
    @just test
    @just _info "Running sample analysis..."
    @uv run quantlite data/sample_portfolio.csv --compact > /dev/null
    @just _ok "CI complete"
