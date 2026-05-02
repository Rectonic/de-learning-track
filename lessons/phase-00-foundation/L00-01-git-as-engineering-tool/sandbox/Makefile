.PHONY: init rebase bisect-demo clean

PROJECT := ../../../../retail-360-data-platform

init:
	@if [ -d $(PROJECT)/.git ]; then \
		echo "Already initialized at $(PROJECT)"; \
	else \
		mkdir -p $(PROJECT)/docs/adr; \
		cp templates/gitignore $(PROJECT)/.gitignore; \
		cp templates/adr-0001.md $(PROJECT)/docs/adr/0001-repo-structure.md; \
		echo '# retail-360-data-platform' > $(PROJECT)/README.md; \
		cd $(PROJECT) && git init -b main && \
			git add .gitignore && git commit -m "chore: init repository" && \
			git add README.md && git commit -m "docs: add placeholder readme" && \
			git add docs/adr/0001-repo-structure.md && \
			git commit -m "docs(adr): record trunk-based + conventional commits"; \
		echo "Initialized at $(PROJECT)"; \
	fi

rebase:
	cd $(PROJECT) && \
	git checkout -b L00-01-rebase-demo && \
	for i in 1 2 3 4 5; do \
		echo "scratch $$i" >> docs/scratch.md && \
		git add docs/scratch.md && \
		git commit -m "wip $$i"; \
	done && \
	echo "Now run: cd $(PROJECT) && git rebase -i HEAD~5" && \
	echo "Squash 5 wip commits into 1 conventional commit (e.g. docs(scratch): add scratch notes)"

bisect-demo:
	@echo "See scenarios/03-bisect.md for full walkthrough."

clean:
	@echo "WARNING: This deletes $(PROJECT) entirely. Press Ctrl+C to abort, Enter to continue."
	@read confirm
	rm -rf $(PROJECT)
