from typing import Any, Dict, List, Union

import meteorjson


def jsonify(data: Union[Dict[str, Any], List[Any]]) -> str:
    """
    This function serializes input data to a json string

    Attributes:
        data: dict or list to serialize as JSON response
    """
    output_binary = meteorjson.dumps(data)
    output_str = output_binary.decode("utf-8")
    return output_str
