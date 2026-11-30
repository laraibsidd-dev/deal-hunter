"""CatalogService — the scalable product catalog.

The hardware DB moves from an in-memory JSON to SQLite tables (`products`,
`product_aliases`, `product_specs`, `msrp_history`). This service:
- loads a bundled seed (from the legacy JSON) into the DB idempotently,
- exposes an alias→product lookup map for the normalizer,
- lets products be enriched over time (source=curated|bundled|ai) without breaking
  the human-curated anchors.
"""
from __future__ import annotations

import json
import logging
import re
from pathlib import Path

from sqlalchemy import text
from sqlmodel import Session, col, select

from deal_hunter.db.models import MsrpHistory, Product, ProductAlias

logger = logging.getLogger(__name__)

_DATA_DIR = Path(__file__).parent.parent / "data"
DEFAULT_SEED = _DATA_DIR / "hardware_db.json"
_TRUSTED_SOURCES = frozenset({"curated", "bundled"})
_MAX_LEARNED_ALIASES = 5


def _compact_alias(alias: str) -> str:
    return re.sub(r"[^a-z0-9]", "", alias.lower())


def _sluggify(name: str) -> str:
    return "".join(c for c in name.lower() if c.isalnum() or c in "-_ ").strip().replace(" ", "-")


class CatalogService:
    """Upsert + query products and aliases from the catalog tables."""

    def __init__(self, engine, seed_path: Path = DEFAULT_SEED) -> None:
        self._engine = engine
        self._seed_path = seed_path

    # --- seeding ---
    def seed_from_json(self, *, only_if_empty: bool = False) -> int:
        """Load the bundled JSON into `products` + `product_aliases` idempotently."""
        if not self._seed_path.exists():
            logger.warning("Catalog seed not found at %s", self._seed_path)
            return 0

        raw = json.loads(self._seed_path.read_text(encoding="utf-8"))
        count = 0
        with Session(self._engine) as session:
            session.exec(text("BEGIN IMMEDIATE"))
            if only_if_empty and session.exec(select(Product.id).limit(1)).first() is not None:
                return 0
            for category in ("gpu", "cpu", "ram", "ssd", "monitor", "motherboard", "psu"):
                for entry in raw.get(category, []):
                    hw_id = entry.get("id") or _sluggify(entry["name"])
                    existing = session.exec(
                        select(Product).where(Product.hardware_id == hw_id)
                    ).first()
                    specs_json = json.dumps(entry.get("specs", {}))
                    mining = hw_id in raw.get("mining_popular_gpus", [])

                    if existing:
                        if not existing.msrp_inr:
                            existing.msrp_inr = entry.get("msrp_inr")
                        if not existing.release_date:
                            existing.release_date = entry.get("release_date")
                        if not existing.specs_json:
                            existing.specs_json = specs_json
                        prod = existing
                    else:
                        prod = Product(
                            hardware_id=hw_id,
                            canonical_name=entry["name"],
                            category=category,
                            brand=entry.get("brand", ""),
                            series=entry.get("series", ""),
                            generation=entry.get("generation", ""),
                            release_date=entry.get("release_date"),
                            msrp_inr=entry.get("msrp_inr"),
                            source="curated",
                            confidence=1.0,
                            specs_json=specs_json,
                            mining_popular=mining,
                        )
                        session.add(prod)
                        session.flush()

                    # aliases
                    for alias in entry.get("aliases", []):
                        al = session.exec(
                            select(ProductAlias).where(
                                ProductAlias.product_id == prod.id,
                                ProductAlias.alias == alias.lower(),
                            )
                        ).first()
                        if al is None:
                            session.add(ProductAlias(
                                product_id=prod.id, alias=alias.lower(), confidence=1.0,
                            ))

                    # MsrpHistory
                    if entry.get("msrp_inr"):
                        session.add(MsrpHistory(
                            product_id=prod.id,
                            msrp_inr=entry["msrp_inr"],
                            source="seed",
                        ))
                    count += 1
            session.commit()

        logger.info("Catalog seeded: %d products", count)
        return count

    # --- lookup map for the normalizer ---
    def alias_rows(self):
        """Return aliases and their products, with curated aliases taking precedence."""
        with Session(self._engine) as session:
            return session.exec(
                select(ProductAlias, Product)
                .join(Product)
                .order_by(col(ProductAlias.source) == "ai", col(ProductAlias.confidence).desc(), col(ProductAlias.id))
            ).all()

    def alias_map(self) -> dict[str, tuple[int, str, str, float]]:
        """Build {alias_lower: (product_id, category, canonical_name, confidence)}."""
        out: dict[str, tuple[int, str, str, float]] = {}
        for alias, prod in self.alias_rows():
            out.setdefault(alias.alias, (prod.id, prod.category, prod.canonical_name, alias.confidence))
        return out

    def learn_alias(self, alias: str, canonical_name: str, category: str, confidence: float) -> Product | None:
        """Store a formatting variant of an existing trusted alias in SQLite."""
        compact = _compact_alias(alias)
        if len(compact) < 4 or not (any(c.isalpha() for c in compact) and any(c.isdigit() for c in compact)):
            return None

        with Session(self._engine, expire_on_commit=False) as session:
            # The catalog has no global unique alias constraint. Serialize the checks and write.
            session.exec(text("BEGIN IMMEDIATE"))
            rows = session.exec(select(ProductAlias, Product).join(Product)).all()
            if any(row.alias == alias for row, _ in rows):
                return None
            related = [
                (row, product, key)
                for row, product in rows
                if (key := _compact_alias(row.alias)) and (key.startswith(compact) or compact.startswith(key))
            ]
            # A prefix shared by several products can be a base model or one of its variants.
            if len({product.id for _, product, _ in related}) != 1:
                return None
            for anchor, product, key in related:
                if key == compact and anchor.source in _TRUSTED_SOURCES and product.source in _TRUSTED_SOURCES:
                    break
            else:
                return None
            if product.category != category or product.canonical_name.casefold() != canonical_name.strip().casefold():
                return None
            if not product.msrp_inr or product.msrp_inr < 0:
                return None
            if sum(row.source == "ai" and row.product_id == product.id for row, _ in rows) >= _MAX_LEARNED_ALIASES:
                return None

            session.add(ProductAlias(product_id=product.id, alias=alias, source="ai", confidence=confidence))
            session.commit()
            return product

    def find_by_id(self, product_id: int) -> Product | None:
        with Session(self._engine) as session:
            return session.get(Product, product_id)
