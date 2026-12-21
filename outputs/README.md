# Generated research artifacts

Run `python src/build.py` from the repository root. The pipeline regenerates the analytical CSVs, twelve PNG figures, data manifest and SQLite database. Execute `jupyter nbconvert --to notebook --execute research.ipynb --output research.executed.ipynb` after building. GitHub Actions is configured to package the generated artifacts; see the Actions tab for actual run status and downloads. The outputs are conditional research results, not investment recommendations.
