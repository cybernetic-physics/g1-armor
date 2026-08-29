PY ?= .venv/bin/python
export MUJOCO_GL ?= egl
all: inventory clearance thickness repr
inventory: ; $(PY) -m g1skin.inventory
clearance: ; $(PY) -m g1skin.clearance
thickness: ; $(PY) -m g1skin.thickness_map
repr: ; $(PY) -m g1skin.repr_parts
full: ; $(PY) -m g1skin.wrap_all && $(PY) -m g1skin.rom && $(PY) -m g1skin.foam_model && $(PY) -m g1skin.report_artifact
venv: ; uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python -e .
clean: ; rm -rf results/clearance results/thickness results/repr results/shells results/baseline
.PHONY: all inventory clearance thickness repr full venv clean
