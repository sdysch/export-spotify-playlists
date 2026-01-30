import yaml


def load_secrets(file):
    with open(file, 'r') as f:
        return yaml.safe_load(f)

