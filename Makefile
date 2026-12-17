.PHONY: setup check feature-check
setup:
	@python3 -c 'import sys; assert sys.version_info >= (3, 10), "Python 3.10+ needed"'
	@if test -f project.mk; then $(MAKE) -f project.mk setup; fi
check:
	@python3 -B -m unittest discover -s tests
	@git diff --check
	@if test -f project.mk; then $(MAKE) -f project.mk check; fi
feature-check:
	@case "$(FEATURE)" in specs/*) ;; *) echo 'Pass FEATURE=specs/<slug>'; exit 1;; esac
	@for file in spec plan tasks; do test -s "$(FEATURE)/$$file.md" || { echo "Missing $$file.md"; exit 1; }; done
	@echo "Feature ready: $(FEATURE)"
