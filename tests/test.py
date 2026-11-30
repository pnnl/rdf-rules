from pathlib import Path
test_dir = Path(__file__).parent.relative_to(Path('.').absolute())
data_dir = test_dir / 'data'
query_dir = test_dir / 'queries'

import pytest
regression = "regression"
@pytest.fixture(scope="session")
def lazy_datadir() -> Path:
    return data_dir / regression
@pytest.fixture(scope="session")
def original_datadir() -> Path:
    return data_dir / regression

from rdflib import Graph
def is_eq(g1: Graph|str, g2: Graph|str):
    from rdflib import Graph
    g1 = Graph().parse(data=g1, format='text/turtle') if isinstance(g1, str) else g1
    g2 = Graph().parse(data=g2, format='text/turtle') if isinstance(g2, str) else g2
    from rdflib.compare import isomorphic
    return isomorphic(g1, g2)

def check_fn(obtained_fn, expected_fn):
    o, e = map(lambda f: open(f).read(), (obtained_fn, expected_fn))
    if not is_eq(o, e): raise AssertionError
    # for file_regression.check(r, check_fn=check_fn, extension='.ttl')


def unstar(ts):
    from rdf_engine.data import reification
    return reification.standard(ts)

def anonids(ts):
    _ = ts
    from rdf_rules.prefixes import prefixes
    p = prefixes['anon.id']
    from pyoxigraph import BlankNode as BN
    from functools import cache
    @cache  # to not make a new bn for each n
    def mka(n):
        uri = n.value
        if uri.startswith(p) or (uri.startswith('urn:anon:hash:')):
            return BN()
        else: return n
    from pyoxigraph import Triple as T
    _ = (T(mka( t.subject), t.predicate,    t.object) for  t in _)
    _ = (T(     t.subject,  t.predicate,mka(t.object)) for t in _)
    yield from _


def serialize(ts, anon=True):
    _ = ts
    _ = unstar(_)
    if anon: _ = anonids(_)
    from rdflib import Graph
    g = Graph()
    sep = '.\n'
    _ = sep.join(str(t) for t in _ )
    if _:
        if not _.endswith(sep):
            _ = _ + sep
    g.parse(data=_, format='nt')
    _ = g.serialize(format='turtle', )
    return _


def f(df):
    df.columns
    from pandas import DataFrame
    _ = {'p':1}
    return DataFrame([_])

import rdf_rules.rule as rule
import pandas as pd
from json import load as jload
import rdf_rules.data.json as rj
import rdf_rules.data.rdf as rr
import rdf_rules.construct as cr
import rdf_rules.ontology as orr
specs = [
# construct
(Path(query_dir  / 'test.rq'), {} ),
(cr.Str(Path(query_dir  / 'test.rq').read_text()),  {}),
# ontology
((Path(data_dir  / 'test-ontology.ttl'), 'inference'), {} ),
((Path(data_dir  / 'test-ontology.ttl'), 'validation'), {} ),
# csv
(pd.read_csv(Path(data_dir / 'test.csv')), {'name': 'test'}), 
(Path(data_dir / 'test.csv'),  {}),
# json
(rj.Str(open(Path(data_dir / 'test.json')).read()), {'name': 'test', 'additional_params': {'additionalk':'additionalv'} }),
(rj.Str(open(Path(data_dir / 'test.json')).read()), {'name': 'test',  'null_values': {'null'} }),
(jload(open(Path(data_dir / 'test.json'))), {'name': 'test', 'additional_params': {'additionalk':'additionalv'} }), 
# rdf
(Path(data_dir / 'test.json'),  {'additional_params': {'additionalk':'additionalv'}}),
( rr.TTL.type.Str(Path(data_dir / 'test.ttl').read_text()),  {'name': 'test' }),
# xl
(Path(data_dir / 'test.xlsx'), {'additional_params': {'additionalk':'additionalv'},
    'reading_args': {'sheet_name': 'Sheet0', 'skiprows': 3, 'usecols': 'F:H',  } }),
([1,2,3,'a','b','c'], {'name': 'test'}),
(Path(data_dir / 'test.parquet'),  {}),
# pydf
((f,  Path(query_dir / 'query.rq')), {} ),
]
@pytest.mark.parametrize('spec',specs)
def test_rule(spec, file_regression):
    p, kw = spec
    r = rule.make(p, **kw)

    if isinstance(r, orr.Shifty):
        s = Store()
        # using fakedata.mapping.rq to mark mapped data
        _ = rr.TTLReader(data_dir / 'test.ttl', additional_params={'path': 'fakedata.mapping.rq' } )
        from pyoxigraph import Quad
        s.bulk_extend(Quad(*t) for t in _())
        _ = rr.TTLReader(data_dir / 'test-ontology.ttl', )
        s.bulk_extend(Quad(*t) for t in _())
        # from pyoxigraph import serialize as os, RdfFormat
        # os(s, format=RdfFormat.TURTLE, output='_.ttl')
    else:
        s = Store()
    data(r, file_regression, s=s)
from pyoxigraph import Store
def data(rule, file_regression, s=Store()):
    _ = rule(s)
    _ = rule(s)  # twice to make sure it returns data
    _ = serialize(_)
    assert(len(_)>5) # gimme /something/
    file_regression.check(_, check_fn=check_fn, extension='.ttl')


@pytest.mark.parametrize('remove_null', [True, False])
def test_engine(remove_null):
    from rdf_rules.engine import run
    db = run(
        data_rules=[ data_dir / 'test.csv' ],
        ontologies=[data_dir / 'test-ontology.ttl'],
        remove_null=remove_null,
        # using fakedata.mapping.rq to mark mapped data
        rules=[(data_dir / 'test.ttl', {'additional_params': {'path': 'fakedata.mapping.rq' } } ) ,  ],
        )

    wonulls, nulls = 475, 479
    assert(wonulls < nulls)
    if remove_null == True:
        assert(len(db) == wonulls) # good enough i guess b/c i tested rules separately
    else:
        assert(len(db) == nulls)

    # so, no data regression
