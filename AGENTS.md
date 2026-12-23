# Working in TARDI

Start with [START_HERE.md](START_HERE.md). For filmmaking, use the [bundled TARDI skill](.agents/skills/tardi-film/SKILL.md) even if a global skill has the same name. Adapt to the user's brief and existing decisions.

- The repository is the toolkit. Keep each person's project under work/ or outside this checkout. Check current decisions before making another cut. Do not overwrite approved files.
- Default to local tools. Provider examples are dry runs. Never submit a billable take without explicit authorization for that request. Confirm the material, account, endpoint and budget. Reconcile uncertain submissions before retrying. Never paste secrets or private links into issues or commits.
- Run commands from the repository root. Use `uv run tardi doctor` for graphics and codecs. Share a working output path and the checks performed. A passing decode does not establish artistic approval.
- For toolkit changes follow [CONTRIBUTING.md](CONTRIBUTING.md). Edit the GLSL source, then regenerate the offline bundle. Keep tests free of provider calls.
