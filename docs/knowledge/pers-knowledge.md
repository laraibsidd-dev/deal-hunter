# Deal Hunter project knowledge

## Guarded catalog alias learning

The ingest and rescore pipeline uses one catalog-backed normalizer per batch. When AI identifies a known product, an exact title phrase can be saved as an alias if its letters and digits match an existing curated alias and the catalog has one unambiguous owner. The catalog provides the product identity and pricing inputs. Learned aliases match on token boundaries after the existing local matching stages. They can be reused without an AI request.

The first eligible proposal initializes the bundled catalog if it is empty. A batch may add one alias, and a product may have at most five AI aliases. SQLite serializes collision and cap checks with the alias insert. Before changing these guards, verify a trusted alias can still win and a nearby hardware variant keeps its own score.

For Windows verification of a copied checkout, point `UV_PROJECT_ENVIRONMENT` at a separate Windows environment and use `uv sync --locked --extra dev`. Async pytest needs Windows loopback. Disable dotenv loading and use temporary databases for mocked runs. The [M4 task packet](../tasks/guarded-catalog-alias-learning.md) records the exact environment and results.
