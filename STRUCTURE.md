# Structure

The national law of Argentina: one folder per norm, inside a folder for its kind of norm, named as InfoLEG
(Ministerio de Justicia) names the kinds. Ley 25.326 (personal data protection) is
`leyes/2000/ley-25326/`, DNU 70/2023 is `decretos-de-necesidad-y-urgencia/2023/dnu-70-2023/`, Decreto-Ley 1285/1958 is
`decretos-leyes/decreto-ley-1285-1958/`.

## Top-level folders

- `leyes/<year>/`: the Leyes (7,683), one folder each named `ley-<number>`, in a folder for the year of
  sanción, or of publication where the record gives no sanción, as `data/acts.json` or the trailers (`Enacted:`,
  `Published:`) of the law's own commits record it: `leyes/1983/ley-22802/`. A year folder holds at most a few hundred
  laws. The 10 laws with no date recorded are in `leyes/sin-fecha/` (ley-13064, ley-14250, ley-17671, ley-18345, ley-19550, ley-19945, ley-20744, ley-22431, ley-24522, ley-27351); no year is
  guessed. The Régimen Penal Tributario (Ley 27.430, title IX) is `leyes/2017/regimen-penal-tributario/`.
- `decretos-de-necesidad-y-urgencia/<year>/`: the decretos de necesidad y urgencia
  (1,018), `dnu-<number>-<year>`, by the year in their name.
- `decretos-leyes/`: the decretos-leyes (547), `decreto-ley-<number>-<year>`.
- `codigos/`: the codes (6): `codigos/codigo-civil-y-comercial/`, `codigos/codigo-penal/`,
  `codigos/codigo-procesal-civil-y-comercial/`, `codigos/codigo-procesal-penal/`,
  `codigos/codigo-procesal-penal-federal/`, `codigos/codigo-aduanero/`.
- `constitucion/`: the Constitution as reformed in 1994, with `notes.json`.
- `international/`: the human-rights declarations with constitutional rank (Constitution art. 75 inc. 22), one
  folder each.
- `data/`: the tables the tools and global-law read: `acts.json` and `versions.json` (the consolidated acts and the day
  each version took effect), `laws.csv`, `commits.csv`, `provisions.tsv`, `assets.tsv`, `paths.json` (each norm's id and
  its folder), and the README charts.
- `tools/`: the build, append, check and reading scripts (`on.py` and `en_vigor_el.py` read a norm on a given day).
- `vulnerabilities/` and `visualisations/`: each holds only a README so far.

`data/paths.json` maps every norm's id (the folder's own name, which `data/versions.json`, the tools and the commit
authors `<id>@infoleg.invalid` use) to its folder: `ley-25326` -> `leyes/2000/ley-25326`.

## Inside a norm's folder

- `README.md`: the norm's provisions or versions and when each changed.
- `art-001.md`, `art-1198.md`, ...: one file per article; `preambulo.md`, `cierre.md` and the like for the opening and
  closing text; `texto.md` for a norm kept as one file.

## The move of 2026-12-17

Until 2026-12-17 every norm's folder was at the top of the repository (`ley-20744/`, `dnu-70-2023/`,
`codigo-penal/`). The commit `Layout: Leyes, DNU, decretos-leyes and codes in folders by kind` moved them, file for
file, with no change to any text, and added `data/paths.json`; commits before it hold the old paths. `git log --follow`
follows a file across the move (`data/provisions.tsv` names each file as it was in the commit it gives), and
`tools/on.py` and `tools/en_vigor_el.py` take a norm's id and read either layout.
