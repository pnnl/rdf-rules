
#from collections.abc import Callable # can't use callable return sigs with dispatch
class Maker:
    # dispatch does not work with beartype_this_package 
    # https://github.com/beartype/plum/issues/291
    # but this class is a workaround
    def __call__(self, *p , **kw):
        return self.make(*p, **kw)

    from plum import dispatch
    from rdf_engine.rules import Rule

    @dispatch
    def make(self, r: Rule) -> Rule:
        """pass through (dispatch only checks if it's callable)"""
        return r
    
    import pandas as pd
    from .data import table as tr
    @dispatch
    def make(self, path: tr.paths.type.csv, **options) -> tr.CSVReader:
        return self.tr.CSVReader(path, **options)
    @dispatch
    def make(self, path: tr.paths.type.pqt, **options) -> tr.ParquetReader:
        return self.tr.ParquetReader(path, **options)
    @dispatch
    def make(self, path: tr.paths.type.xl, **options) -> tr.ExcelReader:
        return self.tr.ExcelReader(path, **options)
    @dispatch
    def make(self, df: pd.DataFrame, **options) -> tr.Table:
        return self.tr.Table(df, **options)

    from .data import json as jr
    @dispatch
    def make(self, path: jr.path.type, **options) -> jr.JsonReader:
        return self.jr.JsonReader(path, **options)
    @dispatch
    def make(self, json: list | dict | jr.Str, **options) -> jr.JSON:
        return self.jr.JSON(json, **options)

    from .data import rdf as rr
    @dispatch
    def make(self, path: rr.paths.type.ttl, **options) -> rr.TTLReader:
        return self.rr.TTLReader(path, **options)
    @dispatch
    def make(self, ttl: rr.TTL.type.Str, **options) -> rr.TTL:
        return self.rr.TTL(ttl, **options)

    from . import construct as cr
    @dispatch
    def make(self, path: cr.path.type, **options) -> cr.ConstructQuery:
        return self.cr.ConstructQuery(path=path, **options)
    @dispatch
    def make(self, query: cr.Str, **options) -> cr.ConstructQuery:
        return self.cr.ConstructQuery(query=query, **options)

    from . import ontology as orr
    @dispatch
    def make(self, ontology: orr.types.path.type, mode: orr.types.modes, **options) -> orr.Shifty:
        return self.orr.Shifty(mode, ontology, **options)

    from . import python as py
    @dispatch
    def make(self, func: py.types.dfCallable, path: py.path.type, **options) -> py.QueryProc:
        return self.py.QueryProc(path=path, func=func, **options)
    @dispatch
    def make(self, func: py.types.dfCallable, query: py.SelectQuery, **options) -> py.QueryProc:
        return self.py.QueryProc(query=query, func=func, **options)

    @dispatch
    def make(self, p: tuple, **options):
        return self(*p, **options)

make = Maker()
