"""Print a deterministic worksheet model, not a simulation of kubelet timing."""
import json
from pathlib import Path


def states(fixture):
    old, new = fixture['initial'], fixture['edit']
    env, key = fixture['env_key'], fixture['file_key']
    # Columns: current process environment, next directory read, already
    # cached reader value (unless explicitly reloaded), separate subPath example.
    start = (old[env], old[key], old[key], old[key])
    return {
        'start': start,
        'source-edited-before-projection': start,
        'projected-before-reload': (old[env], new[key], old[key], old[key]),
        'reader-reloaded': (old[env], new[key], new[key], old[key]),
        'fresh-creation-from-new-source': (new[env], new[key], new[key], new[key]),
    }


if __name__ == '__main__':
    inputs = json.loads(Path(__file__).with_name('refresh-states.json').read_text())
    print('event | env | next directory read | cached reader | separate subPath')
    for event, values in states(inputs).items():
        print(' | '.join((event, *values)))
