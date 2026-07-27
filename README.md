# D3FEND Skill

This repository contains a D3FEND skill to query
the [D3FEND knowledge graph](https://d3fend.mitre.org/)
via an LLM.

The skill uses python, rdflib and pyoxigraph
to optimize the queries to the D3FEND knowledge graph.

## Contributing

Please, see [CONTRIBUTING.md](CONTRIBUTING.md) for more details on:

- using [pre-commit](CONTRIBUTING.md#pre-commit);
- following the git flow and making good [pull requests](CONTRIBUTING.md#making-a-pr).

## Using this repository

You can create new projects starting from this repository,
so you can use a consistent CI and checks for different projects.

The [adr](docs/adr/) directory contains a track of all architecture decision records:
you should really use it.

See the explanations in the [CONTRIBUTING.md](CONTRIBUTING.md) file.

## Testing github actions

Tune the Github pipelines in [.github/workflows](.github/workflows/).

To speed up the development, you can test the pipeline with [act](https://github.com/nektos/act).
Its installation is beyond the scope of this document.

To test the pipeline locally and ensure that secrets (e.g., service accounts and other credentials)
are correctly configured, use:

```bash
# Run a specific job in the pipeline
act -j test -s CI_API_TOKEN="$(cat gh-ci.json)" \
     -s CI_ACCOUNT=my-secret-account
```

## Testing gitlab-ci

Tune the Gitlab pipelines in [.gitlab-ci.yml](.gitlab-ci.yml).

To speed up the development, you can test the pipeline with gitlab-ci-local.
Its installation is beyond the scope of this document.

```bash
gitlab-ci-local --file .gitlab-ci.yaml super-linter
```
