# `tidyfiles` *Dev Branch

> [!NOTE]
> in This Branch (Dev) There are Changes That may not be True
>
> Please use Release or preRelease or use main branch!
>

## File Structure

<!-- cSpell: words pyproject tidyfiles -->

```text
-> .github
  -> workflows
    -> github-yml.yml

-> .idea
  -> inspectionProfiles
    -> profiles_settings.xml
  -> .gitignore
  -> file-organizer.iml
  -> modules.xml
  -> vcs.xml

-> packaging
  -> windows_entry.py

-> src
  -> tidyfiles
    -> __init__.py
    -> __main__.py
    -> .gitignore
    -> categories.py
    -> Dry_Run_Window.py
    -> dry_run.py
    -> Main_Window.py
    -> Main.ico
    -> metdata.py
    -> organizer.py
    -> README.md

-> tests
  -> test_organizer.py

-> .gitignore
-> .prettierrc
-> .python-version
-> pyproject.toml
-> README.md
-> uv.lock
```

## Notes

* Files are moved, not copied or deleted.
* Do not use `tidyfiles` as your primary file-organizing application.
* Existing files with the same names are renamed to prevent overwriting.
