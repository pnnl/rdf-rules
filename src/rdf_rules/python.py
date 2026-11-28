from .construct import path
from .base import BaseMeta
from pandas import DataFrame

class types:
    from typing import Callable
    dfCallable = Callable[[DataFrame], DataFrame]

class SelectQuery(str): ...

from .prefixes import prefixes
class QueryProc(BaseMeta):
    def __init__(self, *, query: SelectQuery | None = None, path: path.type | None = None,
            func = types.dfCallable,
            data_prefix=prefixes['data'],
            data_id_prefix=prefixes['anon.id'],
            json2rdf_options = {},
            additional_params = {},
            null_values = {},):
        assert(query or path)
        assert(not (query and path))
        self.path = path
        self.query = query if query else path.read_text()
        self.func_name = get_fully_qualified_name(func)
        self.func = func
        # for Table
        self.data_prefix = data_prefix
        self.data_id_prefix =data_id_prefix
        self.json2rdf_options = {**json2rdf_options, **{'subject_id_keys':('index',)}}
        self.null_values = null_values
        self.additional_params = additional_params

    def table(self, df):
        from .data.table import Table
        return Table(df,
            data_prefix=self.data_prefix, data_id_prefix=self.data_id_prefix,
            json2rdf_options=self.json2rdf_options,)
    

    from pyoxigraph import Store
    def data(self, db: Store=Store()):
        _ = self.query
        _ = db.query(_)
        idf = query_result_to_dataframe(_)
        odf: DataFrame = self.func(idf)
        assert('index' not in odf.columns )
        _ = self.table(odf).data(self.Store())
        _s = self.Store()
        _s.bulk_extend(_)
        dq = f'prefix : <{self.data_prefix}> \n construct {{?s ?p ?o}} where {{?_dk :data ?_l. ?_l ?_li ?s. ?s ?p ?o.  }}'
        _ = _s.query(dq)
        yield from _

    def params(self):
        return {
            'function': self.func_name,
            **self.additional_params }


def get_fully_qualified_name(func) -> str:
    module =    getattr(func, "__module__",     '')
    qualname =  getattr(func, "__qualname__",   getattr(func, "__name__", str(func)))
    if module and module not in {"builtins", '__main__'}:
        return f"{module}.{qualname}"
    else:
        return qualname
# callable goes to the (main) constructor dispatch


from pyoxigraph import QuerySolutions
def query_result_to_dataframe(result: QuerySolutions) -> DataFrame:
    """Convert a PyOxigraph SELECT result into a pandas DataFrame."""
    if not isinstance(result, QuerySolutions):
        raise TypeError("Expected a SELECT query result (QuerySolutions)")
    columns = [variable.value for variable in result.variables]

    def to_value(term):
        if term is None:
            return None  # Unbound variable, e.g. from OPTIONAL
        else:
            return getattr(term, "value", str(term)) # cant assume homogeneous dtype

    _ =  DataFrame(
        ([to_value(row[i]) for i in range(len(columns))] for row in result),
        columns=columns,
    )
    _ = _.convert_dtypes()
    return _
