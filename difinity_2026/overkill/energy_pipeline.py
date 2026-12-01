"""Enterprise-grade, cloud-native, AI-ready energy aggregation framework.

Computes energy (MWh) by region from 5-minute MW readings.
(The SQL version is 4 lines: energy.sql.)
"""

from __future__ import annotations

import abc
import csv
import functools
import logging
import time
from collections import defaultdict
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal
from enum import Enum
from typing import Callable, Generic, Iterable, Iterator, Protocol, TypeVar

logging.basicConfig(level=logging.WARNING, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("energy.framework")

T = TypeVar("T")
R = TypeVar("R")


# ---------------------------------------------------------------- configuration
class Granularity(Enum):
    FIVE_MINUTES = 5


@dataclass(frozen=True)
class PipelineConfig:
    source_path: str = "scada.csv"
    granularity: Granularity = Granularity.FIVE_MINUTES
    minutes_per_hour: int = 60
    retries: int = 3
    precision: str = "0.01"
    enable_validation: bool = True
    feature_flags: dict[str, bool] = field(default_factory=lambda: {"use_decimal": True, "strict_mode": True})

    @property
    def intervals_per_hour(self) -> int:
        return self.minutes_per_hour // self.granularity.value


# ---------------------------------------------------------------- domain model
@dataclass(frozen=True)
class Reading:
    region: str
    settlementdate: str
    mw: Decimal


@dataclass
class RegionEnergy:
    region: str
    mwh: Decimal = Decimal("0")


# ---------------------------------------------------------------- cross-cutting concerns
def retry(times: int) -> Callable[[Callable[..., R]], Callable[..., R]]:
    def decorator(fn: Callable[..., R]) -> Callable[..., R]:
        @functools.wraps(fn)
        def wrapper(*args, **kwargs) -> R:
            for attempt in range(1, times + 1):
                try:
                    return fn(*args, **kwargs)
                except Exception as exc:  # noqa: BLE001
                    logger.warning("attempt %s/%s failed: %s", attempt, times, exc)
                    time.sleep(0.01 * attempt)
            raise RuntimeError(f"{fn.__name__} failed after {times} attempts")
        return wrapper
    return decorator


def timed(fn: Callable[..., R]) -> Callable[..., R]:
    @functools.wraps(fn)
    def wrapper(*args, **kwargs) -> R:
        start = time.perf_counter()
        try:
            return fn(*args, **kwargs)
        finally:
            logger.info("%s took %.4fs", fn.__qualname__, time.perf_counter() - start)
    return wrapper


# ---------------------------------------------------------------- abstractions
class Source(Protocol[T]):
    def read(self) -> Iterator[T]: ...


class Validator(abc.ABC, Generic[T]):
    @abc.abstractmethod
    def validate(self, item: T) -> bool: ...


class Transformer(abc.ABC, Generic[T, R]):
    @abc.abstractmethod
    def transform(self, items: Iterable[T]) -> R: ...


class Sink(abc.ABC, Generic[T]):
    @abc.abstractmethod
    def write(self, item: T) -> None: ...


# ---------------------------------------------------------------- implementations
class CsvReadingSource:
    def __init__(self, config: PipelineConfig) -> None:
        self.config = config

    @retry(times=3)
    def read(self) -> Iterator[Reading]:
        with open(self.config.source_path, newline="", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        for row in rows:
            yield Reading(row["region"], row["settlementdate"], Decimal(row["mw"]))


class NonNegativeMwValidator(Validator[Reading]):
    def validate(self, item: Reading) -> bool:
        return item.mw >= 0


class RegionValidator(Validator[Reading]):
    VALID = {"NSW1", "VIC1", "QLD1", "SA1", "TAS1"}

    def validate(self, item: Reading) -> bool:
        return item.region in self.VALID


class CompositeValidator(Validator[Reading]):
    def __init__(self, validators: list[Validator[Reading]]) -> None:
        self.validators = validators

    def validate(self, item: Reading) -> bool:
        return all(v.validate(item) for v in self.validators)


class PowerToEnergyStrategy(abc.ABC):
    @abc.abstractmethod
    def convert(self, mw: Decimal, config: PipelineConfig) -> Decimal: ...


class IntervalEnergyStrategy(PowerToEnergyStrategy):
    def convert(self, mw: Decimal, config: PipelineConfig) -> Decimal:
        return mw / Decimal(config.intervals_per_hour)


class StrategyFactory:
    _registry: dict[Granularity, type[PowerToEnergyStrategy]] = {Granularity.FIVE_MINUTES: IntervalEnergyStrategy}

    @classmethod
    def create(cls, granularity: Granularity) -> PowerToEnergyStrategy:
        return cls._registry[granularity]()


class RegionEnergyAggregator(Transformer[Reading, list[RegionEnergy]]):
    def __init__(self, config: PipelineConfig, validator: Validator[Reading]) -> None:
        self.config = config
        self.validator = validator
        self.strategy = StrategyFactory.create(config.granularity)

    @timed
    def transform(self, items: Iterable[Reading]) -> list[RegionEnergy]:
        buckets: dict[str, RegionEnergy] = defaultdict(lambda: RegionEnergy(region=""))
        for item in items:
            if self.config.enable_validation and not self.validator.validate(item):
                logger.warning("dropping invalid reading %s", item)
                continue
            bucket = buckets[item.region]
            bucket.region = item.region
            bucket.mwh += self.strategy.convert(item.mw, self.config)
        quantum = Decimal(self.config.precision)
        return [RegionEnergy(r, b.mwh.quantize(quantum, rounding=ROUND_HALF_UP)) for r, b in sorted(buckets.items())]


class ConsoleSink(Sink[RegionEnergy]):
    def write(self, item: RegionEnergy) -> None:
        print(f"{item.region:<6} {item.mwh:>10}")


# ---------------------------------------------------------------- orchestration
class Pipeline:
    def __init__(self, source: Source[Reading], transformer: Transformer[Reading, list[RegionEnergy]], sink: Sink[RegionEnergy]) -> None:
        self.source, self.transformer, self.sink = source, transformer, sink

    @timed
    def run(self) -> None:
        for result in self.transformer.transform(self.source.read()):
            self.sink.write(result)


class PipelineBuilder:
    def __init__(self) -> None:
        self.config = PipelineConfig()

    def with_config(self, config: PipelineConfig) -> PipelineBuilder:
        self.config = config
        return self

    def build(self) -> Pipeline:
        validator = CompositeValidator([NonNegativeMwValidator(), RegionValidator()])
        return Pipeline(CsvReadingSource(self.config), RegionEnergyAggregator(self.config, validator), ConsoleSink())


if __name__ == "__main__":
    PipelineBuilder().with_config(PipelineConfig()).build().run()
