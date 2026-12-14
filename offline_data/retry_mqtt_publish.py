'''Attempts to republish data that is stored locally due to previous
unsuccessful attempts at publishing via MQTT
'''
import json
import os
from collections.abc import Iterator
from typing import Any


def read_jsonl(filepath: str) -> Iterator[dict[str, Any]]:
    '''Lazily reads in the jsonl field, yielding each measurement
    as a dictionary.
    '''
    with open(filepath, 'r') as fi:
        for line in fi:
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue


def main() -> None:
    # Get list of jsonl files in current directory
    replay_files = [fi for fi in os.listdir('.') if fi.endswith('jsonl')]

    # Iterate through each file
    for fi in replay_files:
        for record in read_jsonl(fi):
            print(record)
