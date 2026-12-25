PYTHON ?= python3
BLENDER ?= blender

.PHONY: smoke rebuild clean-render-cache
smoke:
	$(PYTHON) verify.py
	$(PYTHON) enumerate.py

rebuild:
	TOON_MODE=collect $(PYTHON) bbook.py 45
	$(BLENDER) -b --factory-startup --python toon_renders/render_toon.py
	$(PYTHON) bbook.py 45

clean-render-cache:
	rm -f toon_renders/*.png toon_renders/layout_draft.pdf
