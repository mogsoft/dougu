import xarray as xr
import toolviper.utils.logger as logger


class Erdtree:
    def __init__(self, data):
        self.data_ = data
        self.path_ = data.name
        self.datatree_ = []

    def search(self, query, path=None):
        self.datatree_ = []
        self._search(query, path=path)

        if path is None:
            path = self.data_.name

        # Now check the subtrees
        for tree in self.datatree_:
            self._search(query=query, path=".".join([path, tree]), accessor=tree)

    def _search(self, query, path=None, accessor=None):
        if path is None:
            path = self.data_.name

        data = self.data_
        if accessor is not None:
            data = self.data_[accessor]

        if query in data.dims:
            logger.info(f"{path}.dims.{query}")
        if query in data.coords:
            logger.info(f"{path}.coords['{query}']")

        # Check attributes
        result_ = Erdtree.find_string(data=data.attrs, query=query)
        processed_ = None if result_ is None else list(result_)
        if processed_ is not None:
            processed_ = "".join([f"['{key_}']" for key_ in processed_])
            logger.info(f"{path}.attrs{processed_}")

        for key, value in data.items():
            if isinstance(value, xr.core.datatree.DataTree) and (accessor is None):
                self.datatree_.append(key)

            if isinstance(value, xr.core.datatree.DataArray):
                if key.lower() == query.lower():
                    logger.info(f"{path}.{key}")

    @staticmethod
    def find_string(data, query):
        """Find the first case-insensitive substring match in nested data.

        Dictionaries and lists are traversed depth first in insertion order.
        The returned tuple contains dictionary keys and list indices leading
        to the matching string or dictionary key; ``None`` means no match.
        """
        query = query.casefold()
        pending = [(False, data, ())]

        while pending:
            is_key, value, path = pending.pop()

            if is_key:
                if isinstance(value, str) and query in value.casefold():
                    return path
            elif isinstance(value, str):
                if query in value.casefold():
                    return path
            elif isinstance(value, dict):
                for key in reversed(value):
                    child = value[key]
                    child_path = path + (key,)
                    pending.append((False, child, child_path))
                    pending.append((True, key, child_path))
            elif isinstance(value, list):
                for index in range(len(value) - 1, -1, -1):
                    pending.append((False, value[index], path + (index,)))

        return None